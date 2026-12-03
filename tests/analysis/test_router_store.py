"""The router location table: one row per router per ping run, and which detours cross each router."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from pacific_peering.analysis import router_store as rs
from pacific_peering.analysis import store

ROUTER = "202.84.143.25"


@pytest.fixture
def conn() -> sqlite3.Connection:
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    c.executescript(store._SCHEMA)
    return c


def _row(verdict: str, city: str | None, when: str, address: str = ROUTER, msm: int = 1) -> rs.RouterLocation:
    return rs.RouterLocation(address, 4637, None, verdict, city, (rs.Reply(1.02, "Los Angeles", 16552, 6989),),
                             40, 38, (msm,), when)


def test_a_row_comes_back_as_it_was_filed(conn):
    row = _row("confirmed", "Los Angeles", "2026-12-03T06:00:00+00:00")
    rs.add(conn, row)
    assert rs.all_locations(conn) == [row]


def test_the_same_ping_is_filed_once(conn):
    row = _row("confirmed", "Los Angeles", "2026-12-03T06:00:00+00:00")
    assert rs.add(conn, row) is True
    assert rs.add(conn, row) is False
    assert len(rs.all_locations(conn)) == 1


def test_an_unknown_verdict_is_refused_not_dropped(conn):
    with pytest.raises(sqlite3.IntegrityError):
        rs.add(conn, _row("maybe", "Tokyo", "2026-12-03T06:00:00+00:00"))


def _cities(conn, *rows) -> dict[str, str]:
    for i, (verdict, city) in enumerate(rows):
        rs.add(conn, _row(verdict, city, f"2026-12-{i + 1:02d}T06:00:00+00:00", msm=i + 1))
    return rs.confirmed_cities(conn)


def test_only_confirmed_routers_have_a_city(conn):
    assert _cities(conn, ("likely", "Los Angeles")) == {}


@pytest.mark.parametrize("later", [("silent", None), ("likely", "Los Angeles"), ("bound", "Los Angeles")])
def test_a_later_ping_that_does_not_disagree_keeps_the_city(conn, later):
    assert _cities(conn, ("confirmed", "Los Angeles"), later) == {ROUTER: "Los Angeles"}


@pytest.mark.parametrize("later", [("unplaced", None), ("likely", "Tokyo"), ("bound", "Tokyo")])
def test_a_later_reply_from_elsewhere_drops_the_city(conn, later):
    assert _cities(conn, ("confirmed", "Los Angeles"), later) == {}


def test_a_router_confirmed_in_a_new_city_moves(conn):
    assert _cities(conn, ("confirmed", "Los Angeles"), ("confirmed", "Tokyo")) == {ROUTER: "Tokyo"}


def test_rows_are_read_in_ping_order_not_filing_order(conn):
    rs.add(conn, _row("confirmed", "Tokyo", "2026-12-09T06:00:00+00:00", msm=2))
    rs.add(conn, _row("confirmed", "Los Angeles", "2026-12-01T06:00:00+00:00", msm=1))
    assert rs.confirmed_cities(conn) == {ROUTER: "Tokyo"}


def _finding(conn) -> int:
    return store.create_finding(conn, kind=store.KIND_CONFIRMED_DETOUR, source_cc="FM", source_asn=None,
                                target_cc="WS", target_asn=150321)


def test_detour_crossings_are_replaced_whole(conn):
    fid = _finding(conn)
    rs.replace_detours(conn, [rs.DetourCrossing(ROUTER, fid, 3, 247753999, True)])
    rs.replace_detours(conn, [rs.DetourCrossing("8.0.0.1", fid, 1, 247742564, False)])
    assert rs.detours_by_router(conn) == {"8.0.0.1": [rs.DetourCrossing("8.0.0.1", fid, 1, 247742564, False)]}


def test_removing_a_finding_removes_its_crossings(conn):
    fid = _finding(conn)
    rs.replace_detours(conn, [rs.DetourCrossing(ROUTER, fid, 3, 247753999, True)])
    conn.execute("DELETE FROM findings WHERE id = ?", (fid,))
    assert rs.detours_by_router(conn) == {}


def test_export_then_import_gives_the_same_rows(conn, tmp_path: Path):
    rs.add(conn, _row("confirmed", "Los Angeles", "2026-12-03T06:00:00+00:00"))
    rs.add(conn, _row("silent", None, "2026-12-04T06:00:00+00:00", "8.0.0.1", 2))
    out = tmp_path / "routers.jsonl"
    assert rs.export_jsonl(conn, out) == 2

    other = sqlite3.connect(":memory:")
    other.row_factory = sqlite3.Row
    other.executescript(store._SCHEMA)
    assert rs.import_jsonl(other, out) == 2
    assert rs.import_jsonl(other, out) == 0  # already there
    assert rs.all_locations(other) == rs.all_locations(conn)


def test_rebuilding_the_findings_db_brings_the_locations_back(conn, tmp_path: Path, monkeypatch):
    rs.add(conn, _row("confirmed", "Los Angeles", "2026-12-03T06:00:00+00:00"))
    rs.export_jsonl(conn, tmp_path / "routers.jsonl")
    (tmp_path / "findings.jsonl").write_text("")
    db = tmp_path / "findings.db"

    def connect(path: Path = db) -> sqlite3.Connection:
        c = sqlite3.connect(path)
        c.row_factory = sqlite3.Row
        c.executescript(store._SCHEMA)
        return c

    monkeypatch.setattr(store, "connect", connect)
    store.import_jsonl(tmp_path / "findings.jsonl", db, tmp_path / "routers.jsonl")
    assert rs.confirmed_cities(connect()) == {ROUTER: "Los Angeles"}


def _empty_db() -> sqlite3.Connection:
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    store._apply_schema(c)
    return c


def test_a_globalping_result_and_its_note_survive_the_export(conn, tmp_path):
    row = rs.RouterLocation(ROUTER, 4637, None, "likely", "Honiara", (rs.Reply(0.4, "Honiara", 132468, None),),
                            1, 1, ("2PIbKycxiZuTu5Eme00021cJl",), "2026-12-03T11:00:00+00:00", note="customer end")
    rs.add(conn, row)
    rs.export_jsonl(conn, tmp_path / "r.jsonl")
    other = _empty_db()
    assert rs.import_jsonl(other, tmp_path / "r.jsonl") == 1
    assert rs.all_locations(other) == [row]


def test_a_row_without_a_note_is_exported_as_before_notes_existed(conn, tmp_path):
    rs.add(conn, _row("confirmed", "Tokyo", "2026-12-03T06:00:00+00:00"))
    rs.export_jsonl(conn, tmp_path / "r.jsonl")
    assert '"note"' not in (tmp_path / "r.jsonl").read_text()  # so old lines never change
    other = _empty_db()
    rs.import_jsonl(other, tmp_path / "r.jsonl")
    assert rs.all_locations(other)[0].note is None


def test_an_older_database_gains_the_note_column_and_keeps_its_rows():
    old = _empty_db()
    rs.add(old, _row("confirmed", "Tokyo", "2026-12-03T06:00:00+00:00"))
    old.execute("ALTER TABLE router_locations DROP COLUMN note")
    store._apply_schema(old)
    store._apply_schema(old)  # the second time it is already there
    assert [(r.city, r.note) for r in rs.all_locations(old)] == [("Tokyo", None)]


class _BeatenToIt(sqlite3.Connection):
    """Another process adds the column between this one's check and its ALTER."""

    def execute(self, sql, *args):
        if sql.startswith("ALTER TABLE router_locations ADD"):
            super().execute(sql)
        return super().execute(sql, *args)


def test_two_processes_adding_the_note_column_at_once_both_carry_on():
    old = sqlite3.connect(":memory:", factory=_BeatenToIt)
    old.row_factory = sqlite3.Row
    old.executescript(store._SCHEMA)
    old.execute("ALTER TABLE router_locations DROP COLUMN note")
    store._apply_schema(old)
    assert rs.add(old, _row("confirmed", "Tokyo", "2026-12-03T06:00:00+00:00")) is True
