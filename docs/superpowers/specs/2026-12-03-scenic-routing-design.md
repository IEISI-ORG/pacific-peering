# Scenic routing: stops per detour in the report, and a monthly tube map page

Status: approved by the owner and built, 2026-12-03. The December 2026 edition was published the same day ("yes, publish the
December map"), with the Sunday step. Editions are kept for good ("i want to keep archives of those maps"): each stays as
published at `/scenic-routing/YYYY-MM`, and the page lists them all, newest first.

## Why

A confirmed detour has one label, the last city outside the region (`detour_hub`). That hides how far the traffic goes.
Many paths between two Pacific islands touch two places around the Pacific rim, for example the US west coast and then
Sydney. The owner wants that counted, highlighted in the report, and drawn as a tube map for people who won't read a
report: operators, PacNOG and PITA readers, and anyone following a link from a post or talk.

Counts on 2026-12-03, on the rules below: of 187 current detours, 97 make two or more stops. The preview page still
shows 92, from before the Telstra routers were placed by ping (see "Pinged routers").

| Stops | Detours |
|---|---|
| US west coast, then Sydney | 54 |
| Sydney, then US west coast | 15 |
| Sydney, then Tokyo | 10 |
| Tokyo, then Sydney | 11 |
| US west coast, then Tokyo | 4 |
| Tokyo, then US west coast | 1 |
| Hong Kong, then Sydney | 1 |
| Four stops: Tokyo, Sydney, US west coast, Sydney (#163, seen 20 November and 3 December) | 1 |
| One stop | 90 |

The public report has 205 confirmed detours. The other 18 are left out: 12 have no supporting run in the last 45 days and 6
have a newer retest that no longer shows the detour. (One of the 12 was first listed here as having no router that could be
placed. Both are true, and the code gives the age first.) Of the 96 two-stop
traces, 46 ended before the target, so those counts are minimums.

## Goals

1. Count each confirmed detour's stops around the rim from its latest supporting run, with one set of rules.
2. Show "2 stops" and "3+ stops" in the report, highlighted, with a short summary section. Updated whenever the nightly
   batch rebuilds the report.
3. Publish a tube map page at `https://pacific-peering.ieisi.org/scenic-routing`, one dated edition a month.

## Not in scope

- Working out where every unnamed router is (address provenance). That is the next project. It will add stops to some
  paths. Only the Telstra routers already confirmed by ping are used here.
- New hostname rules. They would also feed the nightly classifier and could move hub labels.
- Changing any `detour_hub` label, the external hub concentration table, or `geographic_detours.svg`.
- New Atlas measurements. Everything comes from runs already collected.
- README counts and the daily email.

## What would make this a failure

- The map and the report giving different numbers for a reason a reader can't see.
- Claiming more than the traces show: a minimum presented as an exact count, or a one-night path presented as settled.
- Showing a path that our latest test contradicts.
- A broken or half-built page replacing a good one.
- A stop count quietly changing a finding or a hub label.

## Approaches

- **A. Monthly edition, built by the Sunday job (chosen by the owner, 2026-12-03).** Dated and citable. The nightly
  rotation retests every finding about every two weeks, though not every retest gives a usable trace: on 2026-12-03, 53
  of the 187 rested on runs older than 14 days, and 5 on runs older than 28. The page can be up to five weeks behind the
  report, so it carries its date.
- **B. Rebuilt every night with the report.** Always matches the report, slightly simpler. Counts would move daily as
  routers answer or don't, and there would be no edition to cite.
- **C. Live page plus monthly snapshots.** Both, at the cost of two sets of numbers to explain and more to maintain.

## Decisions by the owner

- The page and the feature are called "scenic routing", at `/scenic-routing`. Not "rim map".
- Honolulu is not counted as a stop.
- The report highlights both groups: 2 stops and 3+ stops. Two stops is already the main problem and gets full
  prominence.
- 3+ stops reports current data only. No "seen earlier" list.
- A detour drops out as soon as one newer retest comes back as local transit. It returns if a later run shows it again.
  The finding itself stays in the report until the owner retires it.
- The map shows Australia, the US and Japan, with lines to and from Melanesia, Polynesia and Micronesia.
- The map is its own page on the website, updated monthly (approach A).
- Telstra routers confirmed by ping are placed address by address. The 3 December retest counts as support for #163.

All of these are from 2026-12-03. Everything below that isn't in this list is a proposal.

## Counting rules

**Which findings.** The public report's set: `load_confirmed_detours(include_quarantined=False)`.

**Which run.** Each finding's latest supporting run: the highest `measurement_id` in its `corroborations` that has a
parsed file and at least one placed stop. Any vantage economy counts. Filtering on `vantage_point_cc = source_cc` drops
recent runs for 10 findings, because the AS24390 and AS7131 probes are listed under another economy.

**Current.** The run is at most 45 days old (45 times 24 hours) when the page or report is made. The run's time is the
traceroute timestamp in `data/atlas/raw/`, or the corroboration's `created_at` when there is no raw file.

**Contradicted.** A detour is left out if `reverification_attempts` has a `confirmed_local_transit` outcome newer than
its latest corroboration. `candidate_peering` counts the same way, since it is also a path inside the region; no current
detour is in that position. Other outcomes don't remove it. `inconclusive`, `lost` and `no_vantage` say nothing about
the path. `escalated` is waiting for the owner, often because the path left through a different city.

Detours that aren't current, are contradicted, or have no placed stop get no tag and are in no count. The report and the
page say how many were left out and why.

**Placing a router.** Go through the hops in order. Skip a hop unless it has exactly one address and an RTT:
`min_rtt_ms` is one value per hop, so with two addresses the time may belong to either router. Skip the target itself
and anything that isn't a public IPv4 address. Then:

1. An address on an IXP LAN outside the region (`ixp_lan_registry`, `in_fishbowl is False`) is in that exchange's city.
2. An address in the pinged-router table is in the city measured there.
3. Otherwise its hostname is read with `hop_geolocation.resolve_hostname`, and only an off-region city counts.
4. For a hostname or a pinged router, the address must belong to a single network outside the region. This is the
   owner's rule of
   2026-10-21, as in `_guarded_router_hub`. Ownership is read from `data/analysis/ip_resolution_cache.json`, which
   classification has already filled, so there are no new lookups. An address that isn't in it is skipped and logged.
5. The RTT must be at least the fibre floor from the source economy to that city, less the economy's spread. This is the
   calculation `find_router_hub` uses. An impossibly fast name is skipped here, not treated as the answer.

Step 4 rejects two routers today, in findings #81, #99 and #214, and changes none of their stops.

**Pinged routers.** A small table in the code, private to this feature: address, city, ping measurement ID and date. It
holds only `confirmed` routers: replies within 2 ms from probes on two networks in one city. That is 27 addresses: the
25 confirmed in `outputs/reports/telstra_router_locations.txt`, plus 210.57.122.96 (247744958) and 202.47.216.253
(247744961), both in Tokyo. `likely` routers are left out; adding them changes no count. It moves six detours: #57, #90,
#105, #156 and #175 go from Sydney to Tokyo, then Sydney, and #163 from three stops to four. It is never read by the
classifier, so it can't change a hub label.

**Coordinates.** Cities come from `EXTERNAL_HUB_LATLON`, plus a small table private to this feature: Seattle, Palo Alto,
the San Francisco Bay Area (pinged routers that answer San Jose and Palo Alto probes equally fast), and the Any2West
exchange, whose registry city is "Los Angeles and Silicon Valley" (9 current detours cross it). Any2West's floor uses
the nearer of Los Angeles and San Jose. These are not added to `EXTERNAL_HUB_LATLON`, because that would draw new hubs
on the report's map and change what the nightly classifier files. A city in neither table is skipped and logged.

**Stops.** Los Angeles, San Jose, San Francisco, the Bay Area, Palo Alto, Portland, Seattle and Any2West are one stop,
"US west coast". Every other city is its own stop. Honolulu is dropped before counting. Consecutive routers at the same
stop are one stop. Order matters, and coming back to a stop counts again: Sydney, US west coast, Sydney is three.

**Several probes in one run.** Use the sequence most probes saw. A probe that reached the target with no placed stop
votes for "no stops". One that ended early with no placed stop doesn't vote. If "no stops" wins, the detour is left out.
On a tie, use the sequence with fewer stops, with "no stops" as the fewest. No current detour has probes that disagree.
The real case to test is #272's run 231073205, with one probe through Tokyo and two that stayed in the region.

**Minimums.** If no probe with the chosen sequence got a reply from the target, the count is "at least N". Even when the
target replied, an unnamed router can hide a stop, so the method note says every count is of stops that could be placed.

**3+ stops on one night.** A 3+ path is *confirmed* when supporting runs on two different UTC dates, both current, each
show three or more stops. Until then it is labelled "seen on one night", uses the 2-stop colour, and is described in the
page's notes instead of drawn. It counts in the totals either way.

**Distances.** Straight lines: source economy, first city of each stop, target economy. Line figures are medians, and
leave out detours within one economy, whose direct distance is zero. Rounded to the nearest 100 km.

**Names.** Reverse DNS comes from `data/analysis/ptr_cache.json` through `ptr_lookup.resolve_ptrs`, which looks up only
missing or expired addresses, via unbound at no more than 10 a second. This must happen before counting. On 2026-12-03
the cache lacked 338 of the 906 addresses in these runs. Filling it moved no total, but added 22 off-region names. A
failed lookup keeps the old name and never counts as "no name": if more than 10% of the names can't be looked up and have no
older one, the count stops and the last good file stays in use (about 4% fail on a normal day). The cache file is replaced in one move, since the
convergence report writes it too.

## Parts

### 1. Stop counting: `src/pacific_peering/analysis/detour_stops.py`

Pure functions for the rules above, with the name and ownership lookups passed in, plus a command
`pacific-peering-detour-stops` that writes `data/analysis/detour_stops.json` (gitignored). It holds one record per
finding: ID, source and target, run, date, ordered stops with their cities, reached or not, confirmed or not, distances,
and the reason if it is left out. It never writes to `findings.db`.

It also logs the multi-stop detours whose last stop differs from `detour_hub`, for the owner to review. On 2026-12-03
there were nine: #43, #55, #68, #133, #193, #264, #266, #315 and #318.

It runs as a step in `_regenerate_artifacts`, before the two report steps. If it fails, the failure is logged and the
report is still built from the last good file, or without tags if there is none. The file records when it was built, and
the summary section prints that date. The 45-day limit is applied when the report is rendered, so the Wednesday and
Thursday rebuilds, which skip this step, still drop runs that have expired.

### 2. Report

`reports/data.py` loads the file. `ConfirmedDetour` gains `finding_id`, so the join is exact.

- Each affected appendix entry gets a tag, in both the HTML and the text report, such as
  `2 STOPS: Los Angeles/San Jose > Sydney (24 Nov 2026)` or `AT LEAST 2 STOPS: ...`. The cities are the ones seen.
  Honolulu appears in brackets where the path crossed it: `(Honolulu) > Los Angeles > Tokyo`. One-stop entries have no
  tag.
- Amber for 2 stops, red for confirmed 3+. The words are always there, so colour is never the only signal. The existing
  red card border stays.
- A new section, "Findings: scenic routing", follows "external hub concentration". It has one sentence with the totals,
  a table by ordered combination (detours, how many reached the target, typical distance against direct), each 3+ path
  on its own line, the method note, and a link to the map once an edition exists.
- The section says why a tag can end somewhere other than the entry's hub. The hub is the reviewed label. The tag is the
  latest run that supported the detour. A newer run through a different last city waits for review and is in neither.

### 3. Map page: `src/pacific_peering/reports/scenic_routing.py`

The command `pacific-peering-scenic-routing` refreshes the stop counts, then writes:

- `outputs/reports/scenic_routing/YYYY-MM.html`, the edition, which is not changed after that month;
- `outputs/reports/scenic_routing/latest.html`, the same content;
- one line in `outputs/reports/scenic_routing_history.jsonl`: month, build date, totals, and a count per ordered
  combination.

The page is self-contained HTML with inline SVG. The live preview is the visual reference. Its generator,
`temp/tube_map_2026-12-03/build.py` on lab, is not in git; carry over what is useful.

- The page title is "Scenic routing", shown above the headline.
- The headline is the most common ordered pair, so it stays true if the pattern changes. Today: "To reach a neighbour,
  change in the US, then in Sydney".
- Under it: the totals, the edition month, the build date, and the change since the previous edition (nothing for the
  first).
- Japan, the US west coast and Australia are interchanges. The three island regions sit inside, joined by a faint dashed
  triangle marked "the short way".
- Three lines: Australia – US, Australia – Japan, Japan – US. The layout is fixed. A branch between a region and a hub
  is drawn only if at least one counted detour uses it.
- Confirmed 3+ paths are dotted, up to two of them, if they use only the three hubs. Others go in the notes, as do
  combinations with any other city, such as Hong Kong.
- A table has each line's count, order of stops, typical distance and one example. The example is the detour with the
  largest path-to-direct ratio among those that reached the target, given as economies and target ASN with a link to its
  public Atlas measurement. Internal finding numbers are not used.
- One line for one-stop detours, the method note, how many were left out and why, a link to the report, and the report's
  legal notice.
- It works at phone width (the map scrolls sideways inside its own box), in dark mode, by keyboard, and without
  JavaScript, which only highlights a line. It makes no outside requests. The SVG has a text alternative, and the table
  carries every number.

### 4. Monthly schedule

`scripts/weekly_discovery_refresh.sh` runs `pacific-peering-scenic-routing` after the convergence step, every Sunday. If
this month's edition exists, the command does nothing. So the first Sunday builds it, and if that fails the next Sunday
tries again while last month's page stays up.

- The month is the Australia/Brisbane one. The job runs at 01:00 local time, when UTC is still the day before.
- Files are written to a temporary name and moved into place, the history line last.
- It refuses to publish, and writes to `escalations.md`, if current detours are fewer than half the previous edition's.
  That points to missing data, not better routing.
- `--rebuild` replaces the current month's edition and its history line, for a mistake found after publishing.
- `outputs/reports` is already in the script's commit list, and a failure here doesn't stop the rest of the script.

### 5. Website

`reports/site.py` stays standard-library only. It already copies `latest.html` to `scenic-routing.html`, served at
`/scenic-routing`. It will also copy each edition to `scenic-routing/YYYY-MM.html`, served at `/scenic-routing/YYYY-MM`,
and add `/scenic-routing` to the sitemap with the edition's build date. If the report links to the map and `latest.html`
is missing, the build fails, as it does for a missing chart.

The December 2026 edition replaces the preview. The "Preview" label and `noindex` go, and the report link and sitemap
entry are added. An edition exists once there is a history line; the preview has none, so nothing links to it.

## Checks

- Tests first, as in the rest of the repo. Counting rules are tested on real saved traces: #163 (four stops, confirmed
  on two
  dates; three if the pinged table is empty), the
  French Polynesia to Cook Islands example (two stops, reached), one that ended early, one through Honolulu, #272's
  split run, a router that fails the ownership check, and a two-address hop that would give a false stop.
- Contradiction tests: a newer local-transit retest drops the detour, a later supporting run brings it back, and an
  inconclusive or escalated retest changes nothing.
- A one-off comparison of the finished command with this document's table, on the same runs. Any difference is explained
  before launch.
- Scheduling tests: first Sunday, month already built, failed month retried, the UTC/Brisbane month boundary, and the
  half-of-last-edition guard.
- The page is checked in a browser at desktop and phone widths, light and dark, and the new addresses are checked on the
  live site after the first push.

## Order of work

1. Stop counting.
2. Report tags and section.
3. Map page and website.
4. The Sunday step.

Each can ship on its own. The December 2026 edition is built by hand at launch, once the owner has seen it.

## Left to the builder

Function names, the JSON layout, how the SVG is generated, exact colours within the report's palette and contrast rules,
and the wording of the method note within the limits above.
