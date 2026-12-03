# Scenic Routing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Count each detour's stops around the Pacific rim, show them in the report, and publish a monthly tube map page.

**Architecture:** One rules module turns findings and cached traces into `data/analysis/detour_stops.json`. One summary
module reads that file and applies the 45-day limit, so the report and the map page can't disagree. The page command adds
the monthly edition logic on top. Nothing writes to `findings.db`.

**Tech Stack:** Python 3 standard library, existing project modules, pytest, inline SVG.

**Spec:** `docs/superpowers/specs/2026-12-03-scenic-routing-design.md`. Execution: in this session, by the owner's request
of 2026-12-03 ("do scenic routing build now").

## Global Constraints

- The feature and page are "scenic routing", at `/scenic-routing`. Never "rim map".
- No change to `findings.db`, `detour_hub`, `EXTERNAL_HUB_LATLON` or the hostname patterns. No new Atlas measurements.
- A run counts for 45 times 24 hours. 3+ stops is confirmed by two current runs on different UTC dates.
- US west coast is one stop. Honolulu isn't counted. Coming back to a stop counts again.
- PTR lookups only through `ptr_lookup.resolve_ptrs` and unbound.
- `reports/site.py` uses the standard library only.
- The page makes no outside requests and works without JavaScript. Internal finding numbers don't appear on it.
- The Sunday step and the December edition are not pushed until the owner has approved the edition.

## Review Focus

1. The stop file is stale, missing or malformed: the report still builds, without tags. (Task 2)
2. A finding is retired after the stop file was written: it is in no count. (Task 2)
3. The command is interrupted between writing the page and the history line: the next run builds it again. (Task 4)
4. A trace has no target recorded (older parsed files): "at least N", no crash. (Task 1)
5. A line drops to zero detours: it is neither drawn nor listed. (Task 3)

---

### Task 1: Stop counting

**Files:** create `src/pacific_peering/analysis/pinged_routers.py`, `src/pacific_peering/analysis/detour_stops.py`,
`tests/analysis/test_detour_stops.py`, `tests/analysis/fixtures/detour_stops_traces.json`; modify `pyproject.toml`,
`src/pacific_peering/analysis/auto_classify.py` (`_regenerate_artifacts`), `tests/analysis/test_auto_classify.py`.

**Produces:**
- `pinged_routers.PINGED_ROUTERS: dict[str, PingedRouter]`, `PingedRouter(city: str, measurement_id: int, date: str)`
- `detour_stops.Places(names, owners, in_region_asns, ixps, pinged)` with `.city(address) -> str | None`
- `detour_stops.trace_path(trace, source_cc, places) -> TracePath(stops: tuple[str, ...], cities: tuple[str, ...],
  points: tuple[tuple[float, float], ...], reached: bool)`. `cities` is the display form, `"(Honolulu)"` included.
- `detour_stops.vote(paths) -> TracePath | None`, None when nothing voted; `stops == ()` when "no stops" won
- `detour_stops.DetourRecord` (finding_id, source_cc, target_cc, target_asn, hub, measurement_id, run_at, stops, cities,
  reached, path_km, direct_km, long_runs, contradicted_at) and `build_record(...)`
- `detour_stops.refresh(now) -> Path` and `STOPS_PATH = Path("data/analysis/detour_stops.json")`, holding
  `{"built_at": iso, "records": [...]}`

- [x] Write failing tests on real traces cut from `data/atlas/parsed`: #163's 247753999 gives Tokyo, Sydney, US west coast,
  Sydney, and three stops with an empty pinged table; French Polynesia to Cook Islands 241332959 gives two and reached;
  one that ended early; one through Honolulu; #272's 231073205 split vote. Synthetic tests: two-address hop skipped, the
  target skipped, in-region and unknown owner rejected, too-fast name skipped, unknown city skipped, in-region exchange
  address not placed, return to a stop counts again, Honolulu between two US routers is one US stop, tie goes to fewer
  stops, missing target.
- [x] Contradiction tests: newer `confirmed_local_transit` or `candidate_peering` sets `contradicted_at`; a later supporting
  run clears it; `inconclusive`, `escalated`, `lost` don't set it.
- [x] Watch them fail, implement, watch them pass.
- [x] Add the command and the `_regenerate_artifacts` step before the two report steps, with a test for the order.
- [x] Run on live data and compare with the spec's table: 187 current, 90 one, 96 two, one four. Full suite, ruff, commit.

### Task 2: Summary and report

**Files:** create `src/pacific_peering/reports/scenic_data.py`, `tests/reports/test_scenic_data.py`,
`tests/reports/test_scenic_report.py`; modify `confirmed_detours.py` (`finding_id: int = 0`), `store.py`
(`load_confirmed_detours`), `reports/data.py`, `reports/ascii_report.py`, `reports/html_report.py`.

**Consumes:** Task 1's file. **Produces:**
- `scenic_data.Detour` (a record plus `confirmed: bool`), with `.count`, `.level` (`"1"`, `"2"`, `"3+"`) and `.tag() -> str`
- `scenic_data.Summary(built_at, as_of, detours, left_out)` with `.total`, `.one`, `.multi`, `.combinations()`
- `scenic_data.load_summary(finding_ids, now, path) -> Summary | None`
- `scenic_data.latest_edition(path) -> dict | None`, the last line of `outputs/reports/scenic_routing_history.jsonl`

- [x] Failing tests: 45-day edge (45 days in, 45 days and a second out), contradicted left out, two UTC dates confirm a 3+
  path and one doesn't, an expired second date un-confirms it, retired finding dropped, unreadable file gives None,
  exact tag text `2 STOPS: Los Angeles/San Jose > Sydney (24 Nov 2026)` and `AT LEAST 2 STOPS: ...`.
- [x] Renderer tests: section present in both formats, tag on the right entry, amber and red classes, no tag for one stop,
  no section content but no crash without a file, map link only when an edition exists.
- [x] Implement, rebuild both reports, read them, full suite, ruff, commit.

### Task 3: The map page

**Files:** create `src/pacific_peering/reports/scenic_map.py` (SVG), `src/pacific_peering/reports/scenic_page.py` (HTML),
`tests/reports/test_scenic_page.py`.

**Consumes:** `Summary`. **Produces:** `scenic_map.render_map(summary) -> str`,
`scenic_page.render_page(summary, month: str, built: date, previous: dict | None) -> str`.

- [x] Failing tests: headline is the commonest ordered pair; line counts; a branch is drawn only if used; a line with no
  detours is neither drawn nor listed; confirmed 3+ path dotted, one-night path in the notes; Hong Kong in the notes;
  example is the largest ratio among those that reached; no `http` request other than links; no finding numbers; change
  since the previous edition shown only when there is one.
- [x] Implement from `temp/tube_map_2026-12-03/build.py`. Check in a browser: desktop, phone width, light, dark, no script.
- [x] Full suite, ruff, commit.

### Task 4: Editions and website

**Files:** create `src/pacific_peering/reports/scenic_routing.py`, `tests/reports/test_scenic_routing.py`; modify
`reports/site.py`, `tests/reports/test_site.py`, `pyproject.toml`.

**Produces:** `publish(now, *, rebuild=False, force=False, ...) -> Path | None`, `edition_month(now) -> str` (Brisbane),
and the command `pacific-peering-scenic-routing [--rebuild] [--force] [--preview DIR]`. `--preview` writes the page only
to DIR, for the owner to look at. `--force` publishes past the half-of-last-edition guard once a person has checked it.

- [x] Failing tests: first Sunday builds, built month does nothing, page without a history line is built again, 14:30 UTC
  on the last day of a month is the next month in Brisbane, `--rebuild` replaces one history line, the guard refuses and
  writes one escalation a month, history is written last.
- [x] Site tests: editions copied to `scenic-routing/YYYY-MM.html`, sitemap entry only with a history line, build fails if
  the report links to the map and `latest.html` is missing.
- [x] Implement, full suite, ruff, commit. Build the December edition with `--preview` only.

### Task 5: Sunday step (not pushed before the owner approves the edition)

**Files:** modify `scripts/weekly_discovery_refresh.sh`, `CLAUDE.md`, `CHANGELOG.md`, `task_plan.md`.

- [ ] After convergence: `"$UV" run pacific-peering-scenic-routing || echo "Scenic routing page failed (see above); continuing."`
- [ ] `bash -n`, and a dry run of the command against a copy of the tree.
