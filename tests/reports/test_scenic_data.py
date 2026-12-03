"""Scenic routing summary: which detours count today, and what each is tagged (reports/scenic_data.py)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from pacific_peering.reports import scenic_data as sd

NOW = datetime(2026, 12, 3, 6, tzinfo=timezone.utc)
US, SYD, TYO = "US west coast", "Sydney", "Tokyo"


def record(fid=1, stops=(US, SYD), cities=None, run_at=None, reached=True, **over):
    ran = (run_at or NOW - timedelta(days=9)).isoformat()
    return {
        "finding_id": fid, "source_cc": "PF", "target_cc": "CK", "target_asn": 10131, "hub": "Sydney",
        "measurement_id": 1000 + fid, "run_at": ran, "stops": list(stops),
        "cities": list(cities if cities is not None else stops), "reached": reached,
        "path_km": 23650.0, "direct_km": 1140.0,
        "long_runs": [ran] if len(stops) > 2 else [], "contradicted_at": None, **over,
    }


def summary(tmp_path, *records, ids=None, now=NOW):
    path = tmp_path / "stops.json"
    path.write_text(json.dumps({"built_at": NOW.isoformat(), "records": list(records)}))
    return sd.load_summary(ids if ids is not None else [r["finding_id"] for r in records], now, path)


def test_totals_and_combinations(tmp_path):
    s = summary(tmp_path, record(1), record(2, reached=False), record(3, (SYD,)), record(4, (SYD, US)),
                record(5, (TYO, SYD, US, SYD)))
    assert (s.total, s.one, s.multi) == (5, 1, 4)
    first = s.combinations()[0]
    assert (first.stops, first.detours, first.reached) == ((US, SYD), 2, 1)
    assert (first.path_km, first.direct_km) == (23650.0, 1140.0)
    assert [c.stops for c in s.combinations()] == [(US, SYD), (SYD, US), (TYO, SYD, US, SYD)]  # no one-stop rows


def test_a_run_counts_for_45_times_24_hours(tmp_path):
    edge = NOW - timedelta(days=45)
    s = summary(tmp_path, record(1, run_at=edge), record(2, run_at=edge - timedelta(seconds=1)))
    assert [d.record.finding_id for d in s.detours] == [1]
    assert s.left_out == {"contradicted": 0, "old": 1, "unplaced": 0, "uncounted": 0}


def test_left_out_reasons(tmp_path):
    s = summary(tmp_path, record(1, contradicted_at="2026-11-30T15:00:00+00:00"), record(2, ()),
                record(3, run_at=NOW - timedelta(days=60), contradicted_at="2026-11-30T15:00:00+00:00"), ids=[1, 2, 3, 4])
    assert s.total == 0
    assert s.left_out == {"contradicted": 1, "old": 1, "unplaced": 1, "uncounted": 1}
    text = sd.left_out_text(s)
    assert text.startswith("4 of the 4 ")
    assert "1 not seen by a newer test" in text


def test_nothing_left_out_says_nothing(tmp_path):
    assert sd.left_out_text(summary(tmp_path, record(1))) == ""


def test_a_finding_retired_since_the_count_is_dropped(tmp_path):
    s = summary(tmp_path, record(1), record(2), ids=[2])
    assert [d.record.finding_id for d in s.detours] == [2]
    assert sum(s.left_out.values()) == 0


def test_three_stops_need_two_utc_dates_that_are_both_current(tmp_path):
    long = (SYD, US, SYD)
    one = record(1, long, long_runs=["2026-11-20T15:26:00+00:00", "2026-11-20T15:29:00+00:00"])
    two = record(2, long, long_runs=["2026-11-20T23:50:00+00:00", "2026-11-21T00:10:00+00:00"])
    expired = record(3, long, long_runs=["2026-10-01T15:00:00+00:00", "2026-11-20T15:00:00+00:00"])
    s = summary(tmp_path, one, two, expired)
    assert [(d.record.finding_id, d.confirmed) for d in s.detours] == [(1, False), (2, True), (3, False)]
    assert [d.level for d in s.detours] == ["2", "3+", "2"]  # one night uses the two-stop colour


def test_tags(tmp_path):
    day = datetime(2026, 11, 24, 15, tzinfo=timezone.utc)
    s = summary(
        tmp_path,
        record(1, cities=("Los Angeles/San Jose", SYD), run_at=day),
        record(2, cities=("(Honolulu)", "Los Angeles", TYO), stops=(US, TYO), run_at=day, reached=False),
        record(3, (SYD,), run_at=day),
        record(4, (SYD, US, SYD), run_at=day),
    )
    assert [d.tag() for d in s.detours] == [
        "2 STOPS: Los Angeles/San Jose > Sydney (24 Nov 2026)",
        "AT LEAST 2 STOPS: (Honolulu) > Los Angeles > Tokyo (24 Nov 2026)",
        None,
        "3 STOPS: Sydney > US west coast > Sydney (24 Nov 2026, seen on one night)",
    ]


def test_distances_skip_detours_within_one_economy(tmp_path):
    s = summary(tmp_path, record(1), record(2, path_km=None, direct_km=None))
    assert s.combinations()[0].path_km == 23650.0
    s = summary(tmp_path, record(2, path_km=None, direct_km=None))
    assert s.combinations()[0].path_km is None


@pytest.mark.parametrize("text", [None, "", "{", "[]", '{"built_at": "2026-12-03T00:00:00+00:00"}',
                                  '{"built_at": "2026-12-03T00:00:00+00:00", "records": [{"finding_id": 1}]}'])
def test_a_missing_or_broken_file_gives_no_summary(tmp_path, text):
    path = tmp_path / "stops.json"
    if text is not None:
        path.write_text(text)
    assert sd.load_summary([1], NOW, path) is None


def test_latest_edition_is_the_last_history_line(tmp_path):
    path = tmp_path / "history.jsonl"
    assert sd.latest_edition(path) is None
    path.write_text("")
    assert sd.latest_edition(path) is None
    path.write_text('{"month": "2026-12"}\n{"month": "2027-01"}\n')
    assert sd.latest_edition(path) == {"month": "2027-01"}


def test_a_blank_or_broken_history_line_does_not_stop_the_reports(tmp_path):
    path = tmp_path / "history.jsonl"
    path.write_text('{"month": "2026-12"}\n\n')
    assert sd.latest_edition(path) == {"month": "2026-12"}
    path.write_text('{"month": "2026-12"}\n{"mon')
    assert sd.latest_edition(path) is None


def test_distances_are_medians(tmp_path):
    s = summary(tmp_path, *[record(i, path_km=p, direct_km=d) for i, (p, d) in
                            enumerate([(10000.0, 1000.0), (12000.0, 5000.0), (90000.0, 2000.0)])])
    c = s.combinations()[0]
    assert (c.path_km, c.direct_km) == (12000.0, 2000.0)


def test_km_text():
    assert sd.km_text(23374.0) == "23,400"
    assert sd.km_text(None) == "-"
