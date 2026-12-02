"""In-country adjacency check by latency: the shared IX's route servers, the target's IX port, the target itself.

Owner, 2026-12-02: in-country peering "should be easy to test on latency, once
a probe is available", and "check latency to common upstream routers and IXP
route servers"; then "build the route server ping test for the Guam four"
(#225, #229, #256, #260: candidate peerings whose two networks share MARIIX or
Guam IX). A candidate peering rests on traceroutes alone (RIS doesn't see the
link). This adds a measured source from a probe on the source network:

- route servers of the shared IX (PeeringDB networks typed "Route Server"):
  a reply in a few ms shows the source has a local port on that fabric, not
  remote peering;
- the target network's own port on that IX, and a target address
  (`list_target_ips`): a reply in a few ms shows the path stays local.

`LOCAL_MS` (5 ms is ~500 km of fibre: inside the Marianas) and `LEAVES_MS`
(25 ms, ~2,500 km: Tokyo or Manila at the nearest) bound the verdicts:
`local_peering` (local route servers and a local target), `stays_local`
(local target, no route-server reply), `leaves`, `unclear`, `silent`, `not_measured` (no probe ran). Report
only: nothing here changes findings. Run by hand: lists the plan without
`--fire`.
"""

from __future__ import annotations

import argparse
import json
import logging
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import requests

from pacific_peering.atlas.client import create_ping_measurement, fetch_raw_results
from pacific_peering.atlas.rate_limit import wait_for_headroom
from pacific_peering.atlas.router_ping_check import wait_until_done
from pacific_peering.atlas.targets import list_target_ips
from pacific_peering.discovery import peeringdb

logger = logging.getLogger(__name__)

DB_PATH = Path("data/analysis/findings.db")
LISTING_PATH = Path("data/atlas/probe_listing.json")
PDB_CACHE_PATH = Path("data/peeringdb_cache.json")
REPORT_PATH = Path("outputs/reports/ix_rs_ping_check.txt")
HISTORY_PATH = Path("outputs/reports/ix_rs_ping_check_history.jsonl")

LOCAL_MS = 5.0
LEAVES_MS = 25.0
MAX_TARGET_IPS = 2

LOCAL_PEERING, STAYS_LOCAL, LEAVES, UNCLEAR, SILENT = "local_peering", "stays_local", "leaves", "unclear", "silent"
# No probe returned any result at all (e.g. Atlas "No suitable probes": the probe went offline after the
# listing was cached, 23039 on 2026-12-02). Not the same as silent, where the probe ran and nothing answered.
NOT_MEASURED = "not_measured"


@dataclass(frozen=True)
class PairVerdict:
    verdict: str
    rs_ms: float | None = None
    port_ms: float | None = None
    target_ms: float | None = None
    rs_local: bool | None = None


def route_server_addresses(netixlan: list[dict], rs_asns: set[int]) -> list[str]:
    """IPv4 ports at one IX that belong to networks PeeringDB types as route servers."""
    return sorted(r["ipaddr4"] for r in netixlan if r.get("asn") in rs_asns and r.get("ipaddr4"))


def member_ports(netixlan: list[dict], asn: int) -> list[str]:
    return sorted(r["ipaddr4"] for r in netixlan if r.get("asn") == asn and r.get("ipaddr4"))


def shared_local_ixes(src: list[dict], tgt: list[dict], cc: str) -> dict[int, str]:
    """Exchanges (PeeringDB memberships) both networks are on, in the finding's economy only."""
    theirs = {m["ix_id"] for m in tgt}
    return {m["ix_id"]: m["name"] for m in src if m["ix_id"] in theirs and m.get("country") == cc}


def _best(values: list[float | None]) -> float | None:
    got = [v for v in values if v is not None]
    return min(got) if got else None


def judge_pair(rs_ms: list[float | None], port_ms: list[float | None], target_ms: list[float | None]) -> PairVerdict:
    """Fastest reply per kind of address -> verdict (see module docstring)."""
    rs, port, tgt = _best(rs_ms), _best(port_ms), _best(target_ms)
    rs_local = None if rs is None else rs <= LOCAL_MS
    far = _best([port, tgt])
    if rs is None and far is None:
        verdict = SILENT
    elif tgt is not None and tgt >= LEAVES_MS:
        verdict = LEAVES
    elif far is not None and far <= LOCAL_MS:
        verdict = LOCAL_PEERING if rs_local else STAYS_LOCAL
    else:
        verdict = UNCLEAR
    return PairVerdict(verdict, rs, port, tgt, rs_local)


# --- planning and Atlas side ---------------------------------------------------


@dataclass(frozen=True)
class Plan:
    finding_id: int
    source_asn: int
    target_asn: int
    ix_name: str
    probes: tuple[int, ...]
    rs: tuple[str, ...]
    ports: tuple[str, ...]
    targets: tuple[str, ...]


def _rs_asns(asns: set[int]) -> set[int]:
    data = peeringdb._get(f"{peeringdb.PEERINGDB_BASE_URL}/net",
                          {"asn__in": ",".join(map(str, sorted(asns)))}).json()["data"]
    return {n["asn"] for n in data if "Route Server" in (n.get("info_types") or [n.get("info_type")])}


def build_plans(finding_ids: list[int]) -> list[Plan]:
    conn = sqlite3.connect(DB_PATH)
    listing = json.loads(LISTING_PATH.read_text())
    memberships = json.loads(PDB_CACHE_PATH.read_text())["ixp_memberships"]
    plans = []
    try:
        for fid in finding_ids:
            cc, src, tgt = conn.execute(
                "SELECT source_cc, source_asn, target_asn FROM findings WHERE id = ?", (fid,)).fetchone()
            probes = tuple(sorted(p["id"] for p in listing.get(cc, [])
                                  if p.get("status") == "Connected" and p.get("asn_v4") == src))
            shared = shared_local_ixes(memberships.get(str(src), []), memberships.get(str(tgt), []), cc)
            for ix_id, ix_name in sorted(shared.items()):
                rows = peeringdb._get(f"{peeringdb.PEERINGDB_BASE_URL}/netixlan", {"ix_id": ix_id}).json()["data"]
                rs_asns = _rs_asns({r["asn"] for r in rows})
                plans.append(Plan(fid, src, tgt, ix_name, probes,
                                  tuple(route_server_addresses(rows, rs_asns)),
                                  tuple(member_ports(rows, tgt)),
                                  tuple(list_target_ips(tgt)[:MAX_TARGET_IPS])))
    finally:
        conn.close()
    return plans


def _min_rtt(results: list[dict]) -> tuple[float | None, int]:
    """(fastest reply, number of probe results): zero results means no probe ran, not silence."""
    rtts = [x["rtt"] for r in results for x in r.get("result") or [] if isinstance(x, dict) and "rtt" in x]
    return (min(rtts) if rtts else None), len(results)


Rtts = dict[tuple[tuple[int, ...], str], tuple[int | None, float | None, int]]


def fire(plans: list[Plan]) -> Rtts:
    """One ping per (source probes, address), deduplicated across plans.
    -> {(probes, ip): (msm, min rtt, number of probe results)}."""
    jobs = {(p.probes, ip) for p in plans if p.probes for ip in p.rs + p.ports + p.targets}
    ids: dict[tuple[tuple[int, ...], str], int | None] = {}
    for probes, ip in sorted(jobs):
        wait_for_headroom(1)
        spec = [{"type": "probes", "value": ",".join(map(str, probes)), "requested": len(probes)}]
        try:
            ids[(probes, ip)] = create_ping_measurement(spec, ip, f"pacific-peering ix-rs-ping {ip} from {probes[0]}")
        except requests.RequestException as e:
            logger.error("Ping to %s not created (%s)", ip, e)
            ids[(probes, ip)] = None
    wait_until_done([m for m in ids.values() if m])
    out = {}
    for key, mid in ids.items():
        try:
            out[key] = (mid, *(_min_rtt(fetch_raw_results(mid)) if mid else (None, 0)))
        except requests.RequestException as e:
            logger.error("Results for %s unreadable (%s)", mid, e)
            out[key] = (mid, None, 0)
    return out


def judge_plans(plans: list[Plan], rtts: Rtts) -> list[dict]:
    records = []
    for p in plans:
        row = lambda ip: rtts.get((p.probes, ip), (None, None, 0))  # noqa: E731
        get = lambda ips: [row(ip)[1] for ip in ips]  # noqa: E731
        ran = any(row(ip)[2] for ip in p.rs + p.ports + p.targets)
        v = judge_pair(get(p.rs), get(p.ports), get(p.targets)) if ran else PairVerdict(NOT_MEASURED)
        records.append({**asdict(p), **asdict(v),
                        "measurements": {ip: row(ip)[0] for ip in p.rs + p.ports + p.targets}})
    return records


def render_report(records: list[dict], when: str) -> str:
    lines = [f"IX route-server ping check, {when}",
             f"From probes on the source network: the shared IX's route servers, the target's IX port and a target "
             f"address. Local <= {LOCAL_MS:g} ms, leaves >= {LEAVES_MS:g} ms. Fastest reply per kind.", ""]
    fmt = lambda v: "-" if v is None else f"{v:.2f} ms"  # noqa: E731
    for r in records:
        note = "; target runs the route servers" if set(r["ports"]) and set(r["ports"]) <= set(r["rs"]) else ""
        lines.append(f"#{r['finding_id']} AS{r['source_asn']} -> AS{r['target_asn']} at {r['ix_name']}: "
                     f"{r['verdict']}  (route servers {fmt(r['rs_ms'])}, target IX port {fmt(r['port_ms'])}, "
                     f"target {fmt(r['target_ms'])}; probes {list(r['probes'])}{note})")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Ping shared-IX route servers and the far network from source probes.")
    parser.add_argument("--findings", required=True, help="comma-separated finding IDs")
    parser.add_argument("--fire", action="store_true", help="create the pings (spends Atlas credits)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    plans = build_plans([int(x) for x in args.findings.split(",")])
    for p in plans:
        print(f"#{p.finding_id} AS{p.source_asn}->AS{p.target_asn} {p.ix_name}: probes {list(p.probes)} "
              f"rs {list(p.rs)} port {list(p.ports)} targets {list(p.targets)}")
    if not args.fire:
        return
    records = judge_plans(plans, fire(plans))
    when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    REPORT_PATH.write_text(render_report(records, when))
    with HISTORY_PATH.open("a") as f:
        f.write(json.dumps({"ts": when, "records": records}) + "\n")
    print(REPORT_PATH.read_text())


if __name__ == "__main__":
    main()
