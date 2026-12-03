"""Hub-router location check: ping each hub router from data-centre probes in the city its hostname names.

Owner's request (2026-12-02). A finding's hub is the city in its last
off-region router's hostname (`analysis.router_location`), checked only by a
fibre floor from the Pacific source probe. A floor is a lower bound: it can
show a hostname is wrong, never that it is right. A fast ping from a probe in
the named city gives the missing upper bound: the router is at most the
probe's distance from the city plus `FIBRE_KM_PER_MS_RTT` km per ms of
minimum RTT away.

The owner's own measurement 247423264 set the method. To Wave's
`be3.cr4-pdx.bb.as11404.net` (174.127.151.44), Hetzner Hillsboro and Elevate
answered in ~1 ms, while CenturyLink, Comcast and Verizon home probes within
20 km took 21-50 ms because their paths to Wave leave the metro. So probes are
chosen from anchors, then probes tagged as in a data centre, then probes on
curated hosting networks, never ordinary broadband probes; and one network
per probe before a second from the same network.

Verdicts: `confirmed` (fast replies from `MIN_INDEPENDENT_NETWORKS` networks,
the offshore check's rule after a mislocated "LA VM" probe), `likely` (fast
from one network only), `unclear`, `doubtful` (every answering network slow,
from at least two networks), `silent` (no replies), `not_measured`. A slow
reply is weak evidence, since routers answer pings to themselves at low
priority, so `doubtful` is for the owner to look at, never an automatic
relabel. Report only: nothing here changes findings.

Run by hand: `pacific-peering-router-ping-check` lists the plan (no credits);
`--fire` creates one ping per router.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import logging
import re
import sqlite3
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import requests

from pacific_peering.analysis.feasibility import great_circle_km as _gc_km
from pacific_peering.analysis.hop_geolocation import resolve_hostname
from pacific_peering.atlas.client import (
    create_ping_measurement,
    fetch_measurement_status,
    fetch_probes_near,
    fetch_raw_results,
    find_measurement_by_description,
)
from pacific_peering.atlas.rate_limit import wait_for_headroom
from pacific_peering.discovery.economy_coordinates import EXTERNAL_HUB_LATLON

logger = logging.getLogger(__name__)

DB_PATH = Path("data/analysis/findings.db")
PTR_CACHE_PATH = Path("data/analysis/ptr_cache.json")
REPORT_PATH = Path("outputs/reports/router_ping_check.txt")
HISTORY_PATH = Path("outputs/reports/router_ping_check_history.jsonl")

FIBRE_KM_PER_MS_RTT = 100.0  # same convention as offshore_check
PROBE_RADIUS_KM = 50.0
MAX_PROBES = 8
CONFIRM_KM = 200.0  # Portland and Seattle are ~233 km apart; this keeps them distinct
DOUBT_KM = 1000.0
MIN_INDEPENDENT_NETWORKS = 2
WAIT_S = 300.0
CREATE_LOOKUP_WAIT_S = 60

DATACENTRE_TAGS = frozenset({"datacentre", "datacenter", "data-centre", "data-center"})
# Hosting and cloud networks whose probes sit in data centres even untagged
# (owner's 247423264: Hetzner AS212317 and Elevate AS26038 answered in ~1 ms).
HOSTING_ASNS: dict[int, str] = {
    24940: "Hetzner", 212317: "Hetzner Cloud", 26038: "Elevate", 20473: "Vultr",
    14061: "DigitalOcean", 16276: "OVHcloud", 63949: "Akamai Linode",
}
_TERMINAL = {"Stopped", "Failed", "No suitable probes", "Denied", "Archived"}

CONFIRMED, LIKELY, UNCLEAR, DOUBTFUL, SILENT, NOT_MEASURED = (
    "confirmed", "likely", "unclear", "doubtful", "silent", "not_measured")

# "<hostname> (router in <City>" as `router_location` writes detour_ix_name
_ROUTER_IN = re.compile(r"([a-z0-9-]+(?:\.[a-z0-9-]+)+)\s+\(router in ([^,)]+)", re.I)


@dataclass(frozen=True)
class HubRouter:
    address: str
    hostname: str
    city: str
    finding_ids: tuple[int, ...]


@dataclass(frozen=True)
class ProbeInfo:
    asn: int | None
    latlon: tuple[float, float]


@dataclass(frozen=True)
class RouterVerdict:
    verdict: str
    best_probe: int | None = None
    best_rtt_ms: float | None = None
    within_km: float | None = None  # upper bound on the router's distance from the named city
    networks_answering: int = 0
    networks_fast: int = 0


def _is_ipv4(text: str) -> bool:
    try:
        ipaddress.IPv4Address(text)
    except ValueError:
        return False
    return True


def hub_routers_from_findings(
    rows: list[tuple[int, str]], ptr_cache: dict[str, dict]
) -> tuple[list[HubRouter], list[str]]:
    """Routers named in findings' `detour_ix_name`, with addresses from the PTR cache.

    Returns (routers, hostnames with no cached address). One router per
    address: a hostname with several addresses gives several routers.
    """
    by_name: dict[str, list[str]] = {}
    for address, entry in ptr_cache.items():
        name = (entry or {}).get("name")
        if name:
            by_name.setdefault(name.lower(), []).append(address)
    findings: dict[str, set[int]] = {}
    cities: dict[str, str] = {}
    for finding_id, text in rows:
        for hostname, text_city in _ROUTER_IN.findall(text or ""):
            hostname = hostname.lower()
            findings.setdefault(hostname, set()).add(finding_id)
            loc = resolve_hostname(hostname)
            cities[hostname] = loc.city if loc else text_city.strip()
    routers, unresolved = [], []
    for hostname in sorted(findings):
        # A nameless router (`hop_geolocation.LOCATED_ROUTERS`) is filed under its address.
        addresses = [hostname] if _is_ipv4(hostname) else by_name.get(hostname)
        if not addresses:
            unresolved.append(hostname)
            continue
        for address in sorted(addresses):
            routers.append(HubRouter(address, hostname, cities[hostname], tuple(sorted(findings[hostname]))))
    return routers, unresolved


def great_circle_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    return _gc_km(a[0], a[1], b[0], b[1])


def _latlon(probe: dict) -> tuple[float, float] | None:
    coords = (probe.get("geometry") or {}).get("coordinates")
    return (coords[1], coords[0]) if coords else None


def _rank(probe: dict) -> int | None:
    """0 anchor, 1 data-centre tag, 2 hosting network, None for anything else."""
    if probe.get("is_anchor"):
        return 0
    if {t.get("slug") for t in probe.get("tags") or []} & DATACENTRE_TAGS:
        return 1
    if probe.get("asn_v4") in HOSTING_ASNS:
        return 2
    return None


def select_probes(
    candidates: list[dict], city_latlon: tuple[float, float],
    max_probes: int = MAX_PROBES, radius_km: float = PROBE_RADIUS_KM,
) -> list[dict]:
    """Data-centre probes within `radius_km`: anchors first, one per network before any repeat."""
    ranked = []
    for p in candidates:
        rank, ll = _rank(p), _latlon(p)
        if rank is None or ll is None:
            continue
        dist = great_circle_km(ll, city_latlon)
        if dist <= radius_km:
            ranked.append((rank, dist, p))
    ranked.sort(key=lambda x: (x[0], x[1], x[2]["id"]))
    chosen, seen_asns = [], set()
    for _, _, p in ranked:  # first pass: one per network
        if p["asn_v4"] not in seen_asns:
            chosen.append(p)
            seen_asns.add(p["asn_v4"])
    for _, _, p in ranked:  # then fill
        if p not in chosen:
            chosen.append(p)
    return chosen[:max_probes]


def judge_router(
    results: list[dict], probes: dict[int, ProbeInfo], city_latlon: tuple[float, float]
) -> RouterVerdict:
    """Turn each probe's minimum RTT into an upper bound on the router's distance from the city."""
    best: tuple[float, int, float] | None = None  # (within_km, probe, rtt)
    answering, fast = set(), set()
    for r in results:
        probe_id = r.get("prb_id")
        info = probes.get(probe_id) if probe_id is not None else None
        rtts = [x["rtt"] for x in r.get("result") or [] if isinstance(x, dict) and "rtt" in x]
        if info is None or not rtts:
            continue
        rtt = min(rtts)
        within = great_circle_km(info.latlon, city_latlon) + rtt * FIBRE_KM_PER_MS_RTT
        answering.add(info.asn)
        if within <= CONFIRM_KM:
            fast.add(info.asn)
        if best is None or within < best[0]:
            best = (within, r["prb_id"], rtt)
    if best is None:
        return RouterVerdict(SILENT)
    if len(fast) >= MIN_INDEPENDENT_NETWORKS:
        verdict = CONFIRMED
    elif fast:
        verdict = LIKELY
    elif best[0] > DOUBT_KM and len(answering) >= MIN_INDEPENDENT_NETWORKS:
        verdict = DOUBTFUL
    else:
        verdict = UNCLEAR
    return RouterVerdict(verdict, best[1], round(best[2], 2), round(best[0]), len(answering), len(fast))


# --- Atlas side -----------------------------------------------------------------


def _load_rows(db_path: Path = DB_PATH) -> list[tuple[int, str]]:
    conn = sqlite3.connect(db_path)
    try:
        return conn.execute("SELECT id, detour_ix_name FROM findings WHERE detour_ix_name LIKE '%(router in %'").fetchall()
    finally:
        conn.close()


def plan(routers: list[HubRouter]) -> list[tuple[HubRouter, list[dict]]]:
    """Each router with its chosen probes (one probe listing per city). Free: no measurements."""
    near: dict[str, list[dict]] = {}
    out: list[tuple[HubRouter, list[dict]]] = []
    for router in routers:
        latlon = EXTERNAL_HUB_LATLON.get(router.city)
        if latlon is None:
            out.append((router, []))
            continue
        if router.city not in near:
            near[router.city] = fetch_probes_near(latlon, PROBE_RADIUS_KM, "id,asn_v4,tags,is_anchor,geometry")
        out.append((router, select_probes(near[router.city], latlon)))
    return out


def create_ping(address: str, description: str, probe_ids: list[int]) -> int | None:
    """One ping, or None. An ambiguous failure is looked up by description before giving up."""
    spec = [{"type": "probes", "value": ",".join(map(str, probe_ids)), "requested": len(probe_ids)}]
    started_since = int(time.time()) - 120
    try:
        return create_ping_measurement(spec, address, description)
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code < 500:
            logger.error("Atlas refused ping to %s: %s", address, e.response.text[:300])
            return None
        failure: Exception = e
    except requests.RequestException as e:
        failure = e
    logger.warning("Create for %s failed (%s); checking whether Atlas made it", address, failure)
    time.sleep(CREATE_LOOKUP_WAIT_S)
    try:
        return find_measurement_by_description(description, started_since=started_since)
    except requests.RequestException:
        return None


def wait_until_done(ids: list[int], max_wait_s: float = WAIT_S, poll_s: float = 20.0) -> None:
    deadline, pending = time.monotonic() + max_wait_s, set(ids)
    while pending and time.monotonic() < deadline:
        time.sleep(poll_s)
        still = set()
        for m in pending:
            try:
                if fetch_measurement_status(m) not in _TERMINAL:
                    still.add(m)
            except requests.RequestException:
                still.add(m)
        pending = still
    if pending:
        logger.warning("%d ping(s) still running after %ds; using partial results", len(pending), max_wait_s)


def fire(planned: list[tuple[HubRouter, list[dict]]]) -> list[dict]:
    """Ping every router that has probes; return one record per router."""
    ids: dict[str, int | None] = {}
    for router, probes in planned:
        if probes:
            wait_for_headroom(1)
            ids[router.address] = create_ping(
                router.address, f"pacific-peering router-ping {router.hostname} {router.address}",
                [p["id"] for p in probes])
    wait_until_done([m for m in ids.values() if m])
    records = []
    for router, probes in planned:
        mid = ids.get(router.address)
        latlon = EXTERNAL_HUB_LATLON.get(router.city)
        if not mid or latlon is None:
            verdict = RouterVerdict(NOT_MEASURED)
        else:
            info = {p["id"]: ProbeInfo(p.get("asn_v4"), ll) for p in probes if (ll := _latlon(p))}
            try:
                verdict = judge_router(fetch_raw_results(mid), info, latlon)
            except requests.RequestException as e:
                logger.error("Results for %d unreadable (%s)", mid, e)
                verdict = RouterVerdict(NOT_MEASURED)
        records.append({**asdict(router), "measurement_id": mid,
                        "probes": [p["id"] for p in probes], **asdict(verdict)})
    return records


def render_report(records: list[dict], unresolved: list[str], when: str) -> str:
    order = [CONFIRMED, LIKELY, UNCLEAR, DOUBTFUL, SILENT, NOT_MEASURED]
    lines = [f"Hub-router ping check, {when}",
             "Each router pinged from data-centre probes within "
             f"{PROBE_RADIUS_KM:g} km of the city its hostname names. 'within' = probe distance + min RTT x "
             f"{FIBRE_KM_PER_MS_RTT:g} km/ms: an upper bound on how far the router is from that city.", ""]
    for verdict in order:
        rows = [r for r in records if r["verdict"] == verdict]
        if not rows:
            continue
        lines.append(f"{verdict} ({len(rows)})")
        for r in sorted(rows, key=lambda r: (r["city"], r["hostname"])):
            detail = (f"within {r['within_km']} km (probe {r['best_probe']}, {r['best_rtt_ms']} ms), "
                      f"{r['networks_fast']}/{r['networks_answering']} networks fast"
                      if r["within_km"] is not None else f"{len(r['probes'])} probes")
            findings = ", ".join(f"#{f}" for f in r["finding_ids"])
            lines.append(f"  {r['city']:<12} {r['address']:<16} {r['hostname']}  {detail}  "
                         f"[{findings}] msm {r['measurement_id']}")
        lines.append("")
    if unresolved:
        lines.append("Named in findings but no cached address: " + ", ".join(unresolved))
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Ping hub routers from data-centre probes in their named city.")
    parser.add_argument("--fire", action="store_true", help="create the pings (spends Atlas credits)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    routers, unresolved = hub_routers_from_findings(_load_rows(), json.loads(PTR_CACHE_PATH.read_text()))
    planned = plan(routers)
    for router, probes in planned:
        print(f"{router.city:<12} {router.address:<16} {router.hostname:<45} probes {[p['id'] for p in probes]}")
    if unresolved:
        print("no cached address:", ", ".join(unresolved))
    if not args.fire:
        return
    records = fire(planned)
    when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    REPORT_PATH.write_text(render_report(records, unresolved, when))
    with HISTORY_PATH.open("a") as f:
        f.write(json.dumps({"ts": when, "routers": records}) + "\n")
    print(REPORT_PATH.read_text())


if __name__ == "__main__":
    main()
