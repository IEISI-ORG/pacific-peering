"""Where routers are, measured by ping, and which detours cross them.

Owner, 2026-12-03: one table for these records instead of a list in code, and
"knowing these routers are part of detours would be very handy data".

Both tables are in `findings.db` (schema in `store`):

- `router_locations` has one row per router per ping run, filed by
  `atlas.router_locations`. Rows are never changed, so a router that moves
  shows. `router_locations_export.jsonl` is the copy git tracks, and
  `store.import_jsonl` loads it back after a rebuild.
- `router_detours` says which public detours cross which router. It is rebuilt
  whole from the cached traces and isn't exported.

`confirmed_cities` is read only by `analysis.detour_stops`. The nightly
classifier must not use it: it would change which city a run's hub is, and hub
labels are the owner's call.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable
from dataclasses import asdict, astuple, dataclass
from pathlib import Path

from pacific_peering.analysis.atomic_write import write_atomically

DEFAULT_EXPORT_PATH = Path("router_locations_export.jsonl")

CONFIRMED, LIKELY, BOUND, UNPLACED, SILENT = "confirmed", "likely", "bound", "unplaced", "silent"


@dataclass(frozen=True)
class Reply:
    """One probe's fastest reply."""

    rtt_ms: float
    city: str
    asn: int | None
    probe_id: int | None  # None for Globalping, whose probes have no IDs


@dataclass(frozen=True)
class RouterLocation:
    """One ping run of one router."""

    address: str
    asn: int | None
    hostname: str | None
    verdict: str
    city: str | None
    replies: tuple[Reply, ...]  # fastest first
    probes_asked: int
    probes_reported: int
    measurement_ids: tuple[int | str, ...]  # Atlas numbers, or Globalping's text IDs
    measured_at: str
    note: str | None = None  # what the ping alone doesn't say, for rows filed by hand


@dataclass(frozen=True)
class DetourCrossing:
    """One detour that crosses one router."""

    address: str
    finding_id: int
    runs: int
    last_measurement_id: int
    on_latest_run: bool


def add(conn: sqlite3.Connection, row: RouterLocation) -> bool:
    """File one ping run. False when that address and measurement are already on record."""
    with conn:
        cursor = conn.execute(
            "INSERT INTO router_locations (address, asn, hostname, verdict, city, replies, probes_asked, "
            "probes_reported, measurement_ids, measured_at, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(address, measurement_ids) DO NOTHING",
            (row.address, row.asn, row.hostname, row.verdict, row.city, json.dumps([astuple(r) for r in row.replies]),
             row.probes_asked, row.probes_reported, json.dumps(sorted(row.measurement_ids, key=str)), row.measured_at,
             row.note),
        )
    return cursor.rowcount == 1


def all_locations(conn: sqlite3.Connection) -> list[RouterLocation]:
    """Every ping run, oldest first."""
    rows = conn.execute("SELECT * FROM router_locations ORDER BY measured_at, address, measurement_ids").fetchall()
    return [
        RouterLocation(
            r["address"], r["asn"], r["hostname"], r["verdict"], r["city"],
            tuple(Reply(*reply) for reply in json.loads(r["replies"])),
            r["probes_asked"], r["probes_reported"], tuple(json.loads(r["measurement_ids"])), r["measured_at"],
            r["note"],
        )
        for r in rows
    ]


def confirmed_cities(conn: sqlite3.Connection) -> dict[str, str]:
    """Address -> city for confirmed routers.

    A later ping that gets no reply, or a weaker one from the same city, changes
    nothing. One that answers from elsewhere drops the city, or replaces it when
    the new city is confirmed.
    """
    cities: dict[str, str] = {}
    for row in all_locations(conn):
        if row.verdict == CONFIRMED and row.city is not None:
            cities[row.address] = row.city
        elif row.verdict != SILENT and row.city != cities.get(row.address):
            cities.pop(row.address, None)
    return cities


def replace_detours(conn: sqlite3.Connection, crossings: Iterable[DetourCrossing]) -> None:
    with conn:
        conn.execute("DELETE FROM router_detours")
        conn.executemany(
            "INSERT INTO router_detours (address, finding_id, runs, last_measurement_id, on_latest_run) "
            "VALUES (?, ?, ?, ?, ?)",
            [astuple(c) for c in crossings],
        )


def detours_by_router(conn: sqlite3.Connection) -> dict[str, list[DetourCrossing]]:
    out: dict[str, list[DetourCrossing]] = {}
    for r in conn.execute("SELECT * FROM router_detours ORDER BY address, finding_id"):
        out.setdefault(r["address"], []).append(
            DetourCrossing(r["address"], r["finding_id"], r["runs"], r["last_measurement_id"], bool(r["on_latest_run"])))
    return out


def export_jsonl(conn: sqlite3.Connection, path: Path = DEFAULT_EXPORT_PATH) -> int:
    """Write every ping run as one JSON object per line. Old lines never change, so a week's diff is its new pings."""
    objects = [asdict(row) for row in all_locations(conn)]
    for obj in objects:
        if obj["note"] is None:
            del obj["note"]
    lines = [json.dumps(obj, sort_keys=True) for obj in objects]
    write_atomically(path, "".join(f"{line}\n" for line in lines))
    return len(lines)


def import_jsonl(conn: sqlite3.Connection, path: Path = DEFAULT_EXPORT_PATH) -> int:
    """Load the export into `conn`, skipping runs already there. Returns how many were added."""
    added = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        obj = json.loads(line)
        obj["replies"] = tuple(Reply(**reply) for reply in obj["replies"])
        obj["measurement_ids"] = tuple(obj["measurement_ids"])
        added += add(conn, RouterLocation(**obj))
    return added
