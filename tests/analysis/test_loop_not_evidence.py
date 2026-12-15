"""A trace caught in an unrecognised loop before the target is not evidence.

Finding #347 (AS45935 -> AS45495, measurement 253612941, 2026-12-15) was filed
as local transit from a trace that bounced between two addresses in the
source's own network for 31 hops. The target AS never resolved, so RIS was
compared against the last AS reached (the source itself), and it agreed.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from pacific_peering.analysis import auto_classify
from pacific_peering.analysis import store as _store
from pacific_peering.analysis.corridor_backlog import CorridorCandidate

_SOURCE, _TARGET = 45935, 45495
_MEASUREMENT = 900000013


def _hops(addresses: list[str]) -> list[dict]:
    return [{"hop": n, "addresses": [a], "min_rtt_ms": 1.0 + n} for n, a in enumerate(addresses, 1)]


# Measurement 253612941, probe 1069, towards 202.4.251.1.
_LOOP_IN_SOURCE = _hops(["180.222.210.129"] + ["180.222.211.6", "180.222.211.9"] * 15 + ["180.222.211.6"])
# A clean handoff into the target AS, then a loop inside it (as AS17828 -> AS55792, owner 2026-10-05).
_LOOP_PAST_HANDOFF = _hops(["180.222.210.129", "180.222.211.2"] + ["202.4.251.157", "202.4.251.158"] * 8)


def _probe(asns: list[int]) -> dict:
    return {
        "probe_id": 1069,
        "as_sequence": [{"asn": a, "resolution_source": "bgp", "contiguous_with_previous": True} for a in asns],
        "ixp_crossings": [],
        "traceroute_upstream_asn": _SOURCE,
        "ris_agrees": True,
        "contiguous": True,
        "ris_observation_count": 1660,
    }


def _open(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_store._SCHEMA)
    return conn


def _run(
    monkeypatch, tmp_path, probes: list[dict], hops: dict[int, list[dict]],
) -> auto_classify.ClassifyResult:
    db_path = tmp_path / "findings.db"
    monkeypatch.setattr(_store, "connect", lambda: _open(db_path))
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc", lambda path=None: {_SOURCE: "VU", _TARGET: "VU"})
    monkeypatch.setattr(auto_classify, "load_ixp_lan_registry", lambda path: {})
    monkeypatch.setattr(auto_classify, "list_target_ips", lambda asn: ["202.4.251.1"])
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda candidate, ip: _MEASUREMENT)
    monkeypatch.setattr(
        auto_classify,
        "analyze_measurement",
        lambda mid, target_asn: {"measurement_id": mid, "target_asn": target_asn, "probes": probes},
    )
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_PARSED_DIR", tmp_path)
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_RAW_DIR", tmp_path / "raw")
    (tmp_path / f"{_MEASUREMENT}.json").write_text(
        json.dumps([{"probe_id": pid, "target": "202.4.251.1", "hops": h} for pid, h in hops.items()])
    )
    monkeypatch.setattr(auto_classify, "find_router_hub", lambda *a, **k: None)
    monkeypatch.setattr(auto_classify, "load_probe_listing", lambda: {})
    monkeypatch.setattr(auto_classify, "fetch_asn_names", lambda asns: {})
    monkeypatch.setattr(auto_classify, "mark_corridor_tested", lambda *a: None)
    monkeypatch.setattr(auto_classify, "_write_escalations", lambda escalations: None)
    candidate = CorridorCandidate(
        source_asn=_SOURCE, source_cc="VU", source_name="Wantok",
        target_asn=_TARGET, target_cc="VU", target_name="Interchange", rationale="test fixture",
    )
    return auto_classify.classify_corridor(candidate, regenerate=False)


def _findings(tmp_path) -> list[_store.Finding]:
    conn = _open(tmp_path / "findings.db")
    try:
        return _store.all_findings(conn)
    finally:
        conn.close()


def test_unrecognised_loop_before_the_target_files_nothing(monkeypatch, tmp_path):
    result = _run(monkeypatch, tmp_path, [_probe([_SOURCE])], {1069: _LOOP_IN_SOURCE})

    assert [e.reason for e in result.escalations] == ["unrecognized routing loop"]
    assert result.outcome == "escalated"
    assert _findings(tmp_path) == []


def test_loop_after_the_target_was_reached_still_files_the_handoff(monkeypatch, tmp_path):
    result = _run(monkeypatch, tmp_path, [_probe([_SOURCE, _TARGET])], {1069: _LOOP_PAST_HANDOFF})

    assert [e.reason for e in result.escalations] == ["unrecognized routing loop"]
    assert result.outcome == "confirmed_local_transit"
    assert [(f.source_asn, f.target_asn) for f in _findings(tmp_path)] == [(_SOURCE, _TARGET)]


def test_a_looping_probe_does_not_corroborate_another_probes_edge(monkeypatch, tmp_path):
    clean = {**_probe([_SOURCE, _TARGET]), "probe_id": 7777}
    hops = {1069: _LOOP_IN_SOURCE, 7777: _hops(["180.222.210.129", "180.222.211.2", "202.4.251.157"])}

    result = _run(monkeypatch, tmp_path, [_probe([_SOURCE]), clean], hops)

    assert result.outcome == "confirmed_local_transit"
    conn = _open(tmp_path / "findings.db")
    try:
        chains = [c.chain for c in _store.get_corroborations(conn, result.finding_id)]
    finally:
        conn.close()
    assert chains == [f"AS{_SOURCE} -> AS{_TARGET}"]
