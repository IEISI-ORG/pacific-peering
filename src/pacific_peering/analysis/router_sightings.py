"""Choose which routers to ping, judge the replies, and find the detours that cross each router.

The rules behind `atlas.router_locations` (owner, 2026-12-03), with no network
or database access. A router is worth pinging when it is outside the region,
turns up in many corridor traces, and neither its name nor an earlier ping says
where it is.
"""

from __future__ import annotations

import ipaddress
from collections import defaultdict
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta

from pacific_peering.analysis.hop_geolocation import resolve_hostname
from pacific_peering.analysis.router_store import (
    BOUND,
    CONFIRMED,
    LIKELY,
    SILENT,
    UNPLACED,
    DetourCrossing,
    Reply,
    RouterLocation,
)
from pacific_peering.discovery.excluded_asns import EXCLUDED_ASN_SET

# 500 km of fibre. Nothing that close to a pinged city is a different stop: from Tokyo it is all Japan, and Guam is
# never under 34 ms (owner, 2026-12-03; it was 2 ms until then).
PLACED_MS = 5.0
BOUND_MS = 12.0
MIN_NETWORKS = 2

MIN_TRACES = 10
MIN_RUNS = 3  # a one-off trace from every probe can pass MIN_TRACES by itself
MAX_PINGS = 15
REPING_AFTER = timedelta(days=180)


def judge(replies: Collection[Reply]) -> tuple[str, str | None]:
    """(verdict, city) from each probe's fastest reply. A slow reply doesn't rule a city out."""
    if not replies:
        return SILENT, None
    networks: dict[str, set[int | None]] = defaultdict(set)
    for r in replies:
        if r.rtt_ms <= PLACED_MS:
            networks[r.city].add(r.asn)
    if networks:
        sure = [c for c in networks if len(networks[c]) >= MIN_NETWORKS]
        if len(sure) > 1:  # anycast, or a probe that isn't where it says
            return UNPLACED, None
        if sure:
            return CONFIRMED, sure[0]
        return LIKELY, min(replies, key=lambda r: r.rtt_ms).city
    nearest = min(replies, key=lambda r: r.rtt_ms)
    return (BOUND, nearest.city) if nearest.rtt_ms <= BOUND_MS else (UNPLACED, None)


def _is_public_ipv4(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    return ip.version == 4 and ip.is_global


@dataclass(frozen=True)
class Sighting:
    traces: int
    runs: int


def corridor_sightings(
    traces: Iterable[dict],
    probe_asns: Mapping[int, int | None],
    asn_of: Callable[[str], int | None],
    in_scope: Collection[int],
) -> dict[str, Sighting]:
    """How often each router outside the region turns up in traces to in-scope networks.

    Left out: the target, the probe's own network, excluded ASNs, and hops where
    two addresses answered.
    """
    count: dict[str, int] = defaultdict(int)
    runs: dict[str, set[int]] = defaultdict(set)
    for t in traces:
        target = t.get("target")
        if target is None or asn_of(target) not in in_scope:
            continue
        own = probe_asns.get(t["probe_id"])
        seen = {h["addresses"][0] for h in t["hops"] if len(h.get("addresses", [])) == 1}
        for address in seen:
            if address == target or not _is_public_ipv4(address):
                continue
            asn = asn_of(address)
            if asn is not None and (asn in in_scope or asn == own or asn in EXCLUDED_ASN_SET):
                continue
            count[address] += 1
            runs[address].add(t["measurement_id"])
    return {a: Sighting(n, len(runs[a])) for a, n in count.items()}


def is_busy(sighting: Sighting) -> bool:
    return sighting.traces >= MIN_TRACES and sighting.runs >= MIN_RUNS


def choose(
    sightings: Mapping[str, Sighting],
    names: Mapping[str, str | None],
    failed: Collection[str],
    history: Iterable[RouterLocation],
    is_exchange: Callable[[str], bool],
    detour_counts: Mapping[str, int],
    today: str,
    limit: int = MAX_PINGS,
) -> list[str]:
    """Addresses to ping now: new routers first, those on most detours leading, then confirmed ones due again."""
    last_ping: dict[str, str] = {}
    ever_confirmed: set[str] = set()
    for row in history:
        last_ping[row.address] = max(row.measured_at, last_ping.get(row.address, ""))
        if row.verdict == CONFIRMED:
            ever_confirmed.add(row.address)

    def unlocated(address: str) -> bool:
        name = names.get(address)
        return address not in failed and (not name or resolve_hostname(name) is None)

    busy = [a for a, s in sightings.items() if is_busy(s) and not is_exchange(a)]
    new = [a for a in busy if a not in last_ping and unlocated(a)]
    cutoff = (date.fromisoformat(today) - REPING_AFTER).isoformat()
    due = [a for a in busy if a in ever_confirmed and last_ping[a][:10] <= cutoff]
    new.sort(key=lambda a: (-detour_counts.get(a, 0), -sightings[a].traces, a))
    due.sort(key=lambda a: (last_ping[a], a))
    return (new + due)[:limit]


def detour_crossings(
    supporting: Mapping[int, Iterable[int]], traces_of: Callable[[int], list[dict] | None]
) -> list[DetourCrossing]:
    """Every public router on every detour's supporting runs. `supporting` is finding ID -> measurement IDs."""
    out: list[DetourCrossing] = []
    for finding_id, measurement_ids in supporting.items():
        runs: dict[str, list[int]] = defaultdict(list)
        latest = None
        for mid in sorted(set(measurement_ids)):
            traces = traces_of(mid)
            if not traces:
                continue
            latest = mid
            for address in sorted({a for t in traces for h in t["hops"] for a in h.get("addresses", [])
                                   if a != t.get("target") and _is_public_ipv4(a)}):
                runs[address].append(mid)
        out.extend(DetourCrossing(a, finding_id, len(mids), mids[-1], mids[-1] == latest)
                   for a, mids in sorted(runs.items()))
    return out
