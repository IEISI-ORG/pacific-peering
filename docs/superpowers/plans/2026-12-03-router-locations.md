# Router Locations Implementation Plan

> **For agentic workers:** built natively in one session (owner: "yes, build it that way"), then one fresh reviewer. Steps use
> checkboxes.

**Goal:** Keep every router-location ping in one table, find and ping new unnamed routers each week, and record which detours
each router is on.

**Architecture:** Two tables in `findings.db`: `router_locations` (one row per router per ping run, exported to git) and
`router_detours` (which detours cross which router, rebuilt from the cached traces). A weekly command finds routers, pings them
from nine city groups, files the result and rewrites the report. Scenic routing reads confirmed cities from the table.

**Spec:** owner's approval in chat, 2026-12-03, of the three points under Global Constraints, plus "knowing these routers are part
of detours would be very handy data".

## Global Constraints

- One row per router per ping run: address, network, city, verdict, fastest replies, measurement IDs, date. Rows are never changed.
- Weekly, after Sunday's refresh: routers outside the region, in 10 or more corridor traces, no usable name, no ping on record.
  At most 15 pings a week. Confirmed routers are pinged again after 180 days.
- City groups: Sydney, Portland, Tokyo, Los Angeles, San Jose, Hong Kong, Singapore, Auckland, and Guam (added by the owner later that day).
- Confirmed = replies within 5 ms from two networks in one city. Likely = one network. Bound = fastest 5-12 ms. Unplaced =
  slower. Silent = no reply. (It was 2 ms until the owner's correction, 2026-12-03: 5 ms from Tokyo can't be outside Japan.)
- Only `analysis.detour_stops` uses the cities. The nightly classifier must not: hub labels are the owner's call.
- Nothing is pinged without `--fire`. A router already in 10 traces but from under 3 runs waits: one fleet trace isn't a pattern.

## Review Focus

- Atlas outage: few or no probes report. Must not be filed as "silent"; the router is tried again next week.
- A router that moves: a later ping that answers from elsewhere must stop the old city being used.
- A failed re-ping (silent) must not take a confirmed router off the map.
- A failed name lookup is not "no name": such a router waits.
- Rebuilding `findings.db` from the exports must bring the locations back.

## Tasks

- [x] **1. Table and export.** `store._SCHEMA` gains both tables. Create `analysis/router_store.py`: `RouterLocation`, `add`,
  `all_locations`, `confirmed_cities(conn) -> dict[str, str]`, `replace_detours`, `detours_by_router`, `export_jsonl`,
  `import_jsonl`. `store.import_jsonl` loads `router_locations_export.jsonl` too. Test: `tests/analysis/test_router_store.py`.
- [x] **2. Verdict and sightings.** Create `analysis/router_sightings.py`: `judge(replies)`, `corridor_sightings(...)`,
  `detour_crossings(...)`, `choose(...)`. Pure functions. Test: `tests/analysis/test_router_sightings.py`.
- [x] **3. Command.** Create `atlas/router_locations.py` (`pacific-peering-router-locations [--fire]`) and
  `outputs/reports/router_locations.txt`. `router_ping_check._create` is split so both use one `create_ping`.
  Test: `tests/atlas/test_router_locations.py`.
- [x] **4. Load what we have.** The 57 Telstra pings, the 8 for #163 and the 15 of 2026-12-03, all judged by `judge` from the raw
  replies. The Telstra verdicts matched the published table 57 of 57 under its 2 ms rule. Back up `findings.db` first.
- [x] **5. Scenic routing** reads `confirmed_cities`. Delete `analysis/pinged_routers.py`. Compare stop counts before and after.
- [x] **6. Schedule and docs.** `weekly_discovery_refresh.sh` before the scenic routing page, `router_locations_export.jsonl`
  tracked, CLAUDE.md, CHANGELOG, task_plan. Then the reviewer.
