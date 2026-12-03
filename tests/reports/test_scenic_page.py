"""The scenic routing map page: what is drawn, what is listed, and what it says (reports/scenic_map, scenic_page)."""

from __future__ import annotations

import re
from datetime import date

from pacific_peering.reports import scenic_map as sm
from pacific_peering.reports import scenic_page as sp

from .test_scenic_data import SYD, TYO, US, record, summary

HK = "Hong Kong"
TWO_NIGHTS = ["2026-11-20T15:00:00+00:00", "2026-12-03T01:00:00+00:00"]
LONG = (TYO, SYD, US, SYD)


def rec(fid, cc, to, stops, **over):
    return record(fid, stops, source_cc=cc, target_cc=to, **over)


def page(tmp_path, *records, earlier=(), month="2026-12"):
    return sp.render_page(summary(tmp_path, *records), month, date(2026, 12, 3), earlier)


def branches(tmp_path, *records):
    """{line key: branches drawn} for these detours."""
    svg = sm.render_map(sm.layout(summary(tmp_path, *records)))
    return {m[1]: set(re.findall(r'data-b="([^"]+)"', m[2]))
            for m in re.finditer(r'<g class="ln" data-l="(\w+)" data-kind="route".*?>(.*?)</g>', svg)}


def test_a_line_draws_its_trunk_and_only_the_branches_used(tmp_path):
    assert branches(tmp_path, rec(1, "PF", "FJ", (US, SYD))) == {
        "red": {"Sydney-US", "Polynesia-US", "Melanesia-Sydney"}}
    assert branches(tmp_path, rec(1, "FM", "FJ", (TYO, SYD)), rec(2, "PF", "NR", (US, TYO))) == {
        "blue": {"Sydney-Tokyo", "Micronesia-Tokyo", "Melanesia-Sydney"},
        "green": {"Tokyo-US", "Polynesia-US", "Micronesia-Tokyo"}}


def test_every_region_and_hub_has_a_branch_to_draw():
    for region in ("Melanesia", "Polynesia", "Micronesia"):
        for hub in sm.HUBS.values():
            assert f"{region}-{hub}" in sm.BRANCHES


def test_a_line_without_detours_is_neither_drawn_nor_listed(tmp_path):
    text = page(tmp_path, rec(1, "PF", "FJ", (US, SYD)))
    assert "Australia – US line" in text
    assert "Australia – Japan line" not in text and 'data-l="blue"' not in text


def test_both_directions_are_one_line(tmp_path):
    text = page(tmp_path, *[rec(i, "PF", "FJ", (US, SYD)) for i in (1, 2, 3)], rec(4, "FJ", "PF", (SYD, US)))
    assert "3 via the US then Sydney, 1 via Sydney then the US" in text
    assert ">4 detours</text>" in text


def test_headline_is_the_most_common_order(tmp_path):
    assert "change in the US, then in Sydney</h1>" in page(tmp_path, rec(1, "PF", "FJ", (US, SYD)))
    assert "change in Tokyo, then in Sydney</h1>" in page(
        tmp_path, rec(1, "FM", "FJ", (TYO, SYD)), rec(2, "FM", "FJ", (TYO, SYD)), rec(3, "PF", "FJ", (US, SYD)))
    assert "change in Hong Kong, then in Sydney</h1>" in page(tmp_path, rec(1, "NR", "FJ", (HK, SYD)))


def test_no_multi_stop_detours_still_makes_a_page(tmp_path):
    text = page(tmp_path, rec(1, "PF", "FJ", (SYD,)))
    assert "<h1>" in text and "change in" not in text


def test_a_confirmed_long_path_is_drawn_dotted_and_listed(tmp_path):
    r = rec(1, "FM", "WS", LONG, long_runs=TWO_NIGHTS, target_asn=150321)
    assert branches(tmp_path, r) == {
        "ink": {"Micronesia-Tokyo", "Sydney-Tokyo", "Sydney-US", "Polynesia-Sydney"}}
    text = page(tmp_path, r)
    assert "stroke-dasharray" in text
    assert "Federated States of Micronesia to Samoa" in text and "Four stops" in text
    assert "Tokyo, Sydney, the US, then Sydney" in text
    assert "20 Nov 2026" in text and "3 Dec 2026" in text


def test_a_long_path_seen_on_one_night_is_only_in_the_notes(tmp_path):
    r = rec(1, "FM", "WS", (SYD, US, SYD), long_runs=["2026-11-20T15:00:00+00:00"])
    assert branches(tmp_path, r) == {}
    notes = page(tmp_path, r).split("Not on the map", 1)[1]
    assert "Sydney, the US, then Sydney" in notes and "one night" in notes


def test_at_most_two_long_paths_are_drawn(tmp_path):
    rs = [rec(i, "FM", "WS", LONG, long_runs=TWO_NIGHTS, target_asn=64500 + i) for i in (1, 2, 3)]
    assert set(branches(tmp_path, *rs)) == {"ink", "ink2"}
    notes = page(tmp_path, *rs).split("Not on the map", 1)[1]
    assert "AS64503" in notes and "AS64501" not in notes


def test_other_cities_go_in_the_notes(tmp_path):
    text = page(tmp_path, rec(1, "NR", "FJ", (HK, SYD)), rec(2, "PF", "FJ", (US, SYD)))
    notes = text.split("Not on the map", 1)[1]
    assert "Hong Kong, then Sydney: Nauru to Fiji" in notes
    assert "Not on the map" not in page(tmp_path, rec(2, "PF", "FJ", (US, SYD)))


def test_the_example_is_the_worst_ratio_that_reached(tmp_path):
    text = page(
        tmp_path,
        rec(1, "PF", "CK", (US, SYD), path_km=23650.0, direct_km=1140.0),
        rec(2, "NU", "WS", (US, SYD), path_km=24460.0, direct_km=611.0, reached=False),
        rec(3, "PF", "FJ", (US, SYD), path_km=23000.0, direct_km=3000.0))
    assert "French Polynesia to Cook Islands" in text and "23,600 km instead of 1,100" in text
    assert "Niue to Samoa" not in text
    assert 'href="https://atlas.ripe.net/measurements/1001/"' in text


def test_no_example_when_none_reached(tmp_path):
    assert "atlas.ripe.net/measurements" not in page(tmp_path, rec(1, "PF", "CK", (US, SYD), reached=False))


def test_dates_and_the_change_since_the_last_edition(tmp_path):
    r = rec(1, "PF", "FJ", (US, SYD))
    text = page(tmp_path, r)
    assert "December 2026 edition" in text and "3 December 2026" in text
    assert "previous" not in text.lower()
    later = page(tmp_path, r, earlier=[{"month": "2026-10", "total": 9, "multi": 9},
                                        {"month": "2026-11", "total": 180, "multi": 95}])
    assert "The November 2026 edition counted 95 of 180." in later


def test_the_page_is_self_contained_and_public(tmp_path):
    text = page(tmp_path, record(777163, (US, SYD)), rec(2, "FM", "WS", LONG, long_runs=TWO_NIGHTS))
    assert "777163" not in text.replace("778163", "")  # the finding number (1000 more is its measurement)
    assert "noindex" not in text and "Preview" not in text
    assert not re.search(r'<(script|img|iframe|link)[^>]+(src|href)=', text) and "@import" not in text
    assert "url(" not in text
    for link in re.findall(r'(?<!href=")https?://[^\s"<]+', text):
        assert "github.com" in link  # only the legal notice shows an address as text
    assert "Legal notice" in text and 'role="img"' in text and "aria-label=" in text


def test_names_are_escaped(tmp_path):
    assert "<b>" not in page(tmp_path, rec(1, "NR", "FJ", ("<b>X</b>", SYD)))


def test_a_long_paths_label_sits_on_a_branch_it_uses(tmp_path):
    # Tokyo, Sydney, Tokyo never touches the US, so its label can't be on the US side
    drawn = sm.layout(summary(tmp_path, rec(1, "FM", "WS", (TYO, SYD, TYO), long_runs=TWO_NIGHTS)))
    assert sm.plate_branch(drawn.long_paths[0]) == "Sydney-Tokyo"
    drawn = sm.layout(summary(tmp_path, rec(1, "FM", "WS", LONG, long_runs=TWO_NIGHTS)))
    assert sm.plate_branch(drawn.long_paths[0]) == "Sydney-US"


def test_minimums_say_at_least_wherever_the_count_appears(tmp_path):
    drawn = page(tmp_path, rec(1, "FM", "WS", LONG, long_runs=TWO_NIGHTS, reached=False))
    assert "At least four stops" in drawn and ">4+ stops</text>" in drawn and ">4 stops</text>" not in drawn
    once = page(tmp_path, rec(1, "FM", "WS", (SYD, US, SYD), reached=False))
    assert "at least" in once.split("Not on the map", 1)[1].split("</ul>", 1)[0]
    reached = page(tmp_path, rec(1, "FM", "WS", LONG, long_runs=TWO_NIGHTS))
    assert "at least" not in reached.lower()


def test_a_long_path_within_one_economy_has_no_distance(tmp_path):
    text = page(tmp_path, rec(1, "FJ", "FJ", LONG, long_runs=TWO_NIGHTS, path_km=None, direct_km=None))
    assert "Fiji to Fiji (AS10131). <a" in text and "- km" not in text


def test_every_edition_is_linked_newest_first(tmp_path):
    # Owner, 2026-12-03: "i want to keep archives of those maps"
    r = rec(1, "PF", "FJ", (US, SYD))
    first = page(tmp_path, r).split("<h2>Editions</h2>", 1)[1].split("</ul>", 1)[0]
    assert re.findall(r'href="([^"]+)">([^<]+)<', first) == [("/scenic-routing/2026-12", "December 2026")]
    later = page(tmp_path, r, month="2027-01", earlier=[{"month": m, "total": 2, "multi": 1} for m in ("2026-11", "2026-12")])
    listed = later.split("<h2>Editions</h2>", 1)[1].split("</ul>", 1)[0]
    assert re.findall(r'href="/scenic-routing/([^"]+)"', listed) == ["2027-01", "2026-12", "2026-11"]
    assert "1 of 2" in listed
