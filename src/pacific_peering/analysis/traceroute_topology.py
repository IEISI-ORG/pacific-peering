"""Cross-check Atlas traceroutes against RIS-observed neighbors (Validation Rule 1).

Resolves each traceroute hop to an ASN, collapses the result into an
AS-level path, and checks whether the AS immediately upstream of the
target ASN in that path also shows up as a RIS-observed neighbor (Phase
1a's `fishbowl.json`). Per task_plan.md's Validation Rules, an
ASN-to-ASN adjacency only counts as established once RIS and an Atlas
traceroute agree on it — this module is that agreement check, not a
full topology map yet (that needs many more measurements than the one
Phase 1b has produced so far).
"""

from __future__ import annotations

import ipaddress
import json
import logging
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from pacific_peering.analysis.fishbowl import DEFAULT_SUMMARY_PATH
from pacific_peering.analysis.hop_geolocation import LOCATED_ROUTERS, resolve_hostname
from pacific_peering.analysis.ip_resolution_cache import DEFAULT_CACHE_PATH, IpResolutionCache
from pacific_peering.analysis.ixp_lan_registry import (
    DEFAULT_REGISTRY_PATH,
    IxpLanEntry,
    classify_ixp_fabric,
    hub_city_of,
    load_ixp_lan_registry,
)
from pacific_peering.analysis.ptr_lookup import PtrLookupFailed, reverse_dns_checked
from pacific_peering.discovery.ixp_overrides import ROUTE_SERVER, find_port_override, in_override_lan
from pacific_peering.discovery.peeringdb import resolve_ip_via_netixlan
from pacific_peering.discovery.prefix_asn_overrides import find_prefix_override
from pacific_peering.ris.ripestat import resolve_ip_to_asns

logger = logging.getLogger(__name__)

DEFAULT_ATLAS_PARSED_DIR = Path("data/atlas/parsed")
DEFAULT_TRIANGULATION_DIR = Path("data/analysis/triangulation")


@dataclass(frozen=True)
class HopResolution:
    """One traceroute hop resolved to whichever ASN(s) its address(es) belong to.

    An empty `asns` means no specific member ASN could be identified.
    `ixp_context` fills in what we still know in that case: the hop is
    confirmed IXP fabric (exchange known, in/out-of-fishbowl per
    `ixp_lan_registry`, possibly "TBA"), even without a member match.
    Both being empty/None means genuinely unresolved (e.g. private/CGNAT).
    """

    hop: int
    addresses: tuple[str, ...]
    asns: tuple[int, ...]
    resolution_source: str | None  # "bgp", "peeringdb_netixlan", "ixp_override", "ixp_route_server", ...
    ixp_context: dict | None = None  # {"ix_id", "name", "in_fishbowl"}, when known


def _is_private_address(address: str) -> bool:
    """RFC1918/link-local/loopback addresses never resolve to a real ASN globally.

    Common in this region's traceroutes specifically because several
    Pacific carriers don't have enough public IPv4 space for their own
    internal infrastructure and use private addressing for it (per the
    project owner) — confirmed concretely in the AS9471->AS10131
    measurement, where every hop between two publicly-routed AS9471/
    AS10131 addresses was RFC1918. These hops carry no ASN information
    at all, in either direction — not "unknown," just structurally
    unknowable — so they must not be treated the same as a genuinely
    unresolvable *public* address, which at least could plausibly be
    some other real, undetermined AS.
    """
    try:
        return ipaddress.ip_address(address).is_private
    except ValueError:
        return False


def _ixp_context(entry: IxpLanEntry | None) -> dict | None:
    """The `ixp_context` dict recorded for a hop inside a known exchange's LAN."""
    if entry is None:
        return None
    return {"ix_id": entry.ix_id, "name": entry.name, "in_fishbowl": entry.in_fishbowl}


def _resolve_address(
    address: str, cache: IpResolutionCache, ixp_registry: dict[int, IxpLanEntry]
) -> tuple[int | None, str | None, dict | None]:
    """Resolve one address to (asn, source, ixp_context).

    Private addresses (see `_is_private_address`) are recognized before
    ever touching the cache or an API — cheap, purely local, and
    deliberately bypasses any stale cache entry from before this
    distinction existed (private addresses used to be cached identically
    to genuinely-unresolved ones, as `(None, None, None)`).

    ASN resolution, in order:
    1. BGP (`resolve_ip_to_asns`) — covers the general internet.
    2. PeeringDB `netixlan` exact-member lookup — the fallback for IXP
       peering-LAN addresses, which are frequently *not* announced in
       global BGP at all (discovered in loop tranche 4: `103.26.68.83`
       resolved to no ASN via BGP, but PeeringDB's netixlan table
       correctly attributes it to AS45349).

    IXP-fabric membership (`ixp_context`) is checked *independently* of
    which tier resolved the ASN, not only as a last-resort tier 3 for
    addresses neither of the above could attribute. The two facts aren't
    mutually exclusive: a hop can resolve to a real member ASN via BGP or
    netixlan *and* that same address can sit inside a known exchange's
    registered LAN prefix — e.g. a member's own peering-LAN interface.
    Missing this cost a real finding once already: a FSM->Palau
    traceroute's second-to-last hop resolved cleanly via netixlan to
    AS17893 (Palau NCC), so the old tier-3-only logic never even checked
    the registry — silently discarding that this same address
    (`103.142.153.18`) also falls inside Guam IX's registered LAN
    (`103.142.153.0/24`), direct traceroute corroboration of AS17893's
    PeeringDB-claimed Guam IX membership (Validation Rule 4).

    Results (including negative ones) are cached by IP across calls —
    the same backbone/IXP-fabric addresses recur across many
    measurements, and re-querying them every time is exactly what got
    this project rate-limited by PeeringDB in loop tranche 4.
    """
    if _is_private_address(address):
        return None, "private", None

    port_override = find_port_override(address)
    if port_override is not None:
        # Ahead of the cache: it may still hold PeeringDB's stale answer
        # (Fiji-IXP's .10 was cached as Digicel). Written back so the
        # cache stays right after the override is retired.
        override, port = port_override
        ixp_context = _ixp_context(classify_ixp_fabric(address, ixp_registry))
        result: tuple[int | None, str | None, dict | None]
        if port.role == ROUTE_SERVER:
            logger.warning(
                "%s is %s's route server (%s), seen as a traceroute hop; not crediting it to a member",
                address,
                override.name,
                port.holder,
            )
            result = (None, "ixp_route_server", ixp_context)
        else:
            result = (port.asn, "ixp_override", ixp_context)
        cache.set(address, *result)
        return result

    prefix_override = find_prefix_override(address)
    if prefix_override is not None:
        # Unannounced infrastructure space, so BGP has nothing and the
        # cache holds a gap; see `discovery.prefix_asn_overrides`.
        result = (
            prefix_override.asn,
            "prefix_override",
            _ixp_context(classify_ixp_fabric(address, ixp_registry)),
        )
        cache.set(address, *result)
        return result

    cached = cache.get(address)
    if cached is not None and in_override_lan(address):
        # The override LAN may postdate this entry (e.g. an IPv6 address
        # cached before PeeringDB's missing LAN was overridden).
        asn, source, _stale_context = cached
        ixp_context = _ixp_context(classify_ixp_fabric(address, ixp_registry))
        if asn is None and source is None and ixp_context is not None:
            source = "ixp_lan_registry"
        cache.set(address, asn, source, ixp_context)
        return asn, source, ixp_context
    if cached is not None:
        return cached

    ixp_entry = classify_ixp_fabric(address, ixp_registry)
    ixp_context = _ixp_context(ixp_entry)

    bgp_asns = resolve_ip_to_asns(address)
    if len(bgp_asns) == 1:
        result = (bgp_asns[0], "bgp", ixp_context)
    elif not bgp_asns:
        netixlan_asn = resolve_ip_via_netixlan(address)
        if netixlan_asn is not None:
            result = (netixlan_asn, "peeringdb_netixlan", ixp_context)
        else:
            result = (None, "ixp_lan_registry" if ixp_entry is not None else None, ixp_context)
    else:
        result = (None, None, ixp_context)  # ambiguous ASN; IXP-fabric membership (if any) still stands

    cache.set(address, *result)
    return result


def resolve_traceroute_hops(
    hops: list[dict],
    cache_path: Path = DEFAULT_CACHE_PATH,
    ixp_registry_path: Path = DEFAULT_REGISTRY_PATH,
    persist: bool = True,
) -> list[HopResolution]:
    """Resolve every hop's responding address(es) to an ASN (or IXP context).

    Args:
        hops: the `hops` list from one parsed Atlas traceroute record
            (each a dict with "hop" and "addresses").
        cache_path: Where to load/persist the IP-resolution cache.
        ixp_registry_path: Where to load the IXP LAN subnet registry
            from (see `ixp_lan_registry`); an empty registry (e.g. if it
            hasn't been built yet) just means tier 3 never matches.
        persist: save the cache afterwards. The feasibility check passes
            False: it re-resolves a trace just analyzed (all cache hits),
            and a batch worker saving a stale snapshot would drop entries
            other workers just added.
    """
    cache = IpResolutionCache.load(cache_path)
    ixp_registry = load_ixp_lan_registry(ixp_registry_path) if ixp_registry_path.exists() else {}
    resolved: list[HopResolution] = []
    for hop in hops:
        addresses = tuple(hop.get("addresses", []))
        resolutions = [_resolve_address(address, cache, ixp_registry) for address in addresses]
        asns = sorted({asn for asn, _source, _ctx in resolutions if asn is not None})
        source = next((s for _asn, s, _ctx in resolutions if s is not None), None)
        ixp_context = next((c for _asn, _s, c in resolutions if c is not None), None)
        resolved.append(
            HopResolution(
                hop=hop["hop"],
                addresses=addresses,
                asns=tuple(asns),
                resolution_source=source,
                ixp_context=ixp_context,
            )
        )
    if persist:
        cache.save()
    return resolved


def source_lan_asn(
    traceroute: dict,
    cache_path: Path = DEFAULT_CACHE_PATH,
    ixp_registry_path: Path = DEFAULT_REGISTRY_PATH,
    persist: bool = True,
) -> int | None:
    """ASN of the probe's own interface address, when that address is public.

    A probe on public addresses (Niue 64391: 49.156.50.5, AS55885) shows its
    own LAN gateway as the first resolved ASN of every path, which can hide
    a failover to another uplink right behind it (2026-11-11, Starlink).
    None for a private address, or a trace parsed before `source_address`
    was kept (2026-11-13).
    """
    address = traceroute.get("source_address")
    if not address or _is_private_address(address):
        return None
    (resolved,) = resolve_traceroute_hops(
        [{"hop": 0, "addresses": [address]}],
        cache_path=cache_path, ixp_registry_path=ixp_registry_path, persist=persist,
    )
    return resolved.asns[0] if len(resolved.asns) == 1 else None


@dataclass(frozen=True)
class AsHop:
    """One ASN in a resolved AS-level path, with its resolution provenance."""

    asn: int
    resolution_source: str
    contiguous_with_previous: bool  # False if 1+ unresolved hops sit between this and the prior entry
    # True when the step from the prior entry is contiguous only because of hops resolved by a
    # prefix override marked `needs_ris_for_adjacency` (`discovery.prefix_asn_overrides`): without
    # them it would be a gap or not exist. `check_neighbor_agreement` then needs RIS to agree
    # (owner, 2026-11-19, F1 option 2).
    contiguous_via_override: bool = False


def extract_as_sequence(resolved_hops: list[HopResolution]) -> list[AsHop]:
    """Collapse resolved hops into an ordered AS-level path, tracking gaps.

    Unresolved or ambiguous (multi-ASN) hops don't appear in the output,
    but they do mark the *next* resolved entry as non-contiguous with the
    previous one — this distinction matters because a "last resolved ASN
    before target" is only a real adjacency claim when there was no gap;
    across a gap (e.g. an unresolvable IXP fabric hop, or one PeeringDB
    also can't attribute), the true intermediate AS is simply unknown,
    and treating the two sides as directly adjacent would overclaim.

    Private (RFC1918/link-local) hops are the one exception, and are
    treated as fully transparent — skipped without touching gap state
    either way — rather than folded into the same "unresolved" bucket as
    genuinely-unknown public hops. Per the project owner: several Pacific
    carriers don't have enough public IPv4 for their own internal
    infrastructure, so private addressing shows up routinely inside a
    single already-identified AS's own network; unlike a real unresolved
    public hop, it can never resolve to some other ASN globally, so it
    is not evidence of an unknown intermediary and must not manufacture
    a gap that isn't there (first concretely seen, and initially
    mishandled, in the AS9471->AS10131 measurement — see task_plan.md).
    """
    sequence: list[AsHop] = []
    gap_pending = False
    override_since_entry = False  # a guarded prefix-override hop since the last entry's first hop
    for hop in resolved_hops:
        if hop.resolution_source == "private":
            continue  # transparent: can't carry ASN info in either direction, not a gap
        if len(hop.asns) != 1:
            gap_pending = True
            continue
        asn = hop.asns[0]
        is_override = hop.resolution_source == "prefix_override" and any(
            (override := find_prefix_override(address)) is not None and override.needs_ris_for_adjacency
            for address in hop.addresses
        )
        if sequence and sequence[-1].asn == asn:
            # Same-AS repeat hop; not a new entry, doesn't clear/set gap state. Read as a
            # gap without the override, so the next step leans on it.
            override_since_entry = override_since_entry or is_override
            continue
        sequence.append(
            AsHop(
                asn=asn,
                resolution_source=hop.resolution_source or "unknown",
                contiguous_with_previous=not gap_pending,
                contiguous_via_override=bool(sequence) and not gap_pending and (override_since_entry or is_override),
            )
        )
        gap_pending = False
        override_since_entry = is_override
    return sequence


def _bidirectional_ris_check(fishbowl: dict, asn_a: int, asn_b: int) -> tuple[bool, int | None]:
    """Check whether RIS shows `asn_a`<->`asn_b` as neighbors, from *either* side.

    RIS visibility between two ASNs isn't always symmetric — a smaller
    "leaf" network's own AS-path data can show a dominant upstream
    clearly, while that upstream's own neighbor list (aggregated across
    many more customers, seen from more global vantage points) doesn't
    surface that one specific downstream. Confirmed concretely, not just
    theoretically: Tuvalu's AS23917 lists AS9241 (FINTEL, Fiji) as its
    dominant neighbor (1,009 of its only ~1,700 total observations), but
    FINTEL's own neighbor list doesn't mention AS23917 at all. Checking
    only the target-ASN side (the original, one-directional design) would
    silently miss real, well-supported adjacencies like this one.

    Returns:
        `(agrees, observation_count)` — `agrees` is True if either side's
        neighbor list contains the other; `observation_count` is that
        side's count (preferring whichever side actually has the
        entry; if both do, the target side's, kept as the primary
        figure other code already treats it as).
    """
    count_from_b = fishbowl.get(str(asn_b), {}).get("neighbors", {}).get(str(asn_a))
    if count_from_b is not None:
        return True, count_from_b
    count_from_a = fishbowl.get(str(asn_a), {}).get("neighbors", {}).get(str(asn_b))
    if count_from_a is not None:
        return True, count_from_a
    # Adjacent anywhere in a RIS path, e.g. where one side is transit
    # (FINTEL AS9241 -> TFL AS45349 is only seen on paths to AS4638).
    for asn, other in ((asn_b, asn_a), (asn_a, asn_b)):
        count = fishbowl.get(str(asn), {}).get("adjacent", {}).get(str(other))
        if count is not None:
            return True, count
    return False, None


def check_neighbor_agreement(
    as_sequence: list[AsHop], target_asn: int, fishbowl_path: Path = DEFAULT_SUMMARY_PATH
) -> dict:
    """Check whether the traceroute-observed upstream of `target_asn` is a RIS neighbor too.

    Checks both directions (does the target's own neighbor list show the
    upstream, *or* does the upstream's own neighbor list show the
    target) — RIS visibility between two ASNs isn't always symmetric,
    and checking only one side can silently miss a real, well-supported
    adjacency (see `_bidirectional_ris_check`).

    Args:
        as_sequence: Resolved AS-level path from `extract_as_sequence`.
        target_asn: The ASN the traceroute was aimed at.
        fishbowl_path: Path to Phase 1a's `fishbowl.json` (RIS-observed neighbors).

    Returns:
        A dict recording the traceroute-observed upstream ASN (if any),
        whether it was a *contiguous* hop (no unresolved gap in between —
        see `extract_as_sequence`) or just the nearest resolved ASN across
        a gap, and whether RIS independently observed it as a neighbor
        (from either direction).
    """
    fishbowl = json.loads(fishbowl_path.read_text())
    asns = [entry.asn for entry in as_sequence]

    if target_asn not in asns:
        # Common in practice: the traceroute goes dark before a hop
        # actually resolves to target_asn (ICMP filtering near the
        # destination is normal). The last ASN we *did* resolve is still
        # meaningful — if RIS independently lists it as a neighbor of
        # target_asn, that's real corroboration of "traffic got to the
        # right neighborhood," just weaker than a direct hit.
        if not as_sequence:
            return {
                "traceroute_upstream_asn": None,
                "ris_agrees": False,
                "note": "no traceroute hops resolved to any ASN",
            }
        last = as_sequence[-1]
        agrees, ris_count = _bidirectional_ris_check(fishbowl, last.asn, target_asn)
        return {
            "traceroute_upstream_asn": last.asn,
            "contiguous": last.contiguous_with_previous,
            "resolution_source": last.resolution_source,
            "ris_agrees": agrees,
            "ris_observation_count": ris_count,
            "note": (
                "target ASN never resolved (likely ICMP filtering near destination); "
                "comparing RIS against the last ASN the traceroute did reach"
            ),
        }

    target_index = asns.index(target_asn)
    if target_index == 0:
        return {
            "traceroute_upstream_asn": None,
            "ris_agrees": False,
            "note": "target ASN was the first resolved hop; no upstream to compare",
        }

    target_entry = as_sequence[target_index]
    upstream = as_sequence[target_index - 1]
    agrees, ris_count = _bidirectional_ris_check(fishbowl, upstream.asn, target_asn)
    result = {
        "traceroute_upstream_asn": upstream.asn,
        "contiguous": target_entry.contiguous_with_previous,
        "resolution_source": upstream.resolution_source,
        "ris_agrees": agrees,
        "ris_observation_count": ris_count,
    }
    if target_entry.contiguous_with_previous and target_entry.contiguous_via_override and not agrees:
        # Owner, 2026-11-19 (F1 option 2): a guarded prefix override names whose routers an
        # unannounced address belongs to, not who they hand traffic to. Without the override
        # this step is a gap, and RIS hasn't seen it, so it stays one (211259107: AS38195 ->
        # AS3605 through Superloop's unannounced LA routers, kept out in September).
        result["contiguous"] = False
        result["override_step_unconfirmed"] = True
        result["note"] = (
            "the step into the target is contiguous only through prefix-override hops, and RIS "
            "has not seen the adjacency; treated as a gap"
        )
    elif not target_entry.contiguous_with_previous:
        result["note"] = (
            "one or more unresolved hops sit between this ASN and the target; "
            "true adjacency is not confirmed by the traceroute alone"
        )
    return result


CROSSING_COUNTS = "counts"
CROSSING_ELSEWHERE = "elsewhere"  # another address at the hop is named in a different city
CROSSING_UNPLACED = "unplaced"  # DNS can't say where another address at the hop is


@dataclass(frozen=True)
class UnplacedRouter:
    """An address beside an exchange port that nothing places, and why."""

    address: str
    name: str | None
    cause: str  # "no name" | "no city in name" | "lookup failed"


def _judge_off_region_crossing(
    hop: HopResolution, registry: dict[int, IxpLanEntry]
) -> tuple[str, tuple[UnplacedRouter, ...]]:
    """Whether a hop's off-region exchange crossing counts: the verdict and any unplaced routers.

    One reply from an exchange address used to count as a crossing (#69: AARNet's Any2West port
    beside USP's router in Suva). Every other address at the hop now has to be placed in the
    exchange's city. One placed elsewhere settles it against; one DNS can't place leaves it open,
    to be flagged for a human (owner, 2026-12-26). In-region crossings are left as they are.
    """
    context = hop.ixp_context
    if context is None or context["in_fishbowl"] is not False or len(hop.addresses) < 2:
        return CROSSING_COUNTS, ()
    entry = registry.get(context["ix_id"])
    city = None if entry is None else hub_city_of(entry)
    unplaced: list[UnplacedRouter] = []
    for address in hop.addresses:
        fabric = classify_ixp_fabric(address, registry)
        if fabric is not None and fabric.ix_id == context["ix_id"]:
            continue
        location = LOCATED_ROUTERS.get(address)
        name, cause = None, None
        if location is None:
            try:
                name = reverse_dns_checked(address)
            except PtrLookupFailed:
                cause = "lookup failed"
            location = resolve_hostname(name) if name else None
        if location is None:
            unplaced.append(UnplacedRouter(address, name, cause or ("no city in name" if name else "no name")))
        elif location.city != city:
            return CROSSING_ELSEWHERE, ()
    if unplaced:
        return CROSSING_UNPLACED, tuple(unplaced)
    return CROSSING_COUNTS, ()


def counted_hops(resolved_hops: list[HopResolution], registry: dict[int, IxpLanEntry]) -> list[HopResolution]:
    """`resolved_hops` without the exchange context of crossings that don't count.

    Anything that reads a crossing off a hop uses this, so the detour vote and the fibre-floor
    check can't disagree about where a trace went.
    """
    return [
        h if _judge_off_region_crossing(h, registry)[0] == CROSSING_COUNTS else replace(h, ixp_context=None)
        for h in resolved_hops
    ]


def analyze_measurement(
    measurement_id: int,
    target_asn: int,
    atlas_parsed_dir: Path = DEFAULT_ATLAS_PARSED_DIR,
    fishbowl_path: Path = DEFAULT_SUMMARY_PATH,
    output_dir: Path = DEFAULT_TRIANGULATION_DIR,
    ixp_registry_path: Path = DEFAULT_REGISTRY_PATH,
) -> dict:
    """Run the RIS/Atlas agreement check for every probe in one measurement and persist it."""
    parsed_path = atlas_parsed_dir / f"{measurement_id}.json"
    traceroutes = json.loads(parsed_path.read_text())
    ixp_registry = load_ixp_lan_registry(ixp_registry_path) if ixp_registry_path.exists() else {}

    per_probe = []
    for traceroute in traceroutes:
        resolved_hops = resolve_traceroute_hops(traceroute["hops"], ixp_registry_path=ixp_registry_path)
        as_sequence = extract_as_sequence(resolved_hops)
        agreement = check_neighbor_agreement(as_sequence, target_asn, fishbowl_path)
        as_sequence_json = [
            {
                "asn": entry.asn,
                "resolution_source": entry.resolution_source,
                "contiguous_with_previous": entry.contiguous_with_previous,
            }
            for entry in as_sequence
        ]
        rtt_by_hop = {h["hop"]: h.get("min_rtt_ms") for h in traceroute["hops"]}
        ixp_crossings: list[dict] = []
        unplaced_crossings: list[dict] = []
        for h in resolved_hops:
            if h.ixp_context is None:
                continue
            verdict, unplaced = _judge_off_region_crossing(h, ixp_registry)
            if verdict == CROSSING_COUNTS:
                ixp_crossings.append(
                    {"hop": h.hop, "member_asns": list(h.asns), "min_rtt_ms": rtt_by_hop.get(h.hop), **h.ixp_context}
                )
                continue
            logger.log(
                logging.WARNING if unplaced else logging.INFO,
                "Measurement %d probe %s hop %d: %s not counted, %s (%s)",
                measurement_id, traceroute["probe_id"], h.hop, h.ixp_context["name"],
                "an address can't be placed" if unplaced else "an address is in another city",
                ", ".join(h.addresses),
            )
            if unplaced:
                entry = ixp_registry.get(h.ixp_context["ix_id"])
                unplaced_crossings.append({
                    "hop": h.hop,
                    "ix_id": h.ixp_context["ix_id"],
                    "name": h.ixp_context["name"],
                    "city": None if entry is None else hub_city_of(entry),
                    "routers": [asdict(r) for r in unplaced],
                })
        per_probe.append(
            {
                "probe_id": traceroute["probe_id"],
                "source_lan_asn": source_lan_asn(traceroute, ixp_registry_path=ixp_registry_path),
                "as_sequence": as_sequence_json,
                "ixp_crossings": ixp_crossings,
                "unplaced_crossings": unplaced_crossings,
                **agreement,
            }
        )

    result = {"measurement_id": measurement_id, "target_asn": target_asn, "probes": per_probe}
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / f"{measurement_id}.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    # Defaults to Phase 1b's first live measurement (Guam -> PNG DataCo).
    result = analyze_measurement(measurement_id=210901499, target_asn=17828)
    for probe in result["probes"]:
        logger.info(
            "Probe %s: AS-sequence=%s upstream-of-target=%s RIS-agrees=%s",
            probe["probe_id"],
            probe["as_sequence"],
            probe.get("traceroute_upstream_asn"),
            probe.get("ris_agrees"),
        )


if __name__ == "__main__":
    main()
