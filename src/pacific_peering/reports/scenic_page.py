"""The scenic routing page: the tube map, its key, the notes and the method, as one self-contained HTML file.

No outside requests, and it works without JavaScript, which only highlights a
line. Internal finding numbers are never shown: an example is named by its
economies and target ASN, with a link to its public RIPE Atlas measurement.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime, timezone
from html import escape

from pacific_peering.analysis.detour_stops import MAX_RUN_AGE, US_WEST, is_current
from pacific_peering.discovery.economies import ECONOMIES_BY_CC
from pacific_peering.reports.data import ISSUES_URL, LEGAL_NOTICE
from pacific_peering.reports.scenic_data import Combination, Detour, Summary, date_text, km_text, left_out_text
from pacific_peering.reports.scenic_map import Layout, Line, LongPath, detours_text, layout, render_map

_CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#101214);--fg:light-dark(#14171a,#f3f4f5);--soft:light-dark(#565d64,#aab1b8);--mute:light-dark(#b3b9bf,#4d555c);--red:light-dark(#d4232b,#f0525a);--blue:light-dark(#0b5cad,#4f9fea);--green:light-dark(#00784a,#31b581);--ink:light-dark(#14171a,#f3f4f5);--ink2:light-dark(#6b3fa0,#b995e6);--on:light-dark(#fff,#101214)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1120px;margin:auto;padding:clamp(20px,4vw,44px) max(4vw,16px)}h1{font-size:clamp(30px,4.6vw,46px);line-height:1.07;font-weight:800;margin:0 0 10px;max-width:22ch;text-wrap:balance}
a{color:var(--blue)}.kick{font-weight:700;margin:0 0 6px}.soft{color:var(--soft)}h2{font-size:20px;margin:30px 0 8px}footer{margin-top:34px;padding-top:14px;border-top:1px solid var(--mute);color:var(--soft);font-size:14px}p,li{max-width:68ch}p{margin:0 0 14px}
.scroll{overflow-x:auto}.scroll:focus-visible,button:focus-visible{outline:3px solid var(--blue);outline-offset:3px}svg{display:block;width:100%;min-width:640px;height:auto;font-family:inherit}
svg .ln,tr.ln{transition:opacity .2s}.pick .ln:not(.on){opacity:.13}.pick tr.ln:not(.on){opacity:.5}
table{border-collapse:collapse;width:100%;margin:18px 0}th,td{text-align:left;vertical-align:top;padding:10px 14px 10px 0;border-top:1px solid var(--mute)}th{font-weight:600;color:var(--soft);border:0}td.n{text-align:right;font-weight:800;font-size:22px;line-height:1.2}th.n{text-align:right}
button{font:inherit;font-weight:700;color:inherit;background:none;border:0;padding:0;min-height:44px;margin:-10px 0;text-align:left;white-space:nowrap;display:flex;align-items:center;gap:10px}.js button{cursor:pointer}button i{flex:none;width:26px;border-top:9px solid;border-radius:5px}button i.ink,button i.ink2{border-top-width:6px;border-radius:0}button i.ink{border-top-style:dotted}button i.ink2{border-top-style:dashed}
@media(max-width:600px){thead{display:none}tr{display:grid;grid-template-columns:1fr auto;border-top:1px solid var(--mute);padding:8px 0}td{border:0;padding:3px 0}td:nth-child(n+3){grid-column:1/-1}}
@media(prefers-reduced-motion:reduce){.ln{transition:none!important}}
"""
_SCRIPT = """
const m=document.getElementById("m");m.classList.add("js");const h=document.getElementById("pick");if(h)h.textContent="Line (select to highlight)";let cur=null;
for(const b of m.querySelectorAll("button"))b.addEventListener("click",()=>{cur=cur===b.dataset.k?null:b.dataset.k;m.classList.toggle("pick",!!cur);
for(const e of m.querySelectorAll(".ln"))e.classList.toggle("on",e.dataset.l===cur);for(const x of m.querySelectorAll("button"))x.setAttribute("aria-pressed",x.dataset.k===cur)})
"""
_NUMBERS = ("No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")
_NAMED_PER_NOTE = 3


def _place(stop: str) -> str:
    return "the US" if stop == US_WEST else stop


def _in_order(stops: tuple[str, ...]) -> str:
    """"Tokyo, Sydney, the US, then Sydney"."""
    *first, last = (_place(s) for s in stops)
    return f"{', '.join(first)}, then {last}"


def _economy(cc: str) -> str:
    name, _, rest = ECONOMIES_BY_CC[cc].name.partition(", ")
    return f"{rest} {name}" if rest else name


def _journey(d: Detour) -> str:
    r = d.record
    return f"{_economy(r.source_cc)} to {_economy(r.target_cc)} (AS{r.target_asn})"


def _trace(d: Detour) -> str:
    return f'<a href="https://atlas.ripe.net/measurements/{d.record.measurement_id}/">Trace</a>'


def _distance(path_km: float | None, direct_km: float | None) -> str:
    return "-" if path_km is None else f"about {km_text(path_km)} km for a {km_text(direct_km)} km trip"


def _instead(d: Detour) -> str:
    if d.record.path_km is None:  # source and target in one economy
        return f"{escape(_journey(d))}. {_trace(d)}"
    return (f"{escape(_journey(d))}: {km_text(d.record.path_km)} km instead of {km_text(d.record.direct_km)}. "
            f"{_trace(d)}")


def _example(line: Line) -> str:
    """The longest way round, relative to the direct distance, among the traces that reached their target."""
    reached = [(d.record.path_km / d.record.direct_km, d) for d in line.detours
               if d.record.reached and d.record.path_km and d.record.direct_km]
    return _instead(max(reached, key=lambda pair: pair[0])[1]) if reached else "No trace reached its target"


def _row(key: str, name: str, count: int, order: str, distance: str, example: str) -> str:
    return (f'<tr class="ln" data-l="{key}"><td><button type="button" data-k="{key}" aria-pressed="false">'
            f'<i class="{key}" style="border-color:var(--{key})"></i>{name}</button></td><td class="n">{count}</td>'
            f"<td>{order}</td><td>{distance}</td><td>{example}</td></tr>")


def _line_row(line: Line) -> str:
    order = ", ".join(f"{c.detours} via {_place(c.stops[0])} then {_place(c.stops[1])}" for c in line.orders)
    return _row(line.key, line.name, line.total.detours, order,
                _distance(line.total.path_km, line.total.direct_km), _example(line))


def _nights(d: Detour, now: datetime) -> str:
    """The UTC dates of the current runs that showed three stops or more."""
    runs = sorted(datetime.fromisoformat(r).astimezone(timezone.utc) for r in d.record.long_runs if is_current(r, now))
    return " and ".join(dict.fromkeys(date_text(r) for r in runs))


def _stops_name(d: Detour) -> str:
    """"Four stops", or "At least four stops" when the trace ended before its target."""
    number = _NUMBERS[d.count] if d.count < len(_NUMBERS) else str(d.count)
    return f"{number} stops" if d.record.reached else f"At least {number.lower()} stops"


def _long_row(p: LongPath, now: datetime) -> str:
    d = p.detour
    return _row(p.key, _stops_name(d), 1, f"{_in_order(d.record.stops)}. Seen {_nights(d, now)}",
                _distance(d.record.path_km, d.record.direct_km), _instead(d))


def _table(drawn: Layout, now: datetime) -> str:
    rows = "".join([_line_row(line) for line in drawn.lines] + [_long_row(p, now) for p in drawn.long_paths])
    if not rows:
        return ""
    return ('<table><thead><tr><th id="pick">Line</th><th class="n">Detours</th><th>Order of stops</th>'
            f"<th>Typical distance</th><th>Example</th></tr></thead><tbody>{rows}</tbody></table>")


def _notes(drawn: Layout, now: datetime) -> str:
    groups: dict[tuple[tuple[str, ...], bool], list[Detour]] = {}
    for d in drawn.undrawn:
        groups.setdefault((d.record.stops, d.confirmed), []).append(d)
    items = []
    for (stops, confirmed), members in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])):
        named = "; ".join(f"{escape(_journey(d))}{'' if d.record.reached else f', at least {d.count} stops'}"
                          f"{'' if confirmed else f', {_nights(d, now)}'}. {_trace(d)}"
                          for d in members[:_NAMED_PER_NOTE])
        more = f"; and {len(members) - _NAMED_PER_NOTE} more" if len(members) > _NAMED_PER_NOTE else ""
        once = "" if confirmed else " (seen on one night, so not drawn until a second shows it)"
        items.append(f"<li>{escape(_in_order(stops))}{once}: {named}{more}</li>")
    return f"<h2>Not on the map</h2><ul>{''.join(items)}</ul>" if items else ""


def _headline(combinations: list[Combination]) -> str:
    pair = next((c.stops for c in combinations if len(c.stops) == 2), None)
    if pair is None:
        return "Traffic between neighbours can leave the region and come back"
    return f"To reach a neighbour, change in {_place(pair[0])}, then in {_place(pair[1])}"


def month_text(month: str) -> str:
    """"2026-12" as "December 2026"."""
    return f"{date.fromisoformat(f'{month}-01'):%B %Y}"


def _intro(s: Summary, previous: dict | None) -> str:
    text = (
        f"Traffic between Pacific island networks often leaves the region and comes back. Of {s.total} such detours "
        f"measured in the last {MAX_RUN_AGE.days} days, {s.multi} make two or more stops around the Pacific rim on the "
        f"way. The other {s.one} make one."
    )
    if previous is not None:
        text += f" The {month_text(previous['month'])} edition counted {previous['multi']} of {previous['total']}."
    return text


def _method(s: Summary) -> str:
    ended = sum(not d.record.reached for d in s.detours if d.count > 1)
    return f"""<h2>How the stops are counted</h2>
<p>Each detour is counted once, from its latest RIPE Atlas traceroute that showed it. {escape(left_out_text(s))} A router is
placed by its internet exchange address, by ping, or by its public name, and only if its reply time allows for the
distance.</p>
<p>Cities on the US west coast count as one stop, Honolulu is not counted, and coming back to a place counts again. Routers
that can't be placed can hide a stop, and {ended} of the {detours_text(s.multi)} with two or more stops come from traces
that ended before the target, so the counts are minimums. Distances are straight lines between stops, and a line's typical
distance is the median. Real cables are longer.</p>"""


def _legal() -> str:
    address = escape(ISSUES_URL)
    link = f'<a href="{address}">{address}</a>'
    return "".join(f"<p><strong>{escape(heading)}.</strong> {escape(text).replace(address, link)}</p>"
                   for heading, text in LEGAL_NOTICE)


def _editions(summary: Summary, month: str, earlier: Sequence[dict]) -> str:
    """Permanent links to this edition and every one before it, newest first."""
    this = {"month": month, "total": summary.total, "multi": summary.multi}
    items = "".join(
        f'<li><a href="/scenic-routing/{e["month"]}">{month_text(e["month"])}</a>: {e["multi"]} of {e["total"]} detours '
        "make two or more stops</li>" for e in [this, *reversed(earlier)])
    return f"<h2>Editions</h2><p>Each month's map is kept as it was published.</p><ul>{items}</ul>"


def render_page(summary: Summary, month: str, built: date, earlier: Sequence[dict]) -> str:
    """One edition. `earlier` is the history lines of the editions before it, oldest first."""
    drawn = layout(summary)
    built_text = f"{built.day} {built:%B %Y}"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scenic routing, {month_text(month)}: Pacific Peering</title>
<meta name="description" content="How traffic between Pacific island networks travels around the Pacific rim, drawn as a tube map.">
<style>{_CSS}</style></head><body><main id="m">
<p class="kick">Scenic routing</p>
<h1>{escape(_headline(summary.combinations()))}</h1>
<p>{_intro(summary, earlier[-1] if earlier else None)}</p>
<p class="soft">{month_text(month)} edition, built {built_text}. Updated monthly.</p>
<div class="scroll" tabindex="0" role="group" aria-label="Map">{render_map(drawn)}</div>
{_table(drawn, summary.as_of)}
{_notes(drawn, summary.as_of)}
{_method(summary)}
{_editions(summary, month, earlier)}
<p><a href="/">Read the full Pacific Peering report</a></p>
<footer><h2>Legal notice</h2>{_legal()}</footer>
</main><script>{_SCRIPT}</script></body></html>
"""
