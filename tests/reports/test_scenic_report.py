"""Scenic routing in the text and HTML reports: the section, and the tag on each entry."""

from __future__ import annotations

import sqlite3

from pacific_peering.analysis import store
from pacific_peering.reports import scenic_report as sr

from .test_scenic_data import SYD, TYO, US, record, summary


def _summary(tmp_path):
    return summary(tmp_path, record(1), record(2, reached=False), record(3, (SYD,)),
                   record(4, (TYO, SYD, US, SYD),
                          long_runs=["2026-11-20T15:00:00+00:00", "2026-12-03T01:00:00+00:00"]))


def test_text_section(tmp_path):
    text = "\n".join(sr.text_section(_summary(tmp_path), None))
    assert "Of 4 current detours, 3 make two or more stops" in text
    assert "US west coast > Sydney" in text and "23,600" in text
    assert "PF -> CK (AS10131): 4 STOPS" in text
    assert "Counted 3 December 2026" in text
    assert "reviewed label" in text
    assert "scenic-routing" not in text


def test_the_map_is_linked_once_an_edition_exists(tmp_path):
    s, edition = _summary(tmp_path), {"month": "2026-12"}
    assert sr.MAP_URL in "\n".join(sr.text_section(s, edition))
    assert f'href="{sr.MAP_URL}"' in sr.html_section(s, edition)
    assert sr.MAP_URL not in sr.html_section(s, None)


def test_html_section_and_tags(tmp_path):
    s = _summary(tmp_path)
    page = sr.html_section(s, None)
    assert "Findings: scenic routing" in page
    assert "US west coast &gt; Sydney" in page
    by_id = s.by_finding()
    assert 'class="stops stops-2"' in sr.html_tag(by_id[1]) and "2 STOPS" in sr.html_tag(by_id[1])
    assert "AT LEAST 2 STOPS" in sr.html_tag(by_id[2])
    assert sr.html_tag(by_id[3]) == ""
    assert 'class="stops stops-3"' in sr.html_tag(by_id[4])
    assert sr.html_tag(None) == ""


def test_without_a_count_the_sections_say_so():
    assert "haven't been counted" in "\n".join(sr.text_section(None, None))
    assert "haven't been counted" in sr.html_section(None, None).replace("&#x27;", "'")


def test_report_data_loads_the_count_and_the_edition():
    """build_report_data needs the whole project's data, so check the call, as test_aspa_citation does for wording."""
    import inspect

    from pacific_peering.reports import data
    source = inspect.getsource(data.build_report_data)
    assert "scenic=scenic_data.load_summary(" in source and "scenic_edition=scenic_data.latest_edition()" in source


def test_confirmed_detours_carry_their_finding_id():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(store._SCHEMA)
    fid = store.create_finding(
        conn, kind=store.KIND_CONFIRMED_DETOUR, source_cc="FM", source_asn=None, source_name=None, target_cc="WS",
        target_asn=150321, target_name="x", detour_ix_name="y", detour_hub="Sydney")
    assert [d.finding_id for d in store.load_confirmed_detours(conn)] == [fid]


def test_both_reports_tag_the_right_entry_and_build_without_a_count(tmp_path, monkeypatch):
    """Through the real renderers, on the smallest data each needs: the detour list and the summary."""
    from pacific_peering.reports import ascii_report, data, html_report

    class _Data:
        """Empty tuple for any list, zero for any number, except what is set."""

        def __init__(self, **values):
            self.__dict__.update(values)

        def __getattr__(self, name):
            hint = str(data.ReportData.__annotations__.get(name, "int"))
            return () if hint.startswith("tuple") else None if "None" in hint else "" if hint == "str" else 0

    detours = tuple(
        {"source_cc": "PF", "target_cc": "CK", "target_asn": 64500 + i, "detour_ix_name": "x", "detour_hub": "Sydney",
         "measurement_id": i, "ris_observation_count": 1, "note": "n", "finding_id": i} for i in (1, 3))
    leasing = data.LeasingSummary.__new__(data.LeasingSummary)
    for name in data.LeasingSummary.__annotations__:
        object.__setattr__(leasing, name, () if "tuple" in str(data.LeasingSummary.__annotations__[name]) else None)
    for scenic in (_summary(tmp_path), None):
        d = _Data(confirmed_detours=detours, scenic=scenic, scenic_edition=None, leasing=leasing)
        for text, start in ((ascii_report.render_ascii_report(d), "AS64501"),
                            (html_report.render_html_report(d, viz_dir=None), "AS64501")):
            assert "findings: scenic routing" in text.lower()
            assert ("Of 4 current detours" in text) == (scenic is not None)
            first, second = text.split(start, 1)[1].split("AS64503", 1)
            assert ("2 STOPS" in first) == (scenic is not None)
            assert "STOPS" not in second
