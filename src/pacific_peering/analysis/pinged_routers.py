"""Routers whose city was measured by ping, for addresses their names can't place.

Owner, 2026-12-03 ("latency tests on Telstra routers to get their location",
then yes to using them address by address). Telstra Global routers are often
named `unknown`, or with a code no hostname rule reads (`jtha`, `tlot`).

Only `confirmed` routers are here: replies within 2 ms, which is 200 km of
fibre, from RIPE Atlas probes on two networks in one city. The table with
every reply is `outputs/reports/telstra_router_locations.txt`. Two more were
pinged the same day for finding #163.

Read only by `analysis.detour_stops`. The nightly classifier must not use it:
it would change which city a run's hub is, and hub labels are the owner's call.
A router can move, so each entry keeps its measurement and date.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PingedRouter:
    city: str
    measurement_id: int
    date: str


PINGED_ROUTERS: dict[str, PingedRouter] = {
    "202.84.157.38": PingedRouter("Hong Kong", 247811091, "2026-12-03"),
    "210.57.53.126": PingedRouter("Hong Kong", 247811161, "2026-12-03"),
    "210.176.141.53": PingedRouter("Hong Kong", 247808136, "2026-12-03"),
    "62.115.162.135": PingedRouter("Los Angeles", 247805286, "2026-12-03"),
    "202.40.149.178": PingedRouter("Los Angeles", 247805212, "2026-12-03"),
    "202.84.143.25": PingedRouter("Los Angeles", 247805228, "2026-12-03"),
    "202.84.249.1": PingedRouter("Los Angeles", 247812524, "2026-12-03"),
    "213.248.92.107": PingedRouter("Los Angeles", 247812504, "2026-12-03"),
    "134.159.61.13": PingedRouter("San Francisco Bay Area", 247812557, "2026-12-03"),
    "134.159.61.98": PingedRouter("San Francisco Bay Area", 247808152, "2026-12-03"),
    "202.40.149.30": PingedRouter("San Francisco Bay Area", 247805354, "2026-12-03"),
    "202.84.141.1": PingedRouter("San Francisco Bay Area", 247812493, "2026-12-03"),
    "202.84.247.17": PingedRouter("San Francisco Bay Area", 247808075, "2026-12-03"),
    "202.84.247.18": PingedRouter("San Francisco Bay Area", 247812611, "2026-12-03"),
    "202.84.251.62": PingedRouter("San Francisco Bay Area", 247808129, "2026-12-03"),
    "210.57.53.79": PingedRouter("San Francisco Bay Area", 247808120, "2026-12-03"),
    "134.159.92.29": PingedRouter("Sydney", 247802456, "2026-12-03"),
    "134.159.92.30": PingedRouter("Sydney", 247802424, "2026-12-03"),
    "134.159.124.222": PingedRouter("Sydney", 247808029, "2026-12-03"),
    "138.217.219.202": PingedRouter("Sydney", 247805169, "2026-12-03"),
    "202.47.216.101": PingedRouter("Tokyo", 247815235, "2026-12-03"),
    "202.47.216.145": PingedRouter("Tokyo", 247805326, "2026-12-03"),
    "202.47.216.146": PingedRouter("Tokyo", 247805374, "2026-12-03"),
    "202.47.216.253": PingedRouter("Tokyo", 247744961, "2026-12-03"),
    "202.84.148.69": PingedRouter("Tokyo", 247808009, "2026-12-03"),
    "202.84.148.70": PingedRouter("Tokyo", 247805261, "2026-12-03"),
    "210.57.122.96": PingedRouter("Tokyo", 247744958, "2026-12-03"),
}
