"""HTML report renderer (Phase 1f).

Renders the exact same `ReportData` the ASCII report uses — per Phase
1f's spec, both formats come from one shared structure so they can't
disagree — as a single self-contained HTML file, with the Phase 1e
visualizations embedded alongside the tables (the ASCII report can't
show those; this is where the fuller picture belongs).
"""

from __future__ import annotations

import html
import re
import logging
from pathlib import Path

from pacific_peering.reports.data import FISHBOWL_EXPLANATION, ISSUES_URL, LEGAL_NOTICE, ReportData, build_report_data, subregions_served
from pacific_peering.reports.scenic_report import html_section as scenic_html_section
from pacific_peering.reports.scenic_report import html_tag as scenic_html_tag

logger = logging.getLogger(__name__)

DEFAULT_OUTPUT_PATH = Path("outputs/reports/report.html")

# Same tokens as the Phase 1e visualizations (dataviz skill's validated palette).
_INK = "#0b0b0b"
_MUTED = "#898781"
_SURFACE = "#fcfcfb"
_GOOD = "#0ca30c"
_CRITICAL = "#d03b3b"
_FEEDBACK = "#6b3fa0"  # purple: the bug-report notice, distinct from red detour cards
_WARNING = "#fab219"
_SUBREGION_COLOR = {"Melanesia": "#2a78d6", "Polynesia": "#eb6834", "Micronesia": "#1baf7a"}

_CSS = f"""
body {{ font-family: system-ui, -apple-system, "Segoe UI", sans-serif; background: {_SURFACE};
        color: {_INK}; margin: 0; padding: 24px; line-height: 1.5; }}
.wrap {{ max-width: 980px; margin: 0 auto; }}
h1 {{ font-size: 1.5rem; margin-bottom: 0.2em; }}
.meta {{ color: {_MUTED}; font-size: 0.85rem; margin-bottom: 1.5em; }}
h2 {{ font-size: 1.1rem; border-bottom: 1px solid #e1e0d9; padding-bottom: 0.3em;
      margin-top: 2em; }}
details.section-toggle {{ margin-top: 2em; }}
details.section-toggle > summary {{ font-size: 1.1rem; font-weight: 600; cursor: pointer;
      border-bottom: 1px solid #e1e0d9; padding-bottom: 0.3em; list-style: none; }}
details.section-toggle > summary::-webkit-details-marker {{ display: none; }}
details.section-toggle > summary::before {{ content: "▶ "; font-size: 0.8em; }}
details.section-toggle[open] > summary::before {{ content: "▼ "; }}
details.section-toggle > summary .count {{ font-weight: 400; color: {_MUTED}; }}
.headline-banner {{ background: #fdecec; border: 1px solid {_CRITICAL}; border-radius: 8px;
              padding: 14px 18px; margin: 1em 0; font-size: 1.05rem; }}
.headline-banner .value {{ font-weight: 700; color: {_CRITICAL}; }}
.stat-row {{ display: flex; flex-wrap: wrap; gap: 12px; margin: 1em 0; }}
.stat-tile {{ background: white; border: 1px solid #e1e0d9; border-radius: 8px;
              padding: 10px 16px; min-width: 140px; }}
.stat-tile .value {{ font-size: 1.4rem; font-weight: 600; }}
.stat-tile .label {{ font-size: 0.78rem; color: {_MUTED}; }}
.stat-tile.red-box {{ background: #fdecec; border-color: {_CRITICAL}; }}
.stat-tile.red-box .value {{ color: {_CRITICAL}; }}
table {{ border-collapse: collapse; width: 100%; font-size: 0.85rem; }}
th, td {{ text-align: left; padding: 5px 8px; border-bottom: 1px solid #e1e0d9; }}
th {{ color: {_MUTED}; font-weight: 600; font-size: 0.78rem; text-transform: uppercase; }}
table.leasing {{ table-layout: fixed; }}
table.leasing td {{ vertical-align: top; }}
table.leasing td.nowrap {{ white-space: nowrap; }}
table.leasing .marker {{ display: block; margin-bottom: 4px; }}
table.leasing .marker-kind {{ font-weight: 600; font-size: 0.72rem; text-transform: uppercase;
    letter-spacing: .3px; color: {_MUTED}; margin-right: 6px; }}
tr:hover {{ background: #f5f4f0; }}
.subregion-dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%;
                   margin-right: 6px; }}
.detour-card {{ border-left: 4px solid {_CRITICAL}; background: #fdf1f0; padding: 10px 14px;
                margin-bottom: 10px; border-radius: 4px; }}
.detour-card .headline {{ font-weight: 600; }}
.stops {{ display: inline-block; margin: 4px 0; padding: 1px 8px; border-radius: 4px; font-size: 0.8rem;
          font-weight: 600; color: {_INK}; background: {_WARNING}; }}
.stops-3 {{ color: white; background: {_CRITICAL}; }}
.detour-card .note {{ color: {_MUTED}; font-size: 0.85rem; margin-top: 4px; }}
.transit-card {{ border-left: 4px solid {_GOOD}; background: #f0faf0; padding: 10px 14px;
                margin-bottom: 10px; border-radius: 4px; }}
.transit-card .headline {{ font-weight: 600; }}
.transit-card .note {{ color: {_MUTED}; font-size: 0.85rem; margin-top: 4px; }}
.candidate-card {{ border-left: 4px solid {_WARNING}; background: #fef8e8; padding: 10px 14px;
                margin-bottom: 10px; border-radius: 4px; }}
.candidate-card .headline {{ font-weight: 600; }}
.candidate-card .note {{ color: {_MUTED}; font-size: 0.85rem; margin-top: 4px; }}
.issue-card {{ border-left: 4px solid {_MUTED}; background: #f4f4f2; padding: 10px 14px;
                margin-bottom: 10px; border-radius: 4px; }}
.issue-card .headline {{ font-weight: 600; }}
.issue-card .headline .count {{ font-weight: 400; color: {_MUTED}; font-size: 0.8rem; }}
.note summary {{ cursor: pointer; user-select: none; }}
.note summary:hover {{ color: {_INK}; }}
.note[open] summary {{ margin-bottom: 6px; }}
.bool-true {{ color: {_GOOD}; font-weight: 600; }}
.bool-false {{ color: {_CRITICAL}; }}
.section-intro {{ color: {_MUTED}; font-size: 0.88rem; margin: 0.4em 0 1em; max-width: 780px; }}
.callout {{ border-left: 4px solid {_WARNING}; background: #fef8e8; padding: 10px 14px;
            border-radius: 4px; margin: 1em 0; font-size: 0.88rem; }}
.feedback-box {{ border: 2px solid {_FEEDBACK}; background: #f3edfa; color: {_INK};
                 padding: 12px 16px; border-radius: 6px; margin: 1em 0 1.5em; font-size: 0.92rem; }}
.feedback-box strong {{ color: {_FEEDBACK}; }}
.feedback-box a {{ color: {_FEEDBACK}; font-weight: 600; }}
.viz-figure {{ margin: 1.5em 0; }}
.viz-figure img {{ max-width: 100%; border: 1px solid #e1e0d9; border-radius: 6px; }}
.viz-figure figcaption {{ color: {_MUTED}; font-size: 0.8rem; margin-top: 6px; }}
footer.about {{ margin-top: 2.5em; padding-top: 1em; border-top: 1px solid #e1e0d9;
                color: {_MUTED}; font-size: 0.82rem; line-height: 1.6; }}
footer.about h2 {{ border-bottom: none; margin-top: 0; font-size: 0.95rem; color: {_INK}; }}
"""


def _stat_tile(value: object, label: str) -> str:
    return (
        f'<div class="stat-tile"><div class="value">{html.escape(str(value))}</div>'
        f'<div class="label">{html.escape(label)}</div></div>'
    )


_NOTE_PREVIEW_LEN = 160


def _note_block(note: str) -> str:
    """Render a note as a collapsed `<details>` block with a short preview.

    Notes accumulate one paragraph per independent corroboration as a
    corridor gets re-tested from new vantage points — some now run to
    several thousand characters. Full text stays in the page (and in
    `report.txt`, unabridged) but collapsed by default via native
    HTML5 `<details>`, no JS required, so the page doesn't render as
    one continuous wall of text.
    """
    escaped = html.escape(note)
    preview = note.split(". ", 1)[0]
    if len(preview) > _NOTE_PREVIEW_LEN:
        preview = preview[:_NOTE_PREVIEW_LEN].rsplit(" ", 1)[0]
    preview_escaped = html.escape(preview)
    ellipsis = "…" if len(preview) < len(note) else ""
    return (
        f'<details class="note"><summary>{preview_escaped}{ellipsis}</summary>'
        f"{escaped}</details>"
    )


def _bool_cell(value: bool | str) -> str:
    if value is True:
        return '<span class="bool-true">in-fishbowl</span>'
    if value is False:
        return '<span class="bool-false">out-of-fishbowl</span>'
    return f"<span>{html.escape(str(value))}</span>"


def _rov_section_html(data: ReportData) -> str:
    """ROV enforcement, from the weekly Cloudflare test (reports/rov_data.py)."""
    rov = data.rov
    if rov is None:
        return "<h2>ROV enforcement</h2><p>(the weekly Cloudflare ROV test hasn't run yet)</p>"

    def counts(c: tuple[int, int, int] | None) -> str:
        return "&ndash;" if c is None else "{}/{}/{}".format(*c)

    rows = "".join(
        f"<tr><td>{html.escape(e.cc)}</td><td>{html.escape(e.name)}</td>"
        f"<td>{e.asns}</td><td>{e.probes}</td><td>{counts(e.v4)}</td><td>{counts(e.v6)}</td></tr>"
        for e in rov.economies
    )
    drops = "".join(
        f"<li>IPv{d.af[1]} &mdash; {f'AS{d.asn}' if d.asn is not None else 'before the first public hop'}: "
        f"{d.probes} probe(s)</li>"
        for d in rov.drop_points
    ) or "<li>(no probe's path filtered the invalid prefix)</li>"
    splits = "".join(
        f"<li>{html.escape(s.cc)} probe {html.escape(s.probe_id)} (IPv{s.af[1]}): valid via AS{s.valid_next}, "
        f"invalid via AS{s.invalid_next}</li>"
        for s in rov.splits
    )
    splits_html = (
        "<p>Valid and invalid traces left via different upstreams (a sign one of them drops the "
        f"invalid route):</p><ul>{splits}</ul>" if splits else ""
    )
    untested_html = (
        f"<p>Not testable (no connected probe): {html.escape(', '.join(rov.untested))}</p>" if rov.untested else ""
    )
    return f"""<h2>ROV enforcement (Cloudflare RPKI-invalid test, weekly)</h2>
    <p class="section-intro">
        Latest run <strong>{html.escape(rov.date)}</strong>. Every connected probe traces
        Cloudflare's RPKI-valid and RPKI-invalid test prefixes; where the valid one answers but
        the invalid one dies, something on that path drops invalid routes. Where ASPA above counts
        who has <em>published</em> route-security data, this shows whose paths actually
        <em>enforce</em> origin validation. A traceroute can't separate a network filtering from
        its upstream filtering, and Cloudflare is anycast, so a short path only speaks for the
        probe's own network. ASNs and Probes are the networks and probes tested in each economy;
        the IPv4/IPv6 counts are probes: filtered / not filtered / inconclusive.
    </p>
    <table>
        <thead><tr><th>CC</th><th>Name</th><th>ASNs</th><th>Probes</th><th>IPv4</th><th>IPv6</th></tr></thead>
        <tbody>{rows}</tbody>
    </table>
    {untested_html}
    <p>Where invalid traces died (last network reached; it or its upstream dropped the route):</p>
    <ul>{drops}</ul>
    {splits_html}
    <p class="section-intro">Measurements: {html.escape(str(rov.measurement_ids))}.
        Detail: <code>outputs/reports/rov_cloudflare.txt</code></p>"""


def render_html_report(data: ReportData, viz_dir: Path | None = Path("../viz")) -> str:
    """Render `data` as a single self-contained HTML page.

    Args:
        data: The shared report data structure.
        viz_dir: Relative path (from the report file's own location) to
            the Phase 1e visualization SVGs, or None to skip embedding
            them (e.g. if they haven't been generated yet).

    Returns:
        The full HTML document as a string.
    """
    stat_tiles = "".join(
        [
            _stat_tile(data.total_economies, "Economies in scope"),
            _stat_tile(data.total_asns, "ASNs in scope"),
            _stat_tile(data.asns_with_neighbors, "ASNs w/ RIS neighbor"),
            _stat_tile(data.asns_with_ixp, "ASNs w/ IXP membership"),
            _stat_tile(data.asns_with_facility, "ASNs w/ facility presence"),
            _stat_tile(
                f"{data.ixp_registry_in_fishbowl}/{data.ixp_registry_out_of_fishbowl}",
                "IXPs in/out of fishbowl",
            ),
        ]
    )

    transit_supplier_rows = "".join(
        f"""<tr>
            <td>AS{s['asn']}</td><td>{html.escape(s['name'])}</td>
            <td>{html.escape(', '.join(s['dependent_economies']) or '(none)')}</td>
            <td>{html.escape(', '.join(s['vantage_only_economies']) or '(none)')}</td>
            <td>{s['corroboration_count']}</td>
            <td>{'yes' if s['is_regional'] else 'no'}</td>
        </tr>"""
        for s in data.transit_suppliers[:8]
    ) or "<p>(none recorded yet)</p>"

    total_detours = len(data.confirmed_detours)
    subregion_of = {e.cc: e.subregion for e in data.economies}
    regional_hub_rows = "".join(
        f"""<tr>
            <td>{html.escape(h['economy_name'])} ({html.escape(h['economy_cc'])})</td>
            <td>{len(h['dependent_economies'])}</td>
            <td>{h['corroboration_count']}</td>
            <td>{html.escape(', '.join(subregions_served(subregion_of, h['dependent_economies'])))}</td>
            <td>{html.escape(', '.join(h['carriers']))}</td>
            <td>{html.escape(', '.join(h['dependent_economies']))}</td>
        </tr>"""
        for h in data.regional_hubs
    ) or "<p>(none recorded yet)</p>"

    external_hub_rows = "".join(
        f"""<tr>
            <td>{html.escape(h['name'])}</td>
            <td>{h['entry_count']}</td>
            <td>{h['entry_count'] / total_detours if total_detours else 0:.0%}</td>
            <td>{h['carrier_count']}</td>
            <td>{html.escape(', '.join(subregions_served(subregion_of, h['dependent_economies'])))}</td>
            <td>{html.escape(', '.join(h['dependent_economies']))}</td>
        </tr>"""
        for h in data.external_hubs
    ) or "<p>(none recorded yet)</p>"
    top3_hub_share = (
        sum(h["entry_count"] for h in data.external_hubs[:3]) / total_detours
        if total_detours
        else 0
    )

    satellite_rows = "".join(
        f"""<tr>
            <td>AS{s['asn']}</td><td>{html.escape(s['name'])}</td>
            <td>{html.escape(', '.join(subregions_served(subregion_of, set(s['ris_economies']) | set(s['traceroute_confirmed_economies']))))}</td>
            <td>{html.escape(', '.join(s['ris_economies']) or '(none)')}</td>
            <td>{html.escape(', '.join(s['traceroute_confirmed_economies']) or '(none)')}</td>
            <td>{html.escape(', '.join(s['traceroute_vantage_economies']) or '(none)')}</td>
        </tr>"""
        for s in data.satellite_pathways
    ) or "<p>(none recorded yet)</p>"
    satellite_narrative_items = "".join(
        f"<li>{html.escape(n)}</li>" for n in data.satellite_narrative
    )

    scenic = data.scenic.by_finding() if data.scenic is not None else {}
    detour_cards = "".join(
        f"""<div class="detour-card">
            <div class="headline">{html.escape(d['source_cc'])} -&gt; {html.escape(d['target_cc'])}
                (AS{d['target_asn']}): detours via {html.escape(d['detour_ix_name'])}
                ({html.escape(d['detour_hub'])})</div>
            {scenic_html_tag(scenic.get(d['finding_id']))}
            <div>RIS observation count: {d['ris_observation_count']}
                &middot; measurement {d['measurement_id']}</div>
            {_note_block(d['note'])}
        </div>"""
        for d in data.confirmed_detours
    ) or "<p>(none recorded yet)</p>"

    transit_cards = "".join(
        f"""<div class="transit-card">
            <div class="headline">AS{t['provider_asn']} ({html.escape(t['provider_name'])},
                {html.escape(t['provider_cc'])}) -&gt; AS{t['customer_asn']}
                ({html.escape(t['customer_name'])}, {html.escape(t['customer_cc'])})</div>
            <div>RIS observation count: {t['ris_observation_count']}
                &middot; measurement {t['measurement_id']}
                &middot; vantage point {html.escape(t['vantage_point_cc'])}</div>
            {_note_block(t['note'])}
        </div>"""
        for t in data.confirmed_local_transit
    ) or "<p>(none recorded yet)</p>"

    candidate_cards = "".join(
        f"""<div class="candidate-card">
            <div class="headline">AS{c['upstream_asn']} ({html.escape(c['upstream_name'])},
                {html.escape(c['upstream_cc'])}) -&gt; AS{c['target_asn']}
                ({html.escape(c['target_name'])}, {html.escape(c['target_cc'])})</div>
            <div>Traceroute agreement: {html.escape(c['probe_agreement'])}
                &middot; measurement {c['measurement_id']}
                &middot; vantage point {html.escape(c['vantage_point_cc'])}</div>
            {_note_block(c['note'])}
        </div>"""
        for c in data.candidate_peering
    ) or "<p>(none recorded yet)</p>"

    economy_rows = "".join(
        f"""<tr>
            <td><span class="subregion-dot" style="background:{_SUBREGION_COLOR[e.subregion]}">
                </span>{html.escape(e.cc)}</td>
            <td>{html.escape(e.name)}</td>
            <td>{html.escape(e.subregion)}</td>
            <td>{e.asn_count}</td><td>{e.asns_with_neighbors}</td>
            <td>{e.asns_with_ixp}</td><td>{e.asns_with_facility}</td>
        </tr>"""
        for e in data.economies
    )

    ixp_rows = "".join(
        f"""<tr>
            <td>{html.escape(ix.name)}</td><td>{html.escape(ix.city)}</td>
            <td>{html.escape(ix.country)}</td><td>{_bool_cell(ix.in_fishbowl)}</td>
            <td>{ix.member_count}</td>
            <td>{ix.verified_corridors}</td>
            <td>{html.escape(', '.join(ix.economies))}</td>
        </tr>"""
        for ix in data.ixps
    )

    pathway_coverage_rows = "".join(
        f"""<tr>
            <td>{html.escape(p.cc)}</td><td>{html.escape(p.name)}</td>
            <td>{html.escape(p.subregion)}</td>
            <td>{p.asn_count}</td><td>{p.listed_probes}</td><td>{p.active_probes}</td>
            <td>{p.untested_pathways}</td>
        </tr>"""
        for p in data.pathway_coverage
    )

    peeringdb_economy_rows = "".join(
        f"""<tr>
            <td>{html.escape(e.cc)}</td><td>{html.escape(e.name)}</td>
            <td>{e.asn_count}</td><td>{e.on_peeringdb}</td>
            <td>{e.with_facility}</td><td>{e.with_ixp}</td>
        </tr>"""
        for e in data.peeringdb_economies
        if e.on_peeringdb
    ) or "<p>(no in-scope ASN is on PeeringDB)</p>"

    data_quality_issue_blocks = "".join(
        f"""<div class="issue-card">
            <div class="headline">{html.escape(issue.title)}
                <span class="count">[{html.escape(issue.category_label)}]</span></div>
            {_note_block(issue.description)}
        </div>"""
        for issue in data.data_quality_issues
    ) or "<p>(none recorded yet)</p>"

    quarantine_blocks = "".join(
        f"""<div class="issue-card">
            <div class="headline">{html.escape(q.title)}
                <span class="count">[quarantined {html.escape(q.since)}]</span></div>
            {_note_block(q.note)}
            <p><strong>Release when:</strong> {html.escape(q.release_when)}</p>
            <p><strong>Findings held ({len(q.held_findings)}):</strong>
                {html.escape("; ".join(q.held_findings) or "none")}</p>
        </div>"""
        for q in data.quarantined
    ) or "<p>(none)</p>"

    issues_link = f'<a href="{html.escape(ISSUES_URL)}">{html.escape(ISSUES_URL)}</a>'
    legal_notice = "".join(
        f"<p><strong>{html.escape(heading)}.</strong> "
        f"{html.escape(text).replace(html.escape(ISSUES_URL), issues_link)}</p>"
        for heading, text in LEGAL_NOTICE
    )

    lease = data.leasing
    marker_kinds = {"broker": "Leasing broker", "registered_abroad": "Registered abroad",
                    "foreign_registry": "Foreign registry"}

    def _keep_together(text: str) -> str:
        # Non-breaking hyphens inside dates and maintainer handles (2026-10-01,
        # CIL1-MNT) so the narrow columns never split them across lines.
        return re.sub(r"(?<=\w)-(?=\w)", "\u2011", html.escape(text))

    def _marker(m: str) -> str:
        kind, _, detail = m.partition(": ")
        return (f'<span class="marker"><span class="marker-kind">{html.escape(marker_kinds.get(kind, kind))}</span>'
                f'{_keep_together(detail)}</span>')

    leasing_rows = "".join(
        f"""<tr>
            <td class="nowrap">AS{e.asn}</td><td class="nowrap">{html.escape(e.cc)}</td>
            <td class="nowrap"><code>{html.escape(e.prefix)}</code></td>
            <td>{"".join(_marker(m) for m in e.markers)}</td>
            <td>{_keep_together(e.verdict) if e.verdict else "<strong>Not yet reviewed</strong>"}</td>
        </tr>"""
        for e in lease.entries
    )
    if lease.run_at is None:
        leasing_block = "<p>(the leasing-marker check hasn't completed a full run yet)</p>"
    else:
        leasing_block = (
            f"<p>Latest full run {html.escape(lease.run_at[:10])}: {lease.prefixes_checked} prefixes checked; "
            f"{lease.geofeed_prefixes} publish a geofeed.</p>"
            + (f"<table class=\"leasing\"><colgroup><col style=\"width:9%\"><col style=\"width:4%\">"
               f"<col style=\"width:16%\"><col style=\"width:35%\"><col style=\"width:36%\"></colgroup>"
               f"<thead><tr><th>ASN</th><th>CC</th><th>Prefix</th><th>Markers</th><th>Verdict</th></tr></thead>"
               f"<tbody>{leasing_rows}</tbody></table>" if leasing_rows else "<p>(none flagged)</p>")
        )

    aspa_economy_rows = "".join(
        f"""<tr>
            <td>{html.escape(e.cc)}</td><td>{html.escape(e.name)}</td>
            <td>{e.asn_count}</td><td>{e.asns_with_aspa}</td>
            <td>{e.unique_upstream_in_fishbowl}</td>
            <td>{e.unique_upstream_out_of_fishbowl}</td>
        </tr>"""
        for e in data.aspa_economies
        if e.asns_with_aspa
    ) or "<p>(no in-scope ASN publishes an ASPA record yet)</p>"

    rov_html = _rov_section_html(data)
    misplaced_probe_rows = "".join(
        f"<tr><td>{html.escape(m.cc)}</td><td>{m.probe_id}</td><td>AS{m.asn}</td>"
        f"<td>{html.escape(m.status)}</td><td>{html.escape(m.reason)}</td></tr>"
        for m in data.misplaced_probes
    ) or '<tr><td colspan="5">(none)</td></tr>'

    ipv6_economy_rows = "".join(
        f"""<tr>
            <td>{html.escape(e.cc)}</td><td>{html.escape(e.name)}</td>
            <td>{e.asn_count}</td><td>{e.asns_with_ipv6}</td>
        </tr>"""
        for e in data.ipv6_economies
        if e.asns_with_ipv6
    ) or "<p>(no in-scope ASN has an RIS-observed IPv6 prefix yet)</p>"

    viz_html = ""
    if viz_dir is not None:
        viz_html = f"""
        <h2>Visualizations</h2>
        <figure class="viz-figure">
            <img src="{viz_dir}/geographic_detours.svg" alt="Geographic map of confirmed detours">
            <figcaption>Confirmed detours: solid red = actual traceroute-confirmed path,
                dashed = direct-line comparison.</figcaption>
        </figure>
        <figure class="viz-figure">
            <img src="{viz_dir}/as_graph.svg" alt="AS dependency graph">
            <figcaption>ASN dependency graph: green edges stay in-fishbowl,
                red edges leave it.</figcaption>
        </figure>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pacific Peering Report</title>
<style>{_CSS}</style>
</head>
<body>
<div class="wrap">
    <h1>Pacific Peering — Regional Routing Report</h1>
    <div class="meta">Generated {html.escape(data.generated_at)}</div>

    <div class="feedback-box"><strong>Found a bug?</strong> This report is generated
        automatically, and bugs very likely remain in both the code and the data. If
        something looks wrong (a path, a label, a number), please
        <a href="{ISSUES_URL}">open an issue on GitHub</a>.</div>

    <div class="headline-banner">
        <span class="value">{data.ixp_registry_out_of_fishbowl_share:.0%}</span>
        of the real peering points this region's own networks use sit
        <strong>outside</strong> the fish bowl
        ({data.ixp_registry_out_of_fishbowl} of
        {data.ixp_registry_in_fishbowl + data.ixp_registry_out_of_fishbowl})
    </div>

    <div class="stat-row">
        {_stat_tile(data.pathways_total, "Pathways found (total)")}
        {_stat_tile(data.pathways_internal, "Internal (never leave the fish bowl)")}
        <div class="stat-tile red-box"><div class="value">{data.pathways_external}</div>
            <div class="label">External / Leaves the region</div></div>
    </div>
    <p class="section-intro">Full corridor-by-corridor detail for all
        {data.pathways_total} pathways above is further down this report
        (Confirmed sub-optimal routes / Confirmed local transit / Candidate
        peering), collapsed by default so it doesn't dominate the page &mdash;
        click any of those section headings to expand.</p>

    <div class="stat-row">{stat_tiles}</div>

    <h2>Economies</h2>
    <table>
        <thead><tr><th>CC</th><th>Name</th><th>Subregion</th><th>ASNs</th>
            <th>w/ Neighbor</th><th>w/ IXP</th><th>w/ Facility</th></tr></thead>
        <tbody>{economy_rows}</tbody>
    </table>

    <h2>Findings: transit supplier concentration</h2>
    <p class="section-intro">Ranked by <strong>dependent</strong> economies
        &mdash; those whose own reachability this carrier was confirmed as
        the immediate upstream for &mdash; not by every economy a
        measurement happened to be fired from. <strong>Vantage-only</strong>
        economies merely tested a path through this carrier to reach a
        dependent economy elsewhere; they have no confirmed reliance on it
        themselves. This split exists because a single-island submarine-
        cable operator like SISCC was otherwise misreading as a broad
        regional concentration risk, when almost every economy in its count
        was just a vantage point testing a path to Solomon Islands. Counts
        confirmed, measured corridors only, not total internet exposure:
        most economies are likely multi-homed via paths this project
        hasn't measured. "Regional" marks a carrier itself based in an
        in-scope Pacific economy, rather than an external Tier-1.</p>
    <table>
        <thead><tr><th>ASN</th><th>Carrier</th><th>Dependent economies</th>
            <th>Vantage-only economies</th><th>Corrob.</th>
            <th>Regional</th></tr></thead>
        <tbody>{transit_supplier_rows}</tbody>
    </table>
    <div class="callout"><strong>AS9241 (FINTEL, Fiji)</strong> doesn't
        crack the table above by dependent-economy count (just Tuvalu),
        but is the starkest single-point-of-failure finding this project
        has confirmed: it's Tuvalu's <em>only</em> RIS-observed neighbor of
        consequence, reconfirmed by 8 independent vantage points across
        the region. Every measured path into Tuvalu &mdash; from every
        direction this project has tested &mdash; passes through one
        single carrier.</div>

    <h2>Findings: regional hub concentration</h2>
    <p class="section-intro">Which in-scope Pacific economies serve as a
        real transit waypoint for <strong>other</strong> in-scope
        economies, entirely inside the fishbowl &mdash; the mirror image
        of transit supplier concentration above, but for carriers based
        in the region rather than external Tier-1s. Built from
        <code>ConfirmedLocalTransit</code> entries where the provider and
        customer are different economies. "Corrob." sums each underlying
        relationship's own corroboration depth, so an economy serving two
        economies each reconfirmed many times outranks one serving two
        economies confirmed only once each.</p>
    <table>
        <thead><tr><th>Economy</th><th>Serves</th><th>Corrob.</th>
            <th>Subregions served</th><th>Carriers</th>
            <th>Which economies</th></tr></thead>
        <tbody>{regional_hub_rows}</tbody>
    </table>

    <h2>Findings: external hub concentration</h2>
    <p class="section-intro">The mirror image of the regional hubs above:
        the real external cities where confirmed detours physically leave
        the fishbowl. Every confirmed detour names one
        (<code>detour_hub</code>, set from actual hop evidence or a real
        IXP-LAN address match, never a carrier-level guess). Ranked by
        how many confirmed detours cross there. "Carriers" is how many
        distinct confirmed-upstream ASNs have been observed crossing at
        that city &mdash; a high count means a genuine shared crossroads,
        not one carrier's path repeated.</p>
    <table>
        <thead><tr><th>City</th><th>Entries</th><th>Share</th>
            <th>Carriers</th><th>Subregions reached</th>
            <th>Dependent economies</th></tr></thead>
        <tbody>{external_hub_rows}</tbody>
    </table>
    <div class="callout">Just the top 3 cities above account for
        <strong>{top3_hub_share:.0%}</strong> of every confirmed detour
        this project has recorded &mdash; almost the entire region's
        out-of-fishbowl traffic funnels through three physical places.</div>

    {scenic_html_section(data.scenic, data.scenic_edition)}

    <h2>Findings: satellite operator pathways</h2>
    <p class="section-intro">Which in-scope economies have a known
        relationship to a satellite operator, and how strong the evidence
        is. "RIS economies" is a real, BGP-observed neighbor relationship
        (this project's own fishbowl cache) that no traceroute has
        necessarily confirmed carries traffic; "traceroute-confirmed"
        means an Atlas traceroute has actually been observed transiting
        that operator's network.</p>
    <table>
        <thead><tr><th>ASN</th><th>Operator</th><th>Subregions reached</th>
            <th>RIS economies</th>
            <th>Traceroute-confirmed (served)</th>
            <th>Tested from (vantage points)</th></tr></thead>
        <tbody>{satellite_rows}</tbody>
    </table>
    <div class="callout"><strong>Per-operator evidence summary</strong>,
        computed fresh from the current finding dataclasses every
        regeneration &mdash; &ldquo;served&rdquo; means the economy's own
        reachability was confirmed to depend on this operator;
        &ldquo;vantage points&rdquo; just means a traceroute was fired
        from there, which is a measure of testing breadth, not reach:
        <ul>{satellite_narrative_items}</ul>
    </div>

    <details class="section-toggle">
        <summary>Confirmed sub-optimal routes (RIS + Atlas both agree)
            <span class="count">({len(data.confirmed_detours)})</span></summary>
        {detour_cards}
    </details>

    <details class="section-toggle">
        <summary>Confirmed local transit (RIS + Atlas both agree, stays in-fishbowl)
            <span class="count">({len(data.confirmed_local_transit)})</span></summary>
        {transit_cards}
    </details>

    <details class="section-toggle">
        <summary>Candidate peering (strong traceroute signal, RIS disagrees &mdash; unconfirmed)
            <span class="count">({len(data.candidate_peering)})</span></summary>
        {candidate_cards}
    </details>

    <h2>PeeringDB data quality</h2>
    <p class="section-intro">
        <strong>{data.peeringdb_asns_on_pdb} of {data.total_asns}</strong> in-scope ASNs have a
        PeeringDB <code>net</code> record at all. "Zero facilities"/"zero IXP memberships"
        elsewhere in this report can mean either of two very different things: this ASN was
        never on PeeringDB to begin with, or it <em>is</em> registered and simply declared
        nothing. The two columns below are counted against ASNs that are on PeeringDB, not
        against every in-scope ASN, so they show the real gap rather than re-blending the two.
    </p>
    <table>
        <thead><tr><th>CC</th><th>Name</th><th>ASNs</th><th>On PeeringDB</th>
            <th>w/ Facility</th><th>w/ IXP</th></tr></thead>
        <tbody>{peeringdb_economy_rows}</tbody>
    </table>
    <div class="callout"><strong>AS12684 (SES Astra)</strong> and
        <strong>AS3549</strong> (the former Global Crossing backbone ASN) are both real,
        traceroute-confirmed carriers this project has on record with zero PeeringDB
        facilities &mdash; PeeringDB's own coverage gap, not a measurement gap here.</div>
    <!-- TODO: PeeringDB net-record `updated` staleness (a registered-but-
         abandoned org is weaker evidence than a maintained one) -- deferred,
         not in this pass. -->

    <h2>ASPA progress (draft-ietf-sidrops-aspa-profile, upstream-authorization adoption)</h2>
    <p class="section-intro">
        <strong>{data.aspa_asns_with_record} of {data.total_asns}</strong> in-scope ASNs
        now publish an ASPA record ({data.aspa_global_total_records} total across the
        whole internet, per Cloudflare Radar). Adoption is still early &mdash; absence
        means "not published yet," not "no real upstream." Per economy: how many of its
        own ASNs publish a record, and the distinct upstream ASNs those records declare,
        split by whether the declared provider is itself an in-scope Pacific ASN or an
        external carrier.
    </p>
    <table>
        <thead><tr><th>CC</th><th>Name</th><th>ASNs</th><th>w/ ASPA</th>
            <th>Upstream (in-fishbowl)</th><th>Upstream (external)</th></tr></thead>
        <tbody>{aspa_economy_rows}</tbody>
    </table>
    <!-- TODO: once enough ASPA-confirmed findings exist, add a "certified
         supply" marker to the Confirmed Local Transit / Candidate Peering
         sections above so an ASPA-backed confirmation is visually
         distinguishable from a RIS-agreement-only one (see
         store.mark_aspa_checked's aspa_confirmed field, already tracked). -->

    {rov_html}

    <h2>IPv6 coverage</h2>
    <p class="section-intro">
        Adoption signal only &mdash; this project deliberately isn't testing IPv6 corridors
        yet, queued until adoption has advanced further.
        <strong>{data.ipv6_asns_with_routes} of {data.total_asns}</strong> in-scope ASNs
        have at least one RIS-observed IPv6-originated prefix.
        <strong>{data.ipv6_probes_working} of {data.ipv6_probes_total}</strong> connected
        Atlas probes work over IPv6 ({data.ipv6_probes_capable_not_working} more are
        IPv6-capable but tagged as not working).
    </p>
    <table>
        <thead><tr><th>CC</th><th>Name</th><th>ASNs</th><th>w/ IPv6</th></tr></thead>
        <tbody>{ipv6_economy_rows}</tbody>
    </table>
    <!-- TODO: IPv6 corridor testing (traceroute/RIS validation over v6) --
         deliberately deferred per the project owner until adoption advances
         further. Revisit once the ASN/probe counts above look meaningfully
         higher.

         Starlink-specific note (project owner, 2026-09-23): AS14593 is
         IPv6-first internally -- the CGNAT hops seen on every IPv4 Starlink
         traceroute mined so far (100.64.0.0/10 dishy/router/gateway
         addresses; see task_plan.md's 2026-09-23 Guam backhaul-mining
         entry) are an IPv4-only NAT artifact, not Starlink's real internal
         path. atlas/client.py::create_traceroute_measurement takes af
         (default 4) since 2026-09-24, but corridor testing still fires
         IPv4 only; the DNS-anchor follow-up below is done for both
         families (atlas/starlink_anchors.py, --af 6). Once IPv6 corridor
         testing starts, Starlink corridors
         specifically need an af=6 traceroute to see past the CGNAT layer
         and observe the actual native routing.

         Follow-up (owner, 2026-09-23): once af=6 support exists, trace
         every Starlink-hosted probe (atlas.smoketest.run_probe_sourced_
         traceroute) to well-known public DNS anchors -- 1.1.1.1/8.8.8.8
         already queued for IPv4 now (see task_plan.md), 2606:4700:4700::
         1111/2001:4860:4860::8888 for IPv6 then -- rather than only
         in-scope ASN targets. A guaranteed-responsive destination
         separates "this probe's traceroute doesn't work" from "this
         specific path is genuinely dark", which the KI dead end (both
         hosted probes silent inside Starlink's own CGNAT space toward
         AS154100) couldn't distinguish on its own. -->

    {viz_html}

    <h2>IXPs</h2>
    <p class="section-intro">"Verified" is how many distinct findings are actually confirmed
        to cross this exchange's fabric, in- or out-of-fishbowl: a genuine local-peering hop
        for an in-fishbowl exchange (a resolved hop inside its registered LAN prefix), or the
        confirmed international hub for an out-of-fishbowl one. A real corridor reaching this
        exchange's own member ASNs via some other path doesn't count -- only a traceroute hop
        actually confirmed to touch the fabric itself does.</p>
    <table>
        <thead><tr><th>Name</th><th>City</th><th>CC</th><th>Region</th>
            <th>Members</th><th>Verified</th><th>Economies</th></tr></thead>
        <tbody>{ixp_rows}</tbody>
    </table>

    <h2>Pathway coverage</h2>
    <p class="section-intro">How many Atlas probes this economy's own ASNs have ever had
        registered ("Listed", any status) versus currently Connected ("Active" &mdash; zero
        means it can never be a traceroute source right now, only ever reached as a target),
        and how many of the other 19 in-scope economies still have zero finding connecting
        to it. A Listed count above Active is a gap worth closing either way &mdash; a stale
        Atlas registration to clean up, or a real host that could be brought back online
        &mdash; see the pathway counts at the top of this report for the region-wide totals
        this is derived from.</p>
    <table>
        <thead><tr><th>CC</th><th>Name</th><th>Subregion</th><th>ASNs</th>
            <th>Listed probes</th><th>Active probes</th><th>Untested pathways</th></tr></thead>
        <tbody>{pathway_coverage_rows}</tbody>
    </table>

    <h2>Appendix: Low data quality issues
        <span class="count">({len(data.data_quality_issues)} known, resolved)</span></h2>
    <p class="section-intro">Known problems in this project's underlying sources
        (APNIC delegation, PeeringDB, ASPA, etc.) that have already been found,
        verified, and corrected for elsewhere in the pipeline &mdash; kept visible
        here rather than left implicit, so the counts and tables earlier in this
        report can be trusted without re-deriving why they exclude what they
        exclude.</p>
    {data_quality_issue_blocks}

    <h2>Appendix: Quarantined ASNs and findings
        <span class="count">({len(data.quarantined)} &mdash; no proof of routing yet)</span></h2>
    <p class="section-intro">In-scope ASNs whose routing hasn't been proven either way: every
        test so far goes dark before reaching their space. They stay in scope but aren't tested,
        and their findings are held out of every count and map in this report until the evidence
        settles it. Single findings whose evidence doesn't support the recorded path are held the
        same way, without touching their ASNs' other findings.</p>
    {quarantine_blocks}

    <h2>Appendix: Leased and foreign-registered address space
        <span class="count">({len(lease.entries)} prefixes)</span></h2>
    <p class="section-intro">Prefixes announced by in-scope ASNs whose WHOIS shows an IPv4 leasing
        broker, a registration country outside the economy, or a non-APNIC registry (ARIN is expected
        for US-associated economies). Leased space is used wherever the lessee is, so each is a lead for
        offshore hosting; reviewed ones carry the latency verdict. From the monthly leasing-marker
        check (<code>discovery/leasing_check.py</code>).</p>
    {leasing_block}

    <h2>Appendix: Probes not placed optimally for regional testing
        <span class="count">({len(data.misplaced_probes)})</span></h2>
    <p class="section-intro">Connected (or recently disconnected) in-scope Atlas probes whose
        network or location makes them a poor stand-in for local-carrier routing, and why. Built
        from what the pipeline already acts on: the corridor-candidacy exclusions, the proxy list
        and the probe geo-audit.</p>
    <table>
        <thead><tr><th>CC</th><th>Probe</th><th>ASN</th><th>Status</th><th>Why</th></tr></thead>
        <tbody>{misplaced_probe_rows}</tbody>
    </table>

    <footer class="about">
        <h2>About this project</h2>
        <p>{html.escape(FISHBOWL_EXPLANATION)}</p>
        <h2>Legal notice</h2>
        {legal_notice}
    </footer>
</div>
</body>
</html>
"""


def write_html_report(
    output_path: Path = DEFAULT_OUTPUT_PATH, viz_dir: Path | None = Path("../viz")
) -> Path:
    """Build report data, render it, and write it to `output_path`.

    Returns:
        The path the report was written to.
    """
    data = build_report_data()
    text = render_html_report(data, viz_dir=viz_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text)
    logger.info("Wrote HTML report to %s", output_path)
    return output_path


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    write_html_report()


if __name__ == "__main__":
    main()
