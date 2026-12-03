"""Scenic routing summary: the detours that count today, for the report and the map page.

Reads `data/analysis/detour_stops.json` (written by `analysis.detour_stops`) and
applies what depends on today's date: the 45-day limit, and whether a 3+ path
was seen on two current nights. Both the report and the map page use this, so
they can only differ by when they were made. Rules:
`docs/superpowers/specs/2026-12-03-scenic-routing-design.md`.
"""

from __future__ import annotations

import json
import logging
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any

from pacific_peering.analysis.detour_stops import (
    LONG_PATH_STOPS,
    MAX_RUN_AGE,
    STOPS_PATH,
    DetourRecord,
    is_current,
)

logger = logging.getLogger(__name__)

HISTORY_PATH = Path("outputs/reports/scenic_routing_history.jsonl")
MAP_URL = "https://pacific-peering.ieisi.org/scenic-routing"

# Why a public detour isn't counted, in the order tested.
_LEFT_OUT = {
    "uncounted": "recorded since the last count",
    "old": f"with no supporting test in the last {MAX_RUN_AGE.days} days",
    "contradicted": "not seen by a newer test, which stayed in the region",
    "unplaced": "with no router outside the region that could be placed",
}


def date_text(when: datetime) -> str:
    return f"{when.day} {when:%b %Y}"


def long_date_text(when: datetime) -> str:
    return f"{when.day} {when:%B %Y}"


def km_text(km: float | None) -> str:
    """Kilometres to the nearest 100, or "-" where no distance applies."""
    return "-" if km is None else f"{round(km / 100) * 100:,}"


@dataclass(frozen=True)
class Detour:
    record: DetourRecord
    confirmed: bool  # a 3+ path seen on two current UTC dates; True for shorter paths

    @property
    def count(self) -> int:
        return len(self.record.stops)

    @property
    def level(self) -> str:
        """"1", "2" or "3+". A 3+ path seen on one night only is shown as a "2"."""
        if self.count >= LONG_PATH_STOPS and self.confirmed:
            return "3+"
        return "1" if self.count == 1 else "2"

    @property
    def ran(self) -> datetime:
        return datetime.fromisoformat(self.record.run_at or "").astimezone(timezone.utc)

    def tag(self) -> str | None:
        """Such as `AT LEAST 2 STOPS: Los Angeles > Sydney (24 Nov 2026)`; None for one stop."""
        if self.count < 2:
            return None
        least = "" if self.record.reached else "AT LEAST "
        once = "" if self.confirmed else ", seen on one night"
        return f"{least}{self.count} STOPS: {' > '.join(self.record.cities)} ({date_text(self.ran)}{once})"


@dataclass(frozen=True)
class Combination:
    """Every counted detour with the same stops in the same order."""

    stops: tuple[str, ...]
    detours: int
    reached: int
    path_km: float | None  # medians; None when every detour here stays within one economy
    direct_km: float | None


def combine(stops: tuple[str, ...], detours: list[Detour]) -> Combination:
    pairs = [(d.record.path_km, d.record.direct_km) for d in detours
             if d.record.path_km is not None and d.record.direct_km is not None]
    return Combination(
        stops, len(detours), sum(d.record.reached for d in detours),
        median(p for p, _ in pairs) if pairs else None,
        median(d for _, d in pairs) if pairs else None,
    )


@dataclass(frozen=True)
class Summary:
    built_at: datetime  # when the stops were counted
    as_of: datetime  # when the 45-day limit was applied
    detours: tuple[Detour, ...]
    left_out: dict[str, int]

    @property
    def total(self) -> int:
        return len(self.detours)

    @property
    def one(self) -> int:
        return sum(d.count == 1 for d in self.detours)

    @property
    def multi(self) -> int:
        return self.total - self.one

    def by_finding(self) -> dict[int, Detour]:
        return {d.record.finding_id: d for d in self.detours}

    def combinations(self) -> list[Combination]:
        """Two or more stops, most detours first."""
        groups: dict[tuple[str, ...], list[Detour]] = {}
        for d in self.detours:
            if d.count > 1:
                groups.setdefault(d.record.stops, []).append(d)
        rows = [combine(stops, members) for stops, members in groups.items()]
        return sorted(rows, key=lambda c: (-c.detours, len(c.stops), c.stops))


def _is_confirmed(record: DetourRecord, now: datetime) -> bool:
    if len(record.stops) < LONG_PATH_STOPS:
        return True
    nights = {datetime.fromisoformat(r).astimezone(timezone.utc).date()
              for r in record.long_runs if is_current(r, now)}
    return len(nights) >= 2


def _why_left_out(record: DetourRecord | None, now: datetime) -> str | None:
    if record is None:
        return "uncounted"
    if not is_current(record.run_at, now):
        return "old"
    if record.contradicted_at is not None:
        return "contradicted"
    return None if record.stops else "unplaced"


def _record(row: dict[str, Any]) -> DetourRecord:
    values: dict[str, Any] = {k: tuple(v) if isinstance(v, list) else v for k, v in row.items()}
    return DetourRecord(**values)


def _read(path: Path) -> tuple[datetime, dict[int, DetourRecord]] | None:
    """The stop file, or None when it can't be used. The report is then built without stop counts."""
    try:
        payload = json.loads(path.read_text())
        records = [_record(r) for r in payload["records"]]
        return datetime.fromisoformat(payload["built_at"]), {r.finding_id: r for r in records}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        logger.warning("No usable stop counts in %s (%s: %s)", path, type(e).__name__, e)
        return None


def load_summary(finding_ids: Iterable[int], now: datetime, path: Path = STOPS_PATH) -> Summary | None:
    """Count the detours in `finding_ids`, the public ones today, as of `now`."""
    read = _read(path)
    if read is None:
        return None
    built_at, records = read
    reasons: Counter[str] = Counter()
    detours = []
    for finding_id in finding_ids:
        record = records.get(finding_id)
        reason = _why_left_out(record, now)
        if reason is not None:
            reasons[reason] += 1
        elif record is not None:
            detours.append(Detour(record, _is_confirmed(record, now)))
    return Summary(built_at, now, tuple(detours), {reason: reasons[reason] for reason in _LEFT_OUT})


def left_out_text(summary: Summary) -> str:
    """One sentence on the public detours that aren't counted, or ""."""
    missing = sum(summary.left_out.values())
    if not missing:
        return ""
    parts = [f"{summary.left_out[reason]} {words}" for reason, words in _LEFT_OUT.items() if summary.left_out[reason]]
    return f"{missing} of the {missing + summary.total} confirmed detours are not counted: {', '.join(parts)}."


def latest_edition(path: Path = HISTORY_PATH) -> dict | None:
    """The newest published map edition, or None before the first."""
    lines = path.read_text().split("\n") if path.exists() else []
    last = next((line for line in reversed(lines) if line.strip()), None)
    try:
        return json.loads(last) if last else None
    except ValueError as e:
        logger.warning("Last line of %s can't be read (%s); the report won't link to the map", path, e)
        return None
