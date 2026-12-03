"""Find routers whose location nothing tells us, ping them, and file where they are.

Owner, 2026-12-03: "code to cover new routers that emerge". Run every Sunday by
`scripts/weekly_discovery_refresh.sh`:

1. From the last 45 days of cached traces, list routers outside the region seen
   in 10 or more corridor traces, with no city in their name and no ping on
   record (`analysis.router_sightings`).
2. Ping up to 15 of them, those on most detours first, from data-centre probes
   on up to three networks in each of nine cities. Confirmed routers are
   pinged again after 180 days.
3. File every result in `router_locations` (`analysis.router_store`), rebuild
   `router_detours`, and rewrite the export and the report.

`confirmed` means replies within 5 ms (500 km of fibre) from two networks in one
city. Any other verdict is filed only when two networks in every city reported,
because it stands for good: a router is pinged again only if it was confirmed.
Routers at the Pacific end of a link, other than in Guam, come out `unplaced`:
no group is near.

`uv run pacific-peering-router-locations` only lists what it would ping.
`--fire` spends credits and writes.
"""

from __future__ import annotations

import argparse
import json
import logging
import sqlite3
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import requests

from pacific_peering.analysis import detour_stops, router_sightings, router_store, store
from pacific_peering.analysis.atomic_write import write_atomically
from pacific_peering.analysis.convergence import build_asn_lookup, load_traces
from pacific_peering.analysis.ip_resolution_cache import IpResolutionCache
from pacific_peering.analysis.ixp_lan_registry import classify_ixp_fabric, load_ixp_lan_registry
from pacific_peering.analysis.router_store import DetourCrossing, Reply, RouterLocation
from pacific_peering.atlas.client import fetch_probes_near, fetch_raw_results
from pacific_peering.atlas.probes import load_probe_listing
from pacific_peering.atlas.rate_limit import wait_for_headroom
from pacific_peering.atlas.router_ping_check import PROBE_RADIUS_KM, create_ping, select_probes, wait_until_done
from pacific_peering.discovery import bgp_tools
from pacific_peering.discovery.economy_coordinates import ECONOMY_LATLON, EXTERNAL_HUB_LATLON

logger = logging.getLogger(__name__)

REPORT_PATH = Path("outputs/reports/router_locations.txt")
PROBES_PER_CITY = 3
REPLIES_KEPT = 6
_VERDICTS = (router_store.CONFIRMED, router_store.LIKELY, router_store.BOUND, router_store.UNPLACED, router_store.SILENT)


@dataclass(frozen=True)
class CityGroup:
    label: str  # the city as filed
    latlon: tuple[float, float]


# Singapore and Auckland are here, not in EXTERNAL_HUB_LATLON, where they would become hubs on the report's map.
CITY_GROUPS: dict[str, CityGroup] = {
    "Sydney": CityGroup("Sydney", EXTERNAL_HUB_LATLON["Sydney"]),
    "Portland": CityGroup("Portland", EXTERNAL_HUB_LATLON["Portland"]),
    "Tokyo": CityGroup("Tokyo", EXTERNAL_HUB_LATLON["Tokyo"]),
    "Los Angeles": CityGroup("Los Angeles", EXTERNAL_HUB_LATLON["Los Angeles"]),
    "San Jose": CityGroup("San Francisco Bay Area", EXTERNAL_HUB_LATLON["San Jose"]),
    "Hong Kong": CityGroup("Hong Kong", EXTERNAL_HUB_LATLON["Hong Kong"]),
    "Singapore": CityGroup("Singapore", (1.3521, 103.8198)),
    "Auckland": CityGroup("Auckland", (-36.8485, 174.7633)),
    "Guam": CityGroup("Guam", ECONOMY_LATLON["GU"]),  # owner, 2026-12-03; in the region, so never a stop
}

ProbeGroups = Mapping[str, Sequence[tuple[int, int | None]]]  # city -> (probe ID, its network)


@dataclass(frozen=True)
class Target:
    address: str
    asn: int | None
    hostname: str | None


def probe_groups() -> dict[str, list[tuple[int, int | None]]]:
    """Connected data-centre probes for each city, one per network first."""
    groups = {}
    for name, group in CITY_GROUPS.items():
        near = fetch_probes_near(group.latlon, PROBE_RADIUS_KM, "id,asn_v4,tags,is_anchor,geometry")
        chosen = select_probes(near, group.latlon, PROBES_PER_CITY)
        if chosen:
            groups[group.label] = [(p["id"], p.get("asn_v4")) for p in chosen]
        else:
            logger.warning("No data-centre probe near %s; routers there can't be placed this week", name)
    return groups


def _reported(results: Sequence[dict]) -> list[dict]:
    """Results of pings that were sent. A probe that only says "Network is unreachable" measured nothing."""
    return [r for r in results
            if r.get("timestamp") and any(isinstance(x, dict) and ("rtt" in x or "x" in x) for x in r.get("result") or [])]


def short_cities(groups: ProbeGroups, probe_ids: Collection[int] | None = None) -> list[str]:
    """Cities with fewer than two networks in the groups, or among the probes in `probe_ids` when given."""
    return [
        g.label for g in CITY_GROUPS.values()
        if len({asn for probe, asn in groups.get(g.label, ()) if probe_ids is None or probe in probe_ids})
        < router_sightings.MIN_NETWORKS
    ]


def location_from_results(
    target: Target, results: Sequence[dict], groups: ProbeGroups, measurement_ids: tuple[int, ...]
) -> RouterLocation | None:
    """Judge one router's raw ping results. None when under half the probes reported: that's Atlas, not the router."""
    where = {probe: (city, asn) for city, probes in groups.items() for probe, asn in probes}
    reported = [r for r in _reported(results) if r.get("prb_id") in where]
    if not reported or len({r["prb_id"] for r in reported}) * 2 < len(where):
        return None
    replies = []
    for r in reported:
        rtts = [x["rtt"] for x in r.get("result") or [] if isinstance(x, dict) and "rtt" in x]
        if rtts:
            city, asn = where[r["prb_id"]]
            replies.append(Reply(round(min(rtts), 2), city, asn, r["prb_id"]))
    replies.sort(key=lambda r: (r.rtt_ms, r.probe_id or 0))
    verdict, city_found = router_sightings.judge(replies)
    return RouterLocation(
        target.address, target.asn, target.hostname, verdict, city_found, tuple(replies[:REPLIES_KEPT]),
        len(where), len({r["prb_id"] for r in reported}), measurement_ids,
        datetime.fromtimestamp(min(r["timestamp"] for r in reported), timezone.utc).isoformat(),
    )


def fire(conn: sqlite3.Connection, targets: Sequence[Target], groups: ProbeGroups) -> int:
    """Ping each target from every group and file the results. Returns how many were filed."""
    if short := short_cities(groups):
        logger.warning("Nothing pinged: under two networks with a data-centre probe in %s", ", ".join(short))
        return 0
    probe_ids = [probe for probes in groups.values() for probe, _ in probes]
    made: dict[str, int] = {}
    for t in targets:
        wait_for_headroom(1)
        mid = create_ping(t.address, f"pacific-peering router location {t.address}", probe_ids)
        if mid is not None:
            made[t.address] = mid
    wait_until_done(list(made.values()))
    filed = 0
    for t in targets:
        mid = made.get(t.address)
        if mid is None:
            continue
        try:
            results = fetch_raw_results(mid)
            row = location_from_results(t, results, groups, (mid,))
        except requests.RequestException as e:
            logger.error("Results of %d (%s) unreadable: %s", mid, t.address, e)
            continue
        if row is None:
            logger.warning("%s: too few probes reported in %d; not filed, so it is tried again", t.address, mid)
            continue
        short = short_cities(groups, {r["prb_id"] for r in _reported(results)})
        if row.verdict != router_store.CONFIRMED and short:
            logger.warning("%s: %s, but too few probes reported from %s; not filed, so it is tried again", t.address,
                           row.verdict, ", ".join(short))
            continue
        filed += router_store.add(conn, row)
        logger.info("%s: %s %s (%d)", t.address, row.verdict, row.city or "", mid)
    return filed


def _detour_text(crossings: Sequence[DetourCrossing]) -> str:
    now = [f"#{c.finding_id}" for c in crossings if c.on_latest_run]
    before = [f"#{c.finding_id}" for c in crossings if not c.on_latest_run]
    text = f"now on {len(now)} detour{'s' if len(now) != 1 else ''}: {', '.join(now)}" if now else "on no current detour"
    return f"{text}; earlier runs only: {', '.join(before)}" if before else text


def render(
    rows: Sequence[RouterLocation], detours: Mapping[str, Sequence[DetourCrossing]],
    asn_names: Mapping[int, str],
) -> str:
    """The report: each router's latest ping, grouped by verdict, with the detours that cross it."""
    latest = {row.address: row for row in rows}  # rows are oldest first
    lines = [
        f"Router locations by ping, to {max((r.measured_at[:10] for r in rows), default='no date')}",
        f"{len(latest)} routers, {len(rows)} ping runs. Each router's latest run is shown; all runs are in "
        "router_locations_export.jsonl.",
        "confirmed = replies within 5 ms (500 km of fibre) from two networks in one city; likely = from one network;",
        "bound = fastest reply 5-12 ms, city is the nearest probe's, not a placement; unplaced = slower; silent = no reply.",
        "A slow reply doesn't rule a city out. Only confirmed routers are used, and only to count scenic routing stops.",
        "Detours: 'now' = the detour's latest supporting run crosses the router.",
        "",
    ]
    for verdict in _VERDICTS:
        group = [r for r in latest.values() if r.verdict == verdict]
        if not group:
            continue
        lines.append(f"{verdict} ({len(group)})")
        for r in sorted(group, key=lambda r: (r.city or "", -len(detours.get(r.address, [])), r.address)):
            network = f"AS{r.asn} {asn_names.get(r.asn, '')}".strip() if r.asn is not None else "network unknown"
            fastest = ", ".join(f"{x.rtt_ms:g} {x.city}/AS{x.asn}" for x in r.replies[:3]) or "no reply"
            ids = ", ".join(map(str, r.measurement_ids))
            lines.append(f"  {r.city or '-':<22} {r.address:<15}  {network}  {r.hostname or '(no name)'}")
            lines.append(f"      {fastest} ms  [{r.measured_at[:10]}, {ids}]")
            lines.append(f"      {_detour_text(detours.get(r.address, []))}")
            if r.note:
                lines.append(f"      note: {r.note}")
        lines.append("")
    return "\n".join(lines)


def _crossings(conn: sqlite3.Connection) -> list[DetourCrossing]:
    supporting = {f.id: [c.measurement_id for c in store.get_corroborations(conn, f.id)]
                  for f in detour_stops.public_detours(conn)}
    return router_sightings.detour_crossings(supporting, detour_stops.read_traces)


def _plan(conn: sqlite3.Connection, crossings: Sequence[DetourCrossing], now: datetime) -> list[Target]:
    since = (now - detour_stops.MAX_RUN_AGE).date().isoformat()
    traces = [t for t, day in load_traces(detour_stops.PARSED_DIR, detour_stops.RAW_DIR) if day and day >= since]
    addresses = {t["target"] for t in traces} | {a for t in traces for h in t["hops"] for a in h.get("addresses", [])}
    bgp_tools.ensure_table()
    asn_of = build_asn_lookup(addresses, IpResolutionCache.load(), bgp_tools.DEFAULT_TABLE_CACHE)
    registry = json.loads(detour_stops.ASN_REGISTRY_PATH.read_text())
    probe_asns = {p["id"]: p.get("asn_v4") for probes in load_probe_listing().values() for p in probes}
    sightings = router_sightings.corridor_sightings(
        traces, probe_asns, asn_of, frozenset(asn for e in registry.values() for asn in e["asns"]))
    history = router_store.all_locations(conn)
    busy = {a for a, s in sightings.items() if router_sightings.is_busy(s)}
    names, failed, _ = detour_stops.router_names(busy, now.date().isoformat())
    ixps = load_ixp_lan_registry()
    counts: dict[str, int] = {}
    for c in crossings:
        counts[c.address] = counts.get(c.address, 0) + c.on_latest_run
    wanted = router_sightings.choose(
        sightings, names, failed, history, lambda a: classify_ixp_fabric(a, ixps) is not None, counts,
        now.date().isoformat(), limit=len(busy))
    chosen = wanted[:router_sightings.MAX_PINGS]
    if failed:
        logger.warning("%d busy routers wait because their name lookup failed: %s", len(failed), ", ".join(sorted(failed)))
    logger.info("%d traces since %s, %d busy routers outside the region, %d to ping, %d left for later weeks",
                len(traces), since, len(busy), len(chosen), len(wanted) - len(chosen))
    for a in chosen:
        logger.info("  %-15s AS%s  %d traces, %d runs, %d detours now  %s", a, asn_of(a), sightings[a].traces,
                    sightings[a].runs, counts.get(a, 0), names.get(a) or "(no name)")
    return [Target(a, asn_of(a), names.get(a)) for a in chosen]


def write_outputs(conn: sqlite3.Connection) -> None:
    """Write the export, rebuild `router_detours`, then write the report."""
    router_store.export_jsonl(conn)  # first: it is the only copy of the new pings outside findings.db
    router_store.replace_detours(conn, _crossings(conn))
    rows = router_store.all_locations(conn)
    try:
        names = {i.asn: i.name for i in bgp_tools.fetch_asn_names().values()}
    except (requests.RequestException, OSError) as e:
        logger.warning("No network names this time: %s", e)
        names = {}
    write_atomically(REPORT_PATH, render(rows, router_store.detours_by_router(conn), names))
    logger.info("Wrote %s (%d ping runs)", REPORT_PATH, len(rows))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Ping routers whose location nothing tells us, and file the result.")
    parser.add_argument("--fire", action="store_true", help="create the pings (spends Atlas credits) and write the outputs")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    conn = store.connect()
    try:
        if args.fire and router_store.DEFAULT_EXPORT_PATH.exists():
            # An older findings.db put back from a backup would otherwise repeat pings and shorten the export.
            added = router_store.import_jsonl(conn)
            if added:
                logger.warning("%d ping runs were in the export but not in findings.db; loaded", added)
        targets = _plan(conn, _crossings(conn), now)
        if not args.fire:
            logger.info("Nothing pinged or written; add --fire to do it")
            return
        if targets:
            logger.info("Filed %d of %d", fire(conn, targets, probe_groups()), len(targets))
        write_outputs(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
