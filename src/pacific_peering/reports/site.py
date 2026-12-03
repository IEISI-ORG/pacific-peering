"""Assemble the public website from the generated reports (owner, 2026-09-25).

Builds `site/dist/` for a Cloudflare Worker with static assets (`wrangler.jsonc`),
connected to the GitHub repo via Workers Builds, which runs this on every push (build command `python3 src/pacific_peering/reports/site.py`,
output directory `site/dist`), so the nightly/Wednesday report commits
republish the site with no deploy step or credentials here. Standard library
only, so it runs in Cloudflare's build image without installing the project.
- `index.html` is `outputs/reports/report.html`, with its two chart references
  (`../viz/*.svg`, relative to `outputs/reports/`) rewritten to `viz/*.svg`;
- `viz/` holds those SVGs;
- a few plain-text companion reports go under `reports/` for anyone who
  wants the raw tables;
- `scenic-routing.html` (served at `/scenic-routing`) is
  `outputs/reports/scenic_routing/latest.html`, when there is one, and each
  monthly edition is at `/scenic-routing/YYYY-MM` (owner, 2026-12-03);
- `robots.txt` and `sitemap.xml` for search engines and Google Search Console
  (owner, 2026-10-18): the report (lastmod = build date), and the scenic
  routing page once an edition has been published (lastmod = its date).
Nothing else from the repo is published: no data/, no findings database.
Fails loudly if the report references a chart or a scenic routing page that
isn't there, rather than publishing broken images or a dead link.
"""

from __future__ import annotations

import datetime
import json
import logging
import re
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)

REPORT_HTML = Path("outputs/reports/report.html")
VIZ_DIR = Path("outputs/viz")
DEFAULT_OUT_DIR = Path("site/dist")
TEXT_REPORTS = (
    "report.txt",
    "probe_gaps.txt",
    "rov_cloudflare.txt",
    "ipv6_fleet.txt",
    "offshore_check.txt",
)
SCENIC_ROUTING_PAGE = Path("scenic_routing/latest.html")  # under the reports directory, like the next one
SCENIC_ROUTING_HISTORY = Path("scenic_routing_history.jsonl")  # one line per published edition
_EDITION = re.compile(r"\d{4}-\d{2}\.html")
NOT_FOUND_HTML = (
    "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Not found -- Pacific Peering</title>"
    "</head><body><h1>Not found</h1><p>That page isn't part of this site. The report is at "
    "<a href=\"/\">the home page</a>.</p></body></html>\n"
)
_VIZ_REF = re.compile(r'(src|href)="\.\./viz/([^"]+)"')
SITE_URL = "https://pacific-peering.ieisi.org/"
SCENIC_ROUTING_URL = f"{SITE_URL}scenic-routing"
ROBOTS_TXT = f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n"
SITEMAP_XML = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    "{urls}"
    "</urlset>\n"
)
_SITEMAP_URL = "  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lastmod}</lastmod>\n  </url>\n"


def _copy_scenic_routing(reports_dir: Path, out_dir: Path) -> str | None:
    """Copy the map page and its editions; return the latest edition's date, or None before the first."""
    latest = reports_dir / SCENIC_ROUTING_PAGE
    if not latest.exists():
        return None
    shutil.copy2(latest, out_dir / "scenic-routing.html")
    editions = [p for p in sorted(latest.parent.iterdir()) if _EDITION.fullmatch(p.name)]
    if editions:
        (out_dir / "scenic-routing").mkdir()
    for edition in editions:
        shutil.copy2(edition, out_dir / "scenic-routing" / edition.name)
    history = reports_dir / SCENIC_ROUTING_HISTORY
    lines = [line for line in history.read_text().splitlines() if line.strip()] if history.exists() else []
    return json.loads(lines[-1])["built"] if lines else None


def build_site(out_dir: Path = DEFAULT_OUT_DIR, reports_dir: Path = REPORT_HTML.parent, viz_dir: Path = VIZ_DIR,
               build_date: datetime.date | None = None) -> Path:
    html = (reports_dir / REPORT_HTML.name).read_text()
    referenced = sorted(set(m.group(2) for m in _VIZ_REF.finditer(html)))
    missing = [name for name in referenced if not (viz_dir / name).exists()]
    if missing:
        raise FileNotFoundError(f"report.html references missing charts: {missing}")
    if f'"{SCENIC_ROUTING_URL}"' in html and not (reports_dir / SCENIC_ROUTING_PAGE).exists():
        raise FileNotFoundError(f"report.html links to the scenic routing page, but {SCENIC_ROUTING_PAGE} is missing")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "viz").mkdir(parents=True)
    (out_dir / "reports").mkdir()
    (out_dir / "index.html").write_text(_VIZ_REF.sub(r'\1="viz/\2"', html))
    (out_dir / "404.html").write_text(NOT_FOUND_HTML)  # served by wrangler.jsonc's "404-page" handling
    (out_dir / "robots.txt").write_text(ROBOTS_TXT)
    lastmod = (build_date or datetime.date.today()).isoformat()
    urls = _SITEMAP_URL.format(loc=SITE_URL, lastmod=lastmod)
    edition_date = _copy_scenic_routing(reports_dir, out_dir)
    if edition_date is not None:
        urls += _SITEMAP_URL.format(loc=SCENIC_ROUTING_URL, lastmod=edition_date)
    (out_dir / "sitemap.xml").write_text(SITEMAP_XML.format(urls=urls))
    for name in referenced:
        shutil.copy2(viz_dir / name, out_dir / "viz" / name)
    for name in TEXT_REPORTS:
        if (reports_dir / name).exists():
            shutil.copy2(reports_dir / name, out_dir / "reports" / name)
    logger.info("Built site in %s: index.html, %d chart(s), %d text report(s)",
                out_dir, len(referenced), len(list((out_dir / "reports").iterdir())))
    return out_dir


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    build_site()


if __name__ == "__main__":
    main()
