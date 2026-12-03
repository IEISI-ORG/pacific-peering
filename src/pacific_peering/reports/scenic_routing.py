"""Publish the monthly scenic routing page: one dated edition a month (owner, 2026-12-03).

Run every Sunday by `scripts/weekly_discovery_refresh.sh`. It does nothing when
this month's edition exists, so the first Sunday builds it and a failed month is
tried again the next Sunday, while the last edition stays up. An edition exists
once it has a line in `outputs/reports/scenic_routing_history.jsonl`, which is
written last. `reports/site.py` publishes the files.

No Atlas credits. Rules: `docs/superpowers/specs/2026-12-03-scenic-routing-design.md`.
"""

from __future__ import annotations

import argparse
import json
import logging
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from pacific_peering.analysis import detour_stops
from pacific_peering.analysis.atomic_write import write_atomically
from pacific_peering.reports.scenic_data import HISTORY_PATH, Summary, load_summary
from pacific_peering.reports.scenic_page import render_page

logger = logging.getLogger(__name__)

REPORTS_DIR = HISTORY_PATH.parent
ESCALATIONS_PATH = Path("escalations.md")
_LOCAL = ZoneInfo("Australia/Brisbane")  # the Sunday job runs at 01:00 here, when UTC is still the day before

Count = Callable[[datetime], Summary | None]


def edition_month(now: datetime) -> str:
    return f"{now.astimezone(_LOCAL):%Y-%m}"


def _history(reports_dir: Path) -> list[dict]:
    path = reports_dir / HISTORY_PATH.name
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def _earlier(history: list[dict], month: str) -> list[dict]:
    return sorted((e for e in history if e["month"] < month), key=lambda e: e["month"])


def _counted(now: datetime, count: Count) -> Summary:
    summary = count(now)
    if summary is None or not summary.total:
        raise RuntimeError("no detours were counted, so there is nothing to publish")
    return summary


def _escalate(path: Path, month: str, summary: Summary, previous: dict, now: datetime) -> None:
    heading = f"## Scenic routing {month} edition not published"
    if path.exists() and heading in path.read_text():
        return
    with path.open("a") as f:
        f.write(
            f"\n{heading}\n"
            f"- reason: {summary.total} detours counted, fewer than half of the {previous['total']} in the "
            f"{previous['month']} edition. That points to missing data, not better routing.\n"
            "- action: check the recent nightly batches. If the count is right, run "
            "`uv run pacific-peering-scenic-routing --force`\n"
            f"- flagged: {now.isoformat()}\n"
        )


def publish(now: datetime, count: Count, reports_dir: Path = REPORTS_DIR, escalations: Path = ESCALATIONS_PATH,
            *, rebuild: bool = False, force: bool = False) -> Path | None:
    """Build this month's edition, or return None when it exists or the count looks wrong.

    Args:
        now: The time to count at. Decides the month.
        count: Refreshes and returns the stop counts. Not called when there is nothing to do.
        rebuild: Replace this month's edition and its history line.
        force: Publish even if there are fewer than half of the last edition's detours.
    """
    month = edition_month(now)
    history = _history(reports_dir)
    if not rebuild and any(e["month"] == month for e in history):
        logger.info("The %s edition exists; nothing to do", month)
        return None
    summary = _counted(now, count)
    earlier = _earlier(history, month)
    previous = earlier[-1] if earlier else None
    if previous is not None and summary.total * 2 < previous["total"] and not force:
        logger.error("Not publishing %s: %d detours, against %d in %s", month, summary.total, previous["total"],
                     previous["month"])
        _escalate(escalations, month, summary, previous, now)
        return None

    built = now.astimezone(_LOCAL).date()
    page = render_page(summary, month, built, earlier)
    edition = reports_dir / "scenic_routing" / f"{month}.html"
    write_atomically(edition, page)
    write_atomically(edition.with_name("latest.html"), page)
    line = {"month": month, "built": built.isoformat(), "total": summary.total, "one": summary.one,
            "multi": summary.multi, "combinations": {" > ".join(c.stops): c.detours for c in summary.combinations()}}
    kept = [e for e in history if e["month"] != month]
    write_atomically(reports_dir / HISTORY_PATH.name, "".join(json.dumps(e) + "\n" for e in [*kept, line]))
    logger.info("Published %s: %d detours, %d with two or more stops", edition, summary.total, summary.multi)
    return edition


def preview(now: datetime, count: Count, reports_dir: Path, out_dir: Path) -> Path:
    """Write this month's page to `out_dir` only, to look at before it is published."""
    month = edition_month(now)
    path = out_dir / f"{month}.html"
    write_atomically(path, render_page(_counted(now, count), month, now.astimezone(_LOCAL).date(),
                                       _earlier(_history(reports_dir), month)))
    logger.info("Wrote %s; nothing published", path)
    return path


def _count_now(now: datetime) -> Summary | None:
    """Recount the stops, then summarise the findings that are public today."""
    from pacific_peering.reports.data import CONFIRMED_DETOURS

    detour_stops.refresh(now)
    return load_summary([d.finding_id for d in CONFIRMED_DETOURS], now)


def main() -> None:
    """`uv run pacific-peering-scenic-routing` -- publish this month's edition if there isn't one."""
    parser = argparse.ArgumentParser(description="Publish the monthly scenic routing page.")
    parser.add_argument("--rebuild", action="store_true", help="replace this month's edition")
    parser.add_argument("--force", action="store_true", help="publish even with under half of the last edition's detours")
    parser.add_argument("--preview", type=Path, metavar="DIR", help="write the page to DIR and publish nothing")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    now = datetime.now(timezone.utc)
    if args.preview is not None:
        preview(now, _count_now, REPORTS_DIR, args.preview)
    else:
        publish(now, _count_now, rebuild=args.rebuild, force=args.force)


if __name__ == "__main__":
    main()
