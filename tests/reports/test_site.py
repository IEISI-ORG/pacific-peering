"""Tests for the website build (reports/site.py)."""

from __future__ import annotations

import pytest

from pacific_peering.reports import site


def _inputs(tmp_path, html, charts=("as_graph.svg",)):
    reports, viz = tmp_path / "reports", tmp_path / "viz"
    reports.mkdir()
    viz.mkdir()
    (reports / "report.html").write_text(html)
    (reports / "report.txt").write_text("text report")
    for c in charts:
        (viz / c).write_text("<svg/>")
    return reports, viz


def test_build_rewrites_chart_paths_and_copies_assets(tmp_path):
    reports, viz = _inputs(tmp_path, '<img src="../viz/as_graph.svg"><a href="../viz/as_graph.svg">x</a>')
    out = site.build_site(tmp_path / "dist", reports, viz)

    html = (out / "index.html").read_text()
    assert '../viz/' not in html and 'src="viz/as_graph.svg"' in html
    assert (out / "viz" / "as_graph.svg").exists()
    assert (out / "reports" / "report.txt").exists()
    assert "Not found" in (out / "404.html").read_text()
    assert not (out / "reports" / "probe_gaps.txt").exists()  # absent inputs are skipped


def test_missing_chart_fails_instead_of_publishing_broken_images(tmp_path):
    reports, viz = _inputs(tmp_path, '<img src="../viz/missing.svg">', charts=())
    with pytest.raises(FileNotFoundError, match="missing.svg"):
        site.build_site(tmp_path / "dist", reports, viz)


def test_build_writes_robots_and_sitemap_for_search_engines(tmp_path):
    import datetime
    import xml.etree.ElementTree as ET

    reports, viz = _inputs(tmp_path, '<img src="../viz/as_graph.svg">')
    out = site.build_site(tmp_path / "dist", reports, viz, build_date=datetime.date(2026, 10, 18))

    robots = (out / "robots.txt").read_text().splitlines()
    assert "User-agent: *" in robots and "Allow: /" in robots
    assert "Sitemap: https://pacific-peering.ieisi.org/sitemap.xml" in robots

    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    root = ET.fromstring((out / "sitemap.xml").read_text())
    urls = root.findall(f"{ns}url")
    assert root.tag == f"{ns}urlset" and len(urls) == 1
    assert urls[0].findtext(f"{ns}loc") == "https://pacific-peering.ieisi.org/"
    assert urls[0].findtext(f"{ns}lastmod") == "2026-10-18"


def test_scenic_routing_page_is_published_at_its_own_address(tmp_path):
    # Owner, 2026-12-03: the tube map gets its own page, /scenic-routing (Cloudflare serves scenic-routing.html there).
    reports, viz = _inputs(tmp_path, '<img src="../viz/as_graph.svg">')
    (reports / "scenic_routing").mkdir()
    (reports / "scenic_routing" / "latest.html").write_text("<h1>Scenic routing</h1>")
    out = site.build_site(tmp_path / "dist", reports, viz)
    assert (out / "scenic-routing.html").read_text() == "<h1>Scenic routing</h1>"


def test_site_builds_without_a_scenic_routing_page(tmp_path):
    reports, viz = _inputs(tmp_path, '<img src="../viz/as_graph.svg">')
    out = site.build_site(tmp_path / "dist", reports, viz)
    assert not (out / "scenic-routing.html").exists()


_MAP_LINK = '<a href="https://pacific-peering.ieisi.org/scenic-routing">See it as a map</a>'


def _with_editions(reports, *months):
    folder = reports / "scenic_routing"
    folder.mkdir()
    for month in months:
        (folder / f"{month}.html").write_text(month)
    (folder / "latest.html").write_text(months[-1])
    (reports / "scenic_routing_history.jsonl").write_text(
        "".join(f'{{"month": "{m}", "built": "{m}-06"}}\n' for m in months))


def test_each_edition_keeps_its_own_address_and_the_map_is_in_the_sitemap(tmp_path):
    import datetime

    reports, viz = _inputs(tmp_path, _MAP_LINK)
    _with_editions(reports, "2026-12", "2027-01")
    (reports / "scenic_routing" / "notes.html").write_text("not an edition")
    out = site.build_site(tmp_path / "dist", reports, viz, build_date=datetime.date(2027, 1, 20))
    assert (out / "scenic-routing.html").read_text() == "2027-01"
    assert sorted(p.name for p in (out / "scenic-routing").iterdir()) == ["2026-12.html", "2027-01.html"]
    sitemap = (out / "sitemap.xml").read_text()
    assert "<loc>https://pacific-peering.ieisi.org/scenic-routing</loc>\n    <lastmod>2027-01-06</lastmod>" in sitemap
    assert sitemap.count("<url>") == 2


def test_a_link_to_a_missing_map_fails_the_build(tmp_path):
    reports, viz = _inputs(tmp_path, _MAP_LINK)
    with pytest.raises(FileNotFoundError, match="scenic_routing/latest.html"):
        site.build_site(tmp_path / "dist", reports, viz)


def test_the_link_the_site_checks_is_the_one_the_report_writes():
    from pacific_peering.reports import scenic_data
    assert site.SCENIC_ROUTING_URL == scenic_data.MAP_URL
    assert site.SCENIC_ROUTING_HISTORY.name == scenic_data.HISTORY_PATH.name
