"""A corridor whose source economy has no connected probe is skipped, not fired.

Caught 2026-12-01/02: Cook Islands probe 22761 (AS10131) went Disconnected on
2026-11-30 05:36Z, leaving CK with no connected Atlas probe. The batch fell
back to `country=CK`, Atlas answered 400 Bad Request, and the worker logged a
traceback per corridor (3 on 12-01, 5 on 12-02: reverifications of #49, #68,
#73, #108, #118). Nothing was spent, but each night's ration lost those slots
to errors. Now the fire path checks tonight's probe listing first, returns a
`no_source_probe` outcome without calling Atlas, and leaves the finding's
turn alone so it is retested on the first night the probe is back.
"""

from __future__ import annotations

import sqlite3
import threading
from pathlib import Path

import pytest

from pacific_peering.analysis import auto_classify
from pacific_peering.analysis import store as _store
from pacific_peering.analysis.corridor_backlog import CorridorCandidate

# CK as tonight's listing showed it (2026-12-02): nothing Connected.
_LISTING = {
    "CK": [
        {"id": 21091, "status": "Written Off", "asn_v4": 10131},
        {"id": 22761, "status": "Disconnected", "asn_v4": 10131},
        {"id": 52425, "status": "Never Connected", "asn_v4": None},
    ],
    "PG": [{"id": 50365, "status": "Connected", "asn_v4": 17828}],
}


def _candidate(finding_id: int | None = None) -> CorridorCandidate:
    return CorridorCandidate(
        10131, "CK", "Cook Islands", 17828, "PG", "Papua New Guinea", "test fixture",
        reverify_finding_id=finding_id,
    )


def _no_atlas(*args, **kwargs):
    raise AssertionError("must not call Atlas when the source economy has no connected probe")


def test_fire_measurement_raises_no_source_probe_without_calling_atlas(monkeypatch):
    monkeypatch.setattr(auto_classify, "load_probe_listing", lambda: _LISTING)
    monkeypatch.setattr(auto_classify, "run_probe_sourced_traceroute", _no_atlas)
    monkeypatch.setattr(auto_classify, "run_smoketest", _no_atlas)

    with pytest.raises(auto_classify.NoSourceProbe):
        auto_classify._fire_measurement(_candidate(), "103.202.148.1")


def test_classify_corridor_returns_no_source_probe_and_marks_nothing(monkeypatch):
    marked, written = [], []
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc", lambda path=None: {})
    monkeypatch.setattr(auto_classify, "load_ixp_lan_registry", lambda path: {})
    monkeypatch.setattr(auto_classify, "list_target_ips", lambda asn: ["103.202.148.1", "103.202.149.1"])
    monkeypatch.setattr(auto_classify, "load_probe_listing", lambda: _LISTING)
    monkeypatch.setattr(auto_classify, "run_probe_sourced_traceroute", _no_atlas)
    monkeypatch.setattr(auto_classify, "run_smoketest", _no_atlas)
    monkeypatch.setattr(auto_classify, "mark_corridor_tested", lambda *a: marked.append(a))
    monkeypatch.setattr(auto_classify, "_write_escalations", lambda e: written.append(e))

    result = auto_classify.classify_corridor(_candidate(), regenerate=False)

    assert result.outcome == auto_classify.OUTCOME_NO_SOURCE_PROBE
    assert result.escalations == []
    assert marked == []
    assert written == []


def _open(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_store._SCHEMA)
    return conn


def test_a_reverification_with_no_source_probe_keeps_its_turn(monkeypatch, tmp_path):
    db_path = tmp_path / "findings.db"
    conn = _open(db_path)
    finding_id = _store.create_finding(
        conn, kind=_store.KIND_CANDIDATE_PEERING, source_cc="CK", source_asn=10131,
        target_cc="PG", target_asn=17828, created_at="2026-11-04T00:00:00+00:00",
    )
    monkeypatch.setattr(_store, "connect", lambda: _open(db_path))

    auto_classify._note_reverification_attempt(
        _candidate(finding_id), auto_classify.OUTCOME_NO_SOURCE_PROBE, threading.Lock()
    )

    assert _store.last_reverification_attempt(conn, finding_id) is None


def test_run_batch_does_not_repick_a_pair_with_no_source_probe(monkeypatch):
    candidate = _candidate()
    picks: list[frozenset] = []
    classified: list[CorridorCandidate] = []

    def _pick(exclude_source_asns, exclude_pairs):
        picks.append(exclude_pairs)
        if (candidate.source_asn, candidate.target_asn) in exclude_pairs or len(picks) > 3:
            return None
        return candidate

    def _classify(cand, lock=None, regenerate=True):
        classified.append(cand)
        return auto_classify.ClassifyResult(cand, auto_classify.OUTCOME_NO_SOURCE_PROBE)

    monkeypatch.setattr(auto_classify, "_classify_collected", lambda lock: [])
    monkeypatch.setattr(auto_classify, "_pop_reverify_candidate", lambda in_flight: None)
    monkeypatch.setattr(auto_classify, "_pick_next_for_batch", _pick)
    monkeypatch.setattr(auto_classify, "classify_corridor", _classify)
    monkeypatch.setattr(auto_classify, "_regenerate_artifacts", lambda: None)

    results = auto_classify.run_batch(time_budget_seconds=30, max_concurrent=1)

    assert classified == [candidate]
    assert [r.outcome for r in results] == [auto_classify.OUTCOME_NO_SOURCE_PROBE]
