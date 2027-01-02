"""The uv-script replacement for LLM-driven per-corridor classification.

Per the project owner's explicit direction (move off LLM processing, get uv
scripts doing all of the work): this pulls the next candidate off the
corridor backlog, fires a traceroute, triangulates it against RIS, classifies
it via fixed mechanical rules, files a SQLite finding (new or extending an
existing one), marks the corridor tested, and regenerates every derived
artifact -- the same sequence this project's tranches performed by hand,
all session, now scripted end-to-end. An LLM/human is only back in the loop
for a genuine escalation (see `_Escalation`, `escalations.md`) -- everything
else is fully automatic.

Classification rules, in priority order, per probe:

-1. **Zero probe data at all.** If Atlas returned no probe results for a
   measurement, that's a distinct escalation ("no probe data returned"),
   never conflated with rule 0's "every probe is proxy-corrupted" -- the
   two look similar (both end with an empty `clean_probes`) but mean
   opposite things: rule 0 means real data exists and *all of it* shows a
   proxy; this means there was nothing to check in the first place, most
   likely a transient Atlas results-fetch race (see `atlas.client.
   wait_for_results`'s retry-on-empty logic) rather than a fact about the
   corridor. Caught 2026-09-20 the hard way: the old code let rule 0 catch
   this case too, producing a misleading "all probes proxy-corrupted"
   escalation with an empty `()` in its own detail string -- the tell that
   nothing had actually been checked. Deliberately does not mark the
   corridor tested, unlike every other rule here, so it retries on its own.
   The escalation detail reports the measurement's live Atlas status
   (`_zero_probe_detail`): a measurement that never left "Scheduled" or
   ended "Failed" means the source probe never ran it, not a fetch race
   (caught 2026-09-28, Cook Islands probe 22761).
0. **Proxy/VPN / non-local egress check** (`NON_LOCAL_FIRST_HOP_ASNS`:
   `KNOWN_PROXY_ASNS` plus Starlink AS14593, added 2026-09-25 as the guard for
   dual-uplink probe 62046 and Starlink-hosted probes picked by country
   sourcing). If a probe's resolved
   AS-path *starts* with a known corporate proxy/VPN ASN (e.g. Zscaler),
   every hop after it reflects that proxy's own infrastructure, not the
   source network's real path -- discarded before any other check runs,
   not just noted. First caught the hard way (2026-09-19): a probe's LAN-
   level ASN metadata changing off a known-bad ASN was wrongly trusted as
   "fixed" without checking whether its actual egress still routed
   through the same proxy, producing 6 filed findings (later retracted)
   that were really just describing Zscaler's own network. If *every*
   probe in a measurement is proxy-corrupted, that's a genuine escalation
   (this source's own probe is currently unusable, not a real result to
   retry against a different target IP) -- see `atlas/targets.py` and
   `corridor_backlog.py`'s `EXTERNAL_NON_CANDIDATE_ASNS` for the related
   principle of not trusting a probe's/ASN's *previous* classification
   after any material detail about it changes; regression-check the
   actual path data every time, don't assume a metadata change means
   what it seems to.
1. **Loop check** (`has_routing_loop`, called with the real target IP --
   omitting it silently defeats the target-reached exemption, a bug this
   project hit once already). A loop at an address `known_anomalies.py`
   already recognizes is routine, logged but not blocking; a loop at a new
   address is a genuine escalation.
2. **IXP crossing.** If the traceroute crosses a *classified*
   (`in_fishbowl` is `True`/`False`, never `"TBA"`) out-of-fishbowl exchange
   at a hub this project has coordinates for
   (`economy_coordinates.EXTERNAL_HUB_LATLON`), that's a Confirmed Detour --
   `"TBA"` exchanges and unmapped hubs escalate instead of guessing.
   No IXP crossing, but a router whose own hostname places it in an
   off-region hub city (`router_location.find_router_hub`, added 2026-10-12
   after 221439393 left MP for Tonga via Tata Los Angeles over private
   interconnects) is a Confirmed Detour too, provided the hop's RTT clears
   the fibre floor from the source to that city. A hostname that answers too
   fast for its city, or names a city with no hub coordinates, escalates.
3. **RIS+Atlas agreement on the immediate upstream of the target**
   (Validation Rule 1). If the confirmed upstream ASN is itself a fishbowl
   ASN (`data/asn_registry.json`), that's Confirmed Local Transit. If it's
   external and step 2 didn't already resolve a hub, that ambiguity
   escalates rather than being filed as a locationless detour.
4. **Real signal, RIS disagrees** (Validation Rule 4): a resolved,
   contiguous upstream that RIS's neighbor list doesn't independently
   confirm -- Candidate Peering.
5. **Nothing real reached** -- retry once against the target ASN's next
   cached prefix (a dead end can be a property of one destination address,
   not the whole ASN -- confirmed concretely earlier this project). Still
   dark after the retry -- Inconclusive: marked tested, no finding filed.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import logging
import re
import math
import sqlite3
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

import requests

from pacific_peering.analysis import known_anomalies, pending_measurements
from pacific_peering.analysis.hidden_hops import hidden_hops_reason
from pacific_peering.analysis.hop_geolocation import LOCATED_ROUTERS
from pacific_peering.analysis import store as _store
from pacific_peering.analysis.corridor_backlog import (
    CorridorCandidate,
    _same_network,
    enumerate_candidate_corridors,
    mark_corridor_tested,
    pick_next_corridor,
)
from pacific_peering.analysis.feasibility import (
    VERDICT_IMPOSSIBLE,
    VERDICT_MIXED,
    check_detour_trace,
    claim_probes,
    claim_verdict,
    great_circle_km,
    min_feasible_rtt_ms,
    probe_verdict,
)
from pacific_peering.analysis.ixp_lan_registry import (
    DEFAULT_REGISTRY_PATH as IXP_REGISTRY_PATH,
    hub_city_of,
    load_ixp_lan_registry,
)
from pacific_peering.analysis.ptr_lookup import PtrLookupFailed, reverse_dns_checked
from pacific_peering.analysis.router_location import (
    HUB_IN_REGION,
    HUB_NO_OWNER,
    HUB_OK,
    HUB_TOO_FAST,
    RouterHub,
    find_router_hub,
)
from pacific_peering.analysis.traceroute_topology import (
    DEFAULT_ATLAS_PARSED_DIR,
    analyze_measurement,
    counted_hops,
    resolve_traceroute_hops,
)
from pacific_peering.atlas.asn_probes import (
    DEFAULT_REGISTRY_PATH as ASN_PROBE_REGISTRY_PATH,
    PROBE_ASN_OVERRIDES,
    load_asn_probe_registry,
)
from pacific_peering.atlas.client import MeasurementPending, fetch_measurement_status
from pacific_peering.atlas.probes import load_probe_listing
from pacific_peering.atlas.smoketest import DEFAULT_RAW_DIR as DEFAULT_ATLAS_RAW_DIR
from pacific_peering.atlas.smoketest import run_probe_sourced_traceroute, run_smoketest
from pacific_peering.atlas.targets import announces_nothing, list_target_ips, looping_address
from pacific_peering.discovery import cloudflare_radar
from pacific_peering.discovery.bgp_tools import fetch_asn_names
from pacific_peering.discovery.economies import ECONOMIES_BY_CC
from pacific_peering.discovery.economy_coordinates import ECONOMY_LATLON, ECONOMY_SPREAD_KM, EXTERNAL_HUB_LATLON

logger = logging.getLogger(__name__)

DEFAULT_ASN_REGISTRY_PATH = Path("data/asn_registry.json")
DEFAULT_ESCALATIONS_PATH = Path("escalations.md")
DEFAULT_REVERIFY_QUEUE_PATH = Path("data/analysis/reverify_queue.json")
_PROBE_COUNT = 3
_MAX_TARGET_IP_ATTEMPTS = 2  # primary + one alternate prefix, per the retry-on-deadend feedback
_REVERIFY_FRACTION = 1 / 12  # oldest twelfth each testing night (Mon-Sat) -> full rotation roughly every 2 weeks
_ASPA_RECHECK_MAX_AGE_DAYS = 30  # project owner's own cadence choice

# A hop crossing a *local* (in_fishbowl=True) IXP should show fiber-propagation-
# scale RTT, not international-detour-scale RTT -- per the project owner, real
# fiber runs ~10 microseconds/km round-trip (2x the ~4.9us/km one-way speed of
# light in standard single-mode fiber), so even Fiji's largest inter-island
# span (a few hundred km) has a theoretical floor of a few ms, while any real
# Sydney/Auckland/LA/Tokyo detour is tens to a hundred-plus ms -- an order-of-
# magnitude physical separation, not a fitted statistical threshold (this
# project has zero recorded genuinely-local-IXP RTT samples yet to fit one).
# 10ms is a physically-grounded engineering margin for now, confirmed fiber
# (not microwave/satellite) end to end; expect to push it down once real
# local-IXP-crossing RTT data accumulates.
#
# First real data point (2026-09-19, GU domestic exploration) already
# revealed a methodological caveat worth remembering: `min_rtt_ms` on an
# `ixp_crossings` entry is the *cumulative* RTT from the probe to that hop,
# not the exchange segment's own marginal latency. The same physical probe
# (62689) crossed MARIIX at hop 5 with 3.489ms in one measurement and
# 24.484ms in another -- the high reading came from a longer path *before*
# reaching the fabric (a different probe's crossing at hop 8 also read
# high), not from MARIIX itself being non-local. A flagged escalation here
# means "this specific vantage point's cumulative path to the exchange was
# slow", not "this exchange is secretly a detour" -- worth checking the
# hop position and the other probes' readings for the same target before
# concluding anything about the exchange itself.
#
# Since 2026-11-19 the 10ms is the local-fibre part of a larger allowance:
# cable legs to a remote member's router and from the probe's economy are
# added on top (see `_local_ixp_check`).
LOCAL_IXP_LATENCY_THRESHOLD_MS = 10.0

# ASNs known to be corporate proxy/VPN egress points, not real network
# infrastructure -- when a resolved AS-path *starts* with one of these,
# every hop after it describes the proxy's own routing, not the source
# network's real path. Only add an entry once confirmed directly (same
# restraint as corridor_backlog.py's EXTERNAL_NON_CANDIDATE_ASNS and
# excluded_asns.py) -- this one caught the hard way: probe 60575's LAN-
# level ASN metadata changed off Zscaler on 2026-09-17, wrongly trusted
# as "fixed" without checking the actual path, producing 6 findings
# (2026-09-19, later retracted) that were really just Zscaler's own
# network. A probe's metadata changing is a reason to regression-test
# its next real path, not a reason to assume the underlying issue is
# gone.
# AS23959 (2026-09-24): Owl Limited, a VPN operator per the project owner,
# with measured Tokyo-hosted egress space (sole upstream AS4785 xTom JP) --
# see discovery/excluded_asns.py. No probe sits behind it today; listed so a
# probe host that routes through it is treated as proxy-tainted.
KNOWN_PROXY_ASNS: dict[int, str] = {53813: "Zscaler", 23959: "Owl Limited (VPN)"}

# Corridor classification only: a probe whose measured path *starts* in one of
# these isn't showing its economy's local-carrier routing, so its result is
# dropped like a proxy's. Added 2026-09-25 with FM probe 62046 (dual uplink:
# Atlas labels it Starlink, it measures via FSM Telecom; see
# asn_probes.PROBE_ASN_OVERRIDES) -- the guard catches a failover to its
# Starlink uplink. It also covers country-sourced measurements that land on a
# Starlink-hosted probe (e.g. GU 65337: 8 existing corroborations start at
# AS14593). Not in KNOWN_PROXY_ASNS on purpose: the ROV and IPv6 checks
# measure Starlink's own behaviour and want these probes.
NON_LOCAL_FIRST_HOP_ASNS: dict[int, str] = {**KNOWN_PROXY_ASNS, 14593: "Starlink (satellite egress)"}


def egress_guard_asn(as_sequence: list[int], source_lan_asn: int | None) -> int | None:
    """The ASN rule 0 checks: the path's first ASN, unless a non-local one hides behind the probe's own LAN.

    A probe on public addresses (Niue 64391, AS55885) resolves its own LAN
    gateway first, so a failover to Starlink shows as [55885, 14593, ...]
    (236238083, 2026-11-11). When the path starts in the probe's own LAN ASN
    and the next network is non-local, that next network is returned.
    Otherwise the first ASN, so probes on private LANs are unaffected.
    """
    if not as_sequence:
        return None
    first = as_sequence[0]
    if source_lan_asn is not None and first == source_lan_asn:
        following = next((asn for asn in as_sequence[1:] if asn != first), None)
        if following in NON_LOCAL_FIRST_HOP_ASNS:
            return following
    return first


def _probe_egress_asn(probe: dict) -> int | None:
    return egress_guard_asn([e["asn"] for e in probe.get("as_sequence", [])], probe.get("source_lan_asn"))


@dataclass
class _Escalation:
    """Something the mechanical rules couldn't confidently resolve -- surfaced
    to a human/LLM rather than silently guessed at or dropped."""

    candidate: CorridorCandidate
    measurement_id: int
    reason: str
    detail: str
    # A repeat of something already on file (a known slow crossing, an unplaced router): not
    # appended to escalations.md while an entry for the same corridor and reason is open.
    once_while_open: bool = False
    any_corridor: bool = False  # the reason names one address, so one open entry covers every corridor


@dataclass
class ClassifyResult:
    candidate: CorridorCandidate
    # "confirmed_detour" | "confirmed_local_transit" | "candidate_peering" | "inconclusive" | "escalated"
    # | "pending" (measurement parked for a later run -- see pending_measurements.py)
    # | "no_source_probe" (no connected probe in the source economy; nothing fired)
    outcome: str
    finding_id: int | None = None
    escalations: list[_Escalation] = field(default_factory=list)
    # The measurement this result was classified from (the last one fired, or
    # the collected one), so a scheduled retest's attempt row links to its
    # trace whatever the outcome (2026-12-02: worker stamps had none).
    measurement_id: int | None = None


def _asn_holder_name(asn: int, cache: dict[int, str]) -> str:
    if asn not in cache:
        info = fetch_asn_names([asn]).get(asn)
        cache[asn] = info.name if info else f"AS{asn}"
    return cache[asn]


def _load_asn_to_cc(path: Path = DEFAULT_ASN_REGISTRY_PATH) -> dict[int, str]:
    registry = json.loads(path.read_text())
    return {asn: cc for cc, entry in registry.items() for asn in entry["asns"]}


def _local_ixp_excess_ms(ixp_hop: int, hops: list[dict]) -> float | None:
    """Time an in-fishbowl IXP crossing adds: the minimum RTT over the IXP hop
    and every later hop, minus the last answering hop before it (0 if none).

    Owner rule queued 2026-10-05, built 2026-11-02. An exchange router's own
    ICMP reply is often slower than the hops after it (all five 2026-10-05
    MARIIX flags), and some probes sit ~10ms out before any IXP (60689,
    64953), so the IXP hop's absolute RTT overstates the path. None if the
    IXP hop isn't in `hops`.
    """
    if not any(h.get("hop") == ixp_hop for h in hops):
        return None
    after = [h["min_rtt_ms"] for h in hops if h.get("hop", -1) >= ixp_hop and h.get("min_rtt_ms") is not None]
    if not after:
        return None
    return min(after) - _rtt_before_ms(ixp_hop, hops)


def _rtt_before_ms(ixp_hop: int, hops: list[dict]) -> float:
    """RTT of the last answering hop before the exchange hop; 0 if none.

    One definition for both the excess and leg_in, so they always measure from the same hop.
    """
    before = [h["min_rtt_ms"] for h in hops if h.get("hop", -1) < ixp_hop and h.get("min_rtt_ms") is not None]
    return before[-1] if before else 0.0


# Cable paths in this region run 1.2x-1.5x the great-circle floor (review_ixp_latency.md
# section 2, 2026-11-19). An upper allowance, so plain floors, never spread-reduced ones.
LOCAL_IXP_CABLE_STRETCH = 1.5

# Exchange ports whose router sits in another economy, with owner-confirmed evidence only.
# (PeeringDB ix_id, member ASN) -> economy of the router behind the port. Only these get a
# leg_out: a member's home economy alone says nothing about where its port is (FSMTC, AS10130,
# registered FM, has a Guam IX port on a router in Guam; code review of fbbb5e8, owner 2026-11-19).
REMOTE_IXP_PORTS: dict[tuple[int, int], str] = {
    # PNCC Guam IX .18: router in Koror (anchoring mesh 86005050: Guam anchor -> .18 18.90ms ->
    # Koror anchor 19.10ms).
    (4494, 17893): "PW",
    # CenPac Guam IX .24: router in Nauru (234928910: 54.483ms, CenPac core 0.005-0.03ms behind it).
    (4494, 55722): "NR",
}


def _economy_floor_ms(a: str | None, b: str | None) -> float:
    """Plain great-circle fibre floor between two economies; 0 if either is unknown or they match."""
    if a is None or b is None or a == b or a not in ECONOMY_LATLON or b not in ECONOMY_LATLON:
        return 0.0
    return min_feasible_rtt_ms(great_circle_km(*ECONOMY_LATLON[a], *ECONOMY_LATLON[b]))


@dataclass(frozen=True)
class _LocalIxpFlag:
    """An in-fishbowl crossing slower than its allowance; the legs go in the escalation text."""

    excess_ms: float | None
    leg_in_ms: float
    leg_out_ms: float

    @property
    def allowance_ms(self) -> float:
        return LOCAL_IXP_LATENCY_THRESHOLD_MS + self.leg_in_ms + self.leg_out_ms


def _remote_port_leg_out_ms(crossing: dict, ixp_cc: str | None) -> float:
    """stretch x floor(exchange economy -> remote router economy), for confirmed remote ports only.

    Zero unless every member on the hop is in REMOTE_IXP_PORTS for this exchange; with several
    remote members, the shortest leg. `member_asns` is sorted by ASN number, not by who owns
    the port, so no single member is trusted over another.
    """
    ix_id = crossing.get("ix_id")
    if ix_id is None:
        return 0.0
    remote_ccs = [REMOTE_IXP_PORTS.get((ix_id, asn)) for asn in crossing.get("member_asns") or []]
    if not remote_ccs or None in remote_ccs:
        return 0.0
    return min(LOCAL_IXP_CABLE_STRETCH * _economy_floor_ms(ixp_cc, cc) for cc in remote_ccs)


def _local_ixp_check(
    crossing: dict, hops: list[dict], probe_cc: str | None, ixp_cc: str | None,
) -> _LocalIxpFlag | None:
    """Flag an in-fishbowl crossing whose excess beats 10ms + leg_in + leg_out, else None.

    Owner, 2026-11-19 (review_ixp_latency.md, option B). The flat 10ms assumed
    probe, exchange and member router share a metro, so remote member ports
    (PNCC's Guam IX .18 in Koror, CenPac's .24 in Nauru) and cable legs into
    the exchange flagged every rotation.
    - leg_out: stretch x floor(exchange economy -> economy of the router behind
      the port), only for ports in REMOTE_IXP_PORTS (code review of fbbb5e8,
      owner 2026-11-19). Zero for every other port.
    - leg_in: stretch x floor(probe economy -> exchange economy), less the RTT
      of the last answering hop before the exchange, never below 0. A cable
      leg already paid before the exchange earns nothing twice; that is what
      keeps NC -> TFL at Fiji-IXP flagged (FINTEL at 16ms, reply via Sydney).
    An exchange hop at 10ms or less is never flagged; an excess that can't be
    computed still is.
    """
    rtt = crossing.get("min_rtt_ms")
    if rtt is None or rtt <= LOCAL_IXP_LATENCY_THRESHOLD_MS:
        return None
    ixp_hop = crossing.get("hop", -1)
    excess = _local_ixp_excess_ms(ixp_hop, hops)
    leg_in = max(0.0, LOCAL_IXP_CABLE_STRETCH * _economy_floor_ms(probe_cc, ixp_cc) - _rtt_before_ms(ixp_hop, hops))
    leg_out = _remote_port_leg_out_ms(crossing, ixp_cc)
    flag = _LocalIxpFlag(excess, leg_in, leg_out)
    if excess is not None and excess <= flag.allowance_ms:
        return None
    return flag


def _local_ixp_flag_text(flag: _LocalIxpFlag) -> str:
    """The excess-vs-allowance clause of a latency escalation.

    When the excess can't be computed (the exchange hop isn't in the parsed trace), say so
    rather than call the hop's own reply "above" an allowance meant for the excess
    (code review of fbbb5e8, 2026-11-19).
    """
    legs = (
        f"({LOCAL_IXP_LATENCY_THRESHOLD_MS}ms local fibre + {flag.leg_in_ms:.1f}ms "
        f"cable leg in + {flag.leg_out_ms:.1f}ms to a confirmed remote port)"
    )
    if flag.excess_ms is None:
        return (
            "excess could not be computed (exchange hop not in the parsed trace); "
            f"the allowance would be {flag.allowance_ms:.1f}ms {legs}"
        )
    return (
        f"{flag.excess_ms:.1f}ms more than the hop before it (minimum over it and later hops), "
        f"above the {flag.allowance_ms:.1f}ms allowed {legs}"
    )


def _local_ixp_crossing_name(probe: dict) -> str | None:
    """The name of the first *local* (in_fishbowl=True) IXP this probe's path crosses, if any.

    Distinct from the detour_pick/high_latency_local_crossings checks above:
    those ask "does this path cross an *external* hub" or "is a local
    crossing's RTT plausible", this asks the positive question a domestic
    finding otherwise has no record of at all -- did the traceroute actually
    touch the local exchange fabric, or just happen to stay in-country via
    some other path (a carrier's own private backbone, for instance)? Per
    the project owner: "no international detour" and "actually uses the
    local IXP" are two different claims, and only checking `ixp_crossings`
    hop-by-hop tells them apart -- confirmed concretely on the first NC
    domestic sample, where one probe's path to the same target crossed
    CAN'L IX directly (1.154ms RTT) while two other probes reached the
    identical target with zero IXP crossings, via the incumbent's own
    backbone instead. Persisted onto `corroborations.crosses_ixp`, a column
    that already existed in the schema but was never actually populated.
    """
    for crossing in probe.get("ixp_crossings", []):
        if crossing.get("in_fishbowl") is True:
            return crossing.get("name")
    return None


def _probe_asn(probe: dict) -> int | None:
    """A listed probe's ASN, with `PROBE_ASN_OVERRIDES` applied."""
    override = PROBE_ASN_OVERRIDES.get(probe["id"])
    return override[0] if override else probe.get("asn_v4")


def _is_decisive(probe: dict, target_asn: int) -> bool:
    """Whether a probe's result stands without retrying another target IP.

    Decisive: proxy/satellite egress (another address can't fix the source),
    the target reached, RIS corroborating the last-reached ASN, or an
    out-of-fishbowl IXP crossing. Anything else is a dead end -- including one
    inside the probe's own AS (findings #270/#271, 2026-10-02), which the old
    "any resolved upstream" test treated as signal and never retried.

    A trace entering the target from its sibling ASN is never filed (#331), so
    reaching the target or agreeing with RIS doesn't count for it.
    """
    if _probe_egress_asn(probe) in NON_LOCAL_FIRST_HOP_ASNS:
        return True
    upstream_asn = probe.get("traceroute_upstream_asn")
    if upstream_asn is None or not _same_network(upstream_asn, target_asn):
        if target_asn in {e["asn"] for e in probe.get("as_sequence", [])}:
            return True
        if upstream_asn is not None and probe.get("ris_agrees"):
            return True
    if any(c.get("city") in EXTERNAL_HUB_LATLON for c in probe.get("unplaced_crossings", [])):
        return True  # flagged for a human: another target address wouldn't place the router
    return any(c.get("in_fishbowl") is False for c in probe.get("ixp_crossings", []))


def _load_listing_or_empty() -> dict[str, list[dict]]:
    try:
        return load_probe_listing()
    except (OSError, ValueError) as e:
        logger.warning("Probe listing unavailable (%s); falling back to country sourcing", e)
        return {}


def _source_probe_ids(
    candidate: CorridorCandidate, listing: dict[str, list[dict]] | None = None
) -> list[int]:
    """Connected probes on the candidate's own source ASN, in its source economy.

    Caught 2026-09-30 (measurement 216991839): the corridor AS17456 (GU) ->
    AS9246 was fired as `country=GU`, and Atlas picked probes on AS7131,
    AS3605 and Starlink -- none on AS17456, though its probe 23039 was
    Connected. Restricted to the source economy because some ASNs (AS7131)
    have probes in more than one, and the corridor is an economy-level claim.
    """
    listing = listing if listing is not None else _load_listing_or_empty()
    return [
        p["id"]
        for p in listing.get(candidate.source_cc, [])
        if p.get("status") == "Connected" and _probe_asn(p) == candidate.source_asn
    ][:_PROBE_COUNT]


OUTCOME_NO_SOURCE_PROBE = "no_source_probe"


class NoSourceProbe(Exception):
    """Tonight's probe listing has no connected probe in the source economy,
    so `country=` sourcing would only get a 400 from Atlas (CK, 2026-12-01)."""


def _fire_measurement(candidate: CorridorCandidate, target_ip: str) -> int:
    """Fire from the source ASN's own probes; `country=` only when it has none.

    Raises `NoSourceProbe` instead of firing when tonight's listing shows no
    connected probe anywhere in the source economy. An empty listing means it
    couldn't be read, so country sourcing goes ahead as before."""
    listing = _load_listing_or_empty()
    probe_ids = _source_probe_ids(candidate, listing)
    if not probe_ids and listing and not any(
        p.get("status") == "Connected" for p in listing.get(candidate.source_cc, [])
    ):
        raise NoSourceProbe(candidate.source_cc)
    if probe_ids:
        return run_probe_sourced_traceroute(
            probe_ids, candidate.target_asn, target_ip=target_ip, purpose="corridor",
            defer_if_unfinished=True,
        )
    logger.info(
        "AS%d has no connected probe in %s; sourcing by country instead",
        candidate.source_asn, candidate.source_cc,
    )
    return run_smoketest(
        target_asn=candidate.target_asn,
        target_cc=candidate.target_cc,
        probe_count=_PROBE_COUNT,
        source_cc=candidate.source_cc,
        target_ip=target_ip,
        defer_if_unfinished=True,
    )


# Statuses meaning Atlas never ran the measurement on the source probe at
# all (it sat unassigned, or Atlas gave up on it). Zero results after one of
# these is a fact about the source probe, not a results-fetch race.
_SOURCE_NEVER_RAN_STATUSES = ("Specified", "Scheduled", "Failed", "No suitable probes")


def _zero_probe_detail(measurement_id: int) -> str:
    """Explain a zero-probe measurement from its live Atlas status.

    Caught 2026-09-28: all 7 Cook Islands (probe 22761) reverifications sat
    in "Scheduled" for the full wait and Atlas later marked them "Failed",
    yet every escalation blamed a transient results-fetch race -- the only
    explanation this branch used to offer. A status lookup failure falls
    back to "unknown" rather than failing the escalation itself.
    """
    try:
        status = fetch_measurement_status(measurement_id)
    except requests.RequestException as exc:
        logger.warning("Measurement %d: status lookup failed (%s)", measurement_id, exc)
        status = "unknown"
    suffix = (
        "; not marked tested so it retries on its own, not a signal about "
        "this corridor itself"
    )
    if status in _SOURCE_NEVER_RAN_STATUSES:
        return (
            f"Atlas returned zero probe results (status={status}) -- the "
            "source probe never ran this measurement, so check that probe "
            "(it can read as Connected in the probe list while still not "
            "taking measurements) before re-firing from it" + suffix
        )
    if status == "unknown":
        return (
            "Atlas returned zero probe results (status=unknown -- the status "
            "lookup itself failed), so this can't be told apart from a "
            "source-probe failure or a results-fetch race" + suffix
        )
    return (
        f"Atlas returned zero probe results (status={status}) -- most likely "
        "a transient results-fetch race (status went terminal moments before "
        "results were indexed) rather than a real network outcome" + suffix
    )


def _detour_feasibility(
    candidate: CorridorCandidate,
    measurement_id: int,
    clean_probe_ids: set[int],
    hub_city: str,
    ix_city: dict[int, str],
    router_hub_hops: dict[int, int] | None = None,
) -> tuple[str, str] | None:
    """Validation Rule 2 on a detour about to be filed: `(verdict, detail)` if
    impossible or mixed, else None (consistent, or nothing checkable).

    Owner, 2026-09-29, after a report-only sweep of the corpus
    (`feasibility_sweep`, outputs/reports/feasibility_sweep.txt): an RTT below
    the fibre floor for source->hub->target means the path can't have gone
    via the hub. Seen: a target address that answers too fast to be in its
    economy (offshore-hosted), and hubs inferred rather than measured. The
    vantage is `candidate.source_cc`, which reverification already corrects
    to where the probes really are.
    """
    if candidate.source_cc not in ECONOMY_LATLON or candidate.target_cc not in ECONOMY_LATLON:
        return None
    path = DEFAULT_ATLAS_PARSED_DIR / f"{measurement_id}.json"
    try:
        traces = [t for t in json.loads(path.read_text()) if t["probe_id"] in clean_probe_ids]
    except (OSError, ValueError, KeyError, TypeError) as e:
        logger.warning("Feasibility check skipped for measurement %d (%s)", measurement_id, e)
        return None
    try:
        registry = load_ixp_lan_registry(IXP_REGISTRY_PATH)
        checks = claim_probes([
            check_detour_trace(
                t, counted_hops(resolve_traceroute_hops(t["hops"], persist=False), registry),
                ECONOMY_LATLON[candidate.source_cc],
                EXTERNAL_HUB_LATLON[hub_city], hub_city, ECONOMY_LATLON[candidate.target_cc], ix_city,
                ECONOMY_SPREAD_KM.get(candidate.source_cc, 0.0), ECONOMY_SPREAD_KM.get(candidate.target_cc, 0.0),
                router_hub_hop=(router_hub_hops or {}).get(t["probe_id"]),
            )
            for t in traces
        ])
    except (OSError, ValueError, KeyError, TypeError, requests.RequestException) as e:
        # After credits are spent: skip the check and file as before, never lose the result.
        logger.warning("Feasibility check skipped for measurement %d (%s)", measurement_id, e)
        return None
    verdict = claim_verdict(checks)
    if verdict not in (VERDICT_IMPOSSIBLE, VERDICT_MIXED):
        return None
    parts = []
    for c in checks:
        if probe_verdict(c) != VERDICT_IMPOSSIBLE:
            continue
        for name in ("hub", "target_via_hub"):
            r = c[name]
            if r["verdict"] == VERDICT_IMPOSSIBLE:
                parts.append(f"probe {c['probe_id']} {name} hop {r['hop']} {r['rtt_ms']}ms < {r['floor_ms']}ms floor")
    detail = "; ".join(parts) + (
        f" (direct floor {checks[0]['target_direct']['floor_ms']}ms). "
        + ("Not filed as a detour -- " if verdict == VERDICT_IMPOSSIBLE else "Filed; some hub-crossing probes are fine -- ")
        + "check whether the target address is offshore-hosted or the hub hop mislocated."
    )
    return verdict, detail


def _escalate_and_return(
    escalations: list[_Escalation],
    candidate: CorridorCandidate,
    measurement_id: int,
    reason: str,
    detail: str,
    lock: threading.Lock | None,
    also_mark_tested: bool = False,
) -> ClassifyResult:
    """File an escalation and return immediately, before `_finalize()`'s own
    locking takes over -- both early-return escalation branches in
    `classify_corridor` need this, and both used to write `escalations.md`
    (and, for the proxy-corrupted branch, `tested_pairs.json`) *outside*
    `classify_corridor`'s own documented lock contract, a real race under
    `run_batch`'s concurrent workers (two workers's escalation writes could
    interleave, or two `mark_corridor_tested` read-modify-writes could lose
    an update). Centralized here so both branches -- and any future one --
    get the same lock discipline `_finalize()` already has.
    """
    escalations.append(_Escalation(candidate, measurement_id, reason, detail))
    with lock if lock is not None else contextlib.nullcontext():
        if also_mark_tested:
            mark_corridor_tested(candidate.source_asn, candidate.target_asn)
        _write_escalations(escalations)
    return ClassifyResult(candidate, "escalated", None, escalations)


def classify_corridor(
    candidate: CorridorCandidate,
    lock: threading.Lock | None = None,
    regenerate: bool = True,
    measurement_id: int | None = None,
) -> ClassifyResult:
    """Fire, triangulate, and classify one corridor. Files a finding (or an
    escalation) and marks the corridor tested for every real outcome --
    except a "no probe data returned" escalation (zero probes reported
    anything at all, most likely a transient Atlas results-fetch race, not
    a real result about this corridor), which deliberately leaves it
    untested so it retries on its own.

    Args:
        lock: when given (batch mode -- see `run_batch`), every local
            write (SQLite, `tested_pairs.json`, `escalations.md`) is
            serialized under this lock so concurrent workers testing
            *different* corridors can't race each other's read-modify-write
            file updates. The slow part -- firing the measurement and
            waiting for Atlas -- happens *before* this section, unlocked,
            which is the whole point of running workers concurrently in
            the first place.
        regenerate: whether to regenerate every derived artifact after
            this one corridor. `run_batch` passes `False` and regenerates
            once at the end instead -- doing it after every corridor in a
            tight time-boxed batch would spend most of the budget on
            subprocess overhead rather than actual testing.
        measurement_id: classify this already-collected measurement
            instead of firing one (a parked measurement picked up later --
            see `pending_measurements`). No alternate-IP retry.
    """
    progress = _Progress()
    try:
        result = _classify_corridor(candidate, lock, regenerate, measurement_id, progress)
        if result.measurement_id is None:
            result.measurement_id = progress.fired if progress.fired is not None else measurement_id
        return result
    except Exception as exc:
        # A measurement fired in this call is paid for. If the failure came
        # before any finding, corroboration or escalation was written, park
        # it so a later run classifies its results instead of firing again.
        # Once writing has started, re-classifying could file duplicates
        # (corroborations aren't deduplicated), so it isn't parked.
        if progress.fired is not None and not progress.writing:
            with lock if lock is not None else contextlib.nullcontext():
                pending_measurements.add_pending(
                    candidate, progress.fired, f"classify error: {exc}",
                    attempts=1, last_attempt_at=datetime.now(timezone.utc),
                )
        # Tell a caller re-classifying a parked measurement whether it may re-park it.
        exc.classify_writing_started = progress.writing  # type: ignore[attr-defined]
        exc.classify_measurement_id = progress.fired  # type: ignore[attr-defined]
        raise


@dataclass
class _Progress:
    """How far one `classify_corridor` call got, for its failure handling."""

    fired: int | None = None  # measurement fired by this call
    writing: bool = False  # durable writes (findings, escalations) have begun


def _classify_corridor(
    candidate: CorridorCandidate,
    lock: threading.Lock | None,
    regenerate: bool,
    measurement_id: int | None,
    progress: _Progress,
) -> ClassifyResult:
    """`classify_corridor`'s body; `progress` records the fired measurement
    and the start of the write phase."""
    asn_to_cc = _load_asn_to_cc()
    ixp_registry = load_ixp_lan_registry(IXP_REGISTRY_PATH)
    name_cache: dict[int, str] = {}
    escalations: list[_Escalation] = []

    if measurement_id is not None:
        target_ips: list[str] = []
    elif candidate.target_ip is not None:
        target_ips = [candidate.target_ip]
    else:
        target_ips = list_target_ips(candidate.target_asn)
    triangulation: dict | None = None
    parsed: list[dict] = []
    if measurement_id is not None:
        triangulation = analyze_measurement(measurement_id, candidate.target_asn)
        parsed = json.loads((DEFAULT_ATLAS_PARSED_DIR / f"{measurement_id}.json").read_text())

    for attempt, target_ip in enumerate(target_ips[:_MAX_TARGET_IP_ATTEMPTS]):
        try:
            measurement_id = _fire_measurement(candidate, target_ip)
            progress.fired = measurement_id
        except NoSourceProbe:
            # Nothing fired, nothing learned: not marked tested, no escalation.
            logger.info(
                "AS%d -> AS%d: no connected probe in %s tonight; skipped",
                candidate.source_asn, candidate.target_asn, candidate.source_cc,
            )
            return ClassifyResult(candidate, OUTCOME_NO_SOURCE_PROBE)
        except MeasurementPending as exc:
            # Still running and already paid for: park it for a later run
            # rather than fail the corridor or fire it again. Not marked tested.
            with lock if lock is not None else contextlib.nullcontext():
                pending_measurements.add_pending(candidate, exc.measurement_id, exc.reason)
            return ClassifyResult(candidate, "pending")
        triangulation = analyze_measurement(measurement_id, candidate.target_asn)
        parsed_path = DEFAULT_ATLAS_PARSED_DIR / f"{measurement_id}.json"
        parsed = json.loads(parsed_path.read_text())

        if not triangulation["probes"]:
            # Zero probes reported *any* data -- a source-side failure (see
            # the zero-probe escalation below), not a property of this one
            # target IP. Retrying against an alternate prefix can't fix a
            # source that returned nothing, so stop here: doubling Atlas
            # spend on a second, equally-empty measurement previously also
            # overwrote the first attempt's real (merely dark) data, hiding
            # it from the resulting escalation entirely (caught 2026-09-20,
            # reverification of finding #77: the first attempt against
            # 103.202.149.1 was genuinely dark with real probe data; the
            # retry against 203.78.152.1 came back with zero probes due to
            # the client.wait_for_results race, and only that second,
            # information-free measurement ID ended up in the escalation).
            break

        any_signal = any(_is_decisive(p, candidate.target_asn) for p in triangulation["probes"])
        if any_signal or attempt == len(target_ips[:_MAX_TARGET_IP_ATTEMPTS]) - 1:
            break
        logger.info(
            "AS%d -> AS%d: %s was fully dark, retrying against %s (%s)",
            candidate.source_asn, candidate.target_asn, target_ip,
            target_ips[attempt + 1], "alternate cached prefix",
        )

    if measurement_id is None or triangulation is None:
        raise RuntimeError(
            f"AS{candidate.source_asn} -> AS{candidate.target_asn}: "
            "list_target_ips returned no target IPs at all"
        )
    hops_by_probe = {p["probe_id"]: p["hops"] for p in parsed}
    # The measurement's own recorded dst_addr, not the firing loop's
    # target_ip -- a collected parked measurement never enters that loop.
    target_by_probe = {p["probe_id"]: p.get("target") for p in parsed}

    # Zero probes at all is a different failure mode from "every probe is
    # proxy-corrupted" below, and must not be conflated with it -- caught
    # 2026-09-20 (measurement 213457173, AS7131->AS24439): a transient Atlas
    # results-fetch race (see client.wait_for_results, now fixed at the
    # source) left triangulation["probes"] empty, which the old code below
    # unconditionally read as "all probes proxy-corrupted" even though zero
    # probes ever reported data to check for a proxy in the first place --
    # visible in hindsight from the escalation's own empty "()" in its
    # detail string, an empty join over a dict that was never populated.
    # Deliberately does NOT call mark_corridor_tested: this measurement
    # produced no real signal at all, so the corridor should retry on its
    # own next run rather than being permanently skipped.
    if not triangulation["probes"]:
        progress.writing = True
        return _escalate_and_return(
            escalations,
            candidate,
            measurement_id,
            reason="no probe data returned",
            detail=_zero_probe_detail(measurement_id),
            lock=lock,
            also_mark_tested=False,
        )

    # Proxy/VPN egress check -- discard any probe whose resolved AS-path
    # starts with a known corporate proxy ASN before any other classification
    # logic runs; every hop after it describes the proxy's own network, not
    # this probe's real path (see KNOWN_PROXY_ASNS and the module docstring's
    # rule 0). All downstream classification and corroboration-writing uses
    # clean_probes, never the raw triangulation list, from here on.
    proxy_corrupted: dict[int, str] = {}
    clean_probes: list[dict] = []
    for probe in triangulation["probes"]:
        first_asn = _probe_egress_asn(probe)  # past the probe's own public LAN, if any
        proxy_name = NON_LOCAL_FIRST_HOP_ASNS.get(first_asn) if first_asn is not None else None
        if proxy_name is not None:
            proxy_corrupted[probe["probe_id"]] = proxy_name
        else:
            clean_probes.append(probe)

    if not clean_probes:
        progress.writing = True
        return _escalate_and_return(
            escalations,
            candidate,
            measurement_id,
            reason="all probes proxy-corrupted",
            detail=(
                "every probe in this measurement resolved a known "
                "corporate proxy/VPN ASN as its first hop ("
                + ", ".join(f"probe {pid} via {name}" for pid, name in proxy_corrupted.items())
                + ") -- this source's own probe currently can't produce a "
                "real path; needs a human look (a different source, or "
                "wait for the proxy egress to genuinely change), not a "
                "target-IP retry"
            ),
            lock=lock,
            also_mark_tested=True,
        )

    if proxy_corrupted:
        logger.warning(
            "AS%d -> AS%d: %d of %d probe(s) proxy-corrupted (%s), continuing with %d clean",
            candidate.source_asn, candidate.target_asn, len(proxy_corrupted),
            len(triangulation["probes"]), ", ".join(sorted(set(proxy_corrupted.values()))),
            len(clean_probes),
        )

    # Loop check, per probe -- always with the real target IP for this attempt.
    loop_notes: dict[int, str] = {}
    # Probes caught in an unrecognised loop before reaching the target: the packet
    # never got there, so the last AS reached isn't the target's upstream (finding
    # #347, 253612941: 31 hops inside the source's own network, filed because RIS
    # agreed with the source AS). A loop after the target was reached is fine.
    looped_short: set[int] = set()
    for probe in clean_probes:
        hops = hops_by_probe.get(probe["probe_id"], [])
        looping_addr = looping_address(hops, target=target_by_probe.get(probe["probe_id"]))
        if looping_addr is None:
            continue
        known = known_anomalies.classify_loop_address(looping_addr)
        if known is not None:
            loop_notes[probe["probe_id"]] = f"loop at {looping_addr} ({known.description[:80]}...)"
        else:
            if candidate.target_asn not in {e["asn"] for e in probe.get("as_sequence", [])}:
                looped_short.add(probe["probe_id"])
            escalations.append(
                _Escalation(
                    candidate=candidate,
                    measurement_id=measurement_id,
                    reason="unrecognized routing loop",
                    detail=(
                        f"probe {probe['probe_id']}: loop involving address "
                        f"{looping_addr or '(unresolved)'}, not in known_anomalies.py"
                    ),
                )
            )

    raw_path = DEFAULT_ATLAS_RAW_DIR / f"{measurement_id}.json"
    raw_by_probe = (
        {r.get("prb_id"): r for r in json.loads(raw_path.read_text())} if raw_path.exists() else {}
    )

    def _hidden_before_target(probe: dict, target_asn: int) -> str | None:
        """Why this probe's step into the target isn't real hop data, or None.

        Per the project owner (2026-10-09): a lack of real hop data is just
        inconclusive every time. Findings #286/#288/#291/#294 were filed as
        OneQode -> FJ/SB peering across dark hops or a return-TTL jump.
        """
        if not probe.get("contiguous", True):
            return "unresolved or dark hops sit between the upstream and the target"
        raw = raw_by_probe.get(probe["probe_id"])
        if raw is None:
            return None
        resolved = resolve_traceroute_hops(hops_by_probe.get(probe["probe_id"], []), persist=False)
        target_hop = next((h.hop for h in resolved if h.asns == (target_asn,)), None)
        return None if target_hop is None else hidden_hops_reason(raw, target_hop)

    unread: dict[str, tuple[int, int]] = {}  # address whose PTR lookup failed -> (probe, hop) it could matter at

    def _guarded_router_hub(probe: dict, after_hop: int | None = None) -> tuple[RouterHub | None, list[int]]:
        """`find_router_hub` on this probe's trace (only hops after `after_hop`, if
        given), with the network guard applied.

        Network guard (owner, 2026-10-21): a PTR is whatever the address's owner
        says it is. An off-region name on an address BGP gives to a fishbowl
        network is misnamed, spoofed, or that network's own PoP abroad; a human
        reads it, it's never filed as a detour by itself. No single origin
        (lookup failed, unannounced, multi-origin) can't be cleared either: no
        data is inconclusive (owner, 2026-10-21). Returns the hub and the
        fishbowl ASNs that own its address (empty unless HUB_IN_REGION).
        """
        hops = hops_by_probe.get(probe["probe_id"], [])
        if after_hop is not None:
            hops = [h for h in hops if h.get("hop", 0) > after_hop]
        trace = {"probe_id": probe["probe_id"], "hops": hops}
        failed: set[str] = set()

        def _ptr(address: str) -> str | None:
            try:
                return reverse_dns_checked(address)
            except PtrLookupFailed:
                failed.add(address)
                return None

        hub = find_router_hub(trace, candidate.source_cc, resolver=_ptr)
        # A router we couldn't look up, past the one read as the hub, might have been a later city.
        for h in hops:
            addresses = h.get("addresses", [])
            if (len(addresses) == 1 and addresses[0] in failed
                    and addresses[0] not in LOCATED_ROUTERS  # placed by hand: its name is never read
                    and (hub is None or h["hop"] > hub.hop)):
                unread.setdefault(addresses[0], (probe["probe_id"], h["hop"]))
        if hub is None or hub.verdict != HUB_OK:
            return hub, []
        owners = next(
            (h.asns for h in resolve_traceroute_hops(trace["hops"], persist=False) if h.hop == hub.hop), ()
        )
        fishbowl = sorted({asn for asn in owners if asn in asn_to_cc})
        if fishbowl:
            return replace(hub, verdict=HUB_IN_REGION), fishbowl
        if len(owners) != 1:
            return replace(hub, verdict=HUB_NO_OWNER), []
        return hub, []

    # A probe whose last city may rest on an exchange crossing DNS can't place is held: it files
    # and corroborates nothing, and is flagged for a human (owner, 2026-12-26). Only when counting
    # that crossing would change the answer: not if later evidence on the trace sets the last city,
    # or earlier evidence already names the same one (218707446).
    def _settled_without(probe: dict) -> tuple[int, str] | None:
        """(hop, city) of the probe's last city from evidence that doesn't need an unplaced crossing:
        a counted exchange crossing, or a named router on a trace that reaches the target."""
        settled: tuple[int, str] | None = None
        for crossing in probe.get("ixp_crossings", []):
            entry = ixp_registry.get(crossing.get("ix_id"))
            if crossing.get("in_fishbowl") is False and entry and hub_city_of(entry) in EXTERNAL_HUB_LATLON:
                settled = (crossing.get("hop", 0), hub_city_of(entry))
        if (candidate.target_asn in {e["asn"] for e in probe.get("as_sequence", [])}
                and not probe.get("override_step_unconfirmed")):
            hub, _ = _guarded_router_hub(probe)
            if hub is not None and hub.verdict == HUB_OK and (settled is None or hub.hop > settled[0]):
                settled = (hub.hop, hub.city)
        return settled

    def _abstains_either_way(probe: dict, crossing: dict) -> bool:
        """Short of the target, with a router in another city after the crossing: no detour vote
        whether it counts (#52) or not (Rule 2 skips the probe), so there's nothing to hold."""
        if candidate.target_asn in {e["asn"] for e in probe.get("as_sequence", [])}:
            return False
        hub, _ = _guarded_router_hub(probe, after_hop=crossing["hop"])
        return hub is not None and hub.verdict == HUB_OK and hub.city != crossing["city"]

    held: set[int] = set()
    # Held probes that left the region whichever way the flag goes -> the cities they may have ended in.
    held_left: dict[int, set[str]] = {}
    for probe in clean_probes:
        unplaced = [c for c in probe.get("unplaced_crossings", []) if c.get("city") in EXTERNAL_HUB_LATLON]
        if not unplaced:
            continue
        pid = probe["probe_id"]
        settled = _settled_without(probe)
        for crossing in unplaced:
            if settled is not None and (crossing["hop"] < settled[0] or crossing["city"] == settled[1]):
                continue
            if _abstains_either_way(probe, crossing):
                continue
            held.add(pid)
            if settled is not None:
                held_left.setdefault(pid, {settled[1]}).add(crossing["city"])
            for router in crossing["routers"]:  # one entry each, so a flag's key doesn't vary with load balancing
                advice = (
                    "The lookup failed: retest once DNS answers"
                    if router["cause"] == "lookup failed"
                    else "Place the router in hop_geolocation.LOCATED_ROUTERS and the rule decides by itself "
                    "at the next run of this corridor"
                )
                escalations.append(_Escalation(
                    candidate=candidate,
                    measurement_id=measurement_id,
                    reason=f"exchange crossing beside an unplaced router ({crossing['name']}, {router['address']})",
                    detail=(
                        f"probe {pid} hop {crossing['hop']}: {crossing['name']} ({crossing['city']}) answered beside "
                        f"{router['address']} {router['name'] or ''} [{router['cause']}] -- the crossing may not be "
                        f"real, so this probe files and corroborates nothing. {advice}"
                    ),
                    once_while_open=True,
                ))
    clean_probes = [p for p in clean_probes if p["probe_id"] not in held]

    detour_pick: tuple[dict | None, str, str] | None = None  # (crossing, ix_name, hub_city)
    # probe -> its last out-of-fishbowl crossing in a hub city, as (crossing, ix_name, hub_city)
    ixp_hits: dict[int, tuple[dict, str, str]] = {}
    local_transit_pick: dict | None = None
    candidate_picks: list[dict] = []
    tba_ixp_hit = False
    high_latency_local_crossings: list[dict] = []

    for probe in clean_probes:
        for crossing in probe.get("ixp_crossings", []):
            in_fishbowl = crossing.get("in_fishbowl")
            if in_fishbowl == "TBA":
                tba_ixp_hit = True
                continue
            if in_fishbowl is False:
                entry = ixp_registry.get(crossing.get("ix_id"))
                hub_city = hub_city_of(entry) if entry else None
                if hub_city in EXTERNAL_HUB_LATLON:
                    # Crossings are in path order, so the last one stands.
                    ixp_hits[probe["probe_id"]] = (crossing, crossing.get("name", "?"), hub_city)
            elif in_fishbowl is True:
                entry = ixp_registry.get(crossing.get("ix_id"))
                flag = _local_ixp_check(
                    crossing, hops_by_probe.get(probe["probe_id"], []), candidate.source_cc,
                    entry.country if entry else None,
                )
                if flag is not None:
                    high_latency_local_crossings.append({**crossing, "probe_id": probe["probe_id"], "flag": flag})

        upstream_asn = probe.get("traceroute_upstream_asn")
        # A step into the target from its sibling ASN is one operator's internal
        # routing, whichever corridor the run was aimed at (#331).
        if upstream_asn is None or _same_network(upstream_asn, candidate.target_asn):
            continue
        if probe.get("ris_agrees") and probe.get("contiguous", True):
            if upstream_asn in asn_to_cc and probe["probe_id"] not in looped_short:
                local_transit_pick = local_transit_pick or probe
        elif not probe.get("ris_agrees") and candidate.target_asn in {
            e["asn"] for e in probe.get("as_sequence", [])
        }:
            # Only a trace that reached the target shows an adjacency to call
            # peering; a dead end (findings #270/#271, 2026-10-02: died inside
            # the probe's own AS) is rule 5's "nothing real reached".
            hidden = _hidden_before_target(probe, candidate.target_asn)
            if hidden is None:
                candidate_picks.append(probe)
            else:
                logger.info(
                    "AS%d -> AS%d: probe %d left out of candidate peering, %s",
                    candidate.source_asn, candidate.target_asn, probe["probe_id"], hidden,
                )

    router_hubs: dict[int, RouterHub] = {}
    in_region_asns: dict[int, list[int]] = {}  # probe -> fishbowl ASNs BGP gives its hub router's address

    # Rule 1, an out-of-fishbowl IXP crossed. The hub is the last city outside the region
    # (owner: #58, #33; #101 2026-11-24), so a located router after a probe's last crossing,
    # on a trace that reaches the target, sets that probe's city. A router there that can't
    # be placed (too fast, unmapped, failed network guard) leaves the city unknown: that
    # probe is escalated below with Rule 2's reasons and doesn't vote (Fable review,
    # 2026-11-24). Probes that disagree escalate, as Rule 2's do (owner, 2026-10-21).
    # A probe that stops short of the target but shows a located router in another city after its
    # crossing doesn't vote at all: the IX city wasn't its last, and a trace that never reached
    # the target is no evidence for the later one (owner, 2026-12-26, #52).
    ixp_votes: list[tuple[int, tuple[dict, str, str]]] = []
    for probe in clean_probes:
        hit = ixp_hits.get(probe["probe_id"])
        if hit is None:
            continue
        crossing, ix_name, ix_city = hit
        reached = candidate.target_asn in {e["asn"] for e in probe.get("as_sequence", [])}
        if crossing.get("hop") is not None and not reached:
            hub, _ = _guarded_router_hub(probe, after_hop=crossing["hop"])
            if hub is not None and hub.verdict == HUB_OK and hub.city != ix_city:
                logger.info(
                    "AS%d -> AS%d: probe %d left out of the %s vote, it went on to %s but stopped short of the target",
                    candidate.source_asn, candidate.target_asn, probe["probe_id"], ix_city, hub.city,
                )
                del ixp_hits[probe["probe_id"]]  # no vote, so it mustn't switch Rule 2 off either
                continue
        if crossing.get("hop") is not None and reached and not probe.get("override_step_unconfirmed"):
            hub, fishbowl = _guarded_router_hub(probe, after_hop=crossing["hop"])
            if hub is not None and hub.verdict != HUB_OK:
                router_hubs[probe["probe_id"]] = hub
                if fishbowl:
                    in_region_asns[probe["probe_id"]] = fishbowl
                continue
            if hub is not None and hub.city != ix_city:
                router_hubs[probe["probe_id"]] = hub
                hit = (crossing, f"{ix_name}, then {hub.hostname} (router in {hub.city})", hub.city)
        ixp_votes.append((probe["probe_id"], hit))
    if len({city for _, (_, _, city) in ixp_votes}) > 1:
        escalations.append(_Escalation(
            candidate=candidate,
            measurement_id=measurement_id,
            reason="detour hubs in several cities",
            detail="; ".join(f"probe {pid}: {name} -> {city}" for pid, (_, name, city) in ixp_votes)
            + " -- probes leave the region through different last cities; needs a human read, not a detour",
        ))
    elif ixp_votes:
        detour_pick = ixp_votes[0][1]

    # Rule 2, no IXP crossed: a router placed off-region by its own hostname.
    if not ixp_hits:
        for probe in clean_probes:
            if candidate.target_asn not in {e["asn"] for e in probe.get("as_sequence", [])}:
                # Owner, 2026-11-16 (#51, 238217235): a trace that leaves via an
                # off-region router but goes dark before the target AS is no hop
                # data, so inconclusive -- not detour evidence.
                continue
            if probe.get("override_step_unconfirmed"):
                # Owner, 2026-11-19 (F1 option 2): its step into the target is contiguous
                # only through prefix-override hops and RIS hasn't seen it, so the trace
                # doesn't show how it reached the target (211259107, NC -> AS3605).
                logger.info(
                    "AS%d -> AS%d: probe %d left out of the router-hub rule, %s",
                    candidate.source_asn, candidate.target_asn, probe["probe_id"], probe.get("note", ""),
                )
                continue
            hub, fishbowl = _guarded_router_hub(probe)
            if hub is None:
                continue
            if fishbowl:
                in_region_asns[probe["probe_id"]] = fishbowl
            router_hubs[probe["probe_id"]] = hub
        ok = [h for h in router_hubs.values() if h.verdict == HUB_OK]
        if len({h.city for h in ok}) > 1:
            # Owner, 2026-10-21: which city got filed used to depend on probe
            # order, and the other city's router was recorded nowhere.
            escalations.append(_Escalation(
                candidate=candidate,
                measurement_id=measurement_id,
                reason="router hubs in several cities",
                detail="; ".join(f"probe {h.probe_id}: {h.note()}" for h in ok)
                + " -- probes leave the region through different cities; needs a human read, not a detour",
            ))
        elif ok:
            detour_pick = (None, f"{ok[0].hostname} (router in {ok[0].city}, no IXP crossing)", ok[0].city)

    # Routers that couldn't be placed, under either rule: a human read, never a detour.
    for hub in router_hubs.values():
        if hub.verdict == HUB_OK:
            continue
        if hub.verdict == HUB_IN_REGION:
            reason = "router hostname off-region but address in a fishbowl network"
            detail = (
                f"probe {hub.probe_id}: {hub.note()}; BGP gives the address to "
                + ", ".join(f"AS{a} ({asn_to_cc[a]})" for a in in_region_asns[hub.probe_id])
                + " -- a misnamed or spoofed PTR, or that network's own router abroad; "
                "needs a human look, not a detour"
            )
        elif hub.verdict == HUB_NO_OWNER:
            reason = "router address has no single BGP owner"
            detail = (
                f"probe {hub.probe_id}: {hub.note()} -- BGP gives no single origin for the address "
                "(lookup failed, unannounced, or multi-origin), so the hostname can't be checked "
                "against its network; needs a human look, not a detour"
            )
        else:
            reason = (
                "router hostname location physically impossible" if hub.verdict == HUB_TOO_FAST
                else "router in a hub city with no coordinates"
            )
            detail = f"probe {hub.probe_id}: {hub.note()}"
        escalations.append(_Escalation(
            candidate=candidate, measurement_id=measurement_id, reason=reason, detail=detail,
        ))

    # A held probe that left the region either way still bears on the rest of the run: the others
    # can't file a detour via a city it can't have ended in, or fall through to in-region evidence.
    if held_left:
        if detour_pick is not None and any(detour_pick[2] not in cities for cities in held_left.values()):
            escalations.append(_Escalation(
                candidate=candidate,
                measurement_id=measurement_id,
                reason="detour hubs in several cities",
                detail=f"other probes: {detour_pick[1]} -> {detour_pick[2]}; "
                + "; ".join(f"probe {pid} (held): {' or '.join(sorted(c))}" for pid, c in held_left.items())
                + " -- needs a human read, not a detour",
            ))
            detour_pick = None
        if detour_pick is None:
            local_transit_pick, candidate_picks = None, []

    if tba_ixp_hit and detour_pick is None:
        escalations.append(
            _Escalation(
                candidate=candidate,
                measurement_id=measurement_id,
                reason="unclassified (TBA) IXP crossing",
                detail="traceroute crosses an exchange ixp_lan_registry.json has not yet "
                "been told is in- or out-of-fishbowl; needs a human call, not a guess",
            )
        )

    for crossing in high_latency_local_crossings:
        escalations.append(
            _Escalation(
                candidate=candidate,
                measurement_id=measurement_id,
                reason="local IXP crossing with implausibly high latency",
                once_while_open=known_anomalies.known_slow_crossing(
                    candidate.source_asn, candidate.target_asn,
                    crossing.get("name", "?"), crossing["flag"].excess_ms,
                ) is not None,
                detail=(
                    f"probe {crossing['probe_id']}: hop {crossing['hop']} crosses "
                    f"{crossing.get('name', '?')} (in-fishbowl) at {crossing['min_rtt_ms']}ms, "
                    + _local_ixp_flag_text(crossing["flag"])
                    + " -- either this hop isn't genuinely local despite the registry, or there's "
                    "an unexpected detour/backhaul before reaching it; needs a human look, "
                    "not a guess"
                ),
            )
        )

    if detour_pick is not None:
        feasibility = _detour_feasibility(
            candidate, measurement_id, {p["probe_id"] for p in clean_probes}, detour_pick[2],
            {ix_id: hub_city_of(e) for ix_id, e in ixp_registry.items()},
            # Only routers in the claimed city stand in for its hub hop: another
            # city's router judged against this city's floors can pass them and
            # turn an impossible claim into a filed, mixed one.
            {pid: h.hop for pid, h in router_hubs.items() if h.verdict == HUB_OK and h.city == detour_pick[2]},
        )
        if feasibility is not None:
            verdict, detail = feasibility
            escalations.append(_Escalation(
                candidate=candidate,
                measurement_id=measurement_id,
                reason=f"detour via {detour_pick[2]} physically {verdict} (Validation Rule 2)",
                detail=detail,
            ))
            if verdict == VERDICT_IMPOSSIBLE:
                detour_pick = None  # not filed: escalated for a human read instead

    probe_asns = {
        p["id"]: _probe_asn(p) for probes in _load_listing_or_empty().values() for p in probes
    }

    def _corroborate(
        conn: sqlite3.Connection, finding_id: int, probes: list[dict], notes: dict[int, str] | None = None,
    ) -> None:
        """Record each probe's own ASN as its vantage, not the candidate's label
        (the country-sourcing fallback can land on any ASN in the economy)."""
        for probe in probes:
            as_sequence = probe.get("as_sequence", [])
            chain = " -> ".join(f"AS{e['asn']}" for e in as_sequence)
            vantage_asn = (
                probe_asns.get(probe["probe_id"])
                or (as_sequence[0]["asn"] if as_sequence else None)
                or candidate.source_asn
            )
            _store.add_corroboration(
                conn,
                finding_id=finding_id,
                measurement_id=measurement_id,
                vantage_point_cc=candidate.source_cc,
                vantage_point_asn=vantage_asn,
                chain=chain or None,
                ris_observation_count=probe.get("ris_observation_count"),
                ris_agrees=probe.get("ris_agrees"),
                has_loop=probe["probe_id"] in loop_notes,
                loop_note=loop_notes.get(probe["probe_id"]),
                crosses_ixp=_local_ixp_crossing_name(probe),
                note_extra=(notes or {}).get(probe["probe_id"]),
            )

    def _refresh_local_transit_edge(conn: sqlite3.Connection) -> None:
        """A router-located detour (no IXP) and a local-transit edge can sit on the
        same trace (221439393: #92 and #295). Refresh an edge already on file so it
        doesn't age out; never create one from a detour run."""
        if detour_pick is None or detour_pick[0] is not None or local_transit_pick is None:
            return
        upstream_asn = local_transit_pick["traceroute_upstream_asn"]
        edge = _store.find_existing(conn, _store.KIND_CONFIRMED_LOCAL_TRANSIT, upstream_asn, candidate.target_asn)
        if edge is not None:
            _corroborate(conn, edge.id, [
                p for p in clean_probes
                if p.get("traceroute_upstream_asn") == upstream_asn and p["probe_id"] not in looped_short
            ])

    notices = _unread_router_notices(candidate, measurement_id, unread, hops_by_probe, asn_to_cc)

    def _finalize() -> ClassifyResult:
        if notices:  # flags only: they never change the outcome below
            _write_escalations(notices)
        conn = _store.connect()
        try:
            if detour_pick is not None:
                _, ix_name, hub_city = detour_pick
                finding = _reverified_detour(conn, candidate) or _store.find_existing_detour(
                    conn, candidate.source_cc, candidate.target_asn
                )
                if finding is None:
                    finding_id = _store.create_finding(
                        conn,
                        kind=_store.KIND_CONFIRMED_DETOUR,
                        source_cc=candidate.source_cc,
                        source_asn=candidate.source_asn,
                        source_name=candidate.source_name,
                        target_cc=candidate.target_cc,
                        target_asn=candidate.target_asn,
                        target_name=_asn_holder_name(candidate.target_asn, name_cache),
                        detour_ix_name=ix_name,
                        detour_hub=hub_city,
                    )
                elif finding.detour_hub != hub_city:
                    # Owner, 2026-11-16 (#51): a run through another city is a relabel
                    # question for a human (as #77/#84 were on 2026-11-06), never
                    # evidence for the filed hub.
                    escalations.append(_Escalation(
                        candidate=candidate,
                        measurement_id=measurement_id,
                        reason="detour hub differs from the filed finding",
                        detail=(
                            f"finding #{finding.id} is filed via {finding.detour_hub}; this run left the "
                            f"region via {hub_city} ({ix_name}) -- not corroborated; relabel, keep, "
                            "or retest is the owner's call"
                        ),
                    ))
                    _refresh_local_transit_edge(conn)
                    mark_corridor_tested(candidate.source_asn, candidate.target_asn)
                    _write_escalations(escalations)
                    return ClassifyResult(candidate, "escalated", None, escalations)
                else:
                    finding_id = finding.id
                _corroborate(conn, finding_id, clean_probes, {pid: h.note() for pid, h in router_hubs.items()})
                _refresh_local_transit_edge(conn)
                mark_corridor_tested(candidate.source_asn, candidate.target_asn)
                if regenerate:
                    _regenerate_artifacts()
                if escalations:
                    _write_escalations(escalations)
                return ClassifyResult(candidate, "confirmed_detour", finding_id, escalations)

            if local_transit_pick is not None:
                upstream_asn = local_transit_pick["traceroute_upstream_asn"]
                finding = _store.find_existing(
                    conn, _store.KIND_CONFIRMED_LOCAL_TRANSIT, upstream_asn, candidate.target_asn
                )
                if finding is None:
                    finding_id = _store.create_finding(
                        conn,
                        kind=_store.KIND_CONFIRMED_LOCAL_TRANSIT,
                        source_cc=asn_to_cc.get(upstream_asn, "??"),
                        source_asn=upstream_asn,
                        source_name=_asn_holder_name(upstream_asn, name_cache),
                        target_cc=candidate.target_cc,
                        target_asn=candidate.target_asn,
                        target_name=_asn_holder_name(candidate.target_asn, name_cache),
                    )
                else:
                    finding_id = finding.id
                _corroborate(
                    conn,
                    finding_id,
                    [
                        p for p in clean_probes
                        if p.get("traceroute_upstream_asn") == upstream_asn and p["probe_id"] not in looped_short
                    ],
                )
                mark_corridor_tested(candidate.source_asn, candidate.target_asn)
                if regenerate:
                    _regenerate_artifacts()
                if escalations:
                    _write_escalations(escalations)
                return ClassifyResult(candidate, "confirmed_local_transit", finding_id, escalations)

            if candidate_picks:
                # One finding per upstream, each holding only its own probes --
                # caught 2026-09-30 (measurement 216991839): every probe used
                # to land on the first pick's finding, so probe 64953's
                # AS3605 -> MARIIX -> AS9246 chain was filed as evidence for
                # AS7131 -> AS9246. The majority upstream is the one reported.
                by_upstream: dict[int, list[dict]] = {}
                for pick in candidate_picks:
                    by_upstream.setdefault(pick["traceroute_upstream_asn"], []).append(pick)
                first_group_id: int | None = None
                for upstream_asn, picks in sorted(by_upstream.items(), key=lambda kv: -len(kv[1])):
                    finding = _store.find_existing(
                        conn, _store.KIND_CANDIDATE_PEERING, upstream_asn, candidate.target_asn
                    )
                    if finding is None:
                        group_finding_id = _store.create_finding(
                            conn,
                            kind=_store.KIND_CANDIDATE_PEERING,
                            source_cc=asn_to_cc.get(upstream_asn, "??"),
                            source_asn=upstream_asn,
                            source_name=_asn_holder_name(upstream_asn, name_cache),
                            target_cc=candidate.target_cc,
                            target_asn=candidate.target_asn,
                            target_name=_asn_holder_name(candidate.target_asn, name_cache),
                            probe_agreement=f"{len(picks)}/{len(clean_probes)} probes",
                        )
                    else:
                        group_finding_id = finding.id
                    _corroborate(conn, group_finding_id, picks)
                    first_group_id = first_group_id or group_finding_id
                mark_corridor_tested(candidate.source_asn, candidate.target_asn)
                if regenerate:
                    _regenerate_artifacts()
                if escalations:
                    _write_escalations(escalations)
                return ClassifyResult(candidate, "candidate_peering", first_group_id, escalations)
        finally:
            conn.close()

        mark_corridor_tested(candidate.source_asn, candidate.target_asn)
        if escalations:
            _write_escalations(escalations)
            return ClassifyResult(candidate, "escalated", None, escalations)
        logger.info(
            "AS%d -> AS%d: inconclusive, no real signal after %d attempt(s); marked tested",
            candidate.source_asn, candidate.target_asn, len(target_ips[:_MAX_TARGET_IP_ATTEMPTS]),
        )
        return ClassifyResult(candidate, "inconclusive", None, escalations)

    progress.writing = True
    with lock if lock is not None else contextlib.nullcontext():
        return _finalize()


def _open_entries(path: Path) -> set[tuple[str, str]]:
    """(header, reason) of every entry in `path` that has no `- resolved:` line."""
    if not path.exists():
        return set()
    entries: set[tuple[str, str]] = set()
    for block in re.split(r"(?m)^(?=## )", path.read_text())[1:]:
        lines = block.splitlines()
        if any(line.startswith("- resolved:") for line in lines):
            continue
        entries.update((lines[0], line.removeprefix("- reason: ")) for line in lines if line.startswith("- reason: "))
    return entries


# Above this many in one run it's our resolver, not the routers: one flag instead of one each.
_MAX_UNREAD_ROUTERS = 5


def _unread_router_notices(
    candidate: CorridorCandidate,
    measurement_id: int,
    unread: dict[str, tuple[int, int]],
    hops_by_probe: dict[int, list[dict]],
    asn_to_cc: dict[int, str],
) -> list[_Escalation]:
    """Flags for routers whose PTR lookup failed where a name could have changed the hub.

    The run is classified as before (owner, 2026-12-26: stop reverse DNS taking out valid
    results and flag them). An address of an in-region network or exchange LAN is left out:
    no name on it could make it an outside hub. A name could still have blocked a detour
    (off-region name in a fishbowl network, or too fast for its city); that isn't flagged.
    """
    outside: dict[str, tuple[int, int]] = {}
    for address, (probe_id, hop) in sorted(unread.items()):
        resolved = resolve_traceroute_hops(
            [h for h in hops_by_probe.get(probe_id, []) if h.get("hop") == hop], persist=False)
        if not any(
            any(asn in asn_to_cc for asn in h.asns) or (h.ixp_context or {}).get("in_fishbowl") is True
            for h in resolved
        ):
            outside[address] = (probe_id, hop)

    def _notice(reason: str, detail: str) -> _Escalation:
        return _Escalation(
            candidate=candidate, measurement_id=measurement_id, reason=reason, detail=detail,
            once_while_open=True, any_corridor=True,
        )

    if len(outside) > _MAX_UNREAD_ROUTERS:
        return [_notice(
            "reverse DNS lookups failing widely",
            f"{len(outside)} addresses in this run couldn't be looked up ({', '.join(outside)}) -- check the "
            "resolver; runs made meanwhile may read an earlier city than the true last one",
        )]
    return [
        _notice(
            f"reverse DNS lookup failed on a router that could be the hub ({address})",
            f"probe {probe_id} hop {hop}: the lookup failed, so the run was classified without this router's "
            "name. The result stands; if the address keeps failing, place it in "
            "hop_geolocation.LOCATED_ROUTERS",
        )
        for address, (probe_id, hop) in outside.items()
    ]


def _write_escalations(escalations: list[_Escalation], path: Path = DEFAULT_ESCALATIONS_PATH) -> None:
    now = datetime.now(timezone.utc).isoformat()
    lines = []
    if not path.exists():
        lines.append("# Escalations")
        lines.append("")
        lines.append(
            "Corridors `auto_classify.py`'s mechanical rules couldn't confidently "
            "resolve on their own -- a routing loop at an address never seen before, "
            "an IXP crossing PeeringDB/`ixp_lan_registry.json` hasn't been told is "
            "in- or out-of-fishbowl, an external upstream at a hub with no known "
            "coordinates. Each needs a human/LLM look before it's added to "
            "`known_anomalies.py`, `ixp_lan_registry.json`, or "
            "`economy_coordinates.EXTERNAL_HUB_LATLON` and reprocessed."
        )
        lines.append("")
    open_entries = _open_entries(path)
    written = 0
    for esc in escalations:
        c = esc.candidate
        header = f"## AS{c.source_asn} ({c.source_cc}) -> AS{c.target_asn} ({c.target_cc})"
        already = (header, esc.reason) in open_entries or (
            esc.any_corridor and any(reason == esc.reason for _, reason in open_entries))
        if esc.once_while_open and already:
            logger.info("%s: %s, already open in %s; not appended", header[3:], esc.reason, path)
            continue
        open_entries.add((header, esc.reason))
        written += 1
        lines.append(header)
        lines.append(f"- measurement: {esc.measurement_id}")
        lines.append(f"- reason: {esc.reason}")
        lines.append(f"- detail: {esc.detail}")
        lines.append(f"- flagged: {now}")
        lines.append("")
    if not written:
        return
    with path.open("a") as f:
        f.write("\n".join(lines) + "\n")
    logger.warning("Wrote %d escalation(s) to %s", written, path)


def _regenerate_artifacts() -> None:
    """Re-run every derived-artifact command as a subprocess, mirroring how
    this project's tranches have always regenerated reports by hand.
    Subprocesses, not in-process calls, because `reports/data.py` and
    `corridor_backlog.py` read their SQLite-backed constants at import
    time -- a long-lived classifier process can't just re-import them."""
    commands = [
        ["findings-export", "pacific_peering.analysis.store"],
        # --write: the backlog command is a read-only query by default.
        ["corridor-backlog", "pacific_peering.analysis.corridor_backlog", "--write"],
        ["detour-stops", "pacific_peering.analysis.detour_stops"],  # the reports read its file
        ["report-ascii", "pacific_peering.reports.ascii_report"],
        ["report-html", "pacific_peering.reports.html_report"],
        ["viz-detours", "pacific_peering.viz.geographic"],
    ]
    for label, module, *args in commands:
        result = subprocess.run(
            [sys.executable, "-m", module, *args], capture_output=True, text=True
        )
        if result.returncode != 0:
            logger.error("Artifact regeneration step %s failed:\n%s", label, result.stderr)
        elif label == "detour-stops":
            logger.info("%s: %s", label, result.stderr.strip())  # lists hub labels for the owner to review


def classify_next(max_corridors: int = 1) -> list[ClassifyResult]:
    """Pull up to `max_corridors` candidates off the backlog and classify each."""
    results: list[ClassifyResult] = []
    for _ in range(max_corridors):
        candidate = pick_next_corridor()
        if candidate is None:
            logger.info("Corridor backlog is empty; nothing to classify")
            break
        logger.info(
            "Classifying AS%d (%s) -> AS%d (%s): %s",
            candidate.source_asn, candidate.source_cc,
            candidate.target_asn, candidate.target_cc, candidate.rationale,
        )
        results.append(classify_corridor(candidate))
    return results


def _last_verified(conn: sqlite3.Connection, finding: _store.Finding) -> str:
    """The most recent corroboration's timestamp for this finding, or its
    own creation time if it's never been re-corroborated since filing."""
    corrobs = _store.get_corroborations(conn, finding.id)
    if not corrobs:
        return finding.created_at
    return max(c.created_at for c in corrobs)


ATTEMPT_NO_DATA = "no_data"
# A staged retest that would trace a network to itself and whose finding's own
# upstream has no connected probe: skipped, but recorded so it rotates (2026-11-02).
ATTEMPT_NO_VANTAGE = "no_vantage"
# A staged retest whose target ASN originates no prefixes, so there is no address
# to trace: skipped, but recorded so it rotates (#299, 2027-01-02).
ATTEMPT_NO_PREFIXES = "no_prefixes"
NO_DATA_ATTEMPTS_REQUIRED = 3
"""Retests ending in "no probe data returned" that together count as one look
(owner, 2026-10-21). Zero probes reporting is usually a transient Atlas
results-fetch race, not a look at the path, so a finding keeps its turn until
the third in a row since its last real attempt or corroboration."""


def _attempt_outcome(result: ClassifyResult) -> str:
    """The outcome a scheduled retest is recorded under in `reverification_attempts`."""
    if any(e.reason == "no probe data returned" for e in result.escalations):
        return ATTEMPT_NO_DATA
    return result.outcome


def _last_checked(conn: sqlite3.Connection, finding: _store.Finding) -> str:
    """When this finding last got a fresh look: its latest corroboration or
    its latest scheduled retest, whichever is later. A retest that files
    nothing (inconclusive, dark, a different kind) moves `_last_verified`
    not at all, so ranking on that alone re-staged the same findings every
    week (#26/#33/#69/#76/#91/#121/#144, 5 times each over 2026-09-20..
    10-11) while most never came up. ISO-8601 UTC strings sort as text."""
    attempts = _store.reverification_attempts(conn, finding.id)
    base = max([_last_verified(conn, finding)] + [at for at, outcome in attempts if outcome != ATTEMPT_NO_DATA])
    # No-data retests since then count in threes (NO_DATA_ATTEMPTS_REQUIRED).
    no_data = [at for at, outcome in attempts if outcome == ATTEMPT_NO_DATA and at > base]
    counted = len(no_data) // NO_DATA_ATTEMPTS_REQUIRED * NO_DATA_ATTEMPTS_REQUIRED
    return no_data[counted - 1] if counted else base


def select_reverification_batch(fraction: float = _REVERIFY_FRACTION) -> list[int]:
    """IDs of the `fraction` of all findings that have gone longest without
    a fresh look (`_last_checked`) -- the ones due, not the ones already
    checked in on recently, whatever that check concluded.

    A finding whose retest is still parked (`pending_measurements`) is
    skipped: it isn't stamped until collected, so staging it again the next
    night would re-fire a measurement that already ran."""
    parked = {e.candidate.reverify_finding_id for e in pending_measurements.load_pending()}
    conn = _store.connect()
    try:
        # Quarantined ASNs' findings sit out: re-firing the same dark traces
        # spends credits without adding proof (discovery/quarantined_asns.py).
        findings = [f for f in _store.all_findings(conn) if not _store.is_quarantined(f)]
        ranked = sorted(findings, key=lambda f: _last_checked(conn, f))
    finally:
        conn.close()
    n = math.ceil(len(ranked) * fraction)
    return [f.id for f in ranked if f.id not in parked][:n]


def write_reverification_queue(
    path: Path = DEFAULT_REVERIFY_QUEUE_PATH, fraction: float = _REVERIFY_FRACTION
) -> int:
    """Stage the oldest-verified twelfth of findings for tonight's batch to
    re-test. Per the project owner: a rolling reverification rather than
    one giant periodic re-check. Staged nightly since 2026-10-24 (weekly,
    a quarter at a time, before that): the old weekly ration drained in one
    night and left the other five idle, while credits (~121k/day income
    against a ~102M balance) were never the limit. Small nightly rations
    give every finding a fresh look roughly every 2 weeks and date a
    routing change to within a day.
    Overwrites any prior queue contents -- this is "tonight's ration,"
    not an ever-growing backlog; whatever last night's run didn't get to
    is superseded, not lost (it's still among the oldest-checked, so it's
    staged again).
    """
    finding_ids = select_reverification_batch(fraction)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {"finding_ids": finding_ids, "enqueued_at": datetime.now(timezone.utc).isoformat()},
            indent=2,
        )
        + "\n"
    )
    logger.info("Staged %d finding(s) for reverification tonight", len(finding_ids))
    return len(finding_ids)


def recheck_aspa_candidates(
    max_age_days: int = _ASPA_RECHECK_MAX_AGE_DAYS, regenerate: bool = True
) -> dict[str, int]:
    """Re-check every `candidate_peering` finding not ASPA-checked in the
    last `max_age_days` against Cloudflare Radar's current ASPA snapshot,
    promoting any whose upstream is now an ASPA-authorized provider of the
    target ASN to `confirmed_local_transit` -- see
    `store.mark_aspa_checked`/`discovery.cloudflare_radar`.

    Cheap and local (one cached snapshot fetch, then in-memory lookups),
    unlike Atlas-backed reverification -- there's no reason to ration this
    across nightly runs the way `select_reverification_batch` does.
    `max_age_days` exists only so a routine weekly call doesn't redundantly
    re-touch findings checked a few days ago, not to spread out real cost.
    """
    conn = _store.connect()
    try:
        due = _store.find_candidates_due_for_aspa_recheck(conn, max_age_days=max_age_days)
        if not due:
            logger.info("No candidate_peering findings due for an ASPA recheck")
            return {"checked": 0, "promoted": 0}
        checked_at = datetime.now(timezone.utc).isoformat()
        promoted = 0
        for finding in due:
            providers = cloudflare_radar.get_aspa_providers(finding.target_asn)
            confirmed = providers is not None and finding.source_asn in providers
            note = None
            if confirmed:
                note = (
                    "\n\n---\n\n"
                    f"**ASPA-confirmed {checked_at}**: AS{finding.target_asn}'s own "
                    f"published ASPA record (draft-ietf-sidrops-aspa-profile, via Cloudflare Radar) lists "
                    f"AS{finding.source_asn} among its authorized providers "
                    f"{providers} -- a cryptographically-signed statement from the "
                    f"target itself, promoted from candidate_peering on that basis "
                    f"rather than RIS agreement."
                )
            did_promote = _store.mark_aspa_checked(
                conn, finding.id, confirmed=confirmed, checked_at=checked_at, promotion_note=note,
            )
            if did_promote:
                promoted += 1
                logger.info(
                    "AS%d -> AS%d: ASPA-confirmed, promoted candidate_peering -> confirmed_local_transit",
                    finding.source_asn, finding.target_asn,
                )
            elif confirmed:
                logger.warning(
                    "AS%d -> AS%d: ASPA confirms this upstream but an existing "
                    "confirmed_local_transit finding already occupies this "
                    "(source_asn, target_asn) pair -- left as candidate_peering, "
                    "needs a human look",
                    finding.source_asn, finding.target_asn,
                )
        logger.info("ASPA recheck: %d checked, %d promoted", len(due), promoted)
    finally:
        conn.close()
    if regenerate:
        # Re-export so a promotion reaches the committed JSONL. A recheck
        # with zero promotions leaves it unchanged: aspa_checked_at stays
        # in findings.db only (see store.export_jsonl), so a db rebuilt
        # from the export just rechecks every candidate once -- cheap.
        _regenerate_artifacts()
    return {"checked": len(due), "promoted": promoted}


def _any_probe_asn_for_cc(cc: str) -> int | None:
    """Any currently-connected probe ASN for this economy -- used only as a
    firing-bookkeeping fallback when a finding's original vantage-point ASN
    wasn't recorded (every finding migrated from the legacy dataclasses
    only ever tracked the vantage *economy*, never a literal ASN). Firing
    itself is always country-based (`run_smoketest`'s `source_cc`), so this
    doesn't need to be the *exact* original probe -- any connected ASN in
    the same economy fires from the same country selector."""
    registry = load_asn_probe_registry(ASN_PROBE_REGISTRY_PATH)
    asn_to_cc = _load_asn_to_cc()
    candidates = sorted(a for a in registry if asn_to_cc.get(a) == cc)
    return candidates[0] if candidates else None


def _reverified_detour(conn: sqlite3.Connection, candidate: CorridorCandidate) -> _store.Finding | None:
    """The detour finding a reverification is re-testing, if it still is one for this target.

    Needed because `find_existing_detour` keys on source economy, and
    `_original_vantage` may have corrected that economy: without this a
    corrected re-test would file a new finding and leave the original
    un-refreshed, so it would be re-queued every rotation.
    """
    if candidate.reverify_finding_id is None:
        return None
    finding = next((f for f in _store.all_findings(conn) if f.id == candidate.reverify_finding_id), None)
    if finding is None or finding.kind != _store.KIND_CONFIRMED_DETOUR or finding.target_asn != candidate.target_asn:
        return None
    return finding


def _original_vantage(
    measurement_id: int,
    stored_cc: str,
    parsed_dir: Path | None = None,
    listing: dict[str, list[dict]] | None = None,
) -> tuple[str, int | None]:
    """Where the probes behind `measurement_id` actually are, per the live listing.

    A corroboration's `vantage_point_cc` is a label, and firing is by
    country, so a wrong label re-fires from the wrong place. Caught
    2026-09-29: 7 legacy findings labelled FJ were all fired from probe
    11691 (USP Tonga Campus, live cc TO); re-firing `country=FJ` landed on
    the Zscaler-egressing SPC probe 60575 and escalated every time.

    Keeps `stored_cc` if any original probe is still in it (e.g. an MP
    measurement that included a real MP probe alongside Guam-sited AS7131
    probes), or if the probes can't be placed. Otherwise returns the one
    economy all the placeable probes are in now, plus their ASN if they
    share one (for in-flight bookkeeping only).
    """
    path = (parsed_dir or DEFAULT_ATLAS_PARSED_DIR) / f"{measurement_id}.json"
    if not path.exists():
        return stored_cc, None
    try:
        probe_ids = {t["probe_id"] for t in json.loads(path.read_text())}
        listing = listing if listing is not None else load_probe_listing()
        placed = {
            p["id"]: (cc, p.get("asn_v4")) for cc, probes in listing.items() for p in probes if p["id"] in probe_ids
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        # Runs under run_batch's write lock: a malformed file must not kill every worker.
        logger.warning("Can't place measurement %d's probes (%s); keeping %s", measurement_id, e, stored_cc)
        return stored_cc, None
    ccs = {cc for cc, _ in placed.values()}
    if not ccs or stored_cc in ccs or len(ccs) > 1:
        return stored_cc, None
    asns = {asn for _, asn in placed.values()}
    return ccs.pop(), (asns.pop() if len(asns) == 1 else None)


def _traced_address(measurement_id: int, parsed_dir: Path | None = None) -> str | None:
    """The single address `measurement_id` traced to, from its parsed file, or None."""
    path = (parsed_dir or DEFAULT_ATLAS_PARSED_DIR) / f"{measurement_id}.json"
    try:
        targets = {t.get("target") for t in json.loads(path.read_text())} - {None}
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    return targets.pop() if len(targets) == 1 else None


def _candidate_from_finding(conn: sqlite3.Connection, finding_id: int) -> CorridorCandidate | None:
    """Rebuild a firable `CorridorCandidate` from an existing finding, using
    its most recent corroboration's vantage point as the source -- this
    re-runs the exact test that originally produced the finding, rather
    than searching for something new. Returns `None` if the finding has
    since vanished, has no corroboration to derive a vantage point from, or
    its vantage economy no longer has any connected probe at all."""
    finding = next((f for f in _store.all_findings(conn) if f.id == finding_id), None)
    if finding is None:
        return None
    corrobs = _store.get_corroborations(conn, finding_id)
    if not corrobs:
        return None
    latest = max(corrobs, key=lambda c: c.created_at)
    source_cc, probe_asn = _original_vantage(latest.measurement_id, latest.vantage_point_cc)
    if source_cc != latest.vantage_point_cc:
        logger.debug(
            "Finding #%d: stored vantage %s, but measurement %d came from probes now in %s; "
            "reverifying from %s",
            finding_id, latest.vantage_point_cc, latest.measurement_id, source_cc, source_cc,
        )
        source_asn = probe_asn or _any_probe_asn_for_cc(source_cc)
    else:
        source_asn = latest.vantage_point_asn or _any_probe_asn_for_cc(source_cc)
    if source_asn is None:
        return None
    if _same_network(source_asn, finding.target_asn):
        # The finding was corroborated from the target's own probe (#179, #182),
        # so the vantage rebuilds as a trace from the target to itself. Retest
        # from the finding's own upstream instead (owner, 2026-11-02).
        upstream_asn = finding.source_asn
        upstream_probes = (
            _source_probe_ids(CorridorCandidate(
                upstream_asn, finding.source_cc, finding.source_cc, finding.target_asn,
                finding.target_cc, finding.target_cc, "upstream probe check",
            ))
            if upstream_asn is not None and not _same_network(upstream_asn, finding.target_asn)
            else []
        )
        if upstream_asn is None or not upstream_probes:
            logger.info(
                "Finding #%d: retest would trace AS%d to itself and its upstream has no connected probe; "
                "skipping it (%s)", finding_id, finding.target_asn, ATTEMPT_NO_VANTAGE,
            )
            _store.record_reverification_attempt(conn, finding_id=finding_id, outcome=ATTEMPT_NO_VANTAGE)
            return None
        source_asn, source_cc = upstream_asn, finding.source_cc
    source_economy = ECONOMIES_BY_CC.get(source_cc)
    target_economy = ECONOMIES_BY_CC.get(finding.target_cc)
    # A target outside the registry is an external carrier's in-region
    # facility (#272: OneQode Guam), which has no RIS cache, and whose ASN-level
    # pick would land in the wrong city: re-trace the address actually traced.
    target_ip = None
    if finding.target_asn not in _load_asn_to_cc():
        target_ip = _traced_address(latest.measurement_id)
    if target_ip is None and announces_nothing(finding.target_asn):
        logger.info(
            "Finding #%d: AS%d announces no prefixes, so there is nothing to retest; skipping it (%s)",
            finding_id, finding.target_asn, ATTEMPT_NO_PREFIXES,
        )
        _store.record_reverification_attempt(conn, finding_id=finding_id, outcome=ATTEMPT_NO_PREFIXES)
        return None
    return CorridorCandidate(
        source_asn=source_asn,
        source_cc=source_cc,
        source_name=source_economy.name if source_economy else source_cc,
        target_asn=finding.target_asn,
        target_cc=finding.target_cc,
        target_name=target_economy.name if target_economy else finding.target_cc,
        reverify_finding_id=finding.id,
        target_ip=target_ip,
        rationale=(
            f"scheduled reverification of finding #{finding.id} "
            f"(kind={finding.kind}, last verified {latest.created_at})"
        ),
    )


def _pop_reverify_candidate(
    exclude_source_asns: set[int], path: Path = DEFAULT_REVERIFY_QUEUE_PATH
) -> CorridorCandidate | None:
    """Must be called with `run_batch`'s write lock held -- reads, mutates,
    and rewrites the queue file, so two workers popping concurrently would
    otherwise race each other's read-modify-write. Pops the first queued
    finding whose vantage-point ASN isn't already in flight; a finding
    that's vanished (or lost every connected probe in its vantage economy)
    is dropped permanently, not left to jam the queue forever. Leaves
    everything else queued -- including any entry blocked only by
    `exclude_source_asns` right now -- for a later attempt."""
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    finding_ids: list[int] = list(data.get("finding_ids", []))
    if not finding_ids:
        return None
    conn = _store.connect()
    try:
        remaining = list(finding_ids)
        picked: CorridorCandidate | None = None
        for finding_id in finding_ids:
            candidate = _candidate_from_finding(conn, finding_id)
            if candidate is None:
                remaining.remove(finding_id)
                continue
            if candidate.source_asn in exclude_source_asns:
                continue
            remaining.remove(finding_id)
            picked = candidate
            break
    finally:
        conn.close()
    if remaining != finding_ids:
        data["finding_ids"] = remaining
        path.write_text(json.dumps(data, indent=2) + "\n")
    return picked


def _pick_next_for_batch(
    exclude_source_asns: set[int],
    exclude_pairs: frozenset[tuple[int, int]] = frozenset(),
) -> CorridorCandidate | None:
    """Like `pick_next_corridor`, but skips any candidate whose source ASN
    is currently in flight in another worker. Atlas serializes measurements
    per source probe regardless of how fast we submit to it, so two workers
    racing the same source ASN would just queue behind each other for zero
    throughput gain -- the actual lever is running *different* source ASNs
    concurrently, not more work against one.

    `exclude_pairs` additionally skips specific (source_asn, target_asn)
    pairs this same `run_batch` call has already tried and gotten zero
    probe data for (or an uncaught exception from) -- unlike the
    reverification queue, a fresh candidate here isn't consumed on pick, so
    without this a worker would just re-pick the identical still-untested
    pair every time its source ASN frees up, spending the whole time
    budget re-firing one broken corridor instead of covering others
    (caught 2026-09-20, in code review of the "no probe data returned" fix
    before it shipped).
    """
    for candidate in enumerate_candidate_corridors():
        if candidate.source_asn in exclude_source_asns:
            continue
        if (candidate.source_asn, candidate.target_asn) in exclude_pairs:
            continue
        return candidate
    return None


def _note_reverification_attempt(
    candidate: CorridorCandidate, outcome: str, lock: threading.Lock, measurement_id: int | None = None
) -> None:
    """Record that a scheduled retest of `candidate.reverify_finding_id` ran
    to `outcome`, so `select_reverification_batch` moves on from it.

    Stamped once the measurement's fate is known -- classified (any
    outcome), failed after writing began, or given up on (`"lost"`) -- not
    when it's fired: a `"pending"` result is skipped here and stamped by
    `_classify_collected` when the parked measurement is collected or
    dropped, so a parked retest is counted exactly once and never left at
    the head of the ranking. A candidate that errored before any
    measurement existed never reaches this (nothing was spent, nothing was
    learned; it keeps its turn). Never raises: bookkeeping must not sink a
    result that's already been filed.
    """
    if candidate.reverify_finding_id is None or outcome in ("pending", OUTCOME_NO_SOURCE_PROBE):
        return
    with lock:
        try:
            conn = _store.connect()
            try:
                _store.record_reverification_attempt(
                    conn, finding_id=candidate.reverify_finding_id, outcome=outcome,
                    measurement_id=measurement_id,
                )
            finally:
                conn.close()
        except sqlite3.Error as exc:
            logger.warning(
                "Finding #%d: couldn't record reverification attempt (%s): %s",
                candidate.reverify_finding_id, outcome, exc,
            )


def _classify_collected(lock: threading.Lock) -> list[ClassifyResult]:
    """Classify every parked measurement whose results have now arrived.

    Runs only while no batch worker is in flight (start and end of
    `run_batch`). Costs no Atlas credits: the measurements already ran.
    A parked scheduled retest is stamped here (`_note_reverification_attempt`),
    including one `collect_ready` gives up on -- that's still an attempt
    that spent credits, and leaving it unstamped would keep its finding at
    the head of the queue for as long as its retests kept dying.
    """
    results: list[ClassifyResult] = []
    parked_before = {e.measurement_id: e for e in pending_measurements.load_pending()}
    ready = pending_measurements.collect_ready()
    still_parked = {e.measurement_id for e in pending_measurements.load_pending()}
    for measurement_id, entry in parked_before.items():
        if measurement_id not in still_parked and all(r.measurement_id != measurement_id for r in ready):
            _note_reverification_attempt(entry.candidate, "lost", lock, measurement_id)
    for entry in ready:
        candidate, measurement_id = entry.candidate, entry.measurement_id
        try:
            result = classify_corridor(candidate, lock=lock, regenerate=False, measurement_id=measurement_id)
        except Exception as exc:  # noqa: BLE001 - one corridor's failure must not sink the batch
            if getattr(exc, "classify_writing_started", False):
                # Re-classifying could file duplicate corroborations.
                logger.exception(
                    "AS%d -> AS%d: classifying parked measurement %d failed after writing began; "
                    "not re-parking it",
                    candidate.source_asn, candidate.target_asn, measurement_id,
                )
                _note_reverification_attempt(candidate, "error", lock, measurement_id)
                continue
            logger.exception(
                "AS%d -> AS%d: classifying parked measurement %d failed; re-parking it (attempt %d of %d)",
                candidate.source_asn, candidate.target_asn, measurement_id,
                entry.attempts + 1, pending_measurements.MAX_CLASSIFY_ATTEMPTS,
            )
            with lock:
                pending_measurements.add_pending(
                    candidate, measurement_id, f"classify error: {exc}",
                    created_at=entry.created_at, attempts=entry.attempts + 1,
                    last_attempt_at=datetime.now(timezone.utc),
                )
            continue
        logger.info("AS%d -> AS%d: %s (parked measurement %d)",
                    candidate.source_asn, candidate.target_asn, result.outcome, measurement_id)
        _note_reverification_attempt(candidate, _attempt_outcome(result), lock, measurement_id)
        results.append(result)
    return results


def run_batch(time_budget_seconds: float, max_concurrent: int = 5) -> list[ClassifyResult]:
    """Fit as many corridor tests as possible into `time_budget_seconds`,
    running concurrently across different source-economy probes.

    This is the parallel-across-probes insight from earlier in this
    project, applied for real: a single source ASN's connected probe
    serializes its own measurements no matter how fast we submit to it, so
    real throughput comes from running several *different* source ASNs at
    once, not from batching more work against one. Each worker thread only
    ever has one source ASN in flight at a time; picking the next candidate,
    filing a finding, and marking a corridor tested are all serialized
    under one lock (fast, local file/DB writes), while firing a measurement
    and waiting for Atlas -- the actually slow part -- happens unlocked, so
    that's where the concurrency gain is spent.

    Stops pulling *new* work once the deadline passes; corridors already in
    flight are allowed to finish (a fired Atlas measurement can't be
    un-fired). Parked measurements (`pending_measurements`) are collected
    before the workers start and again after they finish. Regenerates
    every derived artifact once at the end, not per corridor -- spending
    a time-boxed budget on repeated subprocess
    overhead instead of actual testing would defeat the point.
    """
    deadline = time.monotonic() + time_budget_seconds
    write_lock = threading.Lock()
    in_flight: set[int] = set()
    # (source_asn, target_asn) pairs this run has already tried and gotten
    # zero probe data, no source probe, or an uncaught exception for -- none leaves the
    # corridor marked tested, so without tracking it here separately from
    # `in_flight` (which frees up again the instant the worker finishes),
    # the exact same still-untested pair gets re-picked and re-fired for
    # the rest of the time budget instead of moving on to other corridors.
    skip_this_run: set[tuple[int, int]] = set()
    results: list[ClassifyResult] = _classify_collected(write_lock)
    results_lock = threading.Lock()

    def worker() -> None:
        while time.monotonic() < deadline:
            with write_lock:
                # Reverification queue first -- it's a fixed nightly ration
                # meant to finish tonight, whereas new corridors
                # just keep accumulating regardless of when they're tested.
                # (Reverify candidates are popped from their queue on pick,
                # so they can't loop the same way a fresh candidate can --
                # skip_this_run only needs to guard _pick_next_for_batch.)
                candidate = _pop_reverify_candidate(in_flight)
                if candidate is None:
                    candidate = _pick_next_for_batch(
                        in_flight, frozenset(skip_this_run | pending_measurements.pending_pairs())
                    )
                if candidate is not None:
                    in_flight.add(candidate.source_asn)
                elif not in_flight:
                    return  # nothing left anywhere, and nothing else will free one up
            if candidate is None:
                time.sleep(2)  # everything left is behind a source ASN another worker holds
                continue
            logger.info(
                "Classifying AS%d (%s) -> AS%d (%s): %s",
                candidate.source_asn, candidate.source_cc,
                candidate.target_asn, candidate.target_cc, candidate.rationale,
            )
            try:
                result = classify_corridor(candidate, lock=write_lock, regenerate=False)
                with results_lock:
                    results.append(result)
                logger.info(
                    "AS%d -> AS%d: %s%s",
                    candidate.source_asn, candidate.target_asn, result.outcome,
                    f" ({len(result.escalations)} escalation(s))" if result.escalations else "",
                )
                if result.outcome == OUTCOME_NO_SOURCE_PROBE or any(
                    e.reason == "no probe data returned" for e in result.escalations
                ):
                    with write_lock:
                        skip_this_run.add((candidate.source_asn, candidate.target_asn))
                _note_reverification_attempt(candidate, _attempt_outcome(result), write_lock, result.measurement_id)
            except Exception as exc:  # noqa: BLE001 - one corridor's failure must not sink the worker
                logger.exception(
                    "AS%d -> AS%d: classification failed, leaving untested for a future pull",
                    candidate.source_asn, candidate.target_asn,
                )
                with write_lock:
                    skip_this_run.add((candidate.source_asn, candidate.target_asn))
                # Failed before writing began: either parked (stamped on
                # collection) or never fired (not an attempt at all).
                if getattr(exc, "classify_writing_started", False):
                    _note_reverification_attempt(
                        candidate, "error", write_lock, getattr(exc, "classify_measurement_id", None)
                    )
            finally:
                with write_lock:
                    in_flight.discard(candidate.source_asn)

    threads = [
        threading.Thread(target=worker, name=f"corridor-worker-{i}") for i in range(max_concurrent)
    ]
    started_at = time.monotonic()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    results += _classify_collected(write_lock)

    if results:
        _regenerate_artifacts()
    logger.info(
        "Batch done: %d corridor(s) tested in %.0fs (budget %.0fs)",
        len(results), time.monotonic() - started_at, time_budget_seconds,
    )
    return results


def main() -> None:
    """`uv run pacific-peering-auto-classify [--fire]` -- classify the next
    backlog corridor. Without `--fire` it only names the corridor it would
    test: firing spends Atlas credits, so it must be asked for (owner,
    2026-10-17, after `--help` ran a real pass)."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Classify the next backlog corridor.")
    parser.add_argument(
        "--fire", action="store_true", help="fire the corridor's traceroute (spends Atlas credits)"
    )
    args = parser.parse_args()
    if not args.fire:
        candidate = pick_next_corridor()
        if candidate is None:
            logger.info("Dry run: the corridor backlog is empty")
        else:
            logger.info(
                "Dry run -- pass --fire to classify AS%d (%s) -> AS%d (%s): %s",
                candidate.source_asn, candidate.source_cc,
                candidate.target_asn, candidate.target_cc, candidate.rationale,
            )
        return
    results = classify_next()
    for r in results:
        logger.info(
            "AS%d -> AS%d: %s%s",
            r.candidate.source_asn, r.candidate.target_asn, r.outcome,
            f" ({len(r.escalations)} escalation(s))" if r.escalations else "",
        )


def main_batch() -> None:
    """`uv run pacific-peering-auto-classify-batch [--hours H] [--max-concurrent N]`
    -- fit as many corridor tests as possible into a fixed wall-clock budget
    (default 2 hours), for unattended cron use. See `run_batch`."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Time-boxed batch corridor classification.")
    parser.add_argument(
        "--hours", type=float, default=2.0, help="time budget in hours (default: 2)"
    )
    parser.add_argument(
        "--max-concurrent", type=int, default=5,
        help="max concurrent source-ASN workers (default: 5)",
    )
    args = parser.parse_args()
    results = run_batch(args.hours * 3600, max_concurrent=args.max_concurrent)
    outcomes: dict[str, int] = {}
    for r in results:
        outcomes[r.outcome] = outcomes.get(r.outcome, 0) + 1
    logger.info("Outcomes: %s", outcomes)


def main_reverify_enqueue() -> None:
    """`uv run pacific-peering-reverify-enqueue [--fraction F]` -- stage the
    oldest-verified fraction of findings (default 1/12) for tonight's batch
    to re-test. Run by the nightly corridor-testing script just before the
    batch -- see `write_reverification_queue`."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Stage findings for reverification.")
    parser.add_argument(
        "--fraction", type=float, default=_REVERIFY_FRACTION,
        help=f"fraction of findings to stage, oldest-verified first (default: {_REVERIFY_FRACTION})",
    )
    args = parser.parse_args()
    write_reverification_queue(fraction=args.fraction)


def main_aspa_recheck() -> None:
    """`uv run pacific-peering-aspa-recheck [--max-age-days N]` -- re-check
    `candidate_peering` findings against Cloudflare Radar's ASPA data,
    promoting any now-confirmed ones. Cheap and local (no Atlas credits) --
    run from the weekly discovery refresh, alongside the reverification
    enqueue step. See `recheck_aspa_candidates`."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Re-check candidate_peering findings against ASPA.")
    parser.add_argument(
        "--max-age-days", type=int, default=_ASPA_RECHECK_MAX_AGE_DAYS,
        help=(
            "only recheck findings not already checked within this many "
            f"days (default: {_ASPA_RECHECK_MAX_AGE_DAYS})"
        ),
    )
    args = parser.parse_args()
    result = recheck_aspa_candidates(max_age_days=args.max_age_days)
    logger.info(
        "ASPA recheck done: %d checked, %d promoted", result["checked"], result["promoted"]
    )


if __name__ == "__main__":
    main()
