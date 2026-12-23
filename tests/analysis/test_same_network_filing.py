"""Two ASNs of one network are never filed as a finding.

Finding #331 (AS45345 -> AS136402, both Nautile) was filed although #221, the
same pair, had been deleted: the same-network check ran when corridors were
picked and retested, not when a run filed its findings. Measurement 256158942
was aimed at AS136402 from AS141197, and two Nautile probes came along.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from pacific_peering.analysis import auto_classify
from pacific_peering.analysis import store as _store
from pacific_peering.analysis.corridor_backlog import CorridorCandidate

_NAUTILE, _NAUTILE_SIBLING, _OTHER = 45345, 136402, 141197
_MEASUREMENT = 256158942
_TARGET_IP = "45.114.232.1"


def _hops(rows: list[tuple[str, float]]) -> list[dict]:
    return [{"hop": n, "addresses": [a], "min_rtt_ms": rtt} for n, (a, rtt) in enumerate(rows, 1)]


# The three probes' traces as measured.
_HOPS = {
    33674: _hops([("100.99.1.1", 0.33), ("103.2.187.254", 0.526), ("100.101.1.17", 0.543), (_TARGET_IP, 0.485)]),
    61210: _hops([
        ("172.18.26.1", 0.449), ("172.18.22.1", 0.95), ("172.18.22.9", 0.855),
        ("202.0.159.1", 0.765), ("172.30.37.153", 1.577), (_TARGET_IP, 1.135),
    ]),
    7018: _hops([("103.2.186.221", 0.391), (_TARGET_IP, 0.451)]),
}


def _probe(probe_id: int, upstream: int, *, ris_agrees: bool) -> dict:
    return {
        "probe_id": probe_id,
        "as_sequence": [
            {"asn": a, "resolution_source": "bgp", "contiguous_with_previous": True}
            for a in (upstream, _NAUTILE_SIBLING)
        ],
        "ixp_crossings": [],
        "traceroute_upstream_asn": upstream,
        "ris_agrees": ris_agrees,
        "contiguous": True,
        "ris_observation_count": 0,
    }


def _open(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_store._SCHEMA)
    return conn


def _patch(monkeypatch, tmp_path, runs: dict[int, list[dict]], target_ips: list[str]) -> None:
    """`runs` maps each measurement ID to the probes it returned."""
    db_path = tmp_path / "findings.db"
    monkeypatch.setattr(_store, "connect", lambda: _open(db_path))
    monkeypatch.setattr(
        auto_classify, "_load_asn_to_cc",
        lambda path=None: {_NAUTILE: "NC", _NAUTILE_SIBLING: "NC", _OTHER: "NC"},
    )
    monkeypatch.setattr(auto_classify, "load_ixp_lan_registry", lambda path: {})
    monkeypatch.setattr(auto_classify, "list_target_ips", lambda asn: target_ips)
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda candidate, ip: _MEASUREMENT)
    monkeypatch.setattr(
        auto_classify,
        "analyze_measurement",
        lambda mid, target_asn: {"measurement_id": mid, "target_asn": target_asn, "probes": runs[mid]},
    )
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_PARSED_DIR", tmp_path)
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_RAW_DIR", tmp_path / "raw")
    for mid, probes in runs.items():
        (tmp_path / f"{mid}.json").write_text(
            json.dumps([
                {
                    "probe_id": p["probe_id"],
                    "target": _TARGET_IP,
                    # A probe with no resolved AS answered nowhere past its gateway.
                    "hops": _HOPS[p["probe_id"]] if p["as_sequence"] else _HOPS[p["probe_id"]][:1],
                }
                for p in probes
            ])
        )
    monkeypatch.setattr(auto_classify, "find_router_hub", lambda *a, **k: None)
    monkeypatch.setattr(auto_classify, "load_probe_listing", lambda: {})
    monkeypatch.setattr(auto_classify, "fetch_asn_names", lambda asns: {})
    monkeypatch.setattr(auto_classify, "mark_corridor_tested", lambda *a: None)
    monkeypatch.setattr(auto_classify, "_write_escalations", lambda escalations: None)


def _candidate() -> CorridorCandidate:
    return CorridorCandidate(
        source_asn=_OTHER, source_cc="NC", source_name="Offratel",
        target_asn=_NAUTILE_SIBLING, target_cc="NC", target_name="Nautile SARL", rationale="test fixture",
    )


def _run(monkeypatch, tmp_path, probes: list[dict]) -> auto_classify.ClassifyResult:
    _patch(monkeypatch, tmp_path, {_MEASUREMENT: probes}, target_ips=[_TARGET_IP])
    return auto_classify.classify_corridor(_candidate(), regenerate=False)


def _filed(tmp_path) -> list[tuple[str, int, int]]:
    conn = _open(tmp_path / "findings.db")
    try:
        return [(f.kind, f.source_asn, f.target_asn) for f in _store.all_findings(conn)]
    finally:
        conn.close()


def test_a_sibling_trace_is_not_filed_as_peering(monkeypatch, tmp_path):
    probes = [
        _probe(33674, _NAUTILE, ris_agrees=False),
        _probe(61210, _OTHER, ris_agrees=False),
        _probe(7018, _NAUTILE, ris_agrees=False),
    ]

    _run(monkeypatch, tmp_path, probes)

    assert _filed(tmp_path) == [(_store.KIND_CANDIDATE_PEERING, _OTHER, _NAUTILE_SIBLING)]


@pytest.mark.parametrize("ris_agrees", [True, False])
def test_only_sibling_traces_file_nothing(monkeypatch, tmp_path, ris_agrees):
    probes = [_probe(33674, _NAUTILE, ris_agrees=ris_agrees), _probe(7018, _NAUTILE, ris_agrees=ris_agrees)]

    result = _run(monkeypatch, tmp_path, probes)

    assert result.outcome == "inconclusive"
    assert _filed(tmp_path) == []


def test_a_sibling_reaching_the_target_does_not_stop_the_second_address(monkeypatch, tmp_path):
    """The sibling's trace is never filed, so it can't make the first address
    good enough: the real source (dark on it here) still gets its retry."""
    dark = {**_probe(61210, _OTHER, ris_agrees=False), "as_sequence": [], "traceroute_upstream_asn": None}
    sibling = _probe(7018, _NAUTILE, ris_agrees=False)
    runs = {_MEASUREMENT: [dark, sibling], _MEASUREMENT + 1: [_probe(61210, _OTHER, ris_agrees=False), sibling]}
    fired: list[str] = []

    def _fire(candidate, ip):
        fired.append(ip)
        return _MEASUREMENT + len(fired) - 1

    _patch(monkeypatch, tmp_path, runs, target_ips=[_TARGET_IP, "45.114.232.2"])
    monkeypatch.setattr(auto_classify, "_fire_measurement", _fire)

    auto_classify.classify_corridor(_candidate(), regenerate=False)

    assert fired == [_TARGET_IP, "45.114.232.2"]
    assert _filed(tmp_path) == [(_store.KIND_CANDIDATE_PEERING, _OTHER, _NAUTILE_SIBLING)]
