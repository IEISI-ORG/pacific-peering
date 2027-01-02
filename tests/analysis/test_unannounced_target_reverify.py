"""A retest of a target that announces nothing is skipped, and rotates.

Caught 2026-12-30: AS154229 (FNPF, Fiji) stopped announcing its one prefix, so
the retest of #299 raised `no cached originated prefixes` before any
measurement existed. Nothing was recorded, so #299 stayed oldest-checked, was
staged again every night and took a slot each time. Owner, 2027-01-02: keep
the finding as a dated result, skip the retest and record the attempt.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from pacific_peering.analysis import auto_classify
from pacific_peering.analysis import store as _store
from pacific_peering.atlas import targets

_LISTING = {"FJ": [{"id": 64086, "status": "Connected", "asn_v4": 141695}]}


def _open(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_store._SCHEMA)
    return conn


def _finding(conn: sqlite3.Connection, target_asn: int) -> int:
    finding_id = _store.create_finding(
        conn, kind=_store.KIND_CONFIRMED_LOCAL_TRANSIT, source_cc="FJ", source_asn=141695,
        target_cc="FJ", target_asn=target_asn, created_at="2026-12-16T15:00:00+00:00",
    )
    _store.add_corroboration(
        conn, finding_id=finding_id, measurement_id=250000000, vantage_point_cc="FJ",
        vantage_point_asn=141695, created_at="2026-12-16T15:00:00+00:00",
    )
    return finding_id


@pytest.fixture
def conn(monkeypatch, tmp_path):
    cache = tmp_path / "ris"
    cache.mkdir()
    (cache / "154229.json").write_text("[]\n")  # announced nothing at the last refresh
    (cache / "9241.json").write_text(json.dumps([{"target_prefix": "202.62.120.0/24"}]))
    monkeypatch.setattr(targets, "DEFAULT_CACHE_DIR", cache)
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_PARSED_DIR", tmp_path)  # no parsed file: vantage kept
    monkeypatch.setattr(auto_classify, "load_probe_listing", lambda: _LISTING)
    monkeypatch.setattr(auto_classify, "_load_listing_or_empty", lambda: _LISTING)
    monkeypatch.setattr(
        auto_classify, "_load_asn_to_cc", lambda path=None: {141695: "FJ", 154229: "FJ", 9241: "FJ", 4638: "FJ"}
    )
    db_path = tmp_path / "findings.db"
    monkeypatch.setattr(_store, "connect", lambda: _open(db_path))
    return _open(db_path)


def test_unannounced_target_is_dropped_from_the_queue_and_recorded(conn, tmp_path):
    unannounced = _finding(conn, 154229)  # #299
    announced = _finding(conn, 9241)
    queue = tmp_path / "queue.json"
    queue.write_text(json.dumps({"finding_ids": [unannounced, announced]}))

    picked = auto_classify._pop_reverify_candidate(set(), queue)

    assert picked.reverify_finding_id == announced
    assert json.loads(queue.read_text())["finding_ids"] == []
    assert [o for _, o in _store.reverification_attempts(conn, unannounced)] == ["no_prefixes"]
    assert _store.reverification_attempts(conn, announced) == []


def test_a_target_with_no_ris_cache_is_not_treated_as_unannounced(conn):
    # No file means the ASN was never fetched, which says nothing about what it announces.
    uncached = _finding(conn, 4638)

    assert auto_classify._candidate_from_finding(conn, uncached) is not None
    assert _store.reverification_attempts(conn, uncached) == []


def test_a_truncated_ris_cache_does_not_raise_out_of_the_queue_pop(conn, tmp_path):
    # run_batch pops the queue outside its try block, so raising here ends the
    # worker; each later worker hits the same file. The trace path reports it instead.
    (tmp_path / "ris" / "4638.json").write_text('[{"target_pre')
    unreadable = _finding(conn, 4638)

    assert auto_classify._candidate_from_finding(conn, unreadable) is not None
    assert _store.reverification_attempts(conn, unreadable) == []
