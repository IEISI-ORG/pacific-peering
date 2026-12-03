"""The scenic routing tube map: which detours make which line, and the SVG.

The layout is fixed: Japan, the US west coast and Australia are interchanges,
with the three island regions inside them. A branch between a region and a hub
is drawn only when a counted detour uses it. Colours are CSS variables that
`scenic_page` sets.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from html import escape

from pacific_peering.analysis.detour_stops import US_WEST
from pacific_peering.discovery.economies import ECONOMIES_BY_CC
from pacific_peering.reports.scenic_data import Combination, Detour, Summary, combine

Point = tuple[float, float]

HUBS = {"Sydney": "Sydney", "Tokyo": "Tokyo", US_WEST: "US"}  # stop -> its name in BRANCHES
_LINES = (  # key, name, the two stops
    ("red", "Australia – US line", frozenset({"Sydney", US_WEST})),
    ("blue", "Australia – Japan line", frozenset({"Sydney", "Tokyo"})),
    ("green", "Japan – US line", frozenset({"Tokyo", US_WEST})),
)
_LONG_KEYS = ("ink", "ink2")  # at most two paths of three stops or more are drawn

BRANCHES: dict[str, list[Point]] = {
    "Sydney-US": [(880, 110), (880, 500), (820, 560), (130, 560)],
    "Sydney-Tokyo": [(130, 560), (130, 110)],
    "Tokyo-US": [(130, 110), (880, 110)],
    "Melanesia-Sydney": [(130, 540), (270, 400), (360, 400)],
    "Melanesia-Tokyo": [(130, 110), (360, 340), (360, 400)],
    "Melanesia-US": [(868, 110), (648, 330), (430, 330), (360, 400)],
    "Polynesia-Sydney": [(130, 545), (155, 520), (570, 520), (680, 410)],
    "Polynesia-Tokyo": [(130, 110), (390, 370), (640, 370), (680, 410)],
    "Polynesia-US": [(853, 120), (853, 237), (680, 410)],
    "Micronesia-Sydney": [(430, 200), (178, 452), (178, 530), (148, 560)],
    "Micronesia-Tokyo": [(130, 110), (220, 200), (430, 200)],
    "Micronesia-US": [(858, 110), (768, 200), (430, 200)],
}
_LANE = 10.0  # between lines that share a branch
_PLATES: dict[str, Point] = {"red": (480, 560), "blue": (130, 330), "green": (500, 110)}
_LONG_PLATES: dict[str, dict[str, Point]] = {  # on the first of these branches the path uses
    "ink": {"Sydney-US": (880, 330), "Tokyo-US": (330, 110), "Sydney-Tokyo": (130, 430)},
    "ink2": {"Sydney-US": (300, 560), "Tokyo-US": (680, 110), "Sydney-Tokyo": (130, 230)},
}


@dataclass(frozen=True)
class Line:
    key: str
    name: str
    detours: tuple[Detour, ...]
    total: Combination
    orders: tuple[Combination, ...]  # one per direction in use, most detours first


@dataclass(frozen=True)
class LongPath:
    key: str
    detour: Detour


@dataclass(frozen=True)
class Layout:
    lines: tuple[Line, ...]
    long_paths: tuple[LongPath, ...]
    undrawn: tuple[Detour, ...]  # two or more stops, but described in the notes instead


def layout(summary: Summary) -> Layout:
    """Put every multi-stop detour on a line, on a path of its own, or in the notes."""
    by_stops: dict[frozenset[str], list[Detour]] = {}
    long_candidates, undrawn = [], []
    for d in summary.detours:
        if d.count == 2 and frozenset(d.record.stops) <= HUBS.keys():
            by_stops.setdefault(frozenset(d.record.stops), []).append(d)
        elif d.level == "3+" and set(d.record.stops) <= HUBS.keys():
            long_candidates.append(d)
        elif d.count > 1:
            undrawn.append(d)
    long_candidates.sort(key=lambda d: (-d.count, d.record.finding_id))
    lines = []
    for key, name, stops in _LINES:
        members = by_stops.get(stops, [])
        if members:
            orders = [combine(order, [d for d in members if d.record.stops == order])
                      for order in {d.record.stops for d in members}]
            lines.append(Line(key, name, tuple(members), combine((), members),
                              tuple(sorted(orders, key=lambda c: (-c.detours, c.stops)))))
    drawn = long_candidates[:len(_LONG_KEYS)]
    return Layout(tuple(lines), tuple(LongPath(k, d) for k, d in zip(_LONG_KEYS, drawn)),
                  tuple(undrawn + long_candidates[len(_LONG_KEYS):]))


def _branches(d: Detour) -> list[str]:
    """The branches one detour follows, in order. A branch travelled twice is there twice."""
    r = d.record
    hubs = [HUBS[s] for s in r.stops]
    return [
        f"{ECONOMIES_BY_CC[r.source_cc].subregion}-{hubs[0]}",
        *("-".join(sorted(pair)) for pair in zip(hubs, hubs[1:])),
        f"{ECONOMIES_BY_CC[r.target_cc].subregion}-{hubs[-1]}",
    ]


def _offset(points: list[Point], d: float) -> list[Point]:
    """Move a polyline sideways by d, with mitred corners, so lines sharing a branch run side by side."""
    if not d:
        return points
    normals = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = math.hypot(x2 - x1, y2 - y1)
        normals.append(((y2 - y1) / length, -(x2 - x1) / length))
    moved = []
    for i, (x, y) in enumerate(points):
        a, b = normals[max(i - 1, 0)], normals[min(i, len(normals) - 1)]
        mx, my = a[0] + b[0], a[1] + b[1]
        k = 2 * d / (mx * mx + my * my)
        moved.append((x + mx * k, y + my * k))
    return moved


def _route(key: str, used: list[tuple[str, float]]) -> str:
    style = {"ink": 'stroke-width="6" stroke-dasharray="2 11"', "ink2": 'stroke-width="6" stroke-dasharray="12 12"'}
    stroke = style.get(key, 'stroke-width="9"')
    paths = "".join(
        f'<path data-b="{b}" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in _offset(BRANCHES[b], d))}"/>' for b, d in used)
    return (f'<g class="ln" data-l="{key}" data-kind="route" fill="none" stroke="var(--{key})"'
            f' {stroke} stroke-linejoin="round" stroke-linecap="round">{paths}</g>')


def plate_branch(path: LongPath) -> str:
    used = _branches(path.detour)
    return next(b for b in _LONG_PLATES[path.key] if b in used)


def _plate(key: str, text: str, at: Point) -> str:
    x, y = at
    width = 24 + 9.6 * len(text)
    return (f'<g class="ln" data-l="{key}"><rect x="{x - width / 2:.0f}" y="{y - 15}" width="{width:.0f}" height="30" '
            f'rx="4" fill="var(--{key})"/><text x="{x}" y="{y + 6}" text-anchor="middle" font-size="17" '
            f'font-weight="700" fill="var(--on)">{text}</text></g>')


def _region(x: int, y: int, name: str, tx: int, ty: int, anchor: str) -> str:
    return (f'<circle cx="{x}" cy="{y}" r="19" fill="var(--bg)" stroke="var(--fg)" stroke-width="6"/>'
            f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-size="25" font-weight="700">{name}</text>')


def _hub(x: int, y: int, name: str, city: str, ty: int) -> str:
    return (f'<rect x="{x - 30}" y="{y - 21}" width="60" height="42" rx="21" fill="var(--bg)" stroke="var(--fg)" '
            f'stroke-width="7"/><text x="{x}" y="{ty}" text-anchor="middle" font-size="27" font-weight="800">{name}'
            f'</text><text x="{x}" y="{ty + 22}" text-anchor="middle" font-size="17">{city}</text>')


def detours_text(n: int) -> str:
    return f"{n} detour{'' if n == 1 else 's'}"


def render_map(drawn: Layout) -> str:
    """The map as one `<svg>`. The page's table carries every number in it."""
    used: dict[str, list[str]] = {line.key: sorted({b for d in line.detours for b in _branches(d)})
                                  for line in drawn.lines}
    used |= {p.key: _branches(p.detour) for p in drawn.long_paths}
    lanes: dict[str, list[str]] = {}
    for key, branches in used.items():
        for b in branches:
            lanes.setdefault(b, []).append(key)
    routes = []
    for key, branches in used.items():
        placed, seen = [], {b: 0 for b in branches}
        for b in branches:
            lane = [i for i, k in enumerate(lanes[b]) if k == key][seen[b]]
            seen[b] += 1
            placed.append((b, (lane - (len(lanes[b]) - 1) / 2) * _LANE))
        routes.append(_route(key, placed))
    plates = [_plate(line.key, detours_text(line.total.detours), _PLATES[line.key]) for line in drawn.lines]
    plates += [_plate(p.key, f"{p.detour.count}{'' if p.detour.record.reached else '+'} stops", _LONG_PLATES[p.key][plate_branch(p)]) for p in drawn.long_paths]
    label = "Map of detours between Melanesia, Micronesia and Polynesia through Australia, Japan and the United States. "
    label += " ".join(f"{line.name}: {detours_text(line.total.detours)}." for line in drawn.lines)
    return (
        f'<svg viewBox="20 20 980 620" role="img" aria-label="{escape(label.strip())}" fill="var(--fg)">'
        '<path d="M430 200L360 400L680 410Z" fill="none" stroke="var(--mute)" stroke-width="3" stroke-dasharray="8 8"/>'
        '<text x="490" y="352" text-anchor="middle" font-size="17" fill="var(--soft)">the short way</text>'
        + "".join(routes + plates)
        + _hub(130, 110, "Japan", "Tokyo", 50) + _hub(880, 110, "United States", "west coast", 50)
        + _hub(130, 560, "Australia", "Sydney", 612)
        + _region(430, 200, "Micronesia", 430, 168, "middle") + _region(360, 400, "Melanesia", 360, 448, "middle")
        + _region(680, 410, "Polynesia", 712, 440, "start") + "</svg>"
    )
