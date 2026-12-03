"""The report's "Findings: scenic routing" section and the stop tag on each detour, in text and HTML."""

from __future__ import annotations

import html

from pacific_peering.reports.scenic_data import MAP_URL, Detour, Summary, km_text, left_out_text, long_date_text

_NOT_COUNTED = "The stops on the confirmed detours haven't been counted yet."
_HUB_NOTE = (
    "A tag can end in a different city from the one its entry names. The entry names the reviewed label, the last "
    "city outside the region. The tag is the latest test that supported the detour. A newer test that left through a "
    "different last city waits for review and is in neither."
)
_METHOD = (
    "A stop is a place outside the region where a router on the path could be placed: by the exchange its address "
    "belongs to, by ping, or by its name. Neighbouring US west coast cities are one stop, Honolulu is not counted, and "
    "coming back to a place counts again. Routers that can't be placed can hide a stop, so every count is of the stops "
    "that could be seen. \"At least\" means the trace also ended before its target. Distances are straight lines "
    "through the stops, as medians."
)


def _intro(s: Summary) -> str:
    return (
        f"How many places around the Pacific rim the traffic visits on its way between two islands. Of {s.total} "
        f"current detours, {s.multi} make two or more stops and {s.one} make one. Counted "
        f"{long_date_text(s.built_at)}. {left_out_text(s)}"
    ).rstrip()


def _long_paths(s: Summary) -> list[Detour]:
    return [d for d in s.detours if d.count > 2]


def _route(d: Detour) -> str:
    r = d.record
    return f"{r.source_cc} -> {r.target_cc} (AS{r.target_asn})"


def text_section(s: Summary | None, edition: dict | None) -> list[str]:
    """The section's lines, without its heading."""
    if s is None:
        return [_NOT_COUNTED]
    lines = [_intro(s), ""]
    lines.append(f"{'Stops, in order':<42} {'Detours':>7} {'Reached':>7} {'Path km':>9} {'Direct':>8}")
    lines.append("-" * 78)
    for c in s.combinations():
        lines.append(f"{' > '.join(c.stops):<42} {c.detours:>7} {c.reached:>7} "
                     f"{km_text(c.path_km):>9} {km_text(c.direct_km):>8}")
    if _long_paths(s):
        lines += ["", "Three stops or more:"]
        lines += [f"  {_route(d)}: {d.tag()} [measurement {d.record.measurement_id}]" for d in _long_paths(s)]
    lines += ["", _METHOD, "", _HUB_NOTE]
    if edition is not None:
        lines += ["", f"Map, updated monthly: {MAP_URL}"]
    return lines


def html_tag(d: Detour | None) -> str:
    """The tag for one appendix entry: amber for two stops, red for a confirmed 3+, nothing for one."""
    tag = d.tag() if d is not None else None
    if d is None or tag is None:
        return ""
    return f'<div class="stops stops-{"3" if d.level == "3+" else "2"}">{html.escape(tag)}</div>'


def html_section(s: Summary | None, edition: dict | None) -> str:
    title = "<h2>Findings: scenic routing</h2>"
    if s is None:
        return f'{title}<p class="section-intro">{html.escape(_NOT_COUNTED)}</p>'
    rows = "".join(
        f"<tr><td>{html.escape(' > '.join(c.stops))}</td><td>{c.detours}</td><td>{c.reached}</td>"
        f"<td>{km_text(c.path_km)}</td><td>{km_text(c.direct_km)}</td></tr>"
        for c in s.combinations()
    )
    long_paths = "".join(
        f"<div><strong>{html.escape(_route(d))}</strong>, measurement {d.record.measurement_id}<br>{html_tag(d)}</div>"
        for d in _long_paths(s)
    )
    link = f'<p><a href="{MAP_URL}">See it as a map</a>, updated monthly.</p>' if edition is not None else ""
    return f"""{title}
    <p class="section-intro">{html.escape(_intro(s))}</p>
    <table>
        <thead><tr><th>Stops, in order</th><th>Detours</th><th>Reached target</th>
            <th>Typical path (km)</th><th>Direct (km)</th></tr></thead>
        <tbody>{rows}</tbody>
    </table>
    {f'<p>Three stops or more:</p>{long_paths}' if long_paths else ''}
    {link}
    <p class="section-intro">{html.escape(_METHOD)}</p>
    <p class="section-intro">{html.escape(_HUB_NOTE)}</p>"""
