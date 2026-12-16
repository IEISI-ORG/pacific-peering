# Escalation triage queue (2026-12-16)

13 of 163 entries in `escalations.md` are open. They make 7 work items, worked one per
hour by a session loop (owner, 2026-12-16: "triage the escalation queue and loop hourly
through each one with the most probable fix to be tested").

## Rules for each iteration

1. Take the first item with status `todo`. Check `git status` and pull first.
2. Read the raw hops and earlier rulings (`escalations.md`, `task_plan.md`,
   `known_anomalies.py`) before accepting the "most probable fix" below.
3. Code fixes: write the failing test first, run `uv run pytest -q`, `ruff check .` and
   `mypy src/`, then commit and push.
4. Retests: one-off traceroutes from the finding's own probes, at most 6 per item. Do not
   wait more than a few minutes for results; record the measurement IDs and finish next hour.
5. Changes to filed findings (relabel, retract, exclude, target pin) and closing an entry
   that no ruling already covers: rehearse on copies, then set `needs ruling`. Do not apply.
   Item 1 is the exception (see its row).
6. No blocking questions during a loop firing. Record the question here and move on.
7. Record the result under "Results". When no `todo` is left, delete the loop job and
   list the rulings owed.

## Queue

| # | Pri | Item | Most probable fix | Test | Status |
|---|-----|------|-------------------|------|--------|
| 1 | P0 | #347 AS45935 -> AS45495 (VU), filed from a looping trace (2 entries) | Re-file on 253616122; an unrecognised loop must not file a finding from that probe. Re-file approved by the owner's "ok" to the question of 2026-12-16 | Regression test from 253612941; DB backup before the change | done |
| 2 | P1 | Nauru hubs #171, #172, #174 now read Sydney | One routing change into AS152706: relabel all three to Sydney | Raw hops plus retests from each probe; rehearse with a control | needs ruling |
| 3 | P1 | #31 TO -> AS9751 read Sydney, filed San Jose | Hop-reading artefact: Sydney is an early hop, path continues to the US | Raw hops of 252961468; retest if the path stops at Sydney | needs ruling |
| 4 | P1 | #92 MP -> TO read San Jose, filed Sydney | Real HE path via San Jose this run; retest before relabelling | Raw hops of 252965042; 2 retests | needs ruling |
| 5 | P2 | Wallis #123, #126, #128, #129 | Expected on each rotation (ruling 2026-12-11), but 3 read Sydney this time, so check before closing | Raw hops: does each path continue past the city read? | needs ruling |
| 6 | P2 | NC -> AS4638 (FJ) Fiji-IXP latency, open since 10-28 | Cause known (TFL returns via Sydney): stop re-escalating this known return path, or close | Cached runs 228735988, 235633070, 242767108 | done (entry stays open) |
| 7 | P3 | AS152706 forged-origin path | Waiting on APNIC (reminder 2026-11-24): no code fix | Read-only RIPEstat check for recurrence | done (waiting on APNIC) |

## Results

### 1. #347 (done)

- Cause: the trace never resolved AS45495, so RIS was compared against the last AS reached
  (the source), which agreed. #347 was the only finding resting on a source-only trace.
- Fix: a probe with an unrecognised loop and no target AS can't supply or corroborate local
  transit. Recognised loops, loops after the target, IXP detours and non-looping short traces
  (23 of 56 local-transit findings, ICMP-filtered destinations) are unchanged.
- #347 re-filed on 253616122; 253612941's corroboration (id 2188) removed.
- Tests: 870 pass; code review found no defects.
- Ruling owed: #347's next retest still targets 202.4.251.1, loops, and now escalates without
  trying another address. Either pin AS45495 to 103.72.90.1, or retry an alternate address
  after such a loop.
- Seen in review, pre-existing: an unrecognised loop after the target is stored with
  `has_loop=False`.

### 2. Nauru hubs #171, #172, #174 (needs ruling: relabel all three to Sydney)

- Real routing change: Neotel (AS152706) added Starlink (AS14593) as an upstream between
  2026-12-09 (RIS neighbours: AS6453 only) and 12-11 (AS14593 and AS6453). 2026-12-16
  looking glass: most peers reach 103.36.150.0/23 via AS137409 -> AS14593; origin unchanged.
- Retests 253897420 (GU), 253899321 (NC), 253899842 (VU) to 103.36.151.1: all six probes
  leave via Sydney and enter Starlink (GU, NC via AS7578/AS137409 GSL; VU via AS55850).
- Rehearsed on tree copies: Sydney corroborates all six runs (three flagged, three retests);
  the filed labels escalate all six. Live database unchanged.
- **Neotel's ASPA still lists only AS6453** (rpki-client console, 2026-12-16), so
  `... 14593 152706` paths are ASPA-invalid. Do not contact Neotel before APNIC answers
  unless the owner says so.
- Untested, likely to flip on rotation: #170 (FM, Tokyo) and #173 (NU, Los Angeles).
- Inference, not verified: RTT past Sydney is +9-13 ms from GU but about +200 ms from NC,
  so replies may return by another path.

### 3. #31 TO -> AS9751 (needs ruling: add two routers, relabel to Portland)

- Path in all 8 cached runs from probe 11691 (09-16 to 12-14): Suva -> AARNet Sydney ->
  AARNet Seattle (`bdr1.seat.us`) -> Wave (AS11404) -> ASTCA. No San Jose hop in any.
- Sydney was read because the Seattle and Wave `cr*-stack`/`cr*-fdcp` names match no
  pattern, so the Sydney router was the last readable city.
- `174.127.138.44` (cr2-fdcp) and `174.127.150.87` (cr1-fdcp) are already confirmed
  Portland by ping (248206248, 248206260; under 1 ms).
- Proposed: add both to `LOCATED_ROUTERS`, relabel #31 San Jose -> Portland.
- Rehearsed on tree copies: current code reads Sydney; with the entries, runs that reach
  the target read Portland and corroborate a Portland #31. The dark run stays inconclusive.
- Effect on other detours' corroborating runs: #34 and #36 (both filed Portland) read
  Portland where they read Los Angeles, Tokyo or nothing. No finding moves away from its
  filed city. No Seattle pattern is needed for this.

### 4. #92 MP -> TO (needs ruling: close, #92 keeps Sydney)

- Silent hop, not a path change. 252965042 and 252966427 ran in the same batch from probe
  65653 and match hop for hop, except that the HE Sydney router (`core3.syd1`, hop 15) did
  not reply in 252965042, so `be7.core1.sjc1` was the last city read.
- Retests 253931109 (202.43.12.1) and 253932118 (202.43.14.1) both cross `core3.syd1` and
  reach the target.
- No data or code change. A silent exit router can raise this flag again.

### 5. Wallis #123, #126, #128, #129 (needs ruling: close, keep the filed cities)

- Same readings as the runs behind the 2026-12-04 target pin (Sydney, or San Jose for #128):
  every cached run to 27.125.192.1 from these probes reads that way.
- The paths go on past the city read:
  - #123 (NC, filed Los Angeles): Superloop Sydney -> Perth -> GTT `cr4-sin1` (Singapore) -> Orange.
  - #126 (PG, filed Los Angeles): Vocus Sydney -> NTT -> Orange 193.251.150.119 (ping: likely Tokyo).
  - #128 (TV, filed Los Angeles): HE San Jose -> Palo Alto -> Ashburn (216.66.41.150 ping-confirmed).
  - #129 (VU, filed Tokyo): Telstra Sydney -> two Orange routers that don't answer ping.
- The last hops before the target are unnamed Orange routers and the target takes 330-440 ms,
  so no run shows the last city outside the region. There is no better label to move to.
- Proposed: close the four entries, keep the filed cities. Those came from the old target
  (103.235.110.1), which no longer answers, so they can't be retested.
- Naming the unread routers (`cr4-sin1.ip4.gtt.net`, `ash1.he.net`) would change the city
  flagged but not stop the flags. Not proposed.

### 6. NC -> AS4638 (FJ) latency (fix applied, entry stays open)

- Delay unchanged: 23.0-24.3 ms over the hop before Fiji-IXP in all 11 readings (228735988,
  235633070, 242767108, 249156442). No connected AS4638 probe, so the return path is still
  unmeasured.
- Fix: `known_anomalies.KNOWN_SLOW_CROSSINGS`. The check still flags the crossing; the entry
  is not re-appended while one for this corridor and reason is open, up to 26 ms excess. A
  larger delay, or closing the entry, raises it again. No findings changed.
- The entry stays open until a probe on AS4638 can measure the return path.

### 7. AS152706 forged-origin path (waiting on APNIC, no code fix)

- RIPEstat bgp-updates for 103.36.150.0/23, 2026-11-24 to 12-16 04:00 UTC: the only
  neighbours next to the origin are AS6453 and AS14593. No `45904 152706`.
- AS38008 appears 82 times as ordinary transit ahead of `3491 6453` or `137409 14593`.
- AS14593 was first seen next to AS152706 at 2026-12-09 00:46 UTC (bears on item 2).
- No APNIC reply in terry@ieisi.org since the 11-24 reminder. Entry stays open.

## Rulings owed (loop finished 2026-12-16)

1. Item 2: relabel #171, #172, #174 to Sydney.
2. Item 3: add two Wave routers to `LOCATED_ROUTERS`, relabel #31 to Portland.
3. Item 4: close, #92 keeps Sydney.
4. Item 5: close, #123, #126, #128, #129 keep their filed cities.
5. Item 1: #347's retest target (pin AS45495 to 103.72.90.1, or retry another address after
   a loop).
