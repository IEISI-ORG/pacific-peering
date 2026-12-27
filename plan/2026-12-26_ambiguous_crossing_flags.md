# Flag exchange crossings that reverse DNS cannot place

Owner, 2026-12-26: "let's stop revdns pulling out valid results and flag them, use a Fable agent to
plan a mod for that". **Status: built 2026-12-27 (owner, 2026-12-26: "yes, build A with per-probe hold, add Suva, then the follow-up"). What changed from this plan is in `task_plan.md`.**

Planned by a Fable agent, read-only, against `8194c05`. Checked afterwards in session: the lookup
warning counts (corrected below) and the existing per-probe precedent.

## The problem

A mixed hop (one exchange address, plus others) is dropped unless every other address is placed in the
exchange's city. Two cases lose a possibly valid crossing with only an INFO log:

- the PTR lookup fails (`reverse_dns` returns None for both "failed" and "no record");
- the other router's name has no city (237478718, #134: `as45891.siscc.com.sb`).

## Three outcomes instead of two

| Other addresses at the hop | Result |
|---|---|
| All placed in the exchange's city | crossing counts (as now) |
| One placed in another city | dropped, INFO log (as now; 212248230) |
| Unplaced: no PTR, no city in the name, or lookup failed | **flag** |

## What a flag does: the choice

| | #69 (USP router) | #134 (SISCC router) | Lookup failure |
|---|---|---|---|
| **A. Hold and flag (recommended)**: crossing not counted, nothing filed on it | flagged once | flagged, not quietly inconclusive | flagged as a failed lookup |
| B. Flag and carry on: today's results plus an escalation | corroborates on a hop the flag calls ambiguous | still inconclusive, visible | result still changes silently |
| C. Count and flag | reads Los Angeles again, every rotation | corroborates on unproven evidence | counted |

**In-session change to A:** hold only the affected probe, not the whole run. The Fable plan held the
run, which would also discard clean probes' evidence. A router that cannot be placed after a crossing
already works per probe (`auto_classify.py`, "that probe is escalated below ... and doesn't vote").

Repeats: the flag names the exchange and the unplaced address and is not re-appended while an entry for
the same corridor and reason is open. A human resolves it by adding the address to `LOCATED_ROUTERS`;
the rule then decides by itself.

## Changes

- `analysis/ptr_lookup.py`: `reverse_dns_checked()`, raising `PtrLookupFailed` after two tries.
  `reverse_dns` wraps it and behaves as before for other callers.
- `analysis/traceroute_topology.py`: `_ambiguous_off_region_crossing` becomes
  `_judge_off_region_crossing` (counts / elsewhere / unplaced; "elsewhere" wins). `counted_hops` still
  strips both, so the fibre-floor check and sweep need no change. `analyze_measurement` adds a per-probe
  `unplaced_crossings` list and logs it at WARNING.
- `analysis/auto_classify.py`: a probe with an unplaced crossing in a hub city is escalated and does not
  vote. `_Escalation.known_slow` becomes a general "once while open".
- `analysis/hop_geolocation.py` (owner's call): `202.158.204.194` in Suva.

## Tests first

1. No-city name (258048483): crossing absent, listed as unplaced.
2. Lookup raises (249642930's addresses): unplaced, cause "lookup failed".
3. Named in another city (212248230): dropped, not listed.
4. Named in the city: counts, not listed.
5. `reverse_dns_checked` raises; `reverse_dns` still returns None.
6. Classifier: the affected probe neither files nor corroborates; a clean probe in the same run still does.
7. A second run appends nothing while the entry is open, and appends again once resolved.
8. Address in `LOCATED_ROUTERS`: no flag.

## Replay

The same 29 runs on tree copies of `8194c05` and the new code, fresh `findings.db` per run, linked to
findings through `corroborations` and `reverification_attempts`. Record PTR answers once and feed both.

- **Success:** 257177178 and 237478718 go inconclusive -> escalated; 258048483 goes Sydney -> escalated
  (with the Suva entry, both #69 runs match today's results and carry no flag); 212248230 and 249642930
  unchanged; resolver stubbed to fail -> 249642930 is flagged.
- **Failure:** a run files or corroborates that did not before, or a run without an unplaced crossing in
  a hub city flips to escalated. Count the runs with one before judging: more than three may flip.

## Separate follow-up: failed lookups in the router-name rule

`find_router_hub` skips a hop whose lookup failed, so a hub can be missed, an earlier city can stand as
the last one, and a probe that should abstain can vote. This is chronic: `logs/cron.log` has 496
"failed twice" warnings over 53 addresses since 2026-11-07, 123 of them for `202.170.33.17`. It touches
every detour run, so it needs its own survey of which failing addresses sit on hub hops.

## Owner decisions

1. A, B or C (and whole-run or per-probe hold).
2. Place `202.158.204.194` in Suva now? And where is SISCC's `103.142.98.129` (Sydney would let #134
   corroborate again; unverified, would need a ping check)?
3. Do the router-name follow-up?
