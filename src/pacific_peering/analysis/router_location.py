"""Locate a traceroute's last off-region router from its own hostname, checked against physics.

Per the project owner (2026-10-12): a corridor can leave the region without
crossing any IXP. 221439393 (MP -> TO, reverification of #92) went Saipan ->
Tata `tcore2.lvw-losangeles.as6453.net` 121ms -> Telstra Global -> Digicel
Fiji -> Digicel Tonga over private interconnects. The IXP-based detour rule
never fired, and the run filed #295 (local transit) instead.

The location comes from the router's PTR record via `hop_geolocation`'s
curated pattern table, or for a few nameless routers from its owner-approved
`LOCATED_ROUTERS`, never from this trace's RTT alone: Pacific paths include satellite
legs whose latency looks like an ocean crossing. RTT is the check, not the
evidence. The hop's cumulative RTT must be at least the fibre floor from the
source economy to the named city (`feasibility.min_feasible_rtt_ms`, with the
source economy's spread taken off so it stays a lower bound), or the hostname
can't be telling the truth about where the router is.

The last located off-region hop of a trace is the hub (owner: #58, #33), but a
too-fast hop anywhere is returned at once, so a later hop never rescues it.
ECMP hops (more than one address) are skipped: their `min_rtt_ms` may belong
to a different router. A city with no
`EXTERNAL_HUB_LATLON` entry has no floor and is reported as unmapped, for a
human to add, never filed as a locationless detour.
"""

from __future__ import annotations

import ipaddress
import logging
from collections.abc import Callable
from dataclasses import dataclass

from pacific_peering.analysis.feasibility import great_circle_km, min_feasible_rtt_ms
from pacific_peering.analysis.hop_geolocation import LOCATED_ROUTERS, resolve_hostname
from pacific_peering.analysis.ptr_lookup import reverse_dns  # unbound, rate-capped, shared (2026-11-06)
from pacific_peering.discovery.economy_coordinates import ECONOMY_LATLON, ECONOMY_SPREAD_KM, EXTERNAL_HUB_LATLON

logger = logging.getLogger(__name__)

HUB_OK = "ok"
HUB_TOO_FAST = "too_fast"  # answered faster than fibre allows from the source to that city
HUB_UNMAPPED = "unmapped"  # city has no EXTERNAL_HUB_LATLON entry, so no floor
HUB_IN_REGION = "in_region"  # placed off-region by its hostname, but BGP puts the address in a fishbowl ASN
HUB_NO_OWNER = "no_owner"  # BGP gives the address no single origin ASN, so the guard above can't clear it

PtrResolver = Callable[[str], "str | None"]

@dataclass(frozen=True)
class RouterHub:
    """The hop of one probe's trace judged as its off-region hub (see `find_router_hub`)."""

    probe_id: int
    hop: int
    address: str
    hostname: str  # the address again for a nameless router in LOCATED_ROUTERS
    city: str
    min_rtt_ms: float
    floor_ms: float | None  # None when `city` has no EXTERNAL_HUB_LATLON entry
    verdict: str  # HUB_OK | HUB_TOO_FAST | HUB_UNMAPPED; auto_classify may set HUB_IN_REGION | HUB_NO_OWNER

    def note(self) -> str:
        floor = "no hub coordinates" if self.floor_ms is None else f"floor {self.floor_ms}ms"
        name = "(no name, placed by LOCATED_ROUTERS)" if self.hostname == self.address else self.hostname
        return (
            f"router hub: hop {self.hop} {self.address} {name} -> {self.city}, "
            f"{self.min_rtt_ms}ms ({floor}, {self.verdict})"
        )


def _is_global(address: str) -> bool:
    try:
        return ipaddress.ip_address(address).is_global
    except ValueError:
        return False


def find_router_hub(trace: dict, source_cc: str, resolver: PtrResolver = reverse_dns) -> RouterHub | None:
    """The last hop of `trace` whose hostname (or `LOCATED_ROUTERS`) places it outside the region, judged against the fibre floor.

    The hub is the last city outside the region, not where the path first leaves it
    (owner: #58 2026-11-02, #33 2026-11-06). A hop whose name is too fast for its
    city is returned at once, wherever it sits: an impossible name is never hidden
    behind a plausible one.

    `trace` is one entry of `data/atlas/parsed/<msm>.json`. Returns None when the
    source economy has no coordinates, or no single-address public hop with an
    RTT is placed off-region (`economy_cc` None).
    """
    if source_cc not in ECONOMY_LATLON:
        return None
    last: RouterHub | None = None
    for h in trace.get("hops", []):
        addresses = h.get("addresses", [])
        rtt = h.get("min_rtt_ms")
        if len(addresses) != 1 or rtt is None or not _is_global(addresses[0]):
            continue
        address = addresses[0]
        hostname = resolver(address)
        location = LOCATED_ROUTERS.get(address) or (resolve_hostname(hostname) if hostname else None)
        if location is None or location.economy_cc is not None:
            continue
        floor_ms: float | None = None
        verdict = HUB_UNMAPPED
        if location.city in EXTERNAL_HUB_LATLON:
            km = max(
                0.0,
                great_circle_km(*ECONOMY_LATLON[source_cc], *EXTERNAL_HUB_LATLON[location.city])
                - ECONOMY_SPREAD_KM.get(source_cc, 0.0),
            )
            floor_ms = round(min_feasible_rtt_ms(km), 2)
            verdict = HUB_OK if rtt >= floor_ms else HUB_TOO_FAST
        last = RouterHub(trace["probe_id"], h["hop"], address, hostname or address, location.city, rtt, floor_ms, verdict)
        if verdict == HUB_TOO_FAST:
            return last
    return last
