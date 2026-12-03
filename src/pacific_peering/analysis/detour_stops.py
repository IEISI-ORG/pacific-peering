"""Count the stops each confirmed detour makes around the Pacific rim.

A finding has one label, `detour_hub`, the last city outside the region. That
hides how far the traffic goes: many paths between two islands touch the US
west coast and then Sydney. This reads each public detour's latest supporting
traceroute and lists its stops in order. The rules are in
`docs/superpowers/specs/2026-12-03-scenic-routing-design.md` (owner, approved
2026-12-03).

It writes `data/analysis/detour_stops.json` and nothing else: no finding, hub
label or corroboration changes. `reports.scenic_data` reads the file and
applies the 45-day limit, so the report and the map page use one set of
numbers.

Run by `auto_classify._regenerate_artifacts` before the reports, and by the
monthly map page. No Atlas credits; reverse DNS goes through `ptr_lookup`.
"""

from __future__ import annotations

import ipaddress
import json
import logging
import sqlite3
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from itertools import pairwise
from pathlib import Path

from pacific_peering.analysis import router_store, store
from pacific_peering.analysis.atomic_write import write_atomically
from pacific_peering.analysis.feasibility import great_circle_km, min_feasible_rtt_ms
from pacific_peering.analysis.hop_geolocation import resolve_hostname
from pacific_peering.analysis.ixp_lan_registry import IxpLanEntry, classify_ixp_fabric, load_ixp_lan_registry
from pacific_peering.analysis.ptr_lookup import resolve_ptrs, unbound_lookup
from pacific_peering.discovery.economy_coordinates import ECONOMY_LATLON, ECONOMY_SPREAD_KM, EXTERNAL_HUB_LATLON

logger = logging.getLogger(__name__)

STOPS_PATH = Path("data/analysis/detour_stops.json")
PARSED_DIR = Path("data/atlas/parsed")
RAW_DIR = Path("data/atlas/raw")
PTR_CACHE_PATH = Path("data/analysis/ptr_cache.json")
OWNER_CACHE_PATH = Path("data/analysis/ip_resolution_cache.json")
ASN_REGISTRY_PATH = Path("data/asn_registry.json")

US_WEST = "US west coast"
NOT_COUNTED = "Honolulu"  # owner, 2026-12-03
LONG_PATH_STOPS = 3
MAX_UNKNOWN_NAMES = 0.10  # share of routers whose name lookup failed with none cached; about 4% on a normal day
MAX_RUN_AGE = timedelta(days=45)  # a detour is current while its latest supporting run is this recent
LatLon = tuple[float, float]

# Cities this feature needs that aren't in EXTERNAL_HUB_LATLON. Adding them there would draw new hubs on the
# report's map and change what the nightly classifier files. Any2West is one exchange in two metros.
_PRIVATE_LATLON: dict[str, tuple[LatLon, ...]] = {
    "Seattle": ((47.6062, -122.3321),),
    "Palo Alto": ((37.4419, -122.1430),),
    "San Francisco Bay Area": ((37.4419, -122.1430), (37.3382, -121.8863)),
    "Los Angeles and Silicon Valley": (EXTERNAL_HUB_LATLON["Los Angeles"], EXTERNAL_HUB_LATLON["San Jose"]),
}
_BAY_AREA = "San Francisco Bay Area"
_BAY_CITIES = frozenset({"San Jose", "San Francisco", "Palo Alto"})
_US_WEST_CITIES = frozenset({"Los Angeles", "San Jose", "San Francisco", "Portland", *_PRIVATE_LATLON})

# A retest that found the traffic staying in the region. Nothing else contradicts a detour: the other outcomes say
# nothing about the path, or wait for the owner.
_LOCAL_OUTCOMES = frozenset({store.KIND_CONFIRMED_LOCAL_TRANSIT, store.KIND_CANDIDATE_PEERING})


def stop_for(city: str) -> str:
    return US_WEST if city in _US_WEST_CITIES else city


def hub_differs(hub: str, stops: tuple[str, ...]) -> bool:
    """True when the last stop isn't where the finding's reviewed label says the traffic re-enters the region."""
    return bool(stops) and stop_for(hub) != stops[-1]


def _cities_text(cities: list[str]) -> str:
    """One stop's cities. The Bay Area is left out beside one of its own cities."""
    return "/".join(c for c in cities if c != _BAY_AREA or not _BAY_CITIES.intersection(cities))


def _city_latlon(city: str, source: LatLon) -> LatLon | None:
    """The city's coordinates; for a place with two, the one nearer the source, so the fibre floor stays a floor."""
    options = (EXTERNAL_HUB_LATLON[city],) if city in EXTERNAL_HUB_LATLON else _PRIVATE_LATLON.get(city, ())
    return min(options, key=lambda p: great_circle_km(*source, *p), default=None)


def _is_public_ipv4(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    return ip.version == 4 and ip.is_global


@dataclass
class Places:
    """Where an address is, from an exchange LAN, a ping, or the router's name."""

    names: Mapping[str, str | None]
    owners: Mapping[str, int | None]
    in_region_asns: frozenset[int]
    ixps: dict[int, IxpLanEntry]
    pinged: Mapping[str, str]  # address -> city, from `router_store.confirmed_cities`
    _seen: dict[str, str | None] = field(default_factory=dict, repr=False)
    _unmapped: set[str] = field(default_factory=set, repr=False)

    def note_unmapped(self, address: str, city: str) -> None:
        if address not in self._unmapped:
            self._unmapped.add(address)
            logger.info("%s is in %s, which has no coordinates here; not counted", address, city)

    def city(self, address: str) -> str | None:
        if address not in self._seen:
            self._seen[address] = self._find(address)
        return self._seen[address]

    def _find(self, address: str) -> str | None:
        if not _is_public_ipv4(address):
            return None
        exchange = classify_ixp_fabric(address, self.ixps)
        if exchange is not None and exchange.in_fishbowl is False:
            return exchange.city
        if exchange is not None and exchange.in_fishbowl is True:
            return None
        city = self._measured_or_named(address)
        if city is None:
            return None
        # Owner's rule of 2026-10-21: a name only counts on a network outside the region.
        owner = self.owners.get(address)
        if owner is None:
            logger.info("%s reads as %s but has no single known owner; not counted", address, city)
            return None
        return None if owner in self.in_region_asns else city

    def _measured_or_named(self, address: str) -> str | None:
        if address in self.pinged:
            return self.pinged[address]
        name = self.names.get(address)
        location = resolve_hostname(name) if name else None
        return location.city if location is not None and location.economy_cc is None else None


@dataclass(frozen=True)
class TracePath:
    """One probe's path: `stops` as counted, `cities` as shown, `points` where each stop was first seen."""

    stops: tuple[str, ...]
    cities: tuple[str, ...]
    points: tuple[LatLon, ...]
    reached: bool


def trace_path(trace: dict, source_cc: str, places: Places) -> TracePath:
    """The stops on one entry of `data/atlas/parsed/<msm>.json`."""
    target = trace.get("target")
    source = ECONOMY_LATLON[source_cc]
    reached = target is not None and any(target in h.get("addresses", []) for h in trace["hops"])
    stops: list[str] = []
    points: list[LatLon] = []
    shown: list[list[str]] = []  # cities of each stop, with Honolulu as an entry of its own
    current: list[str] = []  # the entry of `shown` that belongs to the latest stop
    for hop in trace["hops"]:
        addresses, rtt = hop.get("addresses", []), hop.get("min_rtt_ms")
        # min_rtt_ms is one value per hop, so with two addresses it may belong to either router.
        if len(addresses) != 1 or rtt is None or addresses[0] == target:
            continue
        city = places.city(addresses[0])
        if city is None:
            continue
        where = _city_latlon(city, source)
        if where is None:
            places.note_unmapped(addresses[0], city)
            continue
        km = max(0.0, great_circle_km(*source, *where) - ECONOMY_SPREAD_KM.get(source_cc, 0.0))
        if rtt < min_feasible_rtt_ms(km):
            continue
        if city == NOT_COUNTED:
            if not shown or shown[-1] != [f"({city})"]:
                shown.append([f"({city})"])
        elif stops and stops[-1] == stop_for(city):
            if city not in current:
                current.append(city)
        else:
            stops.append(stop_for(city))
            points.append(where)
            current = [city]
            shown.append(current)
    return TracePath(tuple(stops), tuple(_cities_text(c) for c in shown), tuple(points), reached)


def vote(paths: Iterable[TracePath]) -> TracePath | None:
    """The path most probes saw; a tie goes to fewer stops. None when no probe says anything.

    A probe that reached the target with no stop votes for "no stops". One that
    ended early with no stop doesn't vote.
    """
    voters = [p for p in paths if p.stops or p.reached]
    if not voters:
        return None
    counts = Counter(p.stops for p in voters)
    stops = min(counts, key=lambda s: (-counts[s], len(s), s))
    same = [p for p in voters if p.stops == stops]
    return next((p for p in same if p.reached), same[0])


@dataclass(frozen=True)
class DetourKey:
    finding_id: int
    source_cc: str
    target_cc: str
    target_asn: int
    hub: str


@dataclass(frozen=True)
class DetourRecord:
    """One public detour as `detour_stops.json` holds it. No stops means none could be placed, or the vote said none."""

    finding_id: int
    source_cc: str
    target_cc: str
    target_asn: int
    hub: str
    measurement_id: int | None
    run_at: str | None  # that run's time, or the latest supporting run's when no router could be placed
    stops: tuple[str, ...]
    cities: tuple[str, ...]
    reached: bool
    path_km: float | None
    direct_km: float | None
    long_runs: tuple[str, ...]  # when each supporting run with 3+ stops ran
    contradicted_at: str | None  # a local-transit retest newer than the latest supporting run


def is_current(run_at: str | None, now: datetime) -> bool:
    return run_at is not None and now - datetime.fromisoformat(run_at) <= MAX_RUN_AGE


def _distances(key: DetourKey, points: tuple[LatLon, ...]) -> tuple[float | None, float | None]:
    """(km through the stops, km direct), or Nones within one economy, where direct is zero."""
    if key.source_cc == key.target_cc or not points:
        return None, None
    line = [ECONOMY_LATLON[key.source_cc], *points, ECONOMY_LATLON[key.target_cc]]
    return sum(great_circle_km(*a, *b) for a, b in pairwise(line)), great_circle_km(*line[0], *line[-1])


def build_record(
    key: DetourKey,
    corroborations: list[tuple[int, str]],
    attempts: list[tuple[str, str]],
    paths_of: Callable[[int], list[TracePath] | None],
    run_time: Callable[[int], datetime | None],
) -> DetourRecord:
    """`corroborations` are (measurement ID, created_at), `attempts` (attempted_at, outcome) of scheduled retests."""
    recorded: dict[int, str] = {}
    for mid, created_at in corroborations:
        recorded[mid] = min(created_at, recorded.get(mid, created_at))

    def when(mid: int) -> str:
        ran = run_time(mid)
        return ran.isoformat() if ran is not None else recorded[mid]

    chosen: int | None = None
    best: TracePath | None = None
    long_runs: list[str] = []
    for mid in sorted(recorded, reverse=True):
        paths = paths_of(mid) or []
        if not any(p.stops for p in paths):
            continue
        winner = vote(paths)
        if chosen is None:
            chosen, best = mid, winner
        if winner is not None and len(winner.stops) >= LONG_PATH_STOPS:
            long_runs.append(when(mid))

    supported = max((datetime.fromisoformat(c) for _, c in corroborations), default=None)
    against = [a for a, outcome in attempts
               if outcome in _LOCAL_OUTCOMES and (supported is None or datetime.fromisoformat(a) > supported)]
    path_km, direct_km = _distances(key, best.points if best else ())
    return DetourRecord(
        **asdict(key),
        measurement_id=chosen,
        run_at=when(chosen) if chosen is not None else max(map(when, recorded), default=None),
        stops=best.stops if best else (),
        cities=best.cities if best else (),
        reached=best.reached if best else False,
        path_km=path_km, direct_km=direct_km,
        long_runs=tuple(sorted(long_runs)),
        contradicted_at=max(against, default=None),
    )


# --- reading the project's data ------------------------------------------------


def read_traces(mid: int) -> list[dict] | None:
    path = PARSED_DIR / f"{mid}.json"
    return json.loads(path.read_text()) if path.exists() else None


def _run_time(mid: int) -> datetime | None:
    path = RAW_DIR / f"{mid}.json"
    stamps = [r["timestamp"] for r in json.loads(path.read_text()) if "timestamp" in r] if path.exists() else []
    return datetime.fromtimestamp(min(stamps), timezone.utc) if stamps else None


def router_names(addresses: set[str], today: str) -> tuple[dict[str, str | None], set[str], set[str]]:
    """Router names, looking up only what the shared PTR cache lacks or has held too long.

    Returns (names, failed lookups, failed lookups with no older name to use).
    """
    cache = json.loads(PTR_CACHE_PATH.read_text()) if PTR_CACHE_PATH.exists() else {}
    before = {a: dict(entry) for a, entry in cache.items()}
    names, failed = resolve_ptrs(sorted(addresses), unbound_lookup(), cache, today=today)
    changed = {a: entry for a, entry in cache.items() if before.get(a) != entry}
    if changed:
        # The convergence report writes this file too, so add to what is there now.
        latest = json.loads(PTR_CACHE_PATH.read_text()) if PTR_CACHE_PATH.exists() else {}
        write_atomically(PTR_CACHE_PATH, json.dumps({**latest, **changed}, indent=1, sort_keys=True))
    return names, failed, {a for a in failed if a not in cache}


def _names(addresses: set[str], today: str) -> dict[str, str | None]:
    names, failed, unknown = router_names(addresses, today)
    # A failed lookup isn't "no name": counted that way, an outage would quietly take stops off the map.
    if len(unknown) > MAX_UNKNOWN_NAMES * len(addresses):
        raise RuntimeError(f"{len(unknown)} of {len(addresses)} router names couldn't be looked up; not counting stops")
    if failed:
        logger.warning("%d of %d router name lookups failed, %d with no older name to use",
                       len(failed), len(addresses), len(unknown))
    return names


def public_detours(conn: sqlite3.Connection) -> list[store.Finding]:
    return [f for f in store.all_findings(conn)
            if f.kind == store.KIND_CONFIRMED_DETOUR and not store.is_quarantined(f)]


def refresh(now: datetime | None = None, out_path: Path = STOPS_PATH) -> Path:
    """Recount every public detour and replace `out_path`."""
    now = now or datetime.now(timezone.utc)
    conn = store.connect()
    try:
        detours = public_detours(conn)
        supporting = {f.id: [(c.measurement_id, c.created_at) for c in store.get_corroborations(conn, f.id)]
                      for f in detours}
        attempts = {f.id: store.reverification_attempts(conn, f.id) for f in detours}
        pinged = router_store.confirmed_cities(conn)
    finally:
        conn.close()

    traces = {mid: read_traces(mid) for rows in supporting.values() for mid, _ in rows}
    addresses = {h["addresses"][0] for run in traces.values() for t in run or [] for h in t["hops"]
                 if len(h.get("addresses", [])) == 1 and _is_public_ipv4(h["addresses"][0])}
    registry = json.loads(ASN_REGISTRY_PATH.read_text())
    places = Places(
        names=_names(addresses, now.date().isoformat()),
        owners={a: e.get("asn") for a, e in json.loads(OWNER_CACHE_PATH.read_text()).items()},
        in_region_asns=frozenset(asn for e in registry.values() for asn in e["asns"]),
        ixps=load_ixp_lan_registry(),
        pinged=pinged,
    )

    records = []
    for f in detours:
        key = DetourKey(f.id, f.source_cc, f.target_cc, f.target_asn, f.detour_hub or "")

        def paths_of(mid: int, cc: str = f.source_cc) -> list[TracePath] | None:
            run = traces[mid]
            return None if run is None else [trace_path(t, cc, places) for t in run]

        records.append(build_record(key, supporting[f.id], attempts[f.id], paths_of, _run_time))

    moved = sorted(r.finding_id for r in records if len(r.stops) > 1 and hub_differs(r.hub, r.stops)
                   and is_current(r.run_at, now) and r.contradicted_at is None)
    if moved:
        logger.info("Last stop differs from the hub label (owner to review): %s",
                    ", ".join(f"#{i}" for i in moved))
    write_atomically(out_path, json.dumps({"built_at": now.isoformat(), "records": [asdict(r) for r in records]},
                                          indent=1))
    logger.info("Wrote %s: %d detours", out_path, len(records))
    return out_path


def main() -> None:
    """`uv run pacific-peering-detour-stops` -- recount the stops on every public detour."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    refresh()


if __name__ == "__main__":
    main()
