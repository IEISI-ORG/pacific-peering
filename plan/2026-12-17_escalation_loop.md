# Escalation loop (started 2026-12-17)

Owner, 2026-12-17: "/loop hourly on each escalation, recheck daily and restart any hourly
loops for escalations, review work with Fable once a day". Session-only jobs.

## Jobs

| Job | When (AEST) | Does |
|-----|-------------|------|
| Hourly | :17 | One `todo` item from the queue |
| Daily recheck | 08:07 | Re-reads `escalations.md`, updates the queue, restarts the hourly job |
| Daily Fable review | 17:43 | A Fable agent checks the day's work, read-only |

## Rules for the hourly job

1. Take the first item with status `todo`. Run `git pull --ff-only` and `git status` first.
2. Read the raw hops and earlier rulings (`escalations.md`, `task_plan.md`,
   `known_anomalies.py`) before accepting a proposed fix.
3. Code fixes: failing test first, then `uv run pytest -q`, `ruff check .`, `mypy src/`.
4. Retests: one-off traceroutes from the finding's own probes, at most 6 per item, and only
   if the cached data can't answer. Record the measurement IDs.
5. Changes to filed findings (relabel, retract, exclude, target pin) and closing an entry
   that no ruling covers: rehearse on copies, then set `needs ruling`. Do not apply.
6. No messages to third parties. No blocking questions: record the question here.
7. Record the result under "Results", commit and push. One item per firing.
8. When no `todo` is left, delete the hourly job and list the rulings owed.

## Queue

| # | Item | What to check | Status |
|---|------|---------------|--------|
| 1 | #119 FJ -> AS45879 (Tonga probe, new 12-17) | Path against earlier runs; fold into the Wallis ruling | applied |
| 2 | Probe 62046 (new 12-17) | Starlink egress again; did the classifier drop it from every run? | applied |
| 3 | Probe 11691 latency step (found 12-17, not an entry) | Date the step to the hour; which hops and findings it touches | done (no finding affected) |
| 4 | Nauru #171, #172, #174 | Any change since the 12-16 rehearsal; #170 and #173 | applied |
| 5 | #31 FJ -> AS9751 (Tonga probe) | Any run since triage that contradicts Portland | applied |
| 6 | #92 MP -> TO | Any run since triage with the HE Sydney router | applied |
| 7 | Wallis #123, #126, #128, #129 | Any new run that shows a last city outside the region | applied |
| 8 | NC -> AS4638 (FJ) latency | Is a probe on AS4638 connected yet? Latest reading | done (entry stays open) |
| 9 | AS152706 forged-origin path | RIPEstat recurrence; APNIC reply in terry@ieisi.org | done (waiting on APNIC) |

## Rulings owed

Applied 2026-12-17 ("yes, apply all the rulings"), except the AS45495 pin:

1. Relabelled #171, #172, #174 to Sydney, and #170 (Results item 4).
2. Added the two Wave routers; #31 relabelled to Portland.
3. Closed #92, #119, #123, #126, #128 and the 62046 entry, keeping the filed cities.
4. **Not applied as ruled:** pin AS45495 to 103.72.90.1 (AS132254's prefix). Replaced by the owner's choice of an address in AS45495's own space: 202.4.251.157, applied (see "AS45495 pin").
5. Recorded the Tonga latency change in `task_plan.md`.
7. #129 relabelled to Los Angeles; 81.52.200.98 added to `LOCATED_ROUTERS`.

## Results

### 1. #119 (needs ruling: close with the Wallis entries)

- 254232765 (probe 11691 to 27.125.192.1) reaches the target via AARNet Sydney, NTT Singapore
  and Orange. 224429782 and 233087056 (old target 103.235.110.1) took the same route.
- Corrected 2026-12-17 (item 7): all three runs pass Orange's Los Angeles router, 81.52.166.62
  (ping-confirmed, in 224429782 and 233087056) or 81.52.200.98 (probable, in 254232765). The filed
  Los Angeles is right, as already found on 2026-12-04. The first version of this note said no run
  showed Los Angeles; that was wrong.
- Seen in the same run: hop 3 from this probe is 97.6 ms where it was about 10 ms (item 3).

### 2. Probe 62046 (needs ruling: close, no change)

- Egress trace 254226478 and the five corridor runs (254227017, 254229984, 254230462,
  254232007, 254232805) all have 14.1.90.1 (Starlink) as the probe's first public hop.
- The classifier dropped it from all five (five warnings in `logs/cron.log`). The corroborations
  filed for #90, #101, #105, #120, #163 and #249 have two rows each, from the two other FM probes.
- Same flip as the five entries closed on 2026-10-21, 11-13 and 12-11.

### 3. Probe 11691 latency step (done: no finding affected)

- Built-in traceroute 5001: the probe's traces stop at its own gateway from 2026-11-23 23:26 UTC
  (one good 10 ms sample at 11-24 02:56) and get through again from 11-24 09:26 UTC, at about
  90 ms where it had been 10 ms. Same router addresses before and after.
- The delay sits on the first link, gateway 144.120.68.254 to 144.120.4.210. The only other
  connected Tonga probe (1018023, AS38198) did not change. Cause unknown; no one contacted.
- 39 runs from this probe corroborated 19 detour findings since 11-24 when checked (40 runs and 20 findings once #31's run was filed); 38 of the 39 carry the extra delay; over the 40 it is 63-93 ms (first-hop RTT minus 10.4 ms), and 250846947 has none.
  Latency-floor check rerun in memory as measured and with the delay removed: 39 pass both
  ways. The 6 router-name city readings clear their floors by more than 100 ms without it.
- No report module under `reports/` reads latency, and no escalation names probe 11691. Correction from the review: `analysis/detour_stops.py:181` applies the same fibre floor to the scenic-routing stops, so it has the same blind spot for this probe.
- Going forward, the floor check on this probe can't reject a city whose floor from Tonga is
  below the added delay (about 80 ms). Possible code change, not made: discount the delay to
  the first provider hop before comparing.

### 4. Nauru (needs ruling: #171, #172, #174 as before, plus #170 to Sydney; #173 stays)

- RIS looking glass, 2026-12-17: 271 of 356 peers reach 103.36.150.0/23 through AS14593 and 85
  through AS6453. No change in kind since the 12-16 rehearsal.
- #170: 254416983, probe 7448 (FM) leaves via Sydney (Global Secure Layer) into Starlink and
  reaches 103.36.151.1. Probe 62046 went via Starlink and was dropped; 50897 is disconnected.
- #173: 254418372, probe 64391 (NU) still goes Los Angeles, then AS6453 via Piti. The 12-16
  note that it was likely to flip is not borne out.
- Rehearsed with `classify_corridor` on two tree copies: with Sydney, 254416983 corroborates #170;
  with the filed Tokyo (control) it escalates. 254418372 corroborates #173 as Los Angeles in both.
- #170 has no open entry yet; its next rotation will raise one unless it is relabelled first.

### 5. #31 (needs ruling: unchanged, Portland)

- No run since the triage. The latest cached run, 252961468 (12-14), goes AARNet Sydney, AARNet
  Seattle, Wave, 216.243.25.207, ASTCA.
- Rechecked pings 248206248 and 248206260: 174.127.138.44 and 174.127.150.87 answer in under
  1.4 ms from three Portland probes and about 4.6 ms from a Seattle probe.
- 216.243.25.207, after those two, is about 92 ms further on. The 12-03 note (248206268) puts it
  at the American Samoa end of Wave's link, so Portland is the last city outside the region.

### 6. #92 (needs ruling: unchanged, close and keep Sydney)

- No run since the triage.
- `core3.syd1` (184.104.194.234) replies in 252966427, 253931109 and 253932118, and not in
  252965042, where `be7.core1.sjc1` was therefore the last city read.
- Correction to the 12-16 note: 252965042 and 252966427 do not match hop for hop. The HNL and
  LAX routers were also silent in 252965042. Where both replied, the routers are the same.

### 7. Wallis #123, #126, #128, #129 (needs ruling: close #123, #126, #128; relabel #129)

- Runs to 27.125.192.1 since the triage: 254227016 (#127, PW, inconclusive), 254232007 (#120, FM,
  corroborates Los Angeles via Cogent lax05), 254232765 (#119, item 1). None for #123, #126, #128
  or #129, so those four have no new run.
- Their 12-15 runs, with located routers from `router_locations_export.jsonl`:
  - #123 (NC): GTT, then Orange 193.251.143.27 (116 ms) to the target at 411 ms. Nothing located.
  - #126 (PG): last located router is Orange 193.251.150.119, Tokyo, 189 ms; target at 439 ms. Not
    in `LOCATED_ROUTERS`. Los Angeles is not contradicted: nothing is located after Tokyo.
  - #128 (TV): last located router is HE Ashburn 216.66.41.150, 265 ms; target at 399 ms. The 12-04
    record shows other HE paths carry on through Orange Ashburn and Los Angeles.
  - #129 (VU): Telstra Bay Area router 202.84.141.25 (186 ms), then Orange 81.52.200.98 (190 ms),
    81.52.186.132, target. 81.52.200.98 is the router the 12-04 record and #119 treat as probable
    Los Angeles.
- Triage correction: the 12-16 note says the last hops are unnamed Orange routers, so no label is
  better. That is right for #123, #126 and #128. For #129 the evidence points to Los Angeles, and
  Tokyo rests only on a 16 September corroboration with no hub check. The 12-04 record already
  called Tokyo "doubtful, Los Angeles more likely".
- Proposed: close #123, #126, #128 (as before). Relabel #129 to Los Angeles and add 81.52.200.98
  to `LOCATED_ROUTERS` (not ping-confirmed; placed by its gap before the target, as for #119).
  Rehearse on tree copies before applying; not done this firing.

### 8. NC -> AS4638 (FJ) latency (done, entry stays open)

- No connected probe on AS4638 (Atlas registry, 2026-12-17): 14450, 18627, 32841 and 64611
  abandoned, 32810 disconnected since 2026-10-17. No IPv6 probe either.
- Latest reading is 249156442 (12-06): 22.6-22.7 ms over the hop before the exchange, inside the
  26 ms allowance in `KNOWN_SLOW_CROSSINGS`. The corridor reruns about every 13 days (10-28, 11-10,
  11-23, 12-06), so the next reading is due around 12-19 or 12-20.
- Unblock path is the existing one: the VM-anchor thread with Telecom Fiji and RIPE NCC, and
  the Atlas hardware replacement for 32810 (task_plan.md, 2026-10-20 to 10-21). Nothing new to
  send; no one contacted.

## After the rulings (2026-12-17)

- Code `badcd13`: three routers added, 878 tests pass, ruff and mypy clean, reviewed by a code-review agent. Its findings: the AS45495 pin points at AS132254 space (held back), a test fixture that didn't match the real cache (pin test removed with the pin), a header comment, a test gap and a note on 81.52.200.98's weaker evidence (all fixed).
- Data: `findings.db` backup `findings.db.bak-20261217-pre-rulings`; six relabels; eight runs classified live (`_note_reverification_attempt`); artifacts regenerated; 11 entries resolved.
- Rehearsal on tree copies before applying: #170, #171, #172, #174 and #31 corroborate under the new labels and escalate under the old ones; #173 unchanged; #92, #123, #126, #128 still escalate (closed as expected); #119 and #129 escalate as no_owner.
- 103.72.90.0/24 is announced by AS132254 (RIPEstat), AS45495 announces only 202.4.251.0/24. A pin would also retarget #116 and #117 and AS45495's offshore check.

### 9. AS152706 forged-origin path (done: waiting on APNIC)

- RIPEstat bgp-updates for 103.36.150.0/23, 2026-12-16 04:00 UTC to 12-17 01:59 UTC: 457 announcements,
  all originated by AS152706; AS14593 is next to the origin in 425 and AS6453 in 32. No path
  with AS45904 and none with AS38008 directly before the origin. No recurrence.
- Mailbox terry@ieisi.org: the newest message in the thread is the 2026-11-24 reminder to Dave
  Phelan at APNIC; the last reply from APNIC is 2026-10-28 ("I will have a dig and chat with the
  services team"). No reply since. Nothing sent.
- Not rechecked this firing: Neotel's ASPA record (12-16: lists only AS6453, so paths through
  AS14593 are ASPA-invalid).

### Daily review, 2026-12-17 (Fable, read-only; each point checked by hand)

No conclusion was found wrong. Weaker than written, now corrected in `escalations.md`, `CHANGELOG.md`,
`task_plan.md`, the code comments (`af2b899`) and this file:

- **#174 "leaves via Sydney into Starlink" (confirmed weak).** In 252499531 and 253899842 MegaIX Sydney
  answers at about 50 ms; the next Mercury NZ routers answer at 73 ms (+23 ms, Auckland distance) and the
  code can't place them. Sydney is the last city placed, not a confirmed last city. The relabel stands under
  the project's last-city rule.
- **81.52.200.98 = Los Angeles, and #129's relabel (confirmed weak).** The "4 ms after Telstra's Bay Area
  router" is not support: 185.96 to 190.07 ms (4.1 ms), and a Bay Area probe pings the confirmed Los Angeles
  router 81.52.166.62 at 9.4 ms. The support is the 139-141 ms gap to 81.52.186.132 (same as from the
  confirmed Los Angeles router 193.251.249.81). Tokyo is not supported; Los Angeles is probable and San Jose
  is not excluded. The Singapore point in the evidence note was not a contradiction: 81.52.166.62 sits +84 and
  +121 ms after the same Singapore router in 224429782 and 233087056. Code comment corrected. Terry's yes rested
  on the weaker reasoning, so #129 is raised with them (not reopened as a `todo`: no measurement settles it).
- **#170 and #171 "Tokyo -> Sydney" (omission).** Both paths also touch GTA's Tokyo-link router before GSL
  Guam and Sydney. Sydney is right under the last-city rule; the notes now say so. #172 is clean.
- **Tonga probe 11691 (corrections).** 40 runs and 20 findings, not 39 and 19 (#31's run was filed after the
  count). The delay is 63-93 ms (first-hop RTT minus 10.4 ms; the reviewer got 96 with another measure) and run 250846947 had none. `detour_stops.py:181` has the same blind spot.
- **Nits fixed:** the slow-crossing range now uses the check's own measure (22.5-23.3 ms); "#126 Tokyo" is
  "likely"; 253931109 ends at 202.43.12.5, only 253932118 reaches its target; "#170 (item 6)" pointed at the
  wrong item; 254227017 also filed two rows for #249; Neotel's Starlink upstream is dated to its first
  announcement, 2026-12-09 00:46 UTC; #31 and #119 are filed FJ, from a Tonga probe, not TO.
- **Sound (re-derived by the reviewer):** RIS and RIPEstat figures for Neotel; #173; #31's path and both pings;
  the #119 paths; #123, #126 and #128 hop descriptions; #92; probe 62046; the Tonga step dates and probe 1018023
  staying flat; all 40 runs passing the floor check as measured and with the delay removed; NC -> AS4638 readings
  and dates; the AS45495 pin finding; the database matches the notes (6 labels, 11 resolved, 2 open, 8 runs).
- **Not verified by the reviewer:** the tree-copy rehearsals, the 878-test run (rerun here after the comment
  changes: 878 pass, ruff and mypy clean), Neotel's ASPA record, the APNIC thread.
- No item reopened. Decided (owner, 2026-12-17: "keep #129 at Los Angeles"): #129 stays Los Angeles. Los Angeles is probable, San Jose not excluded; revisit if a router on its path is ping-confirmed.

## AS45495 pin (2026-12-17, owner: "pin AS45495 to an address in its own space")

- Candidates traced from probes 1069 (VU, #347), 64391 (NU, #116) and 7588 (TV, #117): 254566596 (.173), 254567360 (.169), 254568069 (.165), 254568021 (.157 from 1069), 254568770 (.157 from 64391 and 7588).
- 1069 loops inside AS45935 on .1, .173, .169 and .165; NU and TV reach all of them. Only .157 is reached from all three (1069 in three hops: 180.222.210.129, 180.222.211.2, 202.4.251.157). The loop is not specific to .1 as the 12-15 entry said; it covers every routed AS45495 address tried, from one vantage.
- Pinned `45495: ("202.4.251.157",)` (`db004e2`), no alternate (the others loop from 1069). 880 tests pass; reviewed by a code-review agent, whose points are fixed or noted. Rehearsed on a tree copy with each finding's own probe: #116 and #117 corroborate Sydney, #347 local transit, no escalation. Recorded live, backup `findings.db.bak-20261217-pre-45495-pin`.
- Side effect: AS45495's offshore check now tests .157 only (a domestic interconnect router). Adding .173 as a retry alternate would give it two addresses; not added (it loops from 1069).

