"""Monthly editions of the scenic routing page: when one is built, refused or replaced (reports/scenic_routing.py)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from pacific_peering.reports import scenic_routing as sr

from .test_scenic_data import SYD, US, record, summary

SUNDAY = datetime(2026, 12, 5, 15, tzinfo=timezone.utc)  # 01:00 on Sunday 6 December in Brisbane


@pytest.fixture
def desk(tmp_path):
    """A reports directory and a way to publish into it, with `detours` two-stop detours counted."""

    class Desk:
        reports = tmp_path / "reports"
        escalations = tmp_path / "escalations.md"
        history = tmp_path / "reports" / "scenic_routing_history.jsonl"
        counted = 0

        def publish(self, now=SUNDAY, detours=4, **options):
            def count(when):
                self.counted += 1
                return summary(tmp_path, *[record(i, (US, SYD), run_at=when - timedelta(days=2))
                                           for i in range(detours)], now=when)
            return sr.publish(now, count, self.reports, self.escalations, **options)

        def lines(self):
            return [json.loads(x) for x in self.history.read_text().splitlines()] if self.history.exists() else []

        def page(self, name):
            return (self.reports / "scenic_routing" / name).read_text()

    d = Desk()
    d.reports.mkdir()
    d.escalations.write_text("# Escalations\n")
    return d


def test_the_month_is_brisbanes():
    assert sr.edition_month(datetime(2027, 1, 31, 13, 59, tzinfo=timezone.utc)) == "2027-01"
    assert sr.edition_month(datetime(2027, 1, 31, 14, 30, tzinfo=timezone.utc)) == "2027-02"


def test_the_first_sunday_builds_the_edition(desk):
    path = desk.publish()
    assert path == desk.reports / "scenic_routing" / "2026-12.html"
    assert desk.page("latest.html") == desk.page("2026-12.html")
    assert "built 6 December 2026" in desk.page("latest.html")  # the Brisbane date
    assert desk.lines() == [{"month": "2026-12", "built": "2026-12-06", "total": 4, "one": 0, "multi": 4,
                             "combinations": {"US west coast > Sydney": 4}}]


def test_a_month_already_built_does_nothing(desk):
    desk.publish()
    before = desk.page("latest.html")
    assert desk.publish(SUNDAY + timedelta(days=7), detours=9) is None
    assert desk.counted == 1 and desk.page("latest.html") == before and len(desk.lines()) == 1


def test_a_page_without_a_history_line_is_built_again(desk):
    (desk.reports / "scenic_routing").mkdir()
    (desk.reports / "scenic_routing" / "2026-12.html").write_text("half built")
    assert desk.publish() is not None
    assert desk.page("2026-12.html") != "half built"


def test_the_history_line_is_written_last(desk, monkeypatch):
    write = sr.write_atomically

    def fail_on_latest(path, text):
        if path.name == "latest.html":
            raise OSError("disk full")
        write(path, text)

    monkeypatch.setattr(sr, "write_atomically", fail_on_latest)
    with pytest.raises(OSError):
        desk.publish()
    assert desk.lines() == []


def test_the_next_month_names_the_previous_edition(desk):
    desk.publish()
    december = desk.page("2026-12.html")
    desk.publish(datetime(2027, 1, 2, 15, tzinfo=timezone.utc), detours=5)
    assert [x["month"] for x in desk.lines()] == ["2026-12", "2027-01"]
    assert "The December 2026 edition counted 4 of 4." in desk.page("latest.html")
    assert desk.page("2026-12.html") == december
    assert 'href="/scenic-routing/2026-12"' in desk.page("latest.html")


def test_rebuild_replaces_this_months_edition_and_its_line(desk):
    desk.publish()
    desk.publish(detours=6, rebuild=True)
    assert [x["total"] for x in desk.lines()] == [6]
    assert "edition counted" not in desk.page("latest.html")  # not compared with the edition it replaces


def test_fewer_than_half_of_the_last_edition_is_refused_and_escalated_once(desk):
    desk.publish(detours=10)
    december = desk.page("latest.html")
    january = datetime(2027, 1, 2, 15, tzinfo=timezone.utc)
    assert desk.publish(january, detours=4) is None
    assert desk.publish(january + timedelta(days=7), detours=4) is None
    assert desk.page("latest.html") == december and len(desk.lines()) == 1
    text = desk.escalations.read_text()
    assert text.count("## Scenic routing 2027-01") == 1 and "4 detours" in text and "10" in text
    assert desk.publish(january, detours=4, force=True) is not None


def test_exactly_half_is_published(desk):
    desk.publish(detours=10)
    assert desk.publish(datetime(2027, 1, 2, 15, tzinfo=timezone.utc), detours=5) is not None


def test_nothing_counted_is_an_error_and_publishes_nothing(desk):
    with pytest.raises(RuntimeError):
        desk.publish(detours=0)
    with pytest.raises(RuntimeError):
        sr.publish(SUNDAY, lambda now: None, desk.reports, desk.escalations)
    assert not (desk.reports / "scenic_routing").exists()


def test_the_stops_are_recounted_before_an_edition(monkeypatch):
    calls = []
    monkeypatch.setattr(sr.detour_stops, "refresh", lambda now: calls.append(("refresh", now)))
    monkeypatch.setattr(sr, "load_summary", lambda ids, now: calls.append(("load", now)))
    sr._count_now(SUNDAY)
    assert calls == [("refresh", SUNDAY), ("load", SUNDAY)]


def test_preview_writes_only_the_page(desk, tmp_path):
    out = tmp_path / "look"
    path = sr.preview(SUNDAY, lambda now: summary(tmp_path, record(1)), desk.reports, out)
    assert path == out / "2026-12.html" and path.exists()
    assert list(desk.reports.iterdir()) == []
