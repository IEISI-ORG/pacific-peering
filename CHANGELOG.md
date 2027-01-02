# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Fixed: a retest of a target that announces no prefixes is skipped and recorded (`no_prefixes`) instead of raising every night and holding its place at the head of the rotation (owner, 2027-01-02). #299 (FJ -> AS154229, FNPF) stays as a dated result.
- 103.30.251.0/24 (AS58932 Palau) is no longer a traceroute target: 103.30.251.1 answers in under 4 ms from Hong Kong, against a 27.4 ms Palau minimum (measurement 259121900). The ASN stays in scope and its target, 103.30.248.1, is unchanged (owner, 2026-12-29).
- A failed reverse DNS lookup on a router that could be the hub is flagged in `escalations.md`; results don't change (owner, 2026-12-26). More than five such addresses in one run raise a single resolver flag. Addresses already in `LOCATED_ROUTERS`, or on an in-region network or exchange LAN, aren't flagged. Live in the working tree since 2026-12-27, committed 2026-12-29 after review.
- `LOCATED_ROUTERS` gains Telstra's 134.159.92.30 and 134.159.124.222 (Sydney, ping-confirmed, no reverse DNS; owner, 2026-12-29). Replay of the 61 cached corridor runs that cross them: one result changes (212239624, "hubs in several cities" -> #29 detour via Sydney) and 53 lose the lookup flag.
- Closed seven escalations (owner, 2026-12-29): Wallis #123, #126, #128, #129 (Los Angeles kept), NC -> AS23657 (silent hops on one probe) and the two Telstra lookup flags.
- An exchange crossing that reverse DNS can't place is flagged, not dropped quietly (owner, 2026-12-26). If an address beside the exchange port has no name, no city in its name, or its lookup failed, the crossing doesn't count and the probe is held: it files and corroborates nothing, and `escalations.md` gets one entry per router while it is open. A probe is not held when the answer is the same either way, and one that left the region either way still stops the other probes filing a contradicting detour or an in-region finding. `LOCATED_ROUTERS` gains USP's border router 202.158.204.194 (Suva), so #69 is not flagged. Replay of the 15 cached corridor runs: only #134's 237478718 changes, from inconclusive to flagged.
- Fixed: one reply from an exchange address no longer counts as crossing an out-of-region exchange. On a hop that answered from several addresses, every address not on the exchange must be named in the exchange's city (owner, 2026-12-26). #69 had read as Los Angeles because AARNet's Any2West port answered beside USP's router in Suva. Replay of the 15 cached corridor runs with such a hop (first reported as 29: 14 were fleet and test traces, wrongly replayed as a corridor): 3 change, both #69 runs and one #134 run (237478718), which loses its corroboration because SISCC's router has no city in its name. The fibre-floor check and its report-only sweep use the same filter (`counted_hops`), so they can't count a crossing the vote dropped.
- Fixed: a probe that stops short of the target, but shows a located router in another city after its last exchange crossing, no longer votes for the exchange's city (owner, 2026-12-26). #52 (PF -> AS17828) had escalated "detour hubs in several cities" for this reason. Replay of the 270 cached runs that could be affected: 39 change, and no new finding would be created. Recent runs behind #318 (FJ -> AS141368, filed Sydney, traces go on to Tokyo) and #320 (NR -> AS141470, filed Los Angeles, traces go on to Sydney) now count as local transit (#187, #293), so those two detours stop gaining corroborations.
- Closed the #52 and #69 escalations with Sydney kept (owner, 2026-12-26). The planned AS24390 target pin to 144.120.146.2 was not applied: in rehearsal #72 (PW) would have escalated as Los Angeles, and #69 still did.
- Finding #331 (candidate peering NC, AS45345 Nautile -> AS136402 Nautile SARL) is deleted: the two ASNs are one network, as for #221. It was filed because the same-network check ran when corridors were picked and retested, not when a run filed its findings; Nautile probes came along on runs aimed at AS136402 from AS141197. Filing now skips a probe whose upstream ASN is the target's sibling, for peering and local transit (owner, 2026-12-24). Such a trace no longer counts as decisive either, so the second target address is still tried for the real source. Report pathways 307 -> 306.
- The pip-audit job ignores GHSA-rr9w-vmjp-9cg9 (CVE-2026-137940, a Pillow `ImageMath` division crash, no fixed release yet). Pillow comes in through matplotlib and nothing here calls `ImageMath`. Remove the flag once a fixed Pillow can be locked (owner, 2026-12-24).
- Pinned AS45495 (VU) to 202.4.251.157, an address in its own space (owner, 2026-12-17). The cached 202.4.251.1 loops inside AS45935 from probe 1069 (#347's vantage), and so do .173, .169 and .165; .157 is reached from the probes behind #347, #116 and #117. Their retests are recorded: #116 and #117 keep Sydney, #347 holds as local transit. AS45495's offshore check now pings only .157.
- Relabelled #170, #171, #172 (FM, GU, NC -> NR AS152706) Tokyo -> Sydney, #174 (VU -> NR) Los Angeles -> Sydney, #31 (FJ -> AS9751, from the Tonga probe) San Jose -> Portland and #129 (VU -> WF) Tokyo -> Los Angeles (owner, 2026-12-17: "yes, apply all the rulings"). Neotel added Starlink (AS14593) as an upstream (first announced 2026-12-09 00:46 UTC), so Nauru paths now leave via Sydney. Eight runs corroborate the new labels for #170, #171, #172, #174 and #31; #129 has none yet. Backup `findings.db.bak-20261217-pre-rulings`.
- Wave's 174.127.138.44 and 174.127.150.87 (Portland, ping-confirmed) and Orange's 81.52.200.98 (Los Angeles, placed by its RTT gap) added to `LOCATED_ROUTERS` (owner, 2026-12-17). 81.52.200.98 isn't announced in BGP, so the network guard returns no_owner and #119 and #129 keep escalating, with that reason.
- Closed 11 escalations, 2 left open (Neotel forged path, NC -> AS4638 latency): #92, #119, #123, #126, #128 keep their filed cities; #170, #171, #172, #174, #31 and #129 relabelled; probe 62046 Starlink flip reviewed. The AS45495 pin to 103.72.90.1 was not applied (AS132254's prefix; it would retarget #116 and #117).
- Recorded: probe 11691 (USP Tonga) has run about 80 ms slower on its first link since 2026-11-24. No finding is affected: the 40 runs since then pass the latency-floor check with and without the delay.
- Fixed: the known slow Fiji-IXP crossing on NC AS45345 -> AS4638 is no longer re-appended to `escalations.md` while its entry is open and the delay is at most 26 ms over the hop before (2026-12-16). Each retest had added three duplicates.
- Fixed: an unrecognised routing loop that never reaches the target no longer supplies a local-transit finding (2026-12-16). #347 (VU AS45935 -> AS45495) was filed from such a trace (253612941) and now rests on 253616122, from the same probe seven minutes later. Backup `data/analysis/findings.db.bak-20261216-pre-347-refile`.
- Relabelled #32 (FM -> AS9751) San Jose -> Portland, #34 (MP -> AS9751) Honolulu -> Portland, #55 (PF -> AS17893) Los Angeles -> Tokyo, #266 (NC -> AS154100) Sydney -> Tokyo and #303 (TO -> AS140504) Sydney -> Los Angeles; #329 stays Sydney (owner, 2026-12-14: "yes, apply the relabels, close those entries, commit and push"). Closed 12 open escalations and one raised while applying; 3 stay open (AS152706 forged path, NC -> FJ latency, #174).
- An Any2West crossing now counts as Los Angeles when choosing and checking a detour hub (owner, 2026-12-14). Its two-city registry name matched no hub, so retests of findings filed from it came back inconclusive or elsewhere; a replay of 107 cached runs shows #68, #70, #109, #112, #305 and #320 corroborating again. The registry and the detour-stops map keep both cities.
- Known routing loop: AARNet Suva and USP for 144.120.0.1 (113.197.15.213 and 202.158.204.194).
- Closed 11 duplicate, expected and reviewed escalations, 13 left open, and fired 12 hub retests for #32, #34, #55, #266, #303 and #329 (owner, 2026-12-11: "yes, close the 11 and run the retests"). The retests stalled in a RIPE Atlas outage. Relabels were rehearsed on the cached flagged runs; none applied, no findings changed.
- Router location: HE `100ge0-0-0-4.core3.syd1.he.net` (184.104.194.234, AS6939) filed **confirmed Sydney** (owner, 2026-12-09), from one-off ping 250438801 out of Sydney, Melbourne and Brisbane probes: 0.94 ms (AS153346) and 1.80 ms (AS16552) from Sydney, 12.5 ms Melbourne, 16.6 ms Brisbane. The routine run 250429084 had left it unplaced (its Sydney probes reached HE at 15 and 31 ms). Now on 36 current detours. Backup `data/analysis/findings.db.bak-20261209-pre-he-syd1`.
- Retired #309 (GU AS17456 PDS -> AS152735 Guam Exchange, filed via BBIX Tokyo) as filed under the wrong source (owner, 2026-12-09: "retire #309"). Probe 23039 is dual-homed and picks its uplink per destination: both detour runs (229248161 on 10-29, 236239545 and 236240492 on 11-11) left on Teleguam DSL, and their stored chains begin AS9246. Both runs on PDS's own uplink are local: 243245785 (11-24, 0.9 ms) and the pinned retest 250440828 (12-08 23:11Z, three hops, 103 ms only because the probe's PDS link was congested; its built-in k-root trace saw the PDS gateway at 106.6 ms at 23:08Z, 0.6 ms otherwise). The 12-07 rotation run 249639756 didn't use 23039. Removed 1 finding, 3 corroborations, 3 retest attempts and 16 router-detour links; `tested_pairs` keeps the pair. Backup `data/analysis/findings.db.bak-20261209-pre-309-retire`. Findings 313 -> 312, pathways 303 -> 302, Tokyo 20 -> 19 detours.
- Relabelled #38 (PG -> AS9751) San Jose -> Portland, and #43 (MP -> NC AS17480) and #47 (PW -> NC AS17480) Tokyo -> Sydney (owner, 2026-12-09: "apply all three relabels"). Every cached run reads the new city: #38 6/6 via Equinix San Jose then Wave Portland, #47 6/6 via BBIX Tokyo then Superloop Sydney, #43 all via Sydney (Superloop, later HE and Equinix Sydney). The old labels were the first exchange crossed, from before the last-city rule. Rehearsed on tree copies with the filed labels as control; retests 250419992, 250419998, 250420017 and 250420044 corroborate live. 250420011 and 250420030, to 103.23.55.1 on the CAN'L IX LAN, are artefacts and not filed; no target pin. Four hub-mismatch escalations resolved. Backup `data/analysis/findings.db.bak-20261209-pre-38-43-47-relabel`. Sydney 123 -> 125 detours, Tokyo 22 -> 20, Portland 15 -> 16, San Jose 5 -> 4; NC no longer depends on Tokyo.
- Target pin AS45879 (Orange, WF) -> `27.125.192.1`, no alternate (owner, 2026-12-04: "yes, switch the nightly target to 27.125.192.1"). The cached first pick 103.235.110.1 never answers: 21 of the 23 nightly Wallis retests from 11-17 to 12-03 were inconclusive. Rehearsed: #118, #120, #122, #124, #125 and #340 corroborate; #119, #123, #126 and #129 escalate as Sydney and #128 as San Jose; #121 and #127 are inconclusive. No findings changed. The monthly offshore check (one address for AS45879 now, not three) and the weekly Globalping SB traces use it too.
- Relabelled #121 (GU), #122 (MP) and #125 (PF), all to WF AS45879, Tokyo -> Los Angeles, and added Orange's Los Angeles router 81.52.166.62 to `LOCATED_ROUTERS` (owner, 2026-12-04: "go ahead, apply the three relabels and add the router"). Retests 248282262 and 248297154 (#122) and 248282268 and 248297304 (#125) corroborate. #121's two (248282255, 248282257) are inconclusive, so its label rests on reading the traces. 19 routers pinged and filed, 11 of them confirmed. The router entry alone changes no nightly result: the nightly target then, 103.235.110.1, never answers. Backup `data/analysis/findings.db.bak-20261204-pre-121-122-125-relabel`.
- The 15 busiest routers with no name and no ping are pinged and filed (owner, 2026-12-03: "run a Sydney group of pings against the list, then Portland, then Tokyo", then a Guam group, and Singapore for Tata). Confirmed: 154.18.97.50 (Cogent) and 202.167.227.222 (Equinix) in Sydney, 38.104.108.130 (Cogent) in Portland, 4.68.111.54 (Lumen) in Los Angeles. Likely: two Orange routers in Los Angeles and an Internet Multifeed one in Tokyo. Six unplaced, two silent. #306 gains a Sydney stop.
- Router locations are kept in a table (owner, 2026-12-03: "specific table for these records, and code to cover new routers that emerge", "knowing these routers are part of detours would be very handy data"). `router_locations` in `findings.db` has one row per router per ping run, never changed; `router_locations_export.jsonl` is the tracked copy, and a database rebuild loads it. `router_detours` says which public detours cross each router. `outputs/reports/router_locations.txt` shows both.
- `pacific-peering-router-locations` finds routers outside the region seen in 10 or more corridor traces from 3 or more runs in 45 days, with no city in their name and no ping on record, and pings up to 15 a run from three data-centre probes in each of nine cities (Sydney, Portland, Tokyo, Los Angeles, San Jose, Hong Kong, Singapore, Auckland and, at the owner's request, Guam). Confirmed routers are pinged again after 180 days. It only lists unless given `--fire`. The Sunday job runs it with `--fire`, the only step there that spends Atlas credits.
- Tests for `plan()` and `fire()` in `atlas/router_ping_check.py` (owner, 2026-12-03): `test_router_ping_check_fire.py`, 9 tests with only the Atlas client calls and `time.sleep` replaced. 12 deliberate breaks were each caught. No source change.
- Scenic routing in the report (owner, 2026-12-03: "do scenic routing build now"). `pacific-peering-detour-stops` counts the stops around the Pacific rim on each public detour's latest supporting traceroute, after every nightly batch and before the reports. The report has a "Findings: scenic routing" section and a tag on each detour with two or more stops (97 of 187 current detours). No finding or hub label changes. It stops, keeping the last good count, if over 10% of router names can't be looked up
- `pacific-peering-scenic-routing`, the monthly tube map page, and its addresses on the website (`/scenic-routing/YYYY-MM`, sitemap entry, build fails on a dead link). The December 2026 edition is published (owner: "yes, publish the December map") and replaces the preview, and the Sunday job builds each month's. Every edition is kept as published at its own address and listed on the page (owner: "i want to keep archives of those maps")
- Preview of the scenic routing page at `/scenic-routing` (owner, 2026-12-03): a tube map of detours that make two or more stops around the Pacific rim, 92 of 187 current ones. Hand-made from a one-off count, marked Preview, `noindex`, not linked from the report or in the sitemap. `reports/site.py` publishes `outputs/reports/scenic_routing/latest.html` when it exists. Detours whose newer retest came back as local transit are left out (#112, #139, #272, #303, #309, #320). The monthly version is still in design.
- Relabelled #36 (NU -> AS9751) Sydney -> Portland and #176 (NU -> AS154100) Sydney -> Los Angeles, and pinned retest target AS154100 (202.1.22.25, then 202.1.22.29; the cached first pick 202.1.22.1 never answered in 48 traces) (owner, 2026-12-03: "rehearse and apply #36 and #176, pin AS154100"). Retests 247687372, 247687385, 247687399 and 247687409 corroborate. With the pin, #266 (NC -> AS154100, filed Sydney) reads Tokyo on 3 of 3 probes; not relabelled.
- Retest of the single-probe hub disagreements against answering targets (owner, 2026-12-03). #36 goes via Portland and #176 via Los Angeles (both labelled Sydney), 2/2 traces each. #126 goes via Tokyo (labelled Los Angeles) and #129 via California (labelled Tokyo), from pings to routers with no city in their names; the sweep's "Sydney" for those two was wrong. #122 unsettled; #30 and #118 blocked (probe 22761 down). HE `core1.hnl1` checked: consistent with Honolulu. No findings or pins changed.
- Relabelled #74, #75, #78, #81 (-> MH AS24439) and #172 (NC -> NR AS152706) Los Angeles -> Tokyo, and pinned retest targets AS24439 (64.86.23.1, 103.202.148.254, 103.202.148.230) and AS152706 (103.36.150.1, 103.36.151.1) (owner, 2026-12-02: "apply all five and both pins"). The 10 pin retests 247479958..247479977 were classified live: 10/10 confirmed_detour, 22 corroborations, an attempt row each with its measurement ID. #172's escalation resolved. Backup `data/analysis/findings.db.bak-20261202-pre-74-75-78-81-172-relabel`.
- Pin retest of #74/75/78/81 (MH AS24439) and #172 (NR AS152706) against answering targets: 20/20 traces reach the target via Tata Tokyo -> Tata Piti (Guam); a Tokyo relabel rehearsed clean (10/10 corroborate, LA control 10/10 escalates). Relabel and pins proposed, not applied. No findings changed.
- New `pacific-peering-ix-rs-ping-check --findings IDS [--fire]` (owner, 2026-12-02: "build the route server ping test for the Guam four"). From probes on the source network it pings the route servers of the IX both networks share in the finding's economy (PeeringDB networks typed Route Server), the target's IX port and up to two target addresses. Verdicts: local_peering, stays_local, leaves, unclear, silent, not_measured. Local is <= 5 ms and leaves is >= 25 ms. Report only. First run, measurements 247469511..247469667: #225 AS3605->AS9246 at MARIIX is local_peering. Probes 329 and 64953 reach MARIIX .1 in 1.47 ms and Teleguam's port .9 in 1.50 ms; route servers .252/.253 reply in 9.5-10 ms, slow control-plane replies; the two Teleguam target addresses don't answer ping. #229, #256 and #260 are not_measured because their only probe, 23039 (AS17456), went offline at about 07:58Z, after the listing was cached. Exchanges abroad that both networks also use (BBIX Tokyo and Any2West for #225) are left out. `router_ping_check._wait` became the public `wait_until_done`.
- Scheduled retests now record their measurement ID whatever the outcome (owner, 2026-12-02: "fix the missing measurement IDs first"). The batch worker stamped `reverification_attempts` without one, so 732 attempts (every fresh retest; only parked measurements collected later kept theirs) had lost the link to their trace. `ClassifyResult.measurement_id` now carries the measurement classified (the last fired, or the collected one), and the worker passes it, also on the after-writing error path. A dark first measurement that was retried against a second address appears only in the log; one retest stays one row because the no-data rule counts rows in threes. Backfilled 723 of the 732 rows from logs/cron.log. Each was attributed only when exactly one open worker fitted the measurement's target and probes, and every one was checked against its target ASN. 9 rows stay empty: 2 were two attempts on one night, 7 had no log match. Backup `data/analysis/findings.db.bak-20261202-pre-attempt-ids`; the dump diff shows 723 lines, all in reverification_attempts.
- Stale router names fixed on #306, #312 and #321 (owner, 2026-12-02: "fix the text on #306, #312 and #321"). Their hubs had been relabelled (#306 to San Jose 11-16, #321 to Sydney 11-19, #312 Sydney) but `detour_ix_name` still named the first off-region router from before the last-city rule. Each now names the last off-region router on its two latest raw traces: #306 `ae0.cr3-sjc1.ip4.gtt.net` (San Jose; 242768548, 242771180); #312 and #321 `100ge0-0-0-4.core3.syd1.he.net` (Sydney; 245838480/245838969 and 246309309/246312650). `find_router_hub` gives the same result on all six with current code, there is no IXP crossing, and the hubs are unchanged. Backup `data/analysis/findings.db.bak-20261202-pre-306-312-321-names`; dump diff 3 rows; report text regenerated.
- Hub-router ping check (owner, 2026-12-02: "build it, run it once"). `pacific-peering-router-ping-check` pings each router named in a finding's `detour_ix_name` from up to 8 probes within 50 km of the city its hostname names: anchors first, then probes tagged as in a data centre, then probes on a curated list of hosting networks, one per network before repeats. It never uses home-broadband probes: in the owner's 247423264, Portland home probes took 21-50 ms to a router that Hetzner and Elevate reached in about 1 ms. Each reply limits how far the router can be from the city: the probe's distance plus 100 km per ms of minimum RTT. A location is `confirmed` only when probes on 2 networks put the router within 200 km. Without `--fire` it only prints the plan. Report only: `outputs/reports/router_ping_check.txt` plus history. New `atlas.client.fetch_probes_near`.
- First run (2026-12-02 11:01Z, 17 routers, measurements 247426393-247426598): 13 confirmed (every Cogent and Wave Portland router, the GTT and both Tata Los Angeles routers, Tata Tokyo, Telstra Global, AARNet and EdgeIX Sydney); HE `be5.core1.lax2` (1.99 ms) and HE `core1.pdx3` (3.21 ms) unclear; Superloop `bdr03-ipt-47bourke-syd` silent (unannounced 103.200.13.0/24); Cogent `be3578.agr51.syd01` doubtful at 183-228 ms, but in traces 245840411 and 221440484 it answers 0.003-0.04 ms after `be4131.ccr71.syd01` (confirmed at 0.8 ms), so it is in Sydney and its replies take a long way back. No finding changed.
- Target pin AS9751 (ASTCA) -> `103.117.168.1`, then `38.111.133.1` (owner, 2026-12-02: "apply all three"). The cached first pick 38.101.165.1 never answers: traces to it go dark after Wave's `cr1-fdcp` and, where they cross Equinix San Jose, read as San Jose. Rehearsal runs 08:59Z: NC probes 7018/33674/63050 (247378916/919/923) and VU 64783 (247378928/931/934) all enter via Wave Portland; both pinned addresses answer from NC (283ms), 103.117.168.1 from VU (336ms). From VU, 38.111.133.1 is routed NTT -> Cogent Portland instead of Telstra -> Wave. A pinned ASN retries only its pins, so 38.101.165.1, 38.134.240.1 and 8.41.132/134.1 are no longer traced for AS9751.
- Offshore check `retry` mode (owner, 2026-11-26: "build the retry mode too"). The monthly clock now runs from the latest full run, complete or not. If that run left ASNs unmeasured, each later night re-measures only the registry ASNs that no run since it has measured (new ASNs included, untestable ones not), and plans `skip` once none is left. Before this, an incomplete full run (one lost single-address ASN, or the 2026-09-24 Atlas refusals) re-fired the whole sweep (256 + ~96 pings) every night until a run came out complete. A complete full run keeps the `new`/`skip` schedule, and `--full` still forces a sweep. Reports from a retry run cover only the retried ASNs, as a `new` run's do. Still ASN-level: an ASN with several addresses that loses one keeps its verdict from the others, and the lost address waits for the next full run.
- Thursday re-collect in `nightly_corridor_testing.sh` (owner, 2026-11-25: "add the recollect step to Thursday's nightly run"): runs `pacific-peering-ipv6-fleet --recollect` and `pacific-peering-rov-cloudflare --recollect`, then rebuilds report.txt/html only if the ROV history changed. `--recollect` now writes nothing when the re-read results match the stored snapshot (ignoring `recollected_at`), so a normal week isn't rewritten or committed; checked live on the already re-collected 2026-11-24 snapshots (both "unchanged; nothing written").
- `--recollect` for `pacific-peering-ipv6-fleet` and `pacific-peering-rov-cloudflare` (owner, 2026-11-25: "go ahead with both"). It rebuilds the newest history snapshot from that week's own measurement IDs and the results Atlas holds now, keeps the week's probe list, tags and target RPKI states as recorded, replaces the history line in place, and rewrites the report against the weeks before. No measurements are created. Trigger: RIPE Atlas failed one-off measurements platform-wide during the 2026-11-24 nightly run (15:00-16:00 UTC: 31,242 Failed vs 688 Stopped, against 882 vs 24,657 the night before; normal again by 18:00 UTC). All 31 of the night's measurements ended Failed, and the Wednesday checks recorded every probe as no_result/inconclusive although most results landed within the hour. Re-collected the same day: IPv6 fleet 243493079/243494654 (12 false "-> no_result" changes gone; KI 1008228's lost `system-ipv6-works` tag remains, a probe-registry change); ROV 243496559/243498458/243502733/243504657 (verdicts back for about a third of the probes; v4 valid had only 16 of 35 results). Snapshots carry `recollected_at` and the report says so.
- Location pattern `\.hnl\d+\.he\.net$` -> Honolulu, Hurricane Electric's Honolulu routers (owner, 2026-11-24, on #309). GU probe 60703 reaches HE `gum1` at 2ms, `hnl1` at 68ms (floor ~61ms), `lax2` at 129ms (212241945); 411 appearances on 11 probes in the cache. Scoped to he.net; Level3's `hnl1-ar3` is not yet checked. Replay of all 196 detour findings' latest runs: only #309's 11-11 run changes (Los Angeles -> Honolulu, still escalating against the filed Tokyo).
- Globalping SB report tags satellite paths (owner, 2026-11-23: "add the satellite label to the report"). A trace whose AS path crosses a satellite operator ends with `| satellite <operator> (<orbit>)`, and the header says a GEO hop alone adds about 0.5 s. The trigger was the SB -> NU AS10025 trace at 596 ms (Kacific GEO, leg ~558 ms, matching Atlas probes 7588 and 65653; see the #328 escalation). The satellite list moved from `reports/data.py`'s private `_SATELLITE_OPERATORS` to `analysis/satellite_operators.py` with an orbit per operator (Starlink LEO, SES GEO or MEO, Kacific GEO); the site reads it from there.
- Globalping Solomon Islands corridors (owner, 2026-11-23: "add the Globalping step for SB corridors", "use all Globalping probes"). New `pacific_peering.globalping` package and `pacific-peering-globalping-sb` (dry run by default, `--fire` to measure). Atlas had no connected SB probe; Globalping's SATSOL AS132468 Honiara probe was verified the same day (SISCC AS139609 at 0.5 ms, IX Australia NSW at 38 ms). Every Globalping probe in the in-scope economies is used: SB probes trace to every target ASN, the others to each SB target ASN, one ICMP traceroute per target via `list_target_ips` (pins and excluded prefixes apply). Unauthenticated, with a 240-test budget under Globalping's 250-an-hour limit. Writes `outputs/reports/globalping_sb.txt` and `globalping_sb_history.jsonl` (raw JSON in `data/globalping/raw/`), flags traces faster than fibre allows, and files no findings. Runs Wednesdays from `nightly_corridor_testing.sh`. First run: 121 measurements, 165 traces, 81 reached the target.
- Prefix override 103.200.13.0/24 -> AS38195 (Superloop's unannounced Los Angeles border routers, `bdr01-ipt-624sgran-lax`), with a guard (owner, 2026-11-19: "F1 option 2"; F1 of `temp/escalation_reviews_2026-11-19/review_remaining.md`). New `PrefixAsnOverride.needs_ris_for_adjacency` (Superloop True, TFL's core False): a step into the target that is contiguous only through such hops (`AsHop.contiguous_via_override`) counts as contiguous only when RIS agrees; otherwise `check_neighbor_agreement` reads it as a gap (`override_step_unconfirmed`) and the router-hub rule skips that probe. Rehearsed on a findings.db snapshot over the 123 cached measurements with a 103.200.13.x or 202.137.178.x hop (current main vs this change): 95 identical; 5 NC AS45345 -> FM AS45193 runs lose their 3 "router address has no single BGP owner" escalations each and corroborate #110 (Los Angeles) as well as #233; 211259107 (NC -> GU AS3605, September) goes from escalated to inconclusive, nothing filed, keeping the September decision (without the guard it filed a detour via Los Angeles, or a candidate peering AS38195 -> AS3605 without PTRs); the other 22 differ only in AS-path contiguity. A first version that guarded every override dropped the corroborations of candidate peerings #276/#279/#296/#313 (TFL core, accepted with the #276 relabel 2026-10-18), hence the per-override flag. Live DB, caches, triangulation and escalations unchanged.
- Leasing check: an `ACKNOWLEDGED` (ASN, prefix) entry now also covers every more-specific prefix of that block for the same ASN (`leasing_check.acknowledgement`), in the flag keys, the report's reviewed/unreviewed lists and the public summary's verdict (owner, 2026-11-19: "apply F1 and F2"; F2 of `temp/escalation_reviews_2026-11-19/review_remaining.md`). New entry `(45411, "210.79.16.0/20")`: APNIC registers the /20 AU (APCSNET), it has been in `EXCLUDED_TARGET_PREFIXES` since 2026-11-09, and AS45411 spans PNG and Sydney. This covers the 210.79.16.0/21 and 210.79.16.0/24 flags of 2026-11-14 (the only two unacknowledged flags in the stored history; re-checked from `leasing_check_history.jsonl`, no live run) and the other more-specifics RIS shows AS45411 announcing inside the /20, which would otherwise escalate one by one as they enter the RIS cache. Another ASN, or a prefix outside the block, still flags. Fixture tests only.
- Stale `detour_ix_name` on the AS23657 Portland findings fixed (owner, 2026-11-19: "fix the stale IX names on #67, #237 and #311"). Each now names its last off-region router in the router-hub form used for #65/#66, read from the raw hops of its two latest runs (both agree, no IXP crossing in either triangulation): #67 NU "AS17993 (Vodafone Samoa)" -> `be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)` (234374576, 227789050); #237 TO "Equinix Sydney" -> `be2467.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)` (236863495, 229251872); #311 NR "lax-b3-link.ip.twelve99.net (router in Los Angeles, ...)" -> `be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)` (238218647, 238217874). The old names came from the 09-16/09-20 202.4.47.1 runs and the pre-11-16 first-router rule. Hubs unchanged (Portland). Dump diff: 3 rows. Report: Equinix Sydney detour entries 36 -> 35. Backup `data/analysis/findings.db.bak-20261119-pre-ixnames`. Export and reports regenerated; map unchanged.
- AS23657 retry list fixed to its pinned fallbacks (owner, 2026-11-19: "fix the retry list to 67.218.49.1 and 202.70.115.1"). `PINNED_TARGET_IPS` now maps an ASN to a tuple (target first, then retry alternates), and a pinned ASN's `list_target_ips` returns only those, not the cached prefixes. AS23657: 38.134.236.1, 67.218.49.1, 202.70.115.1 (all on the Portland path per `temp/as23657_routing_2026-11-19/report.md`). Previously the alternates were the cached 202.4.47.1 (Sydney via Vodafone Samoa) and 67.218.48.1 (a border router that replies via Sydney), either of which could raise a false hub mismatch on a retry. Unpinned ASNs unchanged.
- Per-ASN target pins: `atlas.targets.PINNED_TARGET_IPS` puts a fixed address first in `list_target_ips` (and so `pick_target_ip`), ahead of the first-sorted RIS prefix; the cached prefixes follow as alternates. The nightly reverification fires the first entry (`run_batch` -> `_pop_reverify_candidate` -> `_candidate_from_finding`, no `target_ip` for in-registry targets -> `classify_corridor` -> `list_target_ips`), so a weekly RIS refresh can no longer move a finding's retests to another prefix. First pin: AS23657 (Blue Sky) -> 38.134.236.1 (owner, 2026-11-19; `temp/as23657_routing_2026-11-19/report.md`). Its retests had moved from 202.4.47.1 (Samoa-registered /24, Sydney via Vodafone Samoa) to 38.134.236.1 (Portland) between 10-18 and 11-05 when the cache changed. Covers #65, #66, #67, #237, #311 and #287; #287's local-transit evidence rests on the 202.4.47.1 path, and a per-finding pin for it is left for the owner. No address changes today: 38.134.236.0/22 already sorts first.
- `docs/kacific_per_prefix_upstreams.md`: Kacific (AS135409) finding. Of 153 IPv4 prefixes checked (Kacific's 26 plus its 10 RIS customers'), 45 reach the internet through Kacific, and each enters through one regional upstream group (OneQode AU, PLDT/HGC PH, Mora/Indosat ID, SG.GS SG, PTCL/Nexlinx PK); only 103.70.66.0/23 is split. Niue (AS10025) enters only via OneQode Sydney; the two-reply RTT pattern toward 202.59.4.1 (#326-#328) explained as gateway then GEO round trip (inference). Report-only, Kacific only (owner, 2026-11-16).
- AS21996 (Guamcell, GU), AS10025 (IUSN Foundation, NU) and AS45411 (APCS, PG) join `supplementary_asns.py` on the owner's direction (2026-11-09). None is labelled with its Pacific economy in APNIC's delegated stats. AS45411's Australian 210.79.16.0/20 is added to `EXCLUDED_TARGET_PREFIXES`, so tests trace only to its PG-registered 103.153.158.0/23. The registry goes from 162 to 165 ASNs at the next weekly refresh.

### Fixed
- Three mypy errors in `atlas/router_ping_check.py` (owner, 2026-12-03). Types only, no change in behaviour; `mypy src/` is clean again.
- AS136996 no longer appears in the report (owner, 2026-12-03: "no longer to be mentioned in the report nor analyzed, it has been confirmed they are not a Vanuatu based network"). It has been out of the analysis since 2026-09-24, but the data-quality appendix still listed it and called it a real Vanuatu company. `ExcludedAsn` has a new `in_report` flag (default true); the AS136996 entry sets it false and stays in `EXCLUDED_ASNS`, because APNIC delegates the ASN to VU. Appendix 9 -> 8 entries, no other count changed. `probe_pathways.txt` (last built 2026-09-17) and `presentation.md` (last edited 2026-10-22) still named it and were regenerated. An excluded ASN can also no longer become a corridor source if an Atlas probe connects on it: sources come from the probe registry, which `EXCLUDED_ASNS` did not filter (`EXCLUDED_ASN_SET` in `corridor_backlog.py`; no excluded ASN has a probe today). Tests: `test_data_quality_issues.py`, `test_corridor_backlog_excluded_asns.py`.
- Findings #35 (NC -> AS9751) and #41 (VU -> AS9751) relabelled San Jose -> Portland, with the AS9751 pin (owner, 2026-12-02). Rehearsed on tree copies: as filed, the pinned runs escalate (Portland) and only the dark 38.101.165.1 run from NC corroborates San Jose; relabelled, all 4 target-reaching runs corroborate. Their router-hub notes had pointed to Portland since 10-28. Applied with `detour_ix_name` `Equinix San Jose, then be3.cr4-pdx.bb.as11404.net (router in Portland)` (#35) and `be3.cr4-pdx.bb.as11404.net (router in Portland, no IXP crossing)` (#41); 247378916/919 and 247378928/931 classified live. Report: Portland 11 -> 13, San Jose 8 -> 6, Equinix San Jose entries 3 -> 1. Backup `data/analysis/findings.db.bak-20261202-pre-35-41-relabel`.
- Finding #40 (TV AS23917 -> AS9751) relabelled Sydney -> Portland (owner, 2026-12-02: "relabel to Portland"). Probe 7588's path has been Suva, HE Sydney, HE San Jose, Wave AS11404 Portland (`be1.cr4-pdx`, 220ms), then Pago Pago (311ms) since 09-16; the Sydney label came from the original Equinix Sydney crossing. The HE -> Wave handoff moved from private at Palo Alto (to 11-18) to Equinix San Jose (12-01 on), and dark traces to the nightly target 38.101.165.1 stop at that fabric and read as San Jose (escalated 12-01). Retests 247373142/144/149 from 7588; rehearsed on tree copies over all 7 cached runs: Portland corroborates 224428877, 247373144, 247373149; Sydney (control) corroborates none; San Jose corroborates only the two dark 38.101.165.1 runs. Applied: `detour_ix_name` `Equinix San Jose, then be1.cr4-pdx.bb.as11404.net (router in Portland)`, 247373144/149 classified live (confirmed_detour). Report: Sydney 125 -> 124, Portland 10 -> 11, Equinix Sydney entries 37 -> 36. Backup `data/analysis/findings.db.bak-20261202-pre-40-relabel`.
- Corridor batch skips a source economy with no connected Atlas probe instead of firing `country=` (owner, 2026-12-02: "do 2"). Cook Islands probe 22761 (AS10131) went Disconnected 2026-11-30 05:36Z, leaving CK with none; the `country=CK` fallback got 400 Bad Request and logged a traceback per corridor (3 on 12-01, 5 on 12-02: retests of #49, #68, #73, #108, #118). `_fire_measurement` now checks tonight's probe listing and raises `NoSourceProbe`; `classify_corridor` returns outcome `no_source_probe` without calling Atlas, marking the corridor tested or escalating; the worker skips that pair for the rest of the run; no reverification attempt is recorded, so the finding keeps its turn and is retested the first night a probe is back. An unreadable (empty) listing still falls back to `country=`. Dry run on the 12-02 listing: CK skipped, PG fires.
- AS45924 (Global Technologies Limited, PG) excluded as `offshore_hosted` (owner, 2026-11-26: "exclude AS45924 202.171.240.0/21 as offshore hosted"). The 2026-11-26 offshore check (244393111) had 202.171.240.1 at 14.05ms and 15.12ms from two Melbourne networks (AS134090, AS151660) against a 31.6ms floor to Port Moresby, and 28.06ms from Tauranga (AS64073) against 42.8ms; it was unconfirmed on 10-25 and consistent on 09-24. RIS: the /21 mostly via PNG DataCo AS17828 (297 of 368 paths), the rest and the 202.171.242.0/24 and 202.1.52.0/24 (PNG Unitech, Lae) more-specifics only via Virtutel AS24516 (AU). The owner chose the whole ASN over a target-prefix exclusion, so the Unitech /24 leaves scope too. No findings targeted it. Registry 164 -> 163 ASNs (PG 41 -> 40); fishbowl, backlog (still 0), probe-gap and summary reports regenerated.
- Offshore check no longer loses a whole run to one Atlas timeout (owner, 2026-11-26: "fix the offshore check before tonight"). On 2026-11-26 02:32 the monthly full sweep's second-chance stage died on a 30 s `ReadTimeout` from a create POST. `_create_with_retry` caught only `HTTPError`, so `run_check` wrote no history, report or escalations, and with no complete full run since 10-25 the next night would re-fire the full sweep (256 + 96 pings). Atlas had in fact created that ping (244221908, AS139263 PF to 103.166.70.9, 16 probes, Stopped): 68 creates were logged and Atlas holds 69. Now only a 4xx counts as a refusal (the concurrency cap is still retried). A timeout, dropped connection, 5xx or unreadable reply is looked up after 60 s by exact description and `start_time__gte` (new `atlas.client.find_measurement_by_description`; Atlas ignores `creation_time__gte`, "Unknown filter", checked live). A measurement that is found is adopted, Atlas having no record means one re-POST, and a failed lookup leaves the address unmeasured rather than risk a duplicate. After the pings are spent, a failed status poll counts as still running, a failed results read leaves only that address unmeasured, and probe metadata (new `atlas.client.fetch_probes`, previously a bare `requests.get`) gets 5 attempts a minute apart before raising. It is never judged without locations, which would read offshore as consistent. Checked live with no credits: the lookup finds 244221908, and the plan for tonight is `mode=full`, 256 addresses. A run left incomplete is now retried by the new `retry` mode (see Added).
- IPv6 fleet diff: a week where a probe returned nothing (`no_result`) is now a gap, like `not_measured`, not an access change in either direction. The 2026-11-24 outage week listed 12 false "reached/no_reach -> no_result" changes and the next week would have listed the reverse.
- The IXP rule now files the last city outside the region, as the router rule does (owner, 2026-11-24, on #101: "relabel to Portland, do the code fix too"). Each probe takes its last out-of-region IXP crossing; a router placed by hostname after it, on a trace that reaches the target and passes the network guard, sets that probe's city (#101: BBIX Tokyo, then HE `core1.pdx3` -> Portland). A router after the crossing that can't be placed (too fast, unmapped, fishbowl-owned, no single origin) escalates with the router rule's reason instead of filing the IXP city, and probes that end in different cities escalate as "detour hubs in several cities" instead of filing by probe order (Fable review). Replay of all 196 detour findings' latest runs against HEAD: 193 unchanged; #27 now corroborates Sydney; #143 (Tokyo -> Sydney) and #309 (Tokyo -> Los Angeles) now escalate "detour hub differs".
- AS132462 (Bemobile Solomon Islands, SB) excluded as `offshore_hosted` (owner, 2026-11-24: "it's a dead brand"; "either been hijacked or sold"). Since 2026-08-08 its 103.21.248.0/22 has been upstreamed only in Bangladesh behind AS38008 (Hong Kong); 326 of 326 RIS paths end `38008 45904 132462` (2026-11-23), and 103.21.248.1 answers in 2.5ms from Hong Kong against a 61ms floor to Honiara. Findings #15 (PG AS38008 -> AS132462, candidate peering, AS38008 mislabelled as Telikom PNG) and #314 (NR -> AS132462, detour) removed with 7 corroborations; findings 288 -> 286, in-scope ASNs 165 -> 164 (SB 10 -> 9).
- Local-IXP latency escalation text: when the excess can't be computed (exchange hop missing from the parsed trace), the detail now says so and gives the allowance it would have used, instead of calling the hop's own reply "above" an allowance meant for the excess (`_local_ixp_flag_text`). The excess and leg_in now share one "last answering hop before the exchange" helper (`_rtt_before_ms`), so they can't drift apart. New classify-level test (`test_local_ixp_latency_classify.py`) drives 235633070 / probe 7018 through `classify_corridor` and checks the "14.0ms allowed" detail; a unit test covers an exchange missing from the registry. Owner, 2026-11-19: "go P1 and P2" (`plan/2026-11-19_escalation_fixes.md` P2.1-P2.3).
- Local-IXP latency check: leg_out now applies only to exchange ports confirmed remote (`auto_classify.REMOTE_IXP_PORTS`, keyed by PeeringDB ix_id and member ASN: Guam IX PNCC AS17893 -> PW, CenPac AS55722 -> NR), not to every member from another economy (owner, 2026-11-19: "go P1 and P2"; code review of `fbbb5e8`, `plan/2026-11-19_escalation_fixes.md` P1). FSMTC (AS10130, FM) has a local Guam IX port and was getting 24.6ms of slack; a PG member at Fiji-IXP would have got 52.6ms. With several members on a hop, leg_out is 0 unless all are listed remote ports (then the shortest leg), so ASN sort order no longer decides it; `member_asns: None` is safe. Over the cached in-fishbowl crossings: 23 old flags -> the same 6 (NC -> TFL at Fiji-IXP), no new flag. Escalation text now says "to a confirmed remote port".
- #66 (NC->AS23657) and #65 (FM->AS23657) detour hubs Sydney -> Portland (owner, 2026-11-19: "relabel #66 and #65 to Portland, pin 38.134.236.1"; `temp/as23657_routing_2026-11-19/report.md`). Routing into Blue Sky is fixed per prefix: the Samoa-registered 202.4.47.0/24, traced on 09-16 and 10-18, enters at Sydney via Vodafone Samoa (AS17993); Blue Sky's own space, including 38.134.236.0/22, enters at Portland (Cogent `pdx02` -> 38.104.108.130 -> Blue Sky 67.218.63.217). #66 failed the relabel test only on "no conflicting IXP run since 10-12", because its 10-18 Equinix Sydney run (224430028) traced 202.4.47.1; the owner ruled that a run to another prefix is not a conflict. Rehearsed on DB copies with current code: with Portland, #66's 240078520 (3 probes) and study runs 240298607/240318863 (probe 7018) corroborate at ~192ms (floor 99.33ms), and #65's 233088743 (3 probes) and the study runs (probe 7448) corroborate at 157.9-160.2ms (floor 71.21ms); the 202.4.47.1 runs escalate. With Sydney, every 38.134.236.1 run escalates. #66's 233087028 (11-05) escalates "router hubs in several cities" under either hub: probe 63050 is dark after Superloop Sydney and answers from the target at 283.6ms, the Portland-path RTT. `detour_ix_name` on both now uses the router-hub form (`be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)`), replacing "Equinix Sydney" and "AS17993 (Vodafone Samoa) -- international transit"; each note records the per-prefix split and the measurement IDs. Dump diff: 2 rows (#65, #66). Hub counts in the DB: Sydney 117 -> 115, Portland 6 -> 8; report Equinix Sydney entries 37 -> 36. Backup `data/analysis/findings.db.bak-20261119-pre-66-65`. Export, reports and map regenerated. #67, #237, #287 and #311 unchanged.
- #321 (NR->AS142245) detour hub Los Angeles -> Sydney, and #109 (FJ->FM AS45193) Sydney -> Los Angeles, reverting its 11-16 relabel (owner, 2026-11-19). #321 was filed from the first off-region router before the last-city fix; all 3 runs (231754568, 239432778, 239434797) end at HE `core3.syd1` (274-317ms, floor 40.39ms) and reach 198.15.17.1. #109's 4 runs (09-16 to 11-18) end at AARNet `bdr1.laxc.us` (179.8-241.6ms, floor 79.56ms) before Any2West, and reach AS45193. Rehearsed on DB copies with current code: the new hub corroborates every run, the old hub escalates every run. #55 -> Tokyo was not applied: its relabel test fails on one consistent last city, because 229249274 (10-29) is dark at hops 7-8 where `tyo1` sits and still reads Los Angeles. Only `detour_hub` changed (dump diff: 2 rows); existing corroboration notes, including #109's 11-18 note naming Sydney, are left as a record. Hub counts unchanged (one each way). Backup `data/analysis/findings.db.bak-20261119-pre-relabel`. Export, reports and map regenerated.
- AARNet's Los Angeles border (`\.laxc\.us\.aarnet\.net\.au$`) -> Los Angeles and Hurricane Electric's Tokyo routers (`\.tyo\d+\.he\.net$`) -> Tokyo (owner, 2026-11-19; `review_hub_mismatch.md` 4.1-4.2). The `lax\d*` pattern needs a boundary after the digits, so `laxc` never matched. Evidence: TO probe 11691 reaches `et-0-0-0.bdr1.laxc.us` at 179.8ms, 133ms after AARNet Sydney, with the Any2West LAN next at 179.7ms (240076669); NR probe 1018134 reaches `ve101.core2.tyo1` at 75ms one hop after Guam (231076198); `be15.core1.tyo1` sits directly before BBIX Tokyo (213456317) and JPNAP Tokyo (231751013). The patterns match only these 10 cached names (1 AARNet, 9 HE); Cogent `tyo01` and GTT `cr4-tyo1` stay unmapped. Rehearsed on DB copies: #109 FJ->FM corroborates on all 4 runs via `laxc` with Los Angeles and escalates on all 4 with Sydney (its 11-16 relabel to Sydney was this naming gap); #55 PF->PW reads Tokyo on 3 of 4 runs, but 229249274 (10-29) is dark where `tyo1` sits and still reads Los Angeles. Latest runs of #303 and #314 now give a different hub from the filed one (#303 Sydney -> Los Angeles, #314 Los Angeles -> Tokyo); left for the owner.
- Local-IXP latency check allows cable legs and remote member ports (owner, 2026-11-19; `temp/escalation_reviews_2026-11-19/review_ixp_latency.md`, option B). It flags only when the excess beats 10ms + leg_in + leg_out, at stretch 1.5 on plain great-circle floors: leg_out = floor(exchange economy -> home economy of the port's member ASN), leg_in = floor(probe economy -> exchange economy) less the RTT of the hop before the exchange. The escalation text now gives the allowance and both legs. Over the 114 cached in-fishbowl crossings the old rule flagged 23, the new one 6: the 12 open Guam IX/GU-IX entries clear (PNCC .18 in Koror, CenPac .24 in Nauru, PW -> GU-IX cable) and the 6 NC -> TFL entries at Fiji-IXP still flag (FINTEL at 16ms has used the NC-FJ allowance; TFL replies via Sydney). The `_GUAM_IX_REMOTE_PORT` fixture (228736794) now clears.
- #91 (GU->TO) and #97 (PW->TO) detour hubs reverted Los Angeles -> Sydney (owner, 2026-11-17). Their runs since 10-18 cross Los Angeles, then end at Telstra's `chw-edge903.sydney.telstra.net` (188-310ms) before Digicel Fiji and Tonga; their 09-16 runs end at Telstra Global `sydp10`. Both were Sydney before the 11-16 relabel, which read Los Angeles only because neither Telstra name had a pattern. Rehearsed on a DB copy: with Sydney all 6 runs corroborate, with Los Angeles all escalate. Only `detour_hub` changed (2 rows). Hub counts: Sydney 112 -> 114, Los Angeles 45 -> 43. Backup `data/analysis/findings.db.bak-20261117-pre-revert-91-97`. Export, reports and map regenerated.
- Telstra's domestic Sydney names (`*.sydney.telstra.net`) -> Sydney, and HKIX member-port names (`*.hkix.net`) -> Hong Kong (owner, 2026-11-17). Every cached Sydney name sits within ~1ms of a router already placed in Sydney (Telstra Global sydp/sydo from VU and PG, AARNet mcqd from TO); the two HKIX names sit next to Telstra Global hkck/hkmi and IIJ hkg002bb01. The new patterns match only these 23 cached names. Melbourne, Perth and Adelaide telstra.net names are seen only from non-Pacific probes and have no hub coordinates, so they are not mapped; `*.lnk.telstra.net` customer links carry no city. Rehearsal: 26 of 67 traces through these addresses change hub, all to Sydney (18 from none, 8 from Los Angeles), none too fast; HKIX changes no hub. 9 of 29 finding-linked runs change: #96 PG->TO gains a Sydney corroboration; #91 GU->TO and #97 PW->TO now escalate hub-mismatch (runs since 10-18 cross LA, then end at `chw-edge903.sydney`; both were Sydney before the 11-16 relabel; left for the owner).
- #26 (GU->VU) and #86 (PW->PG) detour hubs reverted Los Angeles -> Sydney (owner, 2026-11-17). Yesterday's relabel read Los Angeles only because Telstra Global's `sydp` names had no pattern; with them resolving, every run of #26 (4) and #86's runs since 10-18 (2) end at `i-91.sydp10.telstraglobal.net`, above the fibre floor. Both were Sydney before the 11-16 relabel. Rehearsed on a DB copy: with Sydney, all 6 runs corroborate; with Los Angeles, all escalate hub-mismatch. #86's two runs from before 10-18 still escalate under either hub (the BBIX Tokyo LAN match at 101.203.88.74 its note already discounts); reverification fires fresh runs, so they are not replayed. Hub counts: Sydney 110 -> 112, Los Angeles 47 -> 45. Backup `data/analysis/findings.db.bak-20261117-pre-revert`. Export, reports and map regenerated; the map now also draws Hong Kong (every mapped hub is drawn, as San Francisco already was).
- Hong Kong is now a mapped hub (`EXTERNAL_HUB_LATLON`, 22.3193, 114.1694), and Telstra Global's site codes resolve: `sydo`/`sydp` -> Sydney, `hkth`/`hkck`/`hkmi` -> Hong Kong, both scoped to `telstraglobal.net` (owner, 2026-11-17). Evidence: PG probe 50365 reaches sydo-core04/sydo10/sydp10 at ~39ms, 0.1-0.4ms after Telstra's oxf-gw30.sydney.telstra.net; GU probe 65337 reaches hkck-core01 at 58.6ms, 0.1ms after HKIX (212458784); hkth12/hkmi01 sit just before HKIX on 213187876. All 22 such names in the PTR cache now resolve. Guam -> Hong Kong floor 33.27ms. The two unmapped-city tests now drop Hong Kong with monkeypatch, since every city in the pattern table has coordinates. Rehearsed on DB copies (old code from a worktree vs new): 220 of 256 probe traces through these addresses change hub, none too fast; 36 of 90 finding-linked runs change. Runs that went local-transit or inconclusive now corroborate existing Sydney detours (#27, #29, #90, #105, #132, #151, #156, #175, #280, #295); #290's NR runs would file NR->AS137890 via Sydney; #26 (GU->VU) and #86 (PW->PG), relabelled Sydney -> Los Angeles on 2026-11-16 while `sydp` was unmatched, escalate "detour hub differs" on every run since 10-18 -- their last off-region router is Telstra `sydp10`, Sydney. The other 12 relabels hold. No findings changed.
- OneQode router names are located by the router the address is on, not the first token (owner, 2026-11-16). OneQode names an interface `<far-end router>-----<VLAN>.<router it is on>`, so `gu-gnc-rt1-----Vlan780.au-gssyd-rt1` (103.151.64.7) is OneQode's Sydney router, not Guam: Guam probes reach it at ~70ms one hop after OneQode Guam (0.2-0.5ms), and the next hop is EdgeIX Sydney / IX Australia NSW within 1ms. New `au-gssyd` -> Sydney pattern; `...hk-mgi-rt1` (.207) now reads Hong Kong; `...jp-cc1-rt2` and `...us-la2-rt1` read unknown until confirmed. The RTI Guam GNC facility evidence now cites 218411496 (#272) instead of 211527961's Hong Kong address. Rehearsed on DB copies: of 28 finding-linked runs crossing those addresses, 12 change -- old Nauru runs corroborate the existing Sydney detours #310/#312/#319/#322, #328's run would file MP->NU (AS10025) via Sydney, #282's run escalates against #321 (filed via Los Angeles), and #290's runs escalate Hong Kong as a hub with no coordinates. No findings changed.
- Router-hub detours (Rule 2) now take the **last** off-region router on the trace as the hub, per the owner's last-hub-outside-the-region rule (#58 2026-11-02, #33 2026-11-06); `find_router_hub` used the first. A too-fast name anywhere still wins, so an impossible PTR is never hidden behind a plausible one. On 2026-11-16 the first and last cities differed on 92 of 208 recorded router-hub runs, and 46 of the 118 runs the new hub-mismatch check would have escalated actually leave via the filed hub. Replay of the 113 earlier mismatch measurements: 7 hub-mismatch escalations remain, all on findings held for owner review.
- 14 detour hubs relabelled to the last off-region city seen on every target-reaching run since 2026-10-18, each RTT above the fibre floor and with no conflicting IXP-based run (owner, 2026-11-16): #21 GU->FJ and #22 NU->FJ to San Jose; #26 GU->VU, #55 PF->PW, #86 PW->PG, #91 GU->TO, #97 PW->TO, #174 VU->NR to Los Angeles; #67 NU->AS, #237 TO->AS, #311 NR->AS to Portland; #109 FJ->FM, #312 NR->WS to Sydney; #306 NU->VU to San Jose. Held (mixed cities, a conflicting IXP run, or one measurement): #31, #32, #40, #47, #65, #66, #92, #125, #172, #321. Hub counts: Sydney 116 -> 110, Los Angeles 44 -> 47, Tokyo 21 -> 19, San Jose 5 -> 8, Portland 4 -> 6. Export, reports and map regenerated.
- A detour run that leaves the region through a different city from the filed finding's hub now escalates ("detour hub differs from the filed finding") instead of adding a corroboration; a known local-transit edge on the same trace is still refreshed. #51 (filed Sydney) had taken a Portland trace on 2026-11-02 (231073937) and a Los Angeles one on 2026-11-15 (238217235). A Rule 2 router hub also no longer counts when the trace goes dark before the target AS: no hop data, so inconclusive. Owner rulings, 2026-11-16. The parked-collection path was not the cause; RIS agreement made the probe decisive, so an on-time run skips the alternate-prefix retry as well. Existing rows untouched: 61 of 196 detour findings carry router-hub corroborations from another city (113 measurements; 48 never reached the target).
- Rule 0 (Starlink/proxy egress) now sees past a probe's own public LAN. Niue probe 64391 sits on public Telecom Niue space, so its 2026-11-11 Starlink failover traced as [AS55885, AS14593, ...] and passed as Telecom Niue; probe watch logged its egress as AS55885. Parsed traces now keep Atlas `src_addr` (`source_address`), triangulations record its ASN (`source_lan_asn`), and `auto_classify.egress_guard_asn` checks the network after that LAN. Rule 0, `_is_decisive`, probe watch and the feasibility sweep use it. Probes on private LANs are unchanged. No existing finding was affected.
- Transient API failures are retried twice before they raise. This covers the Atlas measurement status and results reads (timeouts, dropped connections, 5xx and 429; a 4xx still raises at once) and RIPEstat's two calls in `fetch_rpki_status`. Two weekly ROV runs died on single failures: a RIPEstat 500 in the RPKI pre-check (2026-11-11) and an Atlas 30 s read timeout polling 236756255 just after creating it (2026-11-12). The shared Atlas reads also cover the IPv6 fleet check and the corridor batch, which now parks a measurement only after the retries fail. `fetch_rpki_status` still raises when every attempt fails, so a failed lookup never counts as an RPKI state.
- The nightly and weekly cron commits no longer end with `Co-Authored-By: Claude Sonnet 5` and `Claude-Session` lines, per the owner's no-attribution rule (2026-11-10). The unattended daily-check prompt (outside the repo) no longer asks for the trailer either. Older commits are left as they are.
- ASPA is cited as `draft-ietf-sidrops-aspa-profile`, not RFC 9582. RFC 9582 is the ROA profile; ASPA has no RFC yet (datatracker, 2026-11-07: revision 30, submitted to the IESG, AD Evaluation). Fixed in the report.txt/html ASPA headings, `auto_classify`'s ASPA-confirmed note, and docstrings in `store`, `reports/data` and `discovery/cloudflare_radar`. Finding #280 (GU -> AS140504, ASPA-confirmed 2026-10-10) had the wrong citation in its stored note; only that string was replaced (DB backed up first). `tests/test_aspa_citation.py` keeps "RFC 9582" out of `src/` (owner, 2026-11-07).
- Findings #77 (MP -> AS24439) and #84 (VU -> AS24439) change their detour hub to Los Angeles, the Tata city each path leaves the region from before Piti, Guam. #77 was Sydney, and MP traces have entered Piti from Tata Los Angeles on every trace since 2026-09-21. #84 was Tokyo, and all 11 VU traces enter from Tata Los Angeles. Hub counts: Sydney 115 -> 114, Los Angeles 42 -> 44, Tokyo 22 -> 21 (owner, 2026-11-06).
- Every other PTR lookup under `src/` now goes through `ptr_lookup` too (owner via the sysadm session, 2026-11-06): `router_location.reverse_dns`, used by the nightly auto_classify router-hub check and `router_detour_sweep`, and `hop_geolocation.geolocate_hop`. They share one process-wide 10/s limiter with `resolve_ptrs`. Names and no-PTR answers are lru-cached. A failure is retried once, then returns None with a warning and is never cached. The old thread-plus-2s-cap `gethostbyaddr` wrapper is gone. `tests/test_no_system_resolver_ptr.py` fails if `gethostbyaddr` or `getnameinfo` reappears anywhere under `src/`.
- Convergence report PTR lookups no longer go through lab's Pi-hole. The first runs (2026-11-06 15:03-15:16 AEST) sent ~4,600 in-addr.arpa lookups from 16 unthrottled `gethostbyaddr` workers via ::1. That tripped Pi-hole's 1000/min per-client limit twice, and each time it REFUSED all of lab's DNS (github.com, api.anthropic.com, cloudflared, the heartbeat), at about 15:04-15:08 and 15:13-15:16. The second time came from re-running the old code. The 967-vs-1003 router drift was this rate limit, not load. New `analysis/ptr_lookup.py`: dnspython straight to unbound at 127.0.0.1:5335, one `RateLimiter` capping both passes at 10 lookups/s, NXDOMAIN/no answer cached as no-PTR, and REFUSED/SERVFAIL/timeout raised as `PtrLookupFailed` (never cached, retried once, counted in a report-header warning). First capped run: 702 lookups in 75 s, 808 names (+75 that had been REFUSED) and 660 no-PTR cached. 42 addresses fail on both passes because their reverse zones SERVFAIL or time out at the authoritative servers. Reported by the sysadm session; Pi-hole's limit is unchanged.

### Added
- `docs/mh_tata_piti_dependency.md`: Marshall Islands finding. 115 of 120 traces into AS24439 cross Tata at Piti, Guam; RIS shows Tata as its only upstream; HANTRU-1 is MH's only in-service cable. Per-economy evidence with measurement IDs, the 5 exceptions, limits, and two hub labels (#77, #84) for owner review (owner, 2026-11-06).
- Convergence report: "always-crossed" section with an RIS upstream check. For each economy pair with >= 3 traces, it lists the routers every trace crossed, and shows routers with >= 3 such pairs. Each pair gets a verdict from the source's and target's only-upstream chain in RIS (`analysis/ris_upstreams.py`, fishbowl `neighbors`, upstreams under 2% of observations ignored, chain followed through in-scope networks): dependency (the single off-region exit is the router's own network), single upstream (a single exit through another network), preferred path (both sides reach more than one off-region network) or unknown. A one-upstream chain that ends at a multi-homed in-scope network, such as NC AS17480 -> OPT-NC AS18200, counts as preferred path. First run: 30 routers, 44 dependency / 43 single upstream / 79 preferred path / 1 unknown. The dependencies are MH via Tata only (AS24439 -> AS6453; qhar1/qhar2.pv4-piti in Guam, LA and Tokyo), WF via Orange only (AS45879 -> AS5511), NU and PF via ONATI -> GTT (cr8/cr10-lax2), and the USP "Tonga" probe AS24390 via AARNet (owner, 2026-11-06).
- Transit router convergence report (`analysis/convergence.py`, `pacific-peering-convergence`, weekly from the discovery refresh): lists routers on out-of-scope networks that the cached traces show carrying corridors between many Pacific economies, written to `outputs/reports/convergence.txt`. Shared transit means >= 3 source economies and >= 3 target economies. Target access means >= 3 sources and < 3 targets, usually a target's own upstream. Source-side routers are counted but not listed. Interfaces are grouped into routers by PTR name with the interface label removed; a PTR shared by several addresses (`unknown.telstraglobal.net`, `ip4.gtt.net`) is treated as a placeholder. PTR answers are cached for 30 days (`data/analysis/ptr_cache.json`); see Fixed for how they are looked up. ASNs come from the IP-resolution cache, then prefix overrides, then the bgp.tools table (`bgp_tools.ensure_table`). No Atlas credits. First run: 3,050 traces, 67 shared transit routers, led by HE core1.lax2 (54 economy pairs, 8 sources, 17 targets) (owner, 2026-11-06).
- Legal notice: new "Router details" paragraph. Router names, addresses and locations are only what public data and an ordinary traceroute show, and a GitHub issue helps fix wrong ones. It appears in report.txt/html, the public site and convergence.txt (owner, 2026-11-06).

### Changed
- The nightly check reads NTT's router names for Sydney, Tokyo, Los Angeles and Hong Kong (owner, 2026-12-04: "yes, teach it NTT names"). Last night's #329 traces (248068523, 248068918) now support its Sydney label instead of reading Los Angeles. Singapore and Taipei are left out, as neither has hub coordinates. Ten more NTT routers pinged, two of them in Singapore; each is in the city its name gives. Scenic stops: #41 gains Sydney.
- Relabelled #30 (CK -> AS9751) Tokyo -> Portland and #118 (CK -> AS45879) Tokyo -> Los Angeles after retests from probe 22761 (owner, 2026-12-04: "retest #30 and #118 now"). Retests 248204957, 248205024 and 248205321 are filed as support. Backup `findings.db.bak-20261204-pre-30-118-relabel`.
- Pinged the 20 routers on the paths of #30, #118 and #329 from up to 8 data-centre probes a city and filed them (owner: "get those routers latency tested to geolocate them more accurately"). 18 are confirmed; 202.84.138.81 and 216.243.25.207 stay unplaced with a note. 210.57.5.98 has a note saying it is almost certainly in Papua New Guinea.
- The nightly check can now see #306's Sydney router (owner, 2026-12-03: "yes, ping both and teach the nightly check"). `hop_geolocation.LOCATED_ROUTERS` places nameless routers the owner has approved (so far only Equinix 202.167.227.222, Sydney), and `client.TARGET_GAP_LIMITS` lets traces to 103.25.229.1 pass 10 silent routers instead of 5. Live retest 248011870 corroborates #306 via Sydney. No other finding's hub changes. Backup `findings.db.bak-20261203-pre-306-live-retest`.
- Router 210.176.152.242 filed as Honiara, likely (owner, 2026-12-03: "yes, file it and look up the other registrations"). It is the customer end of a Telstra link from Sydney (210.176.152.240/30, registered as TELSTRA_SOLOMON_ISLANDS_SUBMARINE_CABLE): 0.40 ms from Globalping's Honiara probe, 35.5 ms from the closest of 429 Atlas probes. `router_locations` rows can now carry a note and a Globalping measurement ID; existing export lines are unchanged.
- Finding #306 (NU -> VU AS132797) relabelled San Jose -> Sydney (owner, 2026-12-03: "yes, retest #306 and relabel it if it agrees"). Retests 247994714 (ICMP), 247994731 (UDP) and 247994749 (TCP) from probe 64391 go GTT Los Angeles -> San Jose -> Equinix 202.167.227.222 -> Vanuatu. That router is confirmed in Sydney by ping, and traces to AS45935, AS132254 and AS133383 reach it right after Equinix's port at Equinix Sydney. All five earlier runs of #306 cross it too. Backup `findings.db.bak-20261203-pre-306-relabel`; dump diff one row.
- A router is confirmed by replies within 5 ms from two networks in one city, not 2 ms (owner, 2026-12-03: "if Japan to Guam is never below 34ms then we're never going to place 4ms or 5ms outside Japan"). Of the 64 routers pinged before the 15 above, 38 are confirmed instead of 27. No detour's stop count changed.
- Scenic routing reads confirmed routers from the table; the hand-kept list `analysis/pinged_routers.py` is gone. The nightly classifier doesn't use them, so hub labels stay the owner's call.
- The nightly and weekly jobs commit only their own paths. Before, anything already staged by hand would have gone out with them.
- #24 TV->GU (AS23917 -> AS9246) relabelled Los Angeles -> Tokyo, IX Any2West -> BBIX Tokyo (owner, 2026-11-30). Last LA run 11-03; 11-16, 11-29 and retests 245928330/245928333 (11-30) go HE Sydney -> Singapore -> Tokyo -> BBIX Tokyo -> GTA. Rehearsed: Tokyo corroborates both, LA control escalates both. 10-11 (221440874) was Tokyo too, not LA as the 11-24 resolution said. Report hubs: Los Angeles 40 -> 39, Tokyo 21 -> 22. 11-29 hub-mismatch escalation resolved.
- #159 CK->NR, #160 PF->NR and #161 TV->NR (target AS140504) relabelled Los Angeles -> Tokyo (owner, 2026-11-28). Every run since 10-02 left the region via JPNAP Tokyo, then Guam Cablevision AS3605, and went dark at 103.20.124.1; retests to 103.49.173.1 (245395829, 245395828, 245395830) reach AS140504 the same way. Rehearsed on a tree copy: Tokyo corroborates all 3, LA control escalates all 3. `detour_ix_name` changed from the SES Astra satellite text to the Guam path. Report hubs: Los Angeles 42 -> 39, Tokyo 18 -> 21. 3 hub-mismatch escalations resolved.
- Finding #33 (GU -> AS9751 American Samoa, IIJ then Cogent) changes its detour hub from Tokyo to Portland, the last hub outside the region. Tokyo is only where IIJ picks the traffic up. Recheck 231754538 shows both Guam probes entering Cogent at Seattle/Portland or San Francisco/Portland, then meeting at pdx02 and the 38.142.108.162 handoff (~+85ms). The rule matches #58 (Sydney) on 2026-11-02. Hub counts: Tokyo 23 -> 22, Portland 3 -> 4 (owner, 2026-11-06).
- The weekly Cloudflare ROV test records each probe's exit carrier (`exit_asn`, the first network past its own) and compares a verdict only with the last week that left by the same carrier. A carrier switch alone is no longer reported as a change. SPC 60575 (FJ, AS141695) alternates TFL AS4638 / Digicel Fiji AS45355, so its verdict flipped not_filtered -> filtered@AS45355 -> not_filtered (10-20/10-27/11-03) with no ROV change anywhere. `exit_asn` was backfilled into all seven recorded snapshots from their parsed traces, and the 11-03 report was re-rendered (its 60575 change line is gone). The per-probe lines now show `via ASx` (owner, 2026-11-05).
- 103.36.146.0/24 (AS132831 TokoWireless, TO) is excluded as a traceroute target: it is WanTok's AU-registered cloud block hosted at Vultr Sydney (sole upstream AS20473, cert au.wantok.cloud). ICMP is filtered, so it was judged on an Atlas TCP/443 trace (230614528): 0.7ms from Sydney, 12.5ms Melbourne, 20.0ms Adelaide, all under the Tonga minimum. AS132831 stays in scope; no finding is affected (owner, 2026-11-02).
- Finding #221 (candidate peering NC, AS45345 Nautile -> AS136402 Nautile SARL) is deleted: the two ASNs are one operator's network (same APNIC org ORG-NS1-AP and maintainer, OPT-NC AS18200 as each one's only RIS neighbour), so the traces showed Nautile's internal routing, not peering. Owner, 2026-10-31: "effectively the same network". `corridor_backlog.SAME_NETWORK_ASN_GROUPS` now skips corridors between sibling ASNs like source == target. Report pathways 269 -> 268 (2026-10-31).
- AS152655 (Digicel PNG) is excluded as `offshore_hosted`: its only prefix, 14.192.75.0/24, terminates in Australia behind SES (AS12684), and all 24 live hosts answer at ground-side RTT. Digicel's main AS58460 stays in scope (2026-10-27).
- TFL's last link before FNPF (202.62.124.40/30, AS4638) is a known loop location: the `.41 .42 * .42` tail is FNPF's filtered edge, reproduced from 17/23 probes on an alternate address (measurement 228090126), with a regression test frozen from 227408126. AS151398 (Credit Corp PNG) joins `SCREEN_ACKNOWLEDGED`: Cloudflare Magic Transit to an origin in PNG (2026-10-27).
- `parse_traceroute_results` now requires `msm_id` and `prb_id` on each Atlas result; a result missing them fails at parse time instead of carrying `None` downstream (2026-10-27).
- Reverification is staged nightly, not weekly: the oldest-checked 1/12 of findings (`_REVERIFY_FRACTION`) before each Mon-Sat batch, so every finding is retested roughly every 2 weeks instead of 4. The Sunday refresh no longer stages anything. The weekly quarter drained in one night (67 tests on 10-19) and left five nights idle; credits were never the limit (balance 102.7M, income ~121k/day). Staging now skips a finding whose retest is still parked, so it isn't fired twice before it's collected (2026-10-24).
- Corridor source selection skips probes whose country Atlas guessed from GeoIP (`system-auto-geoip-country`, now recorded as `auto_geoip` in the probe listing). On 2026-10-22 that excludes 1012513 (GU) and 1008625 (NC), both at their economy's centroid; neither was the only source for its ASN or the vantage of any corroboration. See `docs/traceroute_late_edst_and_guessed_probe_locations.md` (2026-10-22).
- A router located off-region by its hostname must have exactly one BGP origin ASN to back a detour. With none (failed lookup, unannounced space) or several, it escalates ("router address has no single BGP owner") instead (2026-10-21).
- A measurement whose probes reach routers that hostnames place in more than one off-region city now escalates ("router hubs in several cities") instead of filing a detour through whichever city's probe came first (2026-10-21).
- A scheduled retest ending in "no probe data returned" (usually a transient Atlas fetch race) now moves its finding down the reverification queue only on the third such retest in a row (2026-10-21).
- Router-located detours (no IXP crossed) now also corroborate a confirmed local-transit finding already on file for the same trace's upstream -> target edge, so findings like #295 stop ageing out behind their detour (#92). A detour run never creates a local-transit finding (2026-10-21).
- A router whose hostname places it off-region but whose address BGP gives to a fishbowl ASN is escalated ("router hostname off-region but address in a fishbowl network") instead of filing a detour (2026-10-21).
- San Francisco is now a mapped external hub (`EXTERNAL_HUB_LATLON`), so Cogent `sfo01` routers get a fibre-floor check instead of escalating as "router in a hub city with no coordinates" (2026-10-21).

### Fixed
- The leasing check reports `no_delegation` ("no RIR assignment covers it") when RIPEstat returns only the RIR's own parent block, instead of `registered_abroad` from that block's country. 103.16.15.0/24 (AS9249) had been flagged "RIR record country AU" from APNIC's 103.0.0.0/8 record after APNIC reclaimed SPIM's assignment. The marker names the last holder from APNIC's WHOWAS RDAP history (`rdap.apnic.net/history`), e.g. "last held by SPIM-AP (VU) until 2026-04-26". Parent blocks are matched by org/netname (ORG-APNI3-AP, APNIC-AP), not mnt-by, since APNIC-HM maintains member assignments too. `no_delegation` is escalated like the other kinds; 103.16.15.0/24 is acknowledged (recorded, no action; owner) (2026-11-02).
- A scheduled retest no longer traces a network to itself. #182 (PF AS9471 ONATI -> NU AS55885) and #179 (FJ AS9241 FINTEL -> TV AS23917) were corroborated from the target's own probe, so retests rebuilt them as 55885 -> 55885 and 23917 -> 23917 and spent credits on self-traces every two weeks (2026-10-28: a loop inside Niue's network, two dark traces in Tuvalu). Such a retest now fires from the finding's own upstream (#182: PF AS9471's probes); if the upstream has no connected probe (#179: FINTEL's are abandoned), the retest is skipped and recorded as `no_vantage` so it rotates. No other finding is affected (owner, 2026-11-02).
- A parked measurement that Atlas reports Failed or "No suitable probes" with no results is dropped when collected, and its retest stamped lost, instead of being handed back to fail with `FileNotFoundError` on three nights (228276817, AS9249 -> AS17993, 2026-10-28..30; owner, 2026-11-02). Any other finished-but-empty measurement now has its empty result cached, so it reaches the zero-probe escalation its docstring describes rather than the same error (2026-11-02).
- The local-IXP latency check judges an in-fishbowl crossing by the time it adds, not its absolute RTT (owner rule queued 2026-10-05, built 2026-11-02): the minimum RTT over the IXP hop and every later hop, minus the last answering hop before it, must stay within 10ms (`_local_ixp_excess_ms`). Re-judged against all 18 such escalations on record: the 9 ordinary ones (6 MARIIX slow-reply or probe-baseline cases, 3 Fiji-IXP .20 after the NC-Fiji cable) clear; TFL's Fiji-IXP .30 step (+23ms, 3 flags) and CenPac's Guam IX .24 (+54ms) still flag. Remote member ports (PNCC .18 on Guam IX, ~19ms) and cross-economy cable legs (PW -> GU-IX) still flag too; they need a separate rule. The escalation detail now states the added time (2026-11-02).
- The loop check no longer counts two kinds of repeat as a routing loop (owner rule queued 2026-10-05, built 2026-11-02). (1) A repeat whose reply carries an ICMP error (`err`, e.g. host unreachable): that is the router reporting the target unreachable (213209039, 228277577, 230524076). The parser now keeps these as `TracerouteHop.error_addresses`, and new parsed files record them. (2) One address answering exactly two consecutive hops (216154286, 229251973). A third consecutive answer still counts, so stuck traces like Parsun's 188.209.155.250 (217755235, flat RTT on every hop) stay loops. Re-run over all 2,251 cached traces: 73 loops before, 26 after; 33 changed for an ICMP error, 14 for a two-hop answer. The ICMP-error group includes SISCC's 103.142.98.131 and FNPF's 202.62.124.42 tail: each answers once and then again only with host-unreachable, which fits the owner's 2026-10-27 reading of FNPF as a filtered edge. The FNPF regression fixture now carries the real `err` reply. Stored corroborations keep their `has_loop` until retested (2026-11-02).
- Finding #272 (GU AS9246 GTA -> AS140627 OneQode, detour via BBIX Tokyo) can be reverified again. Its target is OneQode's RTI Guam GNC facility, and AS140627 (AU-registered) is outside `asn_registry.json`, so it has no RIS cache. The 2026-11-02 retest failed with `FileNotFoundError: No cached RIS data for AS140627` and recorded no attempt. An ASN-level pick would be wrong even with a cache, because most OneQode space is outside the region. A reverification whose target ASN is outside the registry now re-traces the address its latest corroboration traced (`CorridorCandidate.target_ip`; 103.151.64.31 for #272). An in-scope target with no cache still fails loudly. Of 278 findings only #272 is affected; it heads the 2026-11-02 night's ration (2026-11-02).
- The unattended daily check (~/.config/pacific-peering/unattended, outside the repo) gave up on Bash on 2026-10-31. Its first command, `uv run pacific-peering-corridor-backlog` (which CLAUDE.md says to run first), wasn't on the `dontAsk` allowlist. After that refusal and one for an `ls && python3` chain, the session reported "no shell access", never ran the allowed render command and hand-wrote the email. The bare backlog command is now allowlisted (no `:*`, so `--write` can't be appended), and the prompt says a refusal covers only that command. A forced dry run then ran all five of its commands with no refusals (2026-10-31).
- `mypy src/` is clean (54 errors to 0) with no behaviour change. Two annotations were wrong rather than the code: `store.create_finding`'s `source_asn` is nullable (155 detour findings store NULL), and `write_quarantine` returns str keys. ASCII and HTML reports render byte-identical before and after (2026-10-27).
- Traceroute parsing drops replies marked `late` (an answer to an earlier hop's packet) or `edst` (an ICMP error for a different packet), as RIPE NCC's ixp-country-jedi does. They had put stale addresses into 86 cached hops in 28 measurements, mostly Guam Cablevision's first routers (probes 329, 64953) and Starlink routers at the end of dark traces, creating false AS loops and trailing ASNs and hiding IIJ/Lumen behind two-ASN hops. The 28 parsed files were re-parsed from the raw cache. No finding's conclusion changes. Corroborations #87/#89 (finding 58, GU -> WS) had stored the artefact; both chains are corrected to `AS3605 -> AS3356 -> AS174 -> AS17993`, with the old chain and cause in `note_extra` (2026-10-22).
- Finding #66 (NC -> AS23657) named its target "American Samoa Telecommunications Authority". AS23657 is Blue Sky Communications; ASTCA is AS9751. The note is corrected in `confirmed_detours.py` and `findings.db`, with the correction recorded inline (2026-10-22).
- The weekly reverification ration now rotates. Each scheduled retest is recorded (`reverification_attempts` table) whatever its outcome, and findings rank by `max(last verified, last attempted)`. Previously a retest that filed nothing left its finding at the head of the queue, so #26/#33/#69/#76/#91/#121/#144 were re-fired five times each from 09-20 to 10-11 while most findings never came up (2026-10-21).
- Detour feasibility (Validation Rule 2) now uses only routers in the claimed hub city as that city's hub hop. A probe's router in another city could pass the claimed city's floors and turn an impossible detour into a filed "mixed" one (2026-10-21).
- Parked Atlas measurements are collected only once Atlas has finished them; a still-running one with partial results is no longer classified early (224431120, 2026-10-19). Past 24 h, a running measurement is classified on the results it has rather than dropped.

### Security
- GitHub secret scanning and push protection are enabled on the repo: a push containing a recognised provider credential (e.g. from the gitignored `secrets.yaml`) is rejected before it lands (2026-10-27).
- Upgraded certifi 2026.7.22 -> 2026.10.23 (PYSEC-2026-4320, via requests) and pillow 12.3.0 -> 13.0.0 (37 CVEs, via matplotlib); pip-audit reports no known vulnerabilities. Lockfile-only; both committed SVGs render byte-identical (2026-10-27).

### Added
- CI: `.github/workflows/pip-audit.yml` audits `uv.lock` on every push to main and weekly (Mon 06:17 AEST); a failed run emails the owner and blocks nothing. Chosen over Dependabot, whose uv 0.13.5 lockfile revision 5 the local uv 0.12.5 can't safely read, and whose merges on GitHub would break the cron's push-without-pull flow (2026-10-27).
- Dev dependencies: `mypy`, `types-PyYAML` and `types-networkx`, so `uv run mypy src/` runs from the lockfile (2026-10-27).
- Website: `robots.txt` and a one-URL `sitemap.xml` (lastmod = build date) in `site/dist/`, for search engines and Google Search Console (2026-10-18).
- Project scaffolding: `uv`-managed package layout (`discovery`, `ris`,
  `atlas`, `analysis`, `viz`, `reports` modules), `data/` and `outputs/`
  directories, `.gitignore`.
- `LICENSE` (CC BY-NC-SA 4.0, commercial use requires a separate paid
  license).
- `README.md` project overview and setup instructions.
- `task_plan.md` phased build plan (P0/P1/P2), covering ASN discovery, RIS
  ingestion, RIPE Atlas measurements, scheduling, sub-optimal-routing
  analysis, visualization, and reporting.
- Scope decisions recorded: RIPEstat API as the RIS/ASPATH data source,
  standard APNIC/UN geoscheme economy list for Melanesia/Polynesia/
  Micronesia plus Guam (excluding Australia, New Zealand, Hawaii), monthly
  default update cadence.
- `pacific_peering.discovery`: canonical 20-economy list, an APNIC
  delegated-extended-stats downloader/parser, and a registry builder that
  produces `data/asn_registry.json` (economy -> delegated ASNs). Exposed as
  `pacific-peering-discover-asns`. Found 163 ASNs across all 20 in-scope
  economies on first run.
- `secrets.yaml` (untracked, gitignored) now holds the RIPE Atlas API key
  for the account to be used in Phase 1b measurements.
- `pacific_peering.ris`: a minimal RIPEstat client (`ris-prefixes` +
  `bgp-state`) proving the end-to-end "fish bowl" data flow — registry ASN
  -> originated prefixes -> live AS-paths. Exposed as
  `pacific-peering-ris-smoketest`. First live run against AS9751 (American
  Samoa) returned 993 AS-path observations across 3 prefixes.
- `pacific_peering.ris.bulk`: scales AS-path fetching to the full registry
  (threaded, per-ASN disk cache under `data/ris/raw/`).
- `pacific_peering.discovery.peeringdb` + `pacific_peering.analysis.ixp`:
  real IXP membership per ASN via PeeringDB.
- `pacific_peering.analysis.peering`: observed-neighbor inference from
  AS-path adjacency.
- `pacific_peering.analysis.fishbowl`: combines all of the above into
  `data/analysis/fishbowl.json`. Exposed as `pacific-peering-fishbowl`.
  First full run: 163 ASNs, 119,342 AS-path observations, 124 ASNs with an
  observed neighbor, 38 ASNs with confirmed IXP presence (MARIIX, Guam IX,
  PNG Neutral IX, CAN'L IX, VIX.VU among them).
- `pacific_peering.atlas`: RIPE Atlas client (`secrets.py`, `client.py`,
  `targets.py`, `probes.py`, `smoketest.py`). Entry points
  `pacific-peering-atlas-coverage` and `pacific-peering-atlas-smoketest`.
  Found that 5 of 20 in-scope economies (American Samoa, Nauru, Solomon
  Islands, Wallis & Futuna, Samoa) have zero connected Atlas probes, and
  that ASN-based probe selection fails for most in-scope ASNs — added
  country-based selection as the practical fallback.
- First live Atlas traceroute (measurement 210901499, Guam -> PNG DataCo):
  ground-truthed the Phase 1a Sydney-hub finding — all 3 probes' paths hit
  the exact IP (`45.127.172.31`) recorded as AS17828's Equinix Sydney port
  before reaching PNG DataCo's own network. First finding to move from
  "fish bowl signal" to "Atlas-confirmed."
- `pacific_peering.ris.ripestat.resolve_ip_to_asns` + `pacific_peering.
  analysis.traceroute_topology`: resolves traceroute hops to ASNs and
  checks them against RIS-observed neighbors. Entry point
  `pacific-peering-triangulate`. First result: all 3 Guam probes agree
  AS6939 (Hurricane Electric) is AS17828's immediate upstream, matching
  RIS's independently-observed count of 1,283 — the project's first
  ASN-to-ASN adjacency confirmed by both sources.
- `atlas.client.TracerouteHop` now captures per-hop RTT.
  `pacific_peering.analysis.feasibility`: great-circle distance,
  speed-of-light-in-fiber floor, direct-vs-relay RTT comparison. Entry
  point `pacific-peering-feasibility`. Applied to measurement 210901499:
  observed RTT is 8.5-9.1x the direct Guam->PNG physical floor but only
  2.7-2.9x the via-Sydney-relay floor — quantitative support (not proof)
  for the Sydney-detour finding, on top of the earlier exact-IP match.
- `atlas.smoketest.run_inbound_smoketest` (external vantage point tracing
  *in* to an in-scope ASN — the missing direction). Entry point
  `pacific-peering-atlas-inbound-smoketest`.
- Fixed a real bug: Atlas rejects measurement descriptions containing
  `<`/`>` outright ("Text contains disallowed characters") — this, not a
  propagation delay, was the cause of an earlier "transient" 400 wrongly
  blamed on timing. `create_traceroute_measurement` now validates this
  upfront and raises `ValueError` instead of a confusing 400.
- `analysis.traceroute_topology.check_neighbor_agreement` now handles the
  common case where a traceroute never reaches a hop resolving to the
  target ASN (ICMP filtering near the destination): it compares RIS
  against the last ASN actually reached instead of giving up.
- First inbound result (US -> AS17828, measurement 210913838): both
  probes independently corroborate real RIS-observed neighbors —
  AS58453 (China Mobile International, 129 RIS observations) and AS4637
  (Telstra Global, 214 RIS observations, AS17828's 2nd-largest). AS17828
  now has three RIS+Atlas-confirmed neighbors (AS6939, AS4637, AS58453)
  from three vantage points across both directions.
- `discovery.peeringdb.resolve_ip_via_netixlan`: exact-IP PeeringDB
  lookup, used as a fallback when RIPEstat's BGP-based IP-to-ASN
  resolution returns nothing (common for IXP fabric addresses). Retries
  with backoff on 429 before degrading to "unresolved."
- Fixed a real bug this uncovered: `traceroute_topology`'s AS-sequence
  extraction silently collapsed unresolved hops, which could make a
  non-adjacent ASN look directly adjacent to the target. It now tracks
  hop-to-hop contiguity explicitly and refuses to imply adjacency across
  a gap. Caught via New Caledonia -> Fiji (measurement 210919078): the
  fix correctly resolved MegaIX Sydney's fabric to AS45349 (Telecom Fiji
  Ltd) via the new PeeringDB fallback, matching RIS's independently
  observed neighbor (1,669 observations) exactly — a second
  RIS+Atlas-confirmed adjacency, via a second corridor and a second
  Sydney exchange.
- `analysis.ip_resolution_cache.IpResolutionCache`: persistent JSON cache
  for IP-to-ASN resolution (positive and negative results), wired into
  `traceroute_topology`. Verified via a cold-cache re-run of all three
  measurements: results held, and the NC -> Fiji case actually improved
  (all 3 probes now agree on AS45349, vs. 1 of 3 before hitting
  PeeringDB's rate limit).
- `discovery.supplementary_ixps.SUPPLEMENTARY_IXPS`: this project's own
  record for IXPs confirmed real but absent/incomplete in PeeringDB.
  Seeded with the Solomon Islands Internet Exchange Peering Point
  (SIIXP, operated by TCSI) — resolves Validation Rule 5, the last
  blocked validation item.
- `analysis.ixp_lan_registry`: IXP LAN subnet registry, tagged
  in-fishbowl/out-of-fishbowl. Governance rule: newly discovered
  exchanges are never auto-classified — written as `"TBA"` until
  explicitly confirmed via `confirm_ixp_region`/`add_or_confirm_ixp`.
  30 exchanges registered (29 from `fishbowl.json` + GOREX, added fresh
  since it wasn't linked to any known ASN yet); 3 confirmed in-fishbowl
  (CAN'L IX, Guam IX, GOREX), 27 awaiting confirmation.
- `discovery.peeringdb.fetch_ixp_prefixes` and `fetch_facility_presence`
  (with retry-on-429, after hitting PeeringDB's rate limit again).
  Wired the registry into `traceroute_topology` as a third hop-resolution
  tier (exchange known, member ASN not) — regression-clean against all
  three existing measurements.
- `fishbowl.py` now also captures real colocation facility presence
  (22 of 163 ASNs). Notable: AS24013 (Solomon Islands) shows facilities
  in LA, Fremont, Hong Kong (x2), Osaka (x2), Sydney, and Tallinn,
  Estonia — six facilities, five countries, three continents — strong
  additional evidence for the anycast/hosting-misattribution hypothesis
  already flagged for this ASN.
- Project owner confirmed 10 of the 30 registered exchanges as
  in-fishbowl (CAN'L IX, Guam IX, GOREX, Fiji-IXP, PNG Neutral IX x3,
  VIX.VU, GU-IX, MARIIX); 20 remain TBA.
- Tested the "does Suva show more local peers than PeeringDB's 3 known
  Fiji-IXP members" question (measurement 210930962) and found the
  test unanswerable with the current vantage point: Fiji's one
  connected Atlas probe sits behind AS53813 (Zscaler, a corporate VPN
  gateway), and the traceroute shows Zscaler tunneling to its own
  Sydney PoP before handing off to Digicel Fiji's backbone — never
  touching Fiji-IXP at all. Explicitly excluded from the Australia-hub
  evidence pile (a VPN vendor's routing choice, not an ISP's).
- Project owner confirmed the remaining 20 TBA exchanges as
  out-of-fishbowl. IXP LAN registry fully resolved: 30 exchanges, 10
  in-fishbowl, 20 out-of-fishbowl, 0 TBA.
- `pacific_peering.pipeline` (Phase 1c): recurring orchestrator
  (discovery -> fishbowl -> IXP LAN registry), versioned manifests
  under `outputs/runs/` (now tracked in git). Deliberately does not
  fire Atlas measurements automatically (credits + AS-pair selection
  need a human). First run caught a real bug: rebuilding the IXP LAN
  registry was silently dropping GOREX (added outside the normal
  fishbowl-derived set) — fixed so rebuilds only ever add to the
  existing registry, never discard from it.
- Project owner asked whether to wire the pipeline into a GitHub
  Actions cron; chose manual-only for now. Phase 1c complete as scoped.
- `viz/geographic.py` now also plots `CONFIRMED_LOCAL_TRANSIT` (solid
  green line, provider -> customer economy) alongside the existing
  detour lines — it had fallen behind the reports, which already
  covered both finding types. Verified by rendering to PNG and looking
  at it before calling it done, same as every other viz change.
- Tested a new corridor (Vanuatu -> FSM/AS38875, measurement 210970669).
  Reinforced the AS9249<->AS38442 finding from the reverse direction
  (updated its note rather than duplicating the entry). The actual
  target, AS38875, was correctly *not* confirmed — RIS's only neighbor
  for it is AS10130, not the traceroute's last resolved hop — recorded
  as a genuine negative result, not discarded.
- `analysis.confirmed_local_transit.CONFIRMED_LOCAL_TRANSIT`: the
  positive-finding counterpart to `confirmed_detours` (provider/customer
  ASN pair, both in-fishbowl). Seeded with AS38442 (Vodafone Fiji) ->
  AS9249 (Telecom Vanuatu). Wired into `ReportData` and all three report
  renderers (new ASCII section, green HTML card, new presentation slide
  with a speaker note not to let it get lost after the detour findings).
  Caught and fixed a real Markdown heading bug in the presentation slide
  (a literal newline mid-heading) by actually regenerating and reading
  the output, not just the source.
- Fixed a real crash: `ris.ripestat.resolve_ip_to_asns` had no retry or
  timeout handling — one slow RIPEstat response mid-analysis threw an
  uncaught `ReadTimeout` and killed the whole run. Now retries transient
  network errors with backoff and degrades to unresolved, matching the
  pattern already used for PeeringDB's 429s.
- Fourth RIS+Atlas-confirmed adjacency, and a new kind of finding: French
  Polynesia -> Vanuatu (AS9249) traceroute confirms **AS38442 (Vodafone
  Fiji)** as the last hop before the target, matching RIS's exact
  neighbor count (1,346). Unlike the first three, this is real
  intra-region transit, not a Sydney detour. Checked the remaining gap
  before the destination directly (hypothesized VIX.VU, wasn't it — just
  ordinary ICMP filtering) rather than overreach past what's confirmed.
- Phase 2b complete: docstring audit across all of `src/pacific_peering/`
  (AST-based, not eyeballed). Added module docstrings to all 7 package
  `__init__.py` files, docstrings on a handful of dataclasses/TypedDicts
  and `IpResolutionCache`'s accessor methods, and gave the leftover
  `uv init` placeholder package docstring/message a real purpose.
  Verified by re-running the audit, syntax-checking every file, and
  importing all six subpackages plus running the bare `pacific-peering`
  command. All of P1 and P2 are now complete (2c/changelog discipline
  stays ongoing, not a one-time task).
- Phase 2a complete: `reports/presentation.py` (Marp-compatible Markdown
  slide deck skeleton, same `ReportData` as the other reports). Entry
  point `pacific-peering-presentation`. Real numbers plugged into a
  conference-talk structure, with explicit speaker-note placeholders for
  judgment calls only the presenter can make.
- Phase 2b started: rewrote `README.md` (was still the Phase 0a
  scaffolding version) — a findings section stating both confirmed
  detours, the real project layout, and a usage section listing every
  entry point grouped by what it does.
- Phase 1f complete: `reports/data.py` (`build_report_data` ->
  `ReportData`, the single structure both report formats render from),
  `reports/ascii_report.py`, and `reports/html_report.py` (embeds the
  Phase 1e visualizations). Entry points `pacific-peering-report-ascii`
  and `pacific-peering-report-html`. HTML output verified by rendering
  it in headless Chromium and reviewing the actual screenshot, not just
  the markup. P1 (core pipeline) is now fully complete, 1a-1f.
- Phase 1e (visualization): `discovery.economy_coordinates`,
  `analysis.confirmed_detours`, and two chart modules under `viz/` —
  `geographic.py` (confirmed detours as bent paths vs. a direct-line
  comparison) and `as_graph.py` (full RIS-neighbor graph, green edges
  stay in-fishbowl, red leave it). Entry points
  `pacific-peering-viz-detours` and `pacific-peering-viz-as-graph`.
  Found 92 real intra-fishbowl RIS-neighbor edges (domestic hub-and-
  spoke: smaller ASNs getting transit from a national incumbent in the
  same economy) — not previously written up, and contrary to this
  graph's original assumption that such edges would be rare.
- Fixed a real regression in `analysis.ixp_lan_registry.build_ixp_lan_registry`:
  a rate-limited PeeringDB `ixpfx` refetch during a routine rebuild was silently
  overwriting already-known-good `prefixes` with `[]` (the same class
  of bug as the earlier GOREX/`in_fishbowl`-dropping issue, just in a
  different field). Caught by treating a scheduled pipeline run as a
  regression check rather than trusting a clean exit code: 3 exchanges
  (including GU-IX, a confirmed in-fishbowl exchange the traceroute
  classifier depends on) had lost their real subnet data. Fixed by
  keeping the existing prefixes whenever a fresh fetch comes back empty
  but prior data exists on record. Re-fetched and restored the 3
  already-lost entries directly, then re-ran the rebuild to verify —
  PeeringDB rate-limited again (4 different exchanges this time) and
  the fix correctly preserved all of them; a follow-up check confirmed
  0 of 30 exchanges have empty prefixes.
- Tested a new corridor: FSM -> Palau (AS17893, Palau NCC), measurement
  210986430. All 3 probes show a clean direct path (source's own network
  -> AS139759, an FSM ASN -> AS17893, no external hub in between) but
  RIS's real neighbor list for AS17893 doesn't include AS139759, and
  neither ASN shares a PeeringDB IXP. Recorded as a candidate hidden
  peering, not a confirmed finding — Validation Rule 1 requires RIS and
  Atlas to agree, and here they genuinely don't (not a missing-data
  artifact: AS17893 has plenty of RIS-visible neighbors, just not this
  one). Deliberately not given its own dataclass/module yet, same
  restraint as the earlier AS38875 negative result.
- Fixed a real gap in `traceroute_topology._resolve_address`: it only
  checked the IXP LAN registry when BGP *and* PeeringDB netixlan both
  failed to resolve an ASN, silently discarding cases where an address
  resolves to a real member ASN *and* also sits inside a known
  exchange's LAN. Found by re-examining the FSM->Palau candidate: its
  second-to-last hop resolved cleanly via netixlan to AS17893, but also
  falls inside Guam IX's registered LAN prefix -- direct traceroute
  corroboration of AS17893's PeeringDB-claimed Guam IX membership that
  the old logic never surfaced. Now checks IXP-fabric membership
  unconditionally. Verified by clearing the entire IP resolution cache
  and re-running all 7 measurements this project has fired: the two
  existing confirmed detours gained explicit LAN-prefix corroboration,
  and a new observation surfaced on the confirmed FJ->VU local-transit
  measurement (2 of 3 probes transit AS4637/Telstra Global at Any2West,
  Los Angeles, before reaching AS38442) -- folded into that finding's
  note as an addendum about the vantage point's own path, not a change
  to the confirmed adjacency itself.
- `analysis.candidate_peering` (`CANDIDATE_PEERING`): a third finding
  shape alongside confirmed detours/local-transit -- a clean, repeatable
  traceroute adjacency that RIS does not independently confirm, recorded
  as a candidate rather than forced into either existing category.
  Wired into all three report formats (new amber "warning"-colored
  section/card/slide) and the geographic map (dashed amber line),
  verified by rendering each.
- `discovery.peeringdb.fetch_ixp_members`, `atlas.targets.pick_ixp_member_target`,
  and `atlas.smoketest.run_ixp_member_probe`: a new active data-gathering
  method -- traceroute directly at a known PeeringDB member's peering-LAN
  address, rather than only noticing an IXP crossing incidentally.
  First real test (French Polynesia -> Fiji-IXP's AS38442 address,
  measurement 210990245): reached AS3257 (GTT) and went dark before the
  target -- an honest inconclusive result, but proves the method fires
  correctly end-to-end.
- Generalized `pick_ixp_member_target`/`run_ixp_member_probe`'s
  `exclude_asn` to `exclude_asns` (one ASN or a set), to walk through an
  exchange's full membership. Probed Fiji-IXP's other two members
  (AS45349, AS45355) from the same PF vantage point: all three members
  now show byte-for-byte identical intermediate hops, dying at AS3257
  (GTT) every time -- read honestly as one fact observed three times
  (PF's own fixed outbound route gets filtered before reaching Fiji-IXP
  at all), not three independent results, and not a finding about
  Fiji-IXP either way. Concrete argument for the next report below: this
  corridor needs a different vantage point, not a smarter probe choice
  among ones already known to be unusable.
- `reports.probe_gap_report` (`pacific-peering-report-probe-gaps`): a
  new single-purpose text report -- where to request a new RIPE Atlas
  probe next, kept deliberately separate from the findings-oriented
  reports and meant for its own (weekly) run cadence. Re-fetches live
  probe coverage every run, groups economies into zero/fragile(1)/
  adequate(2+) tiers, flags economies already load-bearing for a
  confirmed/candidate finding, and carries a small hand-curated known-
  issues note (Fiji's confirmed Zscaler-proxy problem). Verified by
  running it live: 5/20 economies have zero connected probes, 10/20
  have exactly one (four of them already central to real findings), 5/20
  adequately covered -- matching prior hand-verified figures.
- `discovery.peeringdb.fetch_irr_as_set_names` and new `discovery.irr`
  (`resolve_as_set`): a fourth lead source alongside RIS, PeeringDB
  IXP/facility membership, and Atlas -- a network's own IRR AS-SET
  declared peering/transit intentions. Per explicit project-owner
  instruction, only APNIC-sourced objects are trusted: queries
  whois.apnic.net directly (not a third-party mirror like RADB) and
  every response's `source:` field must read exactly APNIC or the
  object is treated as unresolved. Verified the rejection actually
  works by querying a known RADB/ARIN-sourced object and confirming it
  comes back empty with a warning, not silently used.
- Third confirmed detour: New Caledonia -> Digicel Fiji (AS45355) via
  Equinix Sydney (measurement 210996533), upstream AS132528 (the
  Telstra-operated backbone behind Digicel's Pacific mobile networks,
  per the project owner). The strongest-evidenced finding so far --
  RIS agrees with an exact 1,326-observation match, Atlas shows a fully
  contiguous 3/3-probe hop chain through an exact PeeringDB netixlan
  address match at Equinix Sydney, and IRR-corroborated on *both* sides
  (AS132528's and AS45355's own declared AS-SETs name each other
  directly). Also added the same IRR corroboration to the two existing
  confirmed findings (AS45349's AS-SET names AS4638; AS38442's names
  AS9249).
- Ran the deferred bulk IRR sweep: 36 of 163 in-scope ASNs have a
  declared irr_as_set; resolved all 36 (APNIC-only), handling
  multi-name fields and SOURCE:: prefixes PeeringDB's raw field can
  carry. Cross-referenced against the in-scope ASN list -- most matches
  are same-economy domestic hub-and-spoke (reinforcing the existing
  AS-graph finding), but surfaced several new cross-economy leads:
  AS3605 (Guam Cablevision) declares transit with all three Palau ASNs
  plus FSM's AS10130 (folded into the FSM->Palau candidate's note as an
  alternative hypothesis); AS10130 declares transit with a Kiribati ASN
  (a brand-new FM<->KI lead); AS45355 (Digicel Fiji) declares peers in
  Nauru, Vanuatu, and Tonga; French Polynesia's AS55943 and Samoa's
  AS38800 both declare a Niue ASN. None fired as new Atlas measurements
  this tranche -- a data-gathering/cross-referencing pass, queued for
  future targeted tests rather than tested all at once.
- `analysis.irr_leads` (`pacific-peering-irr-leads`): the IRR AS-SET
  sweep turned into real, persisted infrastructure (`data/analysis/
  irr_as_sets.json`), wired into `pipeline.run_pipeline` as a fourth
  step so a monthly pipeline run refreshes it automatically, per
  explicit project-owner instruction. Fixed a real bug hit on the first
  live run: `fetch_irr_as_set_names` had no retry/timeout handling and
  crashed on a single slow PeeringDB response -- now retries 429s and
  network errors with backoff, same pattern as this project's other
  PeeringDB calls, skipping (not crashing on) a chunk that still fails.
- `reports.data.FISHBOWL_EXPLANATION`: one shared "what is the fish
  bowl" explanation, added as a footer to the ASCII report, HTML report,
  and probe-gap report (not the presentation, which already has a full
  methodology slide covering the same ground) -- for a reader landing
  on any of them without prior context, including an external one.
- `outputs/reports/` and `outputs/viz/` are now tracked in git (matching
  the existing `outputs/runs/` exception), and the current generated
  reports/visualizations are committed for the first time.
- New confirmed local-transit entry: AS154100 (BNL Tarawa) <-> AS132486
  (Ocean Link Ltd), both Kiribati -- RIS agrees with an exact
  362-observation match. Surfaced while testing the FM<->Kiribati IRR
  lead from two tranches ago; country-based probe selection landed on
  a different FSM ASN (AS139759, not AS10130), so that specific IRR
  lead remains untested. The real, novel finding is the path itself:
  FSM-sourced traffic to Kiribati transits Guam, an Australian carrier
  (GSL Networks), and **Starlink** before reaching a Kiribati-registered
  network -- this project's first observed satellite-constellation hop.
  Not filed as a confirmed detour (no named-IXP crossing, a plain
  carrier-to-carrier chain instead).
- Recovered two Atlas measurement results after the backgrounded
  wait-and-fetch step was killed twice by an unrelated environment
  memory issue (a shared host running several other heavyweight
  services) -- since real Atlas credits had already been spent by the
  time each kill happened, re-ran the recovery step in the foreground
  rather than writing the data off as lost.
- Checked directly whether AS10130 has a usable Atlas probe (per the
  project owner's ask): zero currently connected, and only one ever
  registered against it in total (Abandoned). The AS10130<->AS132486
  IRR lead isn't just untested -- it currently can't be tested via
  Atlas at all, by any probe-selection method. Folded into the
  AS154100<->AS132486 confirmed-transit entry's note.
- Investigated AS141682 (ARENA-PAC, a Pacific research/education
  network) per the project owner: real, peers at GOREX (Guam, already
  in-fishbowl) and BBIX Singapore. Checking GOREX's real membership
  surfaced University of Guam (AS395400) -- real, physically present,
  but registered under ARIN rather than APNIC, so it never appeared in
  this project's APNIC-delegation-based registry.
- New `discovery.supplementary_asns` (mirroring the existing
  `supplementary_ixps` pattern): real in-scope ASNs delegated under a
  different RIR, merged into `registry.build_registry`. Seeded with
  University of Guam after a live cross-RIR audit (RIPEstat's
  `country-resource-list` against all 20 economies) surfaced 11
  candidate ASNs across 4 economies; only this one held up under direct
  verification. The other 10 (8 Marshall Islands, 1 Palau, 1 Vanuatu,
  all RIPE NCC-registered) were checked and confirmed *not* real --
  generic hosting-company holder names, facilities nowhere near the
  Pacific (one is Amsterdam-only, another is Hong Kong/Osaka/Sydney/LA/
  Fremont/Tallinn), independently corroborated by bgp.tools (below).
- Fixed a real data-loss bug in `analysis.irr_leads.build_irr_leads`,
  caught live while propagating the University of Guam addition through
  the pipeline: an un-guarded PeeringDB rate-limited chunk silently
  dropped 3 of 36 previously-good entries. Same fix already applied
  twice to `ixp_lan_registry` -- load existing leads first, never let a
  fresh fetch's gaps overwrite already-confirmed data. Restored the 3
  lost entries and re-verified the guard holds.
- New `discovery.bgp_tools`: a secondary, corroboration-only data
  source (bgp.tools), per the project owner. ASN name/class/country
  export, a live global BGP table with visibility counts, and community
  tags (`uni`, `satnet`, `vpsh`, `vpn`, etc.) -- all cached locally per
  bgp.tools' own posted cache-window guidance, with the required
  identifying User-Agent. Used immediately to independently corroborate
  the ASN-registry findings above: bgp.tools classifies all 10 rejected
  ASNs as non-"Eyeball", and AS43357 ("Owl Limited") carries both the
  `vpsh` and `vpn` community tags -- a third source agreeing it's a
  hosting/VPN provider, not a real Vanuatu ISP.
- Confirmed JPIX Tokyo (ix_id 30) as out-of-fishbowl, per the project
  owner. Zero exchanges remain unconfirmed (10 in-fishbowl, 21
  out-of-fishbowl, 0 TBA, of 31 total).
- Tested University of Guam's traffic against GOREX directly (per the
  project owner), targeting its own GOREX netixlan address from a
  Guam-sourced probe. New confirmed local-transit entry: AS3605 (Guam
  Cablevision) <-> AS395400 (University of Guam), RIS agreeing with an
  exact 1,091-observation match. The actual motivating question --
  does this traffic cross GOREX's own fabric -- came back inconclusive:
  no hop landed inside GOREX's registered LAN prefix before the trail
  went dark, recorded honestly as such rather than stretched to fit.
- Wired up the PeeringDB API key (read-only, per the project owner).
  New `discovery.secrets.load_peeringdb_api_key` (mirrors the existing
  Atlas-key pattern exactly); `discovery.peeringdb` centralized on a
  new `_get()` helper across all 8 of its request call sites, attaching
  the key when present and degrading to unauthenticated otherwise.
  Verified the header is attached correctly (without ever printing the
  key) and re-ran the full pipeline to check the actual motivation:
  a real but partial improvement -- the `net` endpoint hit zero
  rate-limit warnings this run (every prior run hit at least one), but
  `ixpfx` still got rate-limited twice (fewer than the usual 3-4,
  not zero). The existing "never discard already-confirmed data on a
  failed refetch" protections in `ixp_lan_registry`/`irr_leads` caught
  it correctly regardless -- verified no data was lost.
- Tested the queued AS3605<->Palau IRR lead from Guam (not FSM, which
  couldn't actually test it). Result: a second independent
  reinforcement of AS17893's Guam IX presence, landing on the same
  address confirmed twice before now from a different source economy
  -- not a new confirmed adjacency (the immediate upstream, "Guam
  Exchange"/AS152735, looks like Guam IX's own infrastructure ASN, not
  a distinct peer). AS3605 itself didn't appear on this path; the
  specific lead remains untested. Folded into the existing
  AS139759<->AS17893 candidate's note rather than creating a
  near-duplicate entry.
- Fourth confirmed detour, sourced directly from AS3605 (2 connected
  Atlas probes exist, unlike AS10130/AS395400): Guam (AS3605) ->
  AS2497 (IIJ, Japan) -> AS174 (Cogent Communications) -> Palau NCC
  (AS17893), RIS agreeing with an exact 1,333-observation match. A new
  shape for this project -- plain global Tier-1 transit via Tokyo, not
  a named-exchange crossing (labeled honestly as such). The sharpest
  evidence yet for the project's thesis: this exact target has
  confirmed, repeated local exchange presence at Guam IX, and this
  Guam ISP's default route to it simply doesn't use it. New "Tokyo"
  entry in `discovery.economy_coordinates.EXTERNAL_HUB_LATLON` to plot
  it; rendered and checked before calling it done.
- New `atlas.asn_probes` (`pacific-peering-atlas-asn-probes`): a
  persisted, monthly-refreshed record of which specific in-scope ASNs
  have a connected Atlas probe -- replaces three separate ad-hoc live
  checks this session with one lookup. Realized the existing per-economy
  probe-coverage query already returns each probe's own ASN, so this
  needs the same 20 API calls already being made, not 164. Wired into
  `pipeline.run_pipeline` as a fifth step. Verified against this
  session's own prior findings: matches exactly. Ran the full pipeline
  end-to-end afterward -- zero rate-limit warnings this run, no data
  lost.
- New candidate peering entry, the cleanest adjacency this project has
  observed: AS17893 (Palau NCC, sourced directly -- the new ASN probe
  registry found a connected probe on it) -> AS3605 (Guam Cablevision),
  a single fully-contiguous hop crossing GU-IX. AS3605's GU-IX
  membership is independently confirmed via PeeringDB, and this is
  exactly the corridor AS3605's own IRR AS-SET named two tranches ago
  -- the strongest hidden-peering candidate in the project so far, but
  RIS still disagrees, so kept a candidate rather than promoted.
- Recorded a durable methodology note per the project owner: use known
  "edge of the fishbowl" chokepoints (Hawaii, Sydney, Tokyo -- all
  three now empirically confirmed as real transit points this session)
  as external vantage points to triangulate Pacific routing from
  outside-in. Checked live probe availability on every external
  chokepoint ASN already identified: University of Hawaii has 1
  connected probe (notably the same ASN already confirmed as a GOREX
  member) -- queued as the natural next edge-to-edge test.
- Fired the queued Hawaii->Guam/GOREX test, plus a matching one sourced
  from ARENA-PAC itself (also had 2 connected probes). Hawaii (AS6360)
  -> University of Guam: RIS agrees exactly (40 observations) but a
  real gap remains before the target, and no GOREX crossing -- not
  added as a new entry (Hawaii is out-of-scope and this isn't an
  intra-Pacific detour, just Guam's real external connectivity).
  ARENA-PAC -> University of Guam: fully contiguous both probes, via
  WIDE Project and IIJ (Japan) then Guam Cablevision -- a third
  independent reinforcement of the existing AS3605<->AS395400 finding,
  folded into its note. Notable: ARENA-PAC and University of Guam are
  both confirmed GOREX members, yet this path between them still
  doesn't cross GOREX -- same pattern as the AS3605->Cogent detour.
- New confirmed local-transit entry: Niue (AS55885), tested for the
  first time all session via the ASN probe registry. RIS shows exactly
  one neighbor (AS55943, 1,662 observations) -- settling which of two
  competing IRR leads (from Samoa and French Polynesia) was real before
  any traceroute was needed. The traceroute itself resolved cleanly to
  AS9471, a sibling ASN of the same operator (ONATI, French Polynesia's
  telecom incumbent -- confirmed via matching PeeringDB holder names
  and AS9471's own RIS-confirmed 1,838-observation link to AS55943).
  Recorded with the ASN-identity nuance stated plainly. Also recovered
  from another environment memory-kill mid-measurement, same pattern
  and fix as before (measurement already created server-side; re-ran
  the results-fetch in the foreground).
- Fixed a real, generalizable gap in
  `traceroute_topology.check_neighbor_agreement`: it only ever checked
  the *target* ASN's own RIS neighbor list for the upstream, missing
  cases where RIS visibility is asymmetric (a small leaf network's own
  AS-path data shows a dominant upstream clearly, but that upstream's
  much larger, more globally-aggregated neighbor list doesn't surface
  that one specific downstream). Surfaced by testing Tuvalu (AS23917)
  for the first time: a fully contiguous, direct traceroute hop to
  AS9241 (FINTEL, Fiji) that RIS's own numbers overwhelmingly support
  from Tuvalu's side (1,009 of ~1,700 total observations) still came
  back `ris_agrees: false`. New `_bidirectional_ris_check` checks both
  directions. Re-ran all 20 measurements this project has ever fired
  under the fix: every previously-confirmed count stayed exactly the
  same (zero regressions), and the fix automatically re-derived the
  Niue<->ONATI relationship already reasoned through by hand last
  tranche, independent confirmation it generalizes correctly.
- New confirmed local-transit entry: FINTEL (AS9241, Fiji) <-> Tuvalu
  Telecommunications Corporation (AS23917), Tuvalu's first test this
  session, RIS agreeing with 1,009 observations once the bidirectional
  fix above was in place. Also noted in passing: Cook Islands' dominant
  RIS neighbor is AS12684 (SES Astra, a geostationary satellite
  operator) -- a second real satellite-transit finding, not chased
  further this tranche.
- Fired the queued Cook Islands -> SES Astra test. Honestly
  inconclusive: real gaps throughout (AS10131 -> AS9471/ONATI -> AS6939/
  Hurricane Electric -> target never resolved), no contiguous chain
  anywhere. Not added as a new finding -- the trail goes cold at a
  generic transit carrier, nowhere near SES Astra's own network, and
  the ONATI hop reappearing doesn't freshly confirm that relationship
  either (a real gap sits between AS10131 and it in this traceroute).
- Checked whether AS12684 (SES Astra) has a usable Atlas probe: zero
  connected, all 5 ever registered are Abandoned. Sourcing from it
  isn't possible right now by any method -- closes out this corridor.
- Tested AS17828 (PNG DataCo, this project's first-ever confirmed
  detour target) as a source for the first time. Result splits into
  two real findings, documented in full rather than forced into one
  category: PNG DataCo -> AS4826 (Vocus Connect, Australia) is a solid
  RIS+Atlas-confirmed adjacency (202 observations, exact match); the
  next leg, AS4826 -> AS3605 (Guam Cablevision), crosses Any2West (Los
  Angeles) with AS3605's presence there confirmed via an exact
  PeeringDB netixlan match, but RIS doesn't confirm that specific pair.
  Not filed as a new ConfirmedDetour (would overstate the unconfirmed
  Any2West leg) or CandidatePeering entry (would understate the
  genuinely solid PNG<->Vocus relationship) -- the confirmation sits on
  the first leg of a three-ASN chain, not the leg before the target the
  way every existing entry's evidence does.
- Added a second, independent IXP discovery path: direct per-economy
  PeeringDB search (`discovery.peeringdb.fetch_ixp_by_country`), merged
  into `build_ixp_lan_registry` alongside the existing
  membership-derived path. Answers "do we have all IXPs now?" -- a
  direct search across all 20 economies found exactly the same 10
  exchanges already confirmed in-fishbowl, zero gaps. Caught and fixed
  a real 429 bug on the function's first live pipeline run (no
  retry/backoff, unlike every sibling PeeringDB call); pipeline now
  runs clean (31 exchanges, 10 in-fishbowl, 0 empty prefixes). This
  runs on every pipeline cycle going forward, not a one-time check.
- Sourced AS3605 (Guam Cablevision) toward AS17893 (Palau NCC) using
  its now-connected Atlas probes -- then discovered this exact corridor
  was already confirmed in an earlier tranche (measurement 211064438,
  in `confirmed_detours.py`). Corrected course before compounding the
  duplicate: added the new measurement (211181370) as a corroboration
  note on the existing entry instead (identical path, identical exact
  RIS observation count -- real added confidence) and reverted a
  draft addendum that would have mis-framed it as new/unconfirmed
  content in `candidate_peering.py`. Process note added to
  task_plan.md: grep existing findings for an ASN pair before firing a
  new measurement toward it.
- Applied that new process rule immediately: grepped for AS58932 and
  AS133897 (the other two Palau ASNs in AS3605's declared AS-SET)
  first, confirmed neither was tested, then sourced AS3605 toward
  AS58932 (measurement 211185048). Real, clean, new finding: AS3605 is
  immediately adjacent to AS58932 with zero intermediate hops (RIS
  exact match, 664 observations) -- a completely different shape from
  the AS17893 corridor's Tokyo/Cogent transit path, despite both being
  named in the same IRR AS-SET. Added as a new ConfirmedLocalTransit
  entry. AS133897 (100% single-neighbor RIS signal toward AS3605) is
  flagged as the obvious next check, left untested this tranche on
  purpose.
- Fired that flagged next check: AS3605 -> AS133897 (measurement
  211193440), confirmed exactly as its RIS signal predicted (AS3605
  was AS133897's *only* RIS-observed neighbor -- 662/662 observations,
  the strongest single-neighbor signal in the project). Zero
  intermediate hops, exact RIS match. Added as a new
  ConfirmedLocalTransit entry. This completes the test of all three
  Palau ASNs named in AS3605's own IRR AS-SET: one (AS17893) reached
  via global transit, two (AS58932, AS133897) reached directly -- a
  real, mixed picture of one carrier's declared relationships, not a
  uniform one.
- Gave `discovery.bgp_tools.fetch_prefix_visibility` its first real
  exercise: cross-checked all 16 RIS-cached originated prefixes for
  AS3605/AS17893/AS58932/AS133897 against bgp.tools' independent
  global table dump. Complete agreement, zero discrepancies, healthy
  visibility counts (744-2802) throughout -- the first cross-source
  corroboration of this project's prefix-targeting data, not just a
  topology cross-check. AS3605/AS17893 also showed extra prefixes
  bgp.tools sees that RIS's deliberately-capped 5-prefix cache
  doesn't -- expected, not a discrepancy.
- Sourced AS9471 (ONATI, French Polynesia) as a traceroute source for
  the first time -- it has 6 connected Atlas probes, the most in the
  registry, but had only ever been a confirmed endpoint before.
  Targeted AS10131 (Cook Islands), whose own RIS data already showed
  ONATI's sibling ASN (AS55943) as its second-largest neighbor (658
  observations). Result looked inconclusive at first read
  (`contiguous: false`) but turned out to be a resolver limitation,
  not a real gap: the "unresolved" hops were all RFC1918 private
  addresses inside AS9471's own network, confirmed directly via
  RIPEstat rather than assumed. Read correctly, this is a direct
  single-AS-hop path, RIS-confirmed via the same sibling-ASN
  relationship already established for the Niue corridor. Added as a
  new ConfirmedLocalTransit entry. Flagged (not fixed) a generalizable
  resolver gap: private-address hops and genuinely-unresolvable hops
  are currently treated identically, though they mean different
  things.
- Fixed that flagged resolver gap, per the project owner's direct
  guidance: RFC1918/link-local addresses can never resolve to a real
  ASN globally, so `extract_as_sequence` now treats them as fully
  transparent instead of gap-inducing (`traceroute_topology.py`).
  Checked before the IP resolution cache too, so stale
  identically-cached entries from before this distinction existed
  don't mask the fix. Verified via full regression across all 26
  measurements this project has ever fired: zero `ris_agrees` changes
  anywhere, `contiguous` correctly flips false->true in exactly 4
  (the motivating case, 3 already-inconclusive dead-ends, and one
  already-confirmed finding). That last one required a real
  correction: the AS38442<->AS9249 (Fiji<->Vanuatu) entry's note had
  attributed its final-hop gap to "ordinary ICMP filtering" -- actually
  a single RFC1918 hop. Corrected in place; the measurement is now
  fully contiguous end to end, strengthening rather than changing
  this project's very first confirmed finding.
- Sourced AS24390 (University of the South Pacific, Fiji -- with a real
  campus in Vanuatu) for the first time, targeting AS9249 (Telecom
  Vanuatu). New ConfirmedDetour: USP's own inter-campus traffic
  detours via AARNet (Australia) and MegaIX Sydney rather than routing
  directly, landing on the exact same AS38442<->AS9249 adjacency
  (1,346 observations, exact RIS match) already this project's most
  solid finding -- now independently reinforced a third time, from a
  third vantage point. The real story is the detour itself: two
  islands ~1,100km apart, routed via Australia.
- Replaced the standing hourly `/loop` job with a more directive one
  (find + confirm + document + ship a corridor each firing). First
  firing: sourced AS7131 (Northern Mariana Islands, PTI Pacifica Inc.)
  for the first time, targeting its only Pacific-relevant RIS
  neighbor, AS152735 (Guam Exchange, 381 observations). Unanimous,
  clean, zero-hop result across all 3 probes, exact RIS match -- the
  first-ever traceroute confirmation involving Northern Mariana
  Islands. Added as a new ConfirmedLocalTransit entry.
- Sourced AS45345 (Nautile, an independent New Caledonia ISP, not the
  already-tested incumbent) toward AS3605 (Guam Cablevision) -- a
  previously-untested NC<->GU economy pair. Real signal found (crosses
  Any2West via Superloop/Australia) but RIS disagrees on the specific
  upstream adjacency, so not filed as ConfirmedDetour or
  CandidatePeering -- recorded in full prose in task_plan.md instead,
  matching this project's established restraint for partial-evidence
  chains. Investigated the reported traceroute gap directly: two
  unresolved hops belong to Superloop's own unannounced address space
  (WHOIS-attributable, not RFC1918) -- a real but distinct resolver
  edge case, flagged (not code-fixed) for a future tranche. Durable
  takeaway: a second, independent NC carrier also routes its
  Guam-directed traffic via Australia, reinforcing this project's
  broader NC routing pattern.
- Turned the manual Superloop-style gap investigation into a reusable
  helper. `ris/ripestat.py`: `fetch_routing_visibility` (RIS
  BGP-visibility check) and `fetch_whois_inetnum` (allocation record).
  `discovery/bgp_tools.py`: `is_prefix_routed_by_asn` (does a
  suspected operator route this specific address?). New
  `analysis/hop_investigation.py`: `investigate_unresolved_hop`
  orchestrates all three, kept deliberately separate from the
  automatic resolver (per the earlier decision not to add a
  WHOIS-based resolver tier off one occurrence) -- a tool to reach for
  deliberately, not a silent gap-to-confirmed upgrade. New entry point
  `pacific-peering-investigate-hop`. Verified against both the real
  Superloop case (matches the manual finding exactly) and a known-
  routed address (correctly returns the opposite answer).
- Added standing order to task_plan.md's Working Agreements: consult
  the project owner when data looks strange or routing is doing
  something unusual, including during unattended /loop firings --
  investigate first per this project's own discipline, but surface
  genuine anomalies rather than resolving them solo.
- Sourced AS56089 (OFFRATEL, a third distinct New Caledonia carrier)
  toward AS9249 (Telecom Vanuatu) -- a fresh NC<->VU economy pair.
  Fully contiguous, zero-gap result, exact RIS match (1,346) --
  AS38442<->AS9249 reinforced a fourth time, from a fourth vantage
  point. New color: the first measurement to show New Zealand (Spark
  NZ) as a transit waypoint, not just Australia -- the detour pattern
  is "whichever excluded AU/NZ hub sits on the path," matching the
  Fish Bowl's own excluded-zone definition. Added as a new
  ConfirmedDetour entry.
- Checked the RIPE Atlas credit balance: 95,715,160, net growing
  (+63,569/day, $0 expenditure at this project's usage rate) -- no
  concern, nothing flagged.
- Sourced AS17828 (PNG DataCo) toward AS9249 (Telecom Vanuatu) -- a
  fresh PG<->VU economy pair, both Melanesian. Fully contiguous,
  zero-gap result, exact RIS match (1,346) -- AS38442<->AS9249
  reinforced a fifth time, from a fifth distinct source network via
  Telstra's domestic and international ASNs back-to-back (no IXP
  crossing this time, plain Tier-1 transit). Added as a new
  ConfirmedDetour entry.
- Replaced ad-hoc "find the next unknown corridor" reasoning with a
  systematic, maintained backlog. New `analysis/corridor_backlog.py`:
  `tested_pairs.json` (authoritative dedup record, any outcome) +
  `corridor_backlog_snapshot.json` (diffed each run to flag genuinely
  new probes/RIS relationships), both gitignored generated state; new
  committed `corridor_backlog.md` (top 100 by priority). Backfilled 17
  known ASN pairs from this session's history. Wired an 8-hourly cron
  job to regenerate the backlog and a replaced hourly job to pull from
  it and mark pairs tested -- the concrete form of the project owner's
  "keep track of new probes and RIS changes" standing order.
- Proved the new system end-to-end: fired its top live pick, AS3605
  (Guam Cablevision) -> AS4638 (Telecom Fiji), a genuinely untested
  GU<->FJ pair. Result inconclusive but honest -- non-response near
  the destination (ordinary ICMP filtering, not the RFC1918/Superloop
  resolver cases), and RIS shows AS4638's real upstream is AS45349
  (already an existing confirmed detour), not the AS4637 this
  traceroute reached. Not filed in any dataclass, matching this
  project's established dead-end handling. Called
  mark_corridor_tested(3605, 4638) -- confirmed via a full regenerate
  that the pair correctly drops out of the backlog afterward.
- First hourly firing under the new backlog system: sourced AS3605
  toward AS9241 (FINTEL, Fiji). Measurement scheduled unusually slowly
  (checked directly, confirmed as ordinary Atlas latency, not a
  network anomaly -- not escalated). Result: AS3605 -> AS2497 (IIJ,
  Japan) -> AS174 (Cogent) -> AS9241, exact RIS match (830, AS9241's
  largest neighbor) -- the same Tokyo/Cogent transit shape already
  seen for AS3605's Palau corridor. Added as a new ConfirmedDetour
  entry; marked the pair tested; backlog regenerated (1378 -> 1330,
  the whole GU<->FJ economy pair now excluded).
- Second hourly firing: sourced AS3605 toward AS9249 (Telecom
  Vanuatu) -- a fresh GU<->VU pair. Converges onto AS38442<->AS9249
  again, now confirmed from a sixth distinct source network. Added as
  a new ConfirmedDetour entry (its own source economy, matching the
  NC->VU/PG->VU pattern); marked tested; backlog regenerated
  (1330 -> 1293).
- Third hourly firing: sourced AS3605 toward AS9471 (ONATI, French
  Polynesia) -- a fresh GU<->PF pair. Measurement scheduled slowly
  again (same pattern as the AS9241 firing, same non-anomalous
  explanation, resolved on a longer poll). Result: a genuine
  dead-end -- neither probe reached AS9471 or its sibling AS55943,
  stopping at Hurricane Electric in Tokyo instead. Not filed in any
  dataclass; marked tested regardless.
- Fourth hourly firing: sourced AS3605 toward AS9751 (American
  Samoa) -- a fresh GU<->AS pair. Fully contiguous, exact RIS match
  (1,055) via AS174 (Cogent). Third instance of the identical AS3605
  -> Tokyo/IIJ -> Cogent shape this session (after Palau and Fiji/
  FINTEL) -- a real, repeated routing signature, not a one-off. Added
  as a new ConfirmedDetour entry; marked tested; backlog regenerated
  (1293 -> 1285).
- Fifth hourly firing: sourced AS3605 toward AS10131 (Cook Islands)
  -- a fresh GU<->CK pair. Landed on the already-confirmed
  AS9471<->AS10131 adjacency, but as an intermediate transit hop this
  time, not the source -- and AS9471 (ONATI) is itself an in-scope
  Pacific carrier, not an external AU/NZ/JP/US hub the way every
  other detour waypoint has been. Real evidence ONATI transits other
  economies' traffic, not just its own. Not a new entry -- added as a
  corroboration note on the existing ConfirmedLocalTransit entry;
  marked tested; backlog regenerated (1285 -> 1283).
- Sixth hourly firing: sourced AS3605 toward AS17993 (Samoa) -- a
  fresh GU<->WS pair. Third occurrence of the slow-scheduling pattern
  (now recognized, not re-investigated). Fully contiguous, exact RIS
  match (1,455) via AS174 (Cogent), this time via Level 3/Lumen
  instead of Tokyo/IIJ -- the fourth AS3605-sourced measurement to
  land on Cogent as the real upstream, via a different intermediate
  route. Added as a new ConfirmedDetour entry; marked tested; backlog
  regenerated (1283 -> 1265).
- Seventh hourly firing: sourced AS3605 toward AS23917 (Tuvalu) -- a
  fresh GU<->TV pair. Landed on the already-confirmed AS9241<->AS23917
  (FINTEL<->Tuvalu) adjacency, same shape as last hour's ONATI
  corroboration -- FINTEL, an in-fishbowl Fiji carrier, transiting
  Guam's traffic. Second distinct case of a regional hub within the
  fishbowl this session. Not a new entry -- corroboration note added;
  marked tested; backlog regenerated (1265 -> 1263).
- Eighth hourly firing: the flagged AS24013 anomaly arrived.
  Investigated before firing anything -- target IP resolved to RIPE-
  region space, WHOIS confirmed AS24013 is DNS.SB (a global anycast
  DNS resolver), not a Solomon Islands ISP, matching the Germany-only-
  IXP anomaly flagged in Phase 1a and the same pattern as 8 already-
  excluded Marshall Islands shell ASNs. Consulted the project owner
  rather than resolving alone; decision: exclude from the registry.
  New `discovery/excluded_asns.py` (symmetric counterpart to
  `supplementary_asns.py`), wired into `registry.build_registry()`.
  Rebuilt the registry (164 -> 163 ASNs) and fishbowl.json live,
  confirmed AS24013 gone from both, regenerated the corridor backlog
  (1263 -> 1248). Then completed the actual corridor test: AS3605 ->
  AS24439 (Marshall Islands NTA, verified as the real incumbent
  operator, not a shell, before testing). Result: RIS-confirmed via
  the last-resolved-ASN method, exact match (997) via AS6453 (Tata
  Communications) -- AS24439's only RIS neighbor at all. Added as a
  new ConfirmedDetour entry; marked tested; backlog regenerated
  (1248 -> 1242).
- Ninth hourly firing: sourced AS3605 toward AS38198 (Digicel Tonga)
  -- a fresh GU<->TO pair. Both probes actually cross into the target
  network (a real, BGP-confirmed AS38198 address one hop past Digicel
  Fiji), then go silent trying to reach the specific queried address
  -- checked the raw hops directly before treating that as routine,
  confirmed the adjacency itself sits before the silent stretch, not
  inside it. Exact RIS match (1,321) via AS45355 (Digicel Fiji, its
  only neighbor) -- both Digicel regional subsidiaries, likely
  intra-corporate transit, same shape as the Wallis & Futuna->Orange
  relationship. Added as a new ConfirmedDetour entry; marked tested;
  backlog regenerated (1242 -> 1230).
- Sourced AS3605 toward AS38875 (FSM Telecommunications Corporation)
  -- a fresh GU<->FM pair. First AS3605 detour this session to
  actually cross an in-fishbowl exchange: AS3605 -> AS9246 (Teleguam
  Holdings/GTA) at MARIIX -> AS139759 (a confirmed sibling ASN of the
  literal target, same operator as AS38875). RIS doesn't corroborate
  the specific adjacency even correcting for the sibling identity --
  a clean, real exchange crossing kept as a new CandidatePeering
  entry, not ConfirmedDetour. Marked tested; backlog regenerated
  (1230 -> 1208).
- Sourced AS3605 toward AS45879 (Orange Wallis & Futuna) -- a fresh
  GU<->WF pair. Exact RIS match (1,665) via AS5511 (Opentransit
  Orange S.A.), identical to the relationship already found during
  this session's market-concentration analysis -- the operator is a
  direct Orange Group subsidiary on its own parent's backbone. Fifth
  distinct global carrier confirmed filling AS3605's Tokyo-transit
  role. Added as a new ConfirmedDetour entry; marked tested; backlog
  regenerated (1208 -> 1205).
- Replaced the hourly corridor-testing job with a 10-minute cadence
  (`/loop 10m`), per the project owner's request -- flagged the
  overlap with the existing hourly job first, confirmed replacement.
  Ran immediately: sourced AS3605 toward AS45891 (Solomon Telekom) --
  a fresh GU<->SB pair, holder name verified as a real incumbent
  before firing. Exact RIS match (1,652) via AS4637 (Telstra Global)
  -> AS139609 (Solomon Islands Submarine Cable Company, SISCC) --
  AS45891's only RIS neighbor, a clean confirmation with no
  sibling-ASN reasoning needed. Added as a new ConfirmedDetour entry;
  marked tested; backlog regenerated (1205 -> 1178).
- First firing under the 10-minute cadence: sourced AS3605 toward
  AS55722 (Cenpac Net Inc, Nauru) -- a fresh GU<->NR pair. Genuine
  dead-end (weaker than usual -- no intermediate carrier ever
  resolved, not just silence near the destination). Real lead
  surfaced anyway: AS55722's only RIS neighbor is AS7131 (PTI
  Pacifica, Northern Mariana Islands), already a confirmed source
  this session -- flagged for a future firing to test that actual
  relationship instead of an arbitrary pair. Not filed in any
  dataclass; marked tested regardless.
- Immediate follow-through: sourced AS7131 (PTI Pacifica, CNMI)
  directly toward AS55722 (Nauru). Traceroute physically short and
  only 1/3 probes returned, but the resolved upstream is the literal
  source ASN, and RIS confirms it exactly (1,528 observations,
  AS55722's only neighbor) -- Validation Rule 1 satisfied directly.
  Corrects the earlier AS3605 attempt: PTI Pacifica, not Guam
  Cablevision, is Nauru's real upstream. Added as a new
  ConfirmedLocalTransit entry; marked tested; backlog regenerated
  (1178 -> 1173).
- Sourced AS3605 toward AS55885 (Niue) -- a fresh GU<->NU pair.
  Fully contiguous to the literal target via AS9471 (ONATI), landing
  on the already-confirmed Niue<->ONATI relationship (third
  independent-source confirmation of it this session). Added as a
  corroboration note, not a new entry; marked tested; backlog
  regenerated (1173 -> 1171).
- Sourced AS3605 toward AS55943 (ONATI's other ASN, French
  Polynesia) -- GU<->PF had a dead-end via AS9471 earlier this
  session, but that never excluded the economy pair, so retesting the
  sibling ASN was worthwhile. Real, different result: exact RIS match
  (1,657) via AS3257 (GTT Communications), a completely different
  carrier than the earlier dead-end. Added as a new ConfirmedDetour
  entry; marked tested; backlog regenerated (1171 -> 1151).
- Sourced AS3605 toward AS132486 (Ocean Link Ltd, Kiribati) -- a
  fresh GU<->KI pair. Reproduced the exact same Australia->Starlink
  satellite chain already documented for the FSM->Kiribati corridor,
  landing on the identical AS154100<->AS132486 adjacency (exact RIS
  match, 362). Two unrelated, distant sources now confirm the same
  ingress pattern -- real evidence it's Kiribati's actual general
  routing behavior, not one source's quirk. Added as a corroboration
  note, not a new entry; marked tested; backlog regenerated
  (1151 -> 1150).
- Sourced AS3605 toward AS134783 (ATHKL's other ASN, Kiribati) --
  third instance of the identical Australia/Starlink chain, but this
  time a genuinely new adjacency: AS154100 (BNL Tarawa) is AS134783's
  own dominant RIS neighbor too (exact match, 1,392), a second
  distinct Kiribati ASN confirmed reachable through it. Added as a
  new ConfirmedLocalTransit entry; marked tested; backlog regenerated
  (1150 -> 1149).
- Sourced AS3605 toward AS140504 (Digicel Nauru Corporation) -- a
  fresh GU<->NR pair. Real signal (crosses Level 3/Global Crossing)
  but RIS disagrees, and the upstream isn't a Pacific network -- fits
  neither ConfirmedDetour nor CandidatePeering, same reasoning as the
  NC->GU Superloop case. Real color: AS140504's actual neighbors are
  AS132528 (the same Digicel-family Telstra backbone ASN already seen
  for Digicel Fiji) and AS12684 (SES Astra, no connected probes).
  Not filed in any dataclass; marked tested regardless.
- Sourced AS3605 toward AS141368 ("ICT", Nauru) -- a fresh GU<->NR
  pair. Same weak dead-end pattern as the earlier AS55722 attempt.
  Real lead surfaced: AS141368's only RIS neighbor is AS55722, whose
  own real upstream (AS7131/PTI Pacifica) was directly confirmed two
  tranches ago -- flagged for a future firing to test AS7131 ->
  AS141368 directly. Not filed in any dataclass; marked tested
  regardless.
- Sourced AS3605 toward AS152093 (VakaNet Limited, Cook Islands) -- a
  second, distinct CK ASN tested from Guam. Fully contiguous, exact
  RIS match (335) via AS9507 (NextHop Pty Ltd, Australia), crossing
  BBIX Tokyo -- a genuine named-exchange crossing, unlike the earlier
  AS10131 corridor's in-fishbowl ONATI transit. Two real, differently
  -shaped Cook Islands corridors now on record. Added as a new
  ConfirmedDetour entry; marked tested; backlog regenerated to 1136.
- Sourced AS3605 toward AS152706 (Neotel, Nauru) -- closing out a run
  of three Nauru dead-ends with a clean confirmation. Fully
  contiguous, exact RIS match (292) via AS6453 (Tata Communications)
  -- the second distinct instance of Tata this session, a real
  recurring carrier in this Guam network's transit mix. Added as a
  new ConfirmedDetour entry; marked tested; backlog regenerated
  (1136 -> 1127).
- Sourced AS3605 toward AS154100 (BNL Tarawa itself, Kiribati) --
  targeting the provider ASN behind two already-confirmed intra-
  Kiribati relationships directly. Cleanest confirmation yet: AS14593
  (Starlink) is BNL Tarawa's only RIS neighbor, exact match (361).
  Deliberately not filed as a new ConfirmedDetour -- Starlink has no
  fixed terrestrial hub to map, unlike every other detour on record.
  Added as a sharpening note on the existing entry instead. Marked
  tested; backlog regenerated (1127 -> 1126). Notable: the next live
  pick is now sourced from AS7131, not AS3605 -- the backlog is
  diversifying sources as its cheap AS3605 targets run out.
- First firing sourced from a diversified ASN: AS7131 (PTI Pacifica,
  CNMI) toward AS4638 (Telecom Fiji) -- a fresh MP<->FJ pair. Real
  path (via Telstra Global) but RIS disagrees; the gap turned out to
  be the exact same 202.137.178.x unresolved zone already flagged
  back in loop tranche 5, not a new anomaly. AS4637 is an external
  carrier, not a Pacific network, so doesn't fit CandidatePeering
  either. Not filed in any dataclass; marked tested regardless.
- Sourced AS7131 toward AS9241 (FINTEL, Fiji) -- a fresh MP<->FJ
  pair. Complete, ordinary dead-end: zero hops resolved to any ASN,
  only RFC1918 hops then total silence, same pattern already seen a
  few times this session. Not filed in any dataclass; marked tested
  regardless.
- **Correction, prompted by the project owner's own direct field
  testing**: the AS7131->AS9241 "ordinary dead-end" above was wrong.
  Retried against a different AS9241 prefix's address (the original
  `pick_target_ip` only ever surfaces the first cached prefix) and
  found a real routing loop entirely inside AS6939 (Hurricane
  Electric)'s backbone -- the same address repeating across
  consecutive hops, RTT climbing past 300ms, never reaching AS9241 at
  all. Confirmed via RIPEstat that all three repeating addresses
  belong to AS6939.
- feat(atlas): add `list_target_ips` (every cached prefix's address,
  not just the first) and `has_routing_loop` (repeat-plus-never-
  reached-target heuristic) to `atlas/targets.py`, exported from
  `atlas/__init__.py`. Built directly off the correction above so
  future dead-end corridors get retried against an alternate address
  instead of being written off. First version of `has_routing_loop`
  flagged any consecutive repeat and produced a live false positive
  against a real successful traceroute (one benign repeated hop,
  ECMP noise); refined to require the target never appearing in the
  hops at all, re-verified against both real measurements.
- feat(analysis): confirm MP(AS7131, CNMI)->VU(AS9249, Telecom
  Vanuatu) via AS38442 (Vodafone Fiji) -- a fresh MP<->VU pair, and
  the corridor actually queued next this tranche. RIS agrees exactly
  (1,346) -- the project's very first confirmed finding, now
  independently reinforced a seventh time, first time from CNMI as
  source. Backlog: 1126 -> 1113 (both AS9241 and AS9249 marked
  tested).
- Sourced AS7131 toward AS9471 (French Polynesia) -- a fresh MP<->PF
  pair. First address dead-ended past a private hop
  (`has_routing_loop` correctly said "not a loop"); retried with the
  next `list_target_ips` candidate per the new policy and it reached
  the target cleanly on both probes -- confirms the first address's
  silence was address-specific, not structural. RIS disagrees, but
  for a legible reason: the observed upstream is AS6939 (Hurricane
  Electric), an external carrier outside `fishbowl.json`'s
  Pacific-only scope, and AS9471's only fishbowl neighbor is its own
  sibling AS55943. Same shape as the NC->GU Superloop precedent --
  real signal, doesn't fit either dataclass. Not filed; marked
  tested. Backlog: 1113 -> 1111.
- feat(analysis): confirm MP(AS7131, CNMI)->AS(AS9751, American
  Samoa) via AS11404 (Wave Broadband) -- a fresh MP<->AS pair,
  retried against a second address after the first dead-ended past a
  private hop. RIS agrees exactly (267), matching AS9751's own
  fishbowl neighbor list already on record from the existing
  GU(AS3605)->AS9751 Cogent/Tokyo entry -- a genuinely different
  carrier confirmed reaching the same target. Added "Honolulu" to
  `economy_coordinates.EXTERNAL_HUB_LATLON` (new hub, sourced from
  AS9751's own registered DRF IX Honolulu PeeringDB presence, not a
  directly-observed crossing in this traceroute -- noted explicitly
  in the entry). Backlog: 1111 -> 1109.
- Sourced AS7131 toward AS10131 (Cook Islands) -- a fresh MP<->CK
  pair, reached directly on the first address. Landed on an
  already-confirmed adjacency (AS9471/ONATI -> AS10131), now a third
  independently-corroborated source economy for it (after ONATI's
  own vantage point and Guam). RIS "disagrees" on the literal AS9471
  number for the same reason as every prior instance: the real
  confirmation is via ONATI's sibling ASN, AS55943 (658, exact
  match). Extended the existing `ConfirmedLocalTransit` entry's note
  rather than duplicating; entry count unchanged (11). Backlog:
  1109 -> 1107.
- feat(analysis): confirm MP(AS7131, CNMI)->NC(AS17480) via BBIX
  Tokyo (Superloop, AS38195, into AS18200/OPT NC). A retried second
  address dead-ended, but re-triangulating the *first* address's
  attempt showed it had already reached the target cleanly -- a
  raw-hop skim isn't a substitute for running the actual
  triangulation before writing a corridor off. RIS agrees exactly
  (1,665) on AS18200->AS17480, and AS18200's own neighbor list
  independently confirms the AS38195 hop too (332). Unlike this
  session's earlier NC->GU Superloop dead end (unfileable, RIS
  silent), this one is doubly corroborated on both sides -- a clean
  ConfirmedDetour. Backlog: 1107 -> 1090.
- feat(analysis): confirm MP(AS7131, CNMI)->PG(AS17828) via Equinix
  Sydney -- a second independent confirmation of this project's
  very first-ever finding (AS6939<->AS17828), from a genuinely
  different source economy. RIS agrees exactly (1,283), and
  `ixp_crossings` directly confirms both ASNs as members at the same
  Sydney fabric hop this time. One of three probes was a
  probe-specific dead end from the first hop, unrelated to the
  corridor. `has_routing_loop` false-positived on a near-destination
  (but not literal-target) repeated address with stable RTT -- caught
  by checking the raw hops directly, documented as a known heuristic
  limit rather than silently patched (no second data point yet to
  refine against). Backlog: 1090 -> 1060.
- feat(analysis): add MP(AS7131)->PW(AS17893) as a new
  `CandidatePeering` entry -- a direct, single-hop, 3/3-probe-clean
  traceroute (unusually fast RTT, ~20-30ms) with no intermediate ASN
  at all, but RIS confirms it from neither side. Both ends are
  in-fishbowl Pacific ASNs, so not a fishbowl-scope artifact; AS7131
  and AS17893 do share two real PeeringDB IXP memberships (BBIX
  Tokyo, Guam IX) as plausible context, though this traceroute
  itself doesn't land inside either registered LAN. Kept as
  candidate, not promoted, per Validation Rule 1. Backlog:
  1060 -> 1056.
- feat(analysis): confirm MP(AS7131, CNMI)->WS(AS17993, Samoa) via
  Equinix Sydney (Hurricane Electric, AS6939). A different carrier
  than the existing GU->WS entry's dominant AS174/Cogent relationship
  -- RIS agrees exactly (150), matching AS17993's own neighbor list
  already on record from that earlier entry. Real IXP crossing
  confirmed directly (`ixp_crossings` non-empty, Equinix Sydney, all
  3 probes). Ninth occurrence of AS7131's slow-scheduling pattern,
  resolved on a longer background poll. Backlog: 1056 -> 1050.
- Sourced AS7131 toward AS23917 (Tuvalu) -- a fresh MP<->TV pair,
  landing on the existing FINTEL(AS9241)<->Tuvalu adjacency, now a
  third independent corroboration. Same exact RIS match (1,009) but
  a genuinely new upstream path into FINTEL this time: AS6939 ->
  AS4648 (Spark NZ), crossing Equinix Los Angeles -- neither the hub
  nor the carrier had appeared for this adjacency before. Extended
  the existing `ConfirmedLocalTransit` entry's note rather than
  duplicating; entry count unchanged (11). One of three probes was a
  probe-specific dead end, unrelated to the corridor. Backlog:
  1050 -> 1048.
- feat(analysis): confirm MP(AS7131, CNMI)->FJ(AS24390, USP) via
  AS140627 (OneQode) -> AS7575 (AARNet). First time AS24390 has been
  targeted directly as a destination rather than only as a source
  (see the existing FJ->VU/AS9249 entry). RIS agrees exactly (337)
  via the last-reached-ASN method -- the identical AS7575 count
  already on record from that entry's own note, now independently
  confirmed from the opposite direction. Backlog: 1048 -> 1035.
- feat(analysis): confirm MP(AS7131, CNMI)->MH(AS24439) via AS174
  (Cogent) -> AS6453 (Tata Communications) -- second independent
  confirmation of the existing GU->MH adjacency, via a different
  path (Cogent direct, not the original's IIJ/Tokyo route). RIS
  agrees exactly (997) via the last-reached-ASN method. Two of
  three probes false-positived `has_routing_loop` on near-destination
  repeats with stable RTT -- same known heuristic limit documented
  for the AS17828 case, checked directly rather than trusted.
  Backlog: 1035 -> 1033.
- feat(analysis): confirm MP(AS7131, CNMI)->TO(AS38198, Digicel
  Tonga) -- second independent confirmation of the existing GU->TO
  adjacency (AS45355/Digicel Fiji<->AS38198). RIS agrees exactly
  (1,321). New detail: an intermediate hop resolves to AS132528, the
  Telstra-operated Digicel-Australia backbone ASN already confirmed
  at Equinix Sydney in the NC->FJ/AS45355 entry -- a second,
  unrelated measurement finding the same real infrastructure. One
  probe false-positived `has_routing_loop` on a near-destination
  repeat, same known pattern. Backlog: 1033 -> 1029.
- feat(analysis): add MP(AS7131)->FM(AS38875) as a new
  `CandidatePeering` entry -- an unusually fast (9-21ms), genuinely
  regional path crossing Guam IX directly, the first *in-fishbowl*
  IXP crossing this project has recorded. RIS confirms the internal
  FSM sibling relationship crossed there (AS10130<->AS38875/AS139759,
  both siblings list AS10130 as their only neighbor) but not the
  actual AS7131->AS10130 leg itself -- same shape as the existing
  GU->FM MARIIX candidate entry, at a different exchange. Kept as
  candidate per Validation Rule 1. Backlog: 1029 -> 1023.
- feat(analysis): confirm MP(AS7131, CNMI)->WF(AS45879, Orange
  Wallis & Futuna) -- second independent confirmation of the
  existing GU->WF adjacency (AS5511/Opentransit Orange<->AS45879).
  RIS agrees exactly (1,665), via Hurricane Electric directly this
  time rather than the original's Tokyo/IIJ path. Verified the
  "Tokyo" hub still holds by checking AS5511's real PeeringDB
  facility list directly (four Equinix Tokyo DCs, no Sydney
  presence) rather than reusing it on assumption. One probe
  false-positived `has_routing_loop` on a modest, non-climbing RTT
  repeat. Backlog: 1023 -> 1022.
- feat(analysis): confirm MP(AS7131, CNMI)->SB(AS45891, Solomon
  Telekom) -- second independent confirmation of the existing GU->SB
  adjacency (AS139609/SISCC<->AS45891). RIS agrees exactly (1,652),
  via OneQode this time. Crosses a genuinely new named exchange for
  this project: IX Australia Sydney (NSW-IX), distinct from Equinix
  Sydney and MegaIX Sydney already on record. One probe
  false-positived `has_routing_loop`; a transient Atlas API read
  timeout mid-poll resolved on retry. Backlog: 1022 -> 1013.
- Sourced AS7131 toward AS55885 (Niue) -- a fresh MP<->NU pair,
  landing on the existing Niue<->ONATI adjacency, now a fourth
  independent corroboration. Same sibling-ASN basis (AS55943, 1,662,
  exact match), but Telia (AS1299) and Tata (AS6453) both appear for
  this adjacency for the first time. Extended the existing
  `ConfirmedLocalTransit` entry's note rather than duplicating; entry
  count unchanged (11). Backlog: 1013 -> 1011. Notable: the next live
  pick is now sourced from AS9249 (Vanuatu), not AS7131 -- the same
  source-diversification pattern seen once before with AS3605.
- feat(analysis): confirm MP(AS7131, CNMI)->PF(AS55943, ONATI's
  other ASN) -- second independent confirmation of the existing
  GU->PF adjacency (AS3257/GTT<->AS55943). RIS agrees exactly
  (1,657), via Cogent this time. Verified "Tokyo" still holds by
  checking GTT's real PeeringDB facility list (genuine Tokyo and
  Sydney presence) before reusing it. One probe false-positived
  `has_routing_loop` on modest stable-RTT repeats. Backlog:
  1011 -> 1007.
- Sourced AS7131 toward AS132486 (Kiribati) -- a fresh MP<->KI pair,
  landing on the well-established Kiribati Starlink-chain pattern
  (AS7578/GSL -> AS14593/Starlink -> AS154100/BNL Tarawa), now a
  third independent reproduction after FSM and Guam. Identical exact
  RIS match (362). Extended the existing `ConfirmedLocalTransit`
  entry's note rather than duplicating; entry count unchanged (11).
  One of three probes was a probe-specific dead end. Backlog:
  1007 -> 1006.
- Sourced AS7131 toward AS134783 (a distinct Kiribati ASN, ATHKL) --
  a fresh MP<->KI pair, same Australia/Starlink chain shape but a
  different, already-separately-confirmed adjacency than AS132486
  (AS154100/BNL Tarawa<->AS134783, exact RIS match 1,392, not 362).
  Second independent corroboration of this specific adjacency (after
  Guam). Extended the existing `ConfirmedLocalTransit` entry's note
  rather than duplicating; entry count unchanged (11). Backlog:
  1006 -> 1005.
- feat(analysis): confirm MP(AS7131, CNMI)->CK(AS152093, VakaNet) --
  second independent confirmation of the existing GU->CK adjacency
  (AS9507/NextHop<->AS152093). RIS agrees exactly (335). All 3 probes
  cross BBIX Tokyo directly this time, an even stronger confirmation
  than the original's crossing. One probe false-positived
  `has_routing_loop` on a modest stable-RTT repeat. Backlog:
  1005 -> 1004.
- Sourced AS7131 toward AS154100 (BNL Tarawa itself, targeted
  directly rather than a downstream customer) -- a fresh MP<->KI
  pair. 2 of 3 probes resolve cleanly to AS14593 (Starlink) as the
  literal last-reached ASN, identical RIS match (361) to the
  existing "sharpest, most direct" GU-sourced confirmation. Third
  distinct source (CNMI, after Guam) for this specific direct
  relationship. Extended that entry's paragraph rather than
  duplicating; entry count unchanged (11). Backlog: 1004 -> 1003.
- Sourced AS9249 (Telecom Vanuatu) toward AS9471 (ONATI, French
  Polynesia) -- the first firing genuinely sourced from AS9249,
  source diversification having fully shifted off AS7131. Only 1
  connected probe available. First address dead-ended; retry reached
  the target and landed on the same shape already established for
  the earlier AS7131->AS9471 tranche: AS6939 (Hurricane Electric)
  immediately upstream, RIS disagrees, AS9471's fishbowl neighbor
  list only shows its ONATI sibling. Not filed in any dataclass, per
  that precedent. Backlog: 1003 -> 1001.
- feat(analysis): confirm VU(AS9249)->AS(AS9751) via Equinix San
  Jose -- second independent confirmation of the existing
  MP->AS/AS9751 adjacency (Wave Broadband). RIS agrees exactly
  (267). Improves on the original entry: this traceroute directly
  crosses a real named exchange (Equinix San Jose) where the
  original found no crossing at all. Added a fourth external hub
  (San Jose) to `economy_coordinates.EXTERNAL_HUB_LATLON`. Backlog:
  1001 -> 999.
- Sourced AS9249 toward AS10131 (Telecom Cook Islands) -- a fresh
  VU<->CK pair, landing on the well-established ONATI<->Cook-Islands
  sibling-ASN adjacency, now a fourth independent reinforcement
  (after ONATI's own vantage point, Guam, and CNMI). Extended the
  existing `ConfirmedLocalTransit` entry's note rather than
  duplicating; entry count unchanged (11). Backlog: 999 -> 997.
- Sourced AS9249 toward AS17893 (Palau NCC) -- a fresh VU<->PW pair,
  landing on this project's very first confirmed finding
  (AS174/Cogent<->AS17893), now confirmed from a genuinely different
  source economy (Vanuatu) for the first time, not just a repeat
  from Guam. Identical exact RIS match (1,333), via a different path
  into Cogent (NTT instead of IIJ/Tokyo). Extended the existing
  `ConfirmedDetour` entry's note rather than duplicating; entry
  count unchanged (31). Backlog: 997 -> 995.
- feat(analysis): add VU(AS9249)->WS(AS17993) CandidatePeering --
  Vodafone Fiji directly reaching Vodafone Samoa, a clean contiguous
  traceroute crossing a real Equinix Sydney presence (AS17993 as the
  IXP member, confirmed via PeeringDB netixlan). RIS disagrees from
  both sides despite both ends being in-fishbowl. Holder-name
  confirmed as the same corporate brand on both ends, the same shape
  as the established Digicel Fiji<->Digicel Tonga intra-corporate
  pattern -- a well-motivated candidate, kept per Validation Rule 1.
  Backlog: 995 -> 988.
- Sourced AS9249 toward AS23917 (Tuvalu) -- a fresh VU<->TV pair,
  landing on the well-established FINTEL<->Tuvalu adjacency, now a
  fourth independent corroboration (after Tuvalu's own vantage
  point, Guam, and CNMI). Identical exact RIS match (1,009), via a
  third distinct upstream path crossing MegaIX Sydney -- neither
  this exchange nor a Sydney crossing had appeared for this
  adjacency before. Extended the existing `ConfirmedLocalTransit`
  entry's note rather than duplicating; entry count unchanged (11).
  Backlog: 988 -> 986.
- feat(analysis): confirm VU(AS9249)->MH(AS24439) via Singtel/Tata --
  third independent confirmation of AS6453<->AS24439 (after GU via
  IIJ/Tokyo and MP via Cogent). RIS agrees exactly (997). Genuinely
  new intermediate carrier (Singtel). No IXP crossing; verified
  Singtel's real PeeringDB facility list (Tokyo, no Sydney) before
  keeping the Tokyo hub. New entry per the established
  ConfirmedDetour per-source-economy convention. Backlog: 986 -> 984.
- feat(analysis): confirm VU(AS9249)->TO(AS38198) via Digicel Fiji
  -- third independent confirmation of AS45355<->AS38198. RIS agrees
  exactly (1,321). Third occurrence of AS132528 (Digicel Australia/
  Telstra backbone) at Equinix Sydney, this time with a direct
  ixp_crossings match. Backlog: 984 -> 980. First tranche run under
  the newly-started dynamic /loop.
- feat(analysis): add WS(AS38800)->WS(AS38227) `ConfirmedLocalTransit`
  entry, a genuinely new domestic adjacency -- Digicel Samoa acting
  as real transit for CSL Samoa (Samoa's incumbent), for traffic
  from a third economy (Vanuatu). RIS agrees exactly (990). Fourth
  occurrence of AS132528 (Digicel Australia/Telstra backbone) at
  Equinix Sydney this session, further up the same path. Backlog:
  980 -> 979.
- chore: regenerate corridor backlog (979 candidates, 0 new probes,
  0 new RIS relationships) -- standing user-requested check.
- feat(analysis): confirm VU(AS9249)->WS(AS38800, Digicel Samoa)
  directly via Equinix Sydney -- fifth occurrence of AS132528
  (Digicel Australia/Telstra backbone) this session, first time as
  the literal immediate upstream rather than an intermediate
  waypoint. RIS agrees exactly (1,656) -- AS132528 is AS38800's
  *only* RIS-observed neighbor. Backlog: 979 -> 975.
- feat(analysis): confirm VU(AS9249)->WF(AS45879) via Opentransit
  Orange -- third independent confirmation of AS5511<->AS45879
  (after GU and MP). RIS agrees exactly (1,665). No IXP crossing;
  reused the already-verified Tokyo hub. Backlog: 975 -> 974.
- feat(analysis): confirm VU(AS9249)->SB(AS45891) via MegaIX Sydney
  -- third independent confirmation of AS139609<->AS45891 (after GU
  and MP via NSW-IX). RIS agrees exactly (1,652). A third distinct
  Sydney fabric now on record (alongside Equinix Sydney and NSW-IX).
  Backlog: 974 -> 965.
- Sourced AS9249 toward AS55722 (Cenpac Net Inc, Nauru) -- a fresh
  VU<->NR pair, landing on the existing AS7131(PTI Pacifica)<->
  AS55722 adjacency, now a second independent corroboration from a
  genuinely different source economy. Identical exact RIS match
  (1,528). Extended the existing `ConfirmedLocalTransit` entry's
  note rather than duplicating; entry count unchanged (12). Backlog:
  965 -> 964.
- Sourced AS9249 toward AS55885 (Niue) -- a fresh VU<->NU pair,
  landing on the well-established Niue<->ONATI adjacency, now a
  fourth independent corroboration (after Niue's own vantage point,
  Guam, and CNMI). Caught and fixed a factual error in the note
  draft before committing -- it had fabricated "American Samoa" as a
  prior source, corrected after checking the entry's actual history
  directly. New upstream carrier for this adjacency: NTT
  Communications. Backlog: 964 -> 962.
- feat(analysis): confirm VU(AS9249)->PF(AS55943) via GTT/Telstra --
  third independent confirmation of AS3257<->AS55943 (after GU and
  MP via Cogent). RIS agrees exactly (1,657). No IXP crossing;
  reused the already-verified Tokyo hub. Backlog: 962 -> 949.
- Sourced AS9249 toward AS58932 (Palau Mobile Communications Inc.)
  -- a fresh VU<->PW pair, landing on the existing AS3605<->AS58932
  adjacency, now a second independent corroboration from a
  genuinely different source economy. Identical exact RIS match
  (664). Shows AS3605 as a real transit waypoint for third-economy
  traffic, distinct from the original entry's direct-customer shape.
  Extended the existing `ConfirmedLocalTransit` entry's note rather
  than duplicating; entry count unchanged (12). Backlog: 949 -> 948.
- Sourced AS9249 toward AS132486 (Kiribati) -- a fresh VU<->KI pair,
  landing on the well-established Kiribati Starlink-chain, now a
  fourth independent reproduction. Identical exact RIS match (362),
  via a genuinely new intermediate carrier (Mercury NZ Limited) and
  the first named-exchange crossing (MegaIX Sydney) this specific
  chain has shown -- every prior instance used GSL Networks with no
  IXP crossing. Backlog: 948 -> 947.
- Sourced AS9249 toward AS133897 (Palau Equipment Co. Inc.) -- a
  fresh VU<->PW pair, landing on the existing AS3605<->AS133897
  adjacency, now a second independent corroboration, same
  intermediate-carrier shape as the AS58932 corroboration two
  tranches ago. Identical exact RIS match (662). Extended the
  existing `ConfirmedLocalTransit` entry's note rather than
  duplicating; entry count unchanged (12). Backlog: 947 -> 946.
- Sourced AS9249 toward AS134783 (ATHKL, Kiribati) -- a fresh VU<->KI
  pair, landing on the well-established AS154100<->AS134783
  adjacency, now a third independent corroboration. Identical exact
  RIS match (1,392), via genuinely new carriers (Telstra domestic,
  Vocus Connect) neither seen for this adjacency before. Backlog:
  946 -> 945.
- Sourced AS9249 toward AS140504 (a distinct Nauru ASN) -- a fresh
  VU<->NR pair. First address dead-ended on AS36149 (Hawaiian
  Telcom), which doesn't match either of AS140504's real RIS
  neighbors (AS132528, AS12684). Retry reached the target but landed
  on the same non-matching carrier with an unresolved gap. Not filed
  in any dataclass, matching the NC->GU Superloop precedent -- real
  signal, RIS disagrees, doesn't fit. Flagged AS132528 (already
  Nauru's own real dominant neighbor) as worth testing directly in a
  future tranche. Backlog: 945 -> 944.
- feat(analysis): add NR(AS55722)->NR(AS141368) `ConfirmedLocalTransit`
  entry -- the direct test of a lead flagged several tranches ago
  (AS141368's only RIS neighbor is AS55722, itself already confirmed
  as PTI Pacifica's Nauru customer). Confirmed the full chain in one
  traceroute: AS7131 -> AS55722 -> AS141368 ("ICT"). RIS agrees
  exactly (382) -- AS55722 is AS141368's only RIS-observed neighbor.
  Domestic intra-Nauru adjacency, same shape as Digicel Samoa<->CSL
  Samoa. Backlog: 944 -> 943.
- feat(analysis): confirm VU(AS9249)->CK(AS152093) via Equinix
  Sydney -- third independent confirmation of AS9507<->AS152093
  (after GU and MP). RIS agrees exactly (335), via the shortest path
  yet for this adjacency. Backlog: 943 -> 933.
- feat(analysis): confirm VU(AS9249)->NR(AS152706) via Telstra/Tata
  -- second independent confirmation of AS6453<->AS152706 (after GU
  via IIJ/Tokyo). RIS agrees exactly (292). No IXP crossing; verified
  Tata's real PeeringDB facility list (Tokyo and Sydney) before
  reusing the Tokyo hub. Backlog: 933 -> 932.
- Sourced AS9249 toward AS154100 (BNL Tarawa, targeted directly) --
  a fresh VU<->KI pair. Fourth independent confirmation of the direct
  AS154100<->AS14593 relationship, identical exact RIS match (361),
  via the same Mercury NZ carrier just seen two tranches ago for the
  AS132486 downstream chain. Extended the existing entry's paragraph
  rather than duplicating. Backlog: 932 -> 931.
- Sourced AS9471 (ONATI, French Polynesia) toward AS4638 (Telecom
  Fiji) -- the first firing genuinely sourced from AS9471. Hits the
  well-known 202.137.178.x gap zone already flagged twice before,
  this time via SingTel Optus (AS7474), which doesn't match AS4638's
  real RIS neighbor (AS45349, this project's very first confirmed
  finding). Not filed, same established precedent. Backlog:
  931 -> 930.
- fix(atlas): `has_routing_loop` missed alternating-address routing
  loops -- caught live sourcing AS9471 (ONATI) -> AS9241 (FINTEL): a
  real loop between two of AS9241's own routers, alternating
  (A, B, A, B, ...) rather than repeating consecutively, so the old
  immediate-previous-hop check never fired. Fixed by checking each
  resolved address against a rolling window of the last 3 instead of
  just the one before it. Regression-tested against every prior
  recorded case (the original Hurricane Electric loop, the
  successful AS9249 traceroute, and all four previously-documented
  false-positive cases) -- identical results across the board, zero
  regressions.
- Sourced AS9471 toward AS9241 (FINTEL, Fiji) again with a different
  address per the retry policy: took a completely different path via
  Hurricane Electric and dead-ended at `65.19.142.246`, the exact
  same landmark address from the original AS7131->AS9241 loop
  discovery. A second, independent real problem at FINTEL's network
  edge, from a different vantage point and address. Not filed in any
  dataclass, matching the original loop's precedent. Backlog:
  930 -> 929.
- feat(analysis): confirm PF(AS9471)->AS(AS9751) via Cogent -- third
  confirmation for this target, same ultimate carrier as the original
  GU entry, fresh vantage point. RIS agrees exactly (1,055). No IXP
  crossing; verified Cogent's real PeeringDB facility list (Tokyo
  and Sydney) before keeping the Tokyo hub. Also re-verified the
  just-fixed `has_routing_loop` correctly returns `False` on this
  clean traceroute. Backlog: 929 -> 927.
- feat(analysis): confirm PF(AS9471)->NC(AS17480) via Equinix Sydney
  -- second independent confirmation of AS18200<->AS17480 (after MP
  via Superloop/BBIX Tokyo). RIS agrees exactly (1,665), via a
  genuinely different named exchange this time. Notable: this
  crossing matches AS17480's own registered Sydney facility
  presence, unlike the original measurement which used neither of
  its registered regional presences. Backlog: 927 -> 902.
- feat(analysis): confirm PF(AS9471)->PG(AS17828) via Hurricane
  Electric -- third independent confirmation of this project's very
  first-ever finding (AS6939<->AS17828), after GU and MP. RIS agrees
  exactly (1,283). All 3 probes reach the same real near-destination
  address already established from the GU entry. Backlog:
  902 -> 868.
- feat(analysis): confirm PF(AS9471)->PW(AS17893) via Hurricane
  Electric -- the first direct traceroute confirmation of
  AS6939<->AS17893. AS6939 had only ever appeared as quoted context
  in AS17893's neighbor list inside the existing CandidatePeering
  entries, never itself confirmed. RIS agrees exactly (106), a real
  if minor relationship. No IXP crossing; verified Hurricane
  Electric's real Sydney presence. Backlog: 868 -> 860.
- feat(analysis): confirm PF(AS9471)->WS(AS17993) via Equinix Sydney
  -- second independent confirmation of AS6939<->AS17993 (after MP).
  RIS agrees exactly (150), crossing Equinix Sydney directly,
  confirmed for all 3 probes this time. Backlog: 860 -> 854.
- Sourced AS9471 toward AS23917 (Tuvalu) -- a fresh PF<->TV pair,
  landing on the well-established FINTEL<->Tuvalu adjacency, now a
  fifth independent corroboration. Identical exact RIS match (1,009),
  via the same Spark NZ carrier as the VU instance but no IXP
  crossing this time. Extended the existing `ConfirmedLocalTransit`
  entry's note rather than duplicating; entry count unchanged (13).
  Backlog: 854 -> 852.
- feat(analysis): confirm PF(AS9471)->FJ(AS24390) via Any2West --
  second independent confirmation of AS7575<->AS24390 (after MP via
  OneQode), this time via Hurricane Electric and a real named
  exchange crossing (Any2West). RIS agrees exactly (337). Caught and
  fixed a hub-attribution error before committing: first draft
  guessed "Honolulu" from memory; corrected after re-verifying
  Any2West's actual location (LA/Silicon Valley), too far from the
  existing San Jose hub to reuse -- added a genuine fifth hub
  ("Los Angeles") instead of either error. Backlog: 852 -> 835.
- feat(analysis): confirm PF(AS9471)->MH(AS24439) via GTT/Tata --
  fourth independent confirmation of AS6453<->AS24439 (after GU, MP,
  VU). RIS agrees exactly (997), via a genuinely new intermediate
  carrier (GTT). No IXP crossing; reused the already-verified Tokyo
  hub. Backlog: 835 -> 833.
- feat(analysis): confirm PF(AS9471)->TO(AS38198) via Digicel Fiji
  -- fourth independent confirmation of AS45355<->AS38198 (after GU,
  MP, VU). RIS agrees exactly (1,321). Sixth occurrence of AS132528
  (Digicel Australia/Telstra backbone) at Equinix Sydney this
  session. Backlog: 833 -> 829.
- docs(analysis): PF(AS9471)->FM(AS38875) candidate peering -- third
  source economy (after GU, MP) for the FSM sibling-substitution
  corridor (AS38875/AS139759 share AS10130 as their only RIS
  neighbor). RIS disagrees on AS9246 (Teleguam/GTA) as expected, but
  this instance crosses Any2West (PeeringDB-verified), the first
  out-of-fishbowl exchange seen for this corridor vs. MARIIX/Guam IX
  previously. Backlog: 829 -> 828.
- feat(analysis): confirm PF(AS9471)->FM(AS45193) via Any2West --
  first traceroute to reach an FSM Telecom sibling ASN directly
  instead of stalling on the AS139759 substitution. RIS agrees
  exactly (1,681) on AS139759<->AS45193. Promotes the previously
  candidate-only sibling corridor (GU, MP) to a confirmed detour.
  Backlog: 828 -> 819.
- feat(analysis): confirm PF(AS9471)->WF(AS45879) via Opentransit
  Orange -- fourth independent confirmation of AS5511<->AS45879
  (after GU, MP, VU). RIS agrees exactly (1,665), via a genuinely
  new intermediate carrier (GTT). Backlog: 819 -> 818.
- feat(analysis): confirm PF(AS9471)->SB(AS45891) via NSW-IX --
  fourth independent confirmation of AS139609(SISCC)<->AS45891
  (after GU, MP, VU). RIS agrees exactly (1,652), AS139609 remains
  AS45891's only RIS-observed neighbor. Backlog: 818 -> 809 (source
  ASN's remaining cheap targets exhausted; AS10131/Cook Islands now
  leads the backlog).
- docs(analysis): PF(AS9471)->NR(AS55722) third corroboration of
  AS7131's transit-waypoint role for Nauru (after MP, VU). RIS
  agrees exactly (1,528). Backlog: 809 -> 808.
- docs(analysis): PF(AS9471)->KI(AS132486) fifth reproduction of the
  AS154100<->AS132486 Kiribati Starlink chain (after FSM, GU, MP,
  VU). RIS agrees exactly (362), crosses EdgeIX Auckland
  (PeeringDB-verified), only the second real exchange crossing this
  chain has shown. Backlog: 808 -> 807.
- docs(analysis): PF(AS9471)->KI(AS134783) fourth corroboration of
  AS154100<->AS134783 (after GU, MP, VU). RIS agrees exactly
  (1,392), also crosses EdgeIX Auckland. Backlog: 807 -> 806.
- feat(analysis): confirm PF(AS9471)->NR(AS140504) via AS12684 (SES
  Astra) -- first-ever traceroute-confirmed SES Astra relationship
  in the project, closing the open thread from the earlier Cook
  Islands tranche. RIS agrees exactly (616), the previously-untested
  half of AS140504's two-relationship neighbor list. Caught and
  fixed a PeeringDB query bug (wrong netfac filter param) before
  trusting hub-attribution evidence. Backlog: 806 -> 803.
- docs(analysis): PF(AS9471)->KI(AS154100) fifth corroboration of
  the direct AS154100<->AS14593 relationship. RIS agrees exactly
  (361). Also surfaced a third distinct routing loop this session,
  this time inside Starlink's own network (AS14593) -- flagged to
  the project owner per the standing anomaly rule; did not affect
  this probe's own RIS agreement, which resolved before the loop.
  Backlog: 803 -> 802.
- docs(analysis): CK(AS10131)->FJ(AS4638) inconclusive -- fourth
  hit on the known 202.137.178.x gap zone this session, via a
  fourth distinct carrier chain (SingTel Optus). RIS disagrees;
  AS4638's only real neighbor remains AS45349. Not filed. Source
  diversified to AS10131 (Cook Islands) as AS9471 ran out. Backlog:
  802 -> 801.
- feat(reports): surface the IXP out-of-fishbowl share as the report
  headline. 21 of 31 real peering points this project's in-scope
  ASNs actually use (67.7%, i.e. "2/3rds") sit outside the 20-economy
  study region -- added `ReportData.ixp_registry_out_of_fishbowl_share`
  (computed, not stored) and a headline line/banner at the top of
  both the ASCII and HTML reports.
- docs(analysis): CK(AS10131)->FJ(AS9241) third reproduction of the
  FINTEL routing loop (202.170.33.17/.11, both AS9241 itself),
  after the original MP discovery and PF reproduction. Not filed.
  Backlog: 801 -> 800.
- docs(analysis): confirmed a project-owner-flagged lead -- the
  earlier MP(AS7131)->FJ(AS4638) detour genuinely transits OneQode's
  real Guam infrastructure (PTR: gu-gnc-rt1-----Vlan756.hk-mgi-rt1.
  oneqode.net, matching OneQode's PeeringDB-listed RTI Guam GNC
  facility exactly) before continuing to Hong Kong.
- feat(analysis): add `regional_carrier_facilities.py` -- a new
  hand-curated, evidence-gated registry for external carriers'
  specific in-region facilities. Per the project owner, OneQode's
  confirmed Guam facility (RTI Guam GNC) now counts as in-fishbowl
  for hops that match it, while OneQode's other PoPs stay
  out-of-fishbowl -- corrects the classification call made in the
  addendum above. Scoped narrowly to the specific confirmed
  facility, not the whole carrier, mirroring `ixp_lan_registry.py`'s
  governance style.
- feat(analysis): confirm CK(AS10131)->AS(AS9751) via Cogent --
  fourth confirmation of AS174<->AS9751 (after GU, VU, PF). RIS
  agrees exactly (1,055), transiting ONATI's own network. Backlog:
  800 -> 798.
- feat(analysis): confirm CK(AS10131)->NC(AS17480) via Equinix
  Sydney -- third confirmation of AS18200<->AS17480 (after MP, PF).
  RIS agrees exactly (1,665). Backlog: 798 -> 779.
- feat(analysis): confirm CK(AS10131)->PG(AS17828) via Hurricane
  Electric -- fourth confirmation of this project's very first
  finding (AS6939<->AS17828), after GU, MP, PF. RIS agrees exactly
  (1,283). Backlog: 779 -> 748.
- fix(reports): collapse HTML report notes behind native
  `<details>`/`<summary>` elements -- notes now run 2-8KB per entry
  after repeated corroboration extensions, rendering as an
  uncollapsed wall of text. Each card now shows a short preview,
  full text one click away. No data removed; report.txt and the
  underlying dataclass notes are untouched.
- feat(analysis): confirm CK(AS10131)->PW(AS17893) via BBIX Tokyo --
  second confirmation of AS6939<->AS17893 (after PF), and stronger
  evidence: target resolves directly this time and crosses BBIX
  Tokyo (PeeringDB-verified), where the PF entry had neither. RIS
  agrees exactly (106). Backlog: 748 -> 743.
- feat(analysis): confirm CK(AS10131)->WS(AS17993) via Equinix
  Sydney -- third confirmation of AS6939<->AS17993 (after MP, PF).
  RIS agrees exactly (150). Backlog: 743 -> 737.
- docs(analysis): CK(AS10131)->TV(AS23917) sixth corroboration of
  AS9241(FINTEL)<->AS23917 (after TV, GU, MP, VU, PF). RIS agrees
  exactly (1,009), crosses Equinix Los Angeles. Checked raw hops
  directly against FINTEL's known loop zone (202.170.33.x) given
  its history this session -- genuinely clean. Backlog: 737 -> 735.
- feat(analysis): add hop_geolocation.py -- a hand-curated,
  evidence-gated hostname-pattern registry for geolocating
  traceroute hops from their real PTR records, instead of picking a
  facility off a carrier's PeeringDB list. Used it to fix two
  PF-sourced ConfirmedDetour entries mislabeled "Tokyo": AS9751
  (Cogent) corrected to Portland (real path: lax01/sfo01/pdx02, all
  US West Coast); AS24439 (Tata) corrected to Los Angeles (real
  path: LA then Piti/Guam -- added as a second entry in
  regional_carrier_facilities.py, PeeringDB-verified). A third
  entry (AS45879/Orange) has no PTR evidence either way; downgraded
  its note to say so honestly rather than replace one guess with
  another. Added "Portland" to EXTERNAL_HUB_LATLON.
- feat(analysis): confirm CK(AS10131)->FJ(AS24390) via Any2West --
  third confirmation of AS7575<->AS24390 (after MP, PF). RIS agrees
  exactly (337). Backlog: 735 -> 721.
- feat(analysis): confirm CK(AS10131)->MH(AS24439) via GTT/Tata --
  fifth confirmation of AS6453<->AS24439 (after GU, MP, VU, PF). RIS
  agrees exactly (997). Geolocated correctly from the start using
  hop_geolocation.py (Los Angeles, then Piti/Guam) rather than
  inheriting a hub label. Backlog: 721 -> 719.
- feat(analysis): confirm CK(AS10131)->TO(AS38198) via Digicel Fiji
  -- fifth confirmation of AS45355<->AS38198 (after GU, MP, VU, PF).
  RIS agrees exactly (1,321). Seventh occurrence of AS132528 at
  Equinix Sydney this session. Backlog: 719 -> 715.
- docs(analysis): CK(AS10131)->FM(AS38875) fourth source economy
  for the FSM sibling-substitution corridor (after GU, MP, PF). RIS
  disagrees as expected; crosses Any2West again. Kept as candidate.
  Backlog: 715 -> 714.
- feat(analysis): confirm CK(AS10131)->FM(AS45193) via Any2West --
  second confirmation of the direct AS139759<->AS45193 relationship
  (after PF). RIS agrees exactly (1,681). Backlog: 714 -> 708.
- docs(analysis): CK(AS10131)->WF(AS45879) fifth confirmation of
  AS5511<->AS45879 (after GU, MP, VU, PF). Same unresolvable Orange
  hops as the PF entry; also audited the MP sibling's hops -- no PTR
  evidence found either. Only the GU entry has real Tokyo evidence
  (via IIJ). Backlog: 708 -> 707.
- feat(analysis): confirm CK(AS10131)->SB(AS45891) via NSW-IX --
  fifth confirmation of AS139609<->AS45891 (after GU, MP, VU, PF).
  RIS agrees exactly (1,652). Backlog: 707 -> 698 (AS17456/Guam now
  appearing as a new source ASN).
- docs(analysis): CK(AS10131)->NR(AS55722) fourth corroboration of
  AS7131's transit-waypoint role for Nauru (after MP, VU, PF). RIS
  agrees exactly (1,528). Backlog: 698 -> 697. Source fully
  diversified to AS17456 (Guam) as AS10131's targets are exhausted.
- docs(analysis): CK(AS10131)->NU(AS55885) sixth corroboration of
  ONATI's real relationship with Niue via its AS55943 sibling
  identity (after NU, GU, MP, VU). RIS "disagreement" checked
  directly against fishbowl.json and confirmed as the established
  sibling-substitution pattern, not a real anomaly. Shortest path
  yet, no intermediate carrier. Backlog: 697 -> 695. AS10131 now
  fully exhausted; AS17456 (Guam) is the sole leading source.
- docs(analysis): CK(AS10131)->KI(AS132486) sixth reproduction of
  the AS154100<->AS132486 Kiribati Starlink chain (after FSM, GU,
  MP, VU, PF). RIS agrees exactly (362), crosses EdgeIX Auckland
  again. Backlog: 695 -> 694.
- docs(analysis): CK(AS10131)->KI(AS134783) fifth corroboration of
  AS154100<->AS134783 (after GU, MP, VU, PF). RIS agrees exactly
  (1,392). Backlog: 694 -> 693. AS17828 (PNG) now also appearing as
  a new source ASN.
- feat(analysis): confirm CK(AS10131)->NR(AS140504) via SES Astra --
  second confirmation of the AS140504<->AS12684 satellite
  relationship, fully contiguous this time (the PF entry had a
  gap). RIS agrees exactly (616). Backlog: 693 -> 690.
- docs(analysis): CK(AS10131)->KI(AS154100) sixth confirmation of
  the direct AS154100<->AS14593 relationship (after GU, MP, VU, PF).
  RIS agrees exactly (361), no loop anomaly this time. Backlog:
  690 -> 689. AS10131's corridors now fully exhausted; source moves
  to AS17828 (PNG DataCo).
- docs(analysis): GU(AS17456/Pacific Data Systems)->TV(AS23917)
  inconclusive -- complete dead-end on both the original and retried
  addresses, identical shape (own gateway then total silence). Reads
  as probe-side filtering, not a hidden loop. Not filed. Backlog:
  689 -> 687.
- docs(analysis): GU(AS17456)->NU(AS55885) seventh corroboration of
  ONATI's Niue relationship, second distinct Guam carrier. Fully
  contiguous to the literal target this time, transiting through
  AS3605 (Guam Cablevision) first. Same established sibling-ASN
  basis. Backlog: 687 -> 685.
- docs(analysis): GU(AS17456)->KI(AS132486) inconclusive -- identical
  total dead-end for both the target address and a diagnostic direct
  AS154100 test, ruling out a single bad address. Same probe traced
  20 hops to Niue moments earlier, so the silence is genuinely
  direction-specific toward Kiribati/Starlink, not probe-wide. Not
  filed. Backlog: 685 -> 684.
- docs(analysis): GU(AS17456)->KI(AS134783) inconclusive -- third
  reproduction of the identical dead-end pattern toward Kiribati
  from this probe, now well-established as direction-specific
  rather than a one-off. Not filed. Backlog: 684 -> 683.
- chore: GU(AS17456)->KI(AS154100) marked tested using the existing
  diagnostic measurement from two tranches ago, avoiding a redundant
  duplicate traceroute. Backlog: 683 -> 682. AS17456 now exhausted;
  AS17828 (PNG DataCo) is the sole leading source.
- docs(analysis): PG(AS17828)->FJ(AS4638) inconclusive -- fifth hit
  on the known 202.137.178.x gap zone this session, via a fresh
  carrier chain (Vocus Connect/Telstra). RIS disagrees; AS4638's
  only real neighbor remains AS45349. Not filed. Backlog: 682 -> 681.
- chore: standing corridor backlog regeneration check, user-directed
  -- 681 candidates, 0 new-probe, 0 new-RIS-relationship flags,
  byte-identical to the prior state besides the timestamp.
- docs(analysis): PG(AS17828)->FJ(AS9241) fourth reproduction of the
  FINTEL routing loop (202.170.33.11/.17, both AS9241 itself), after
  MP, PF, CK. Not filed. Backlog: 681 -> 680.
- feat(analysis): confirm PG(AS17828)->AS(AS9751) via Equinix San
  Jose -- third confirmation of AS11404(Wave Broadband)<->AS9751
  (after MP, VU). RIS agrees exactly (267). Backlog: 680 -> 678.
- feat(analysis): confirm PG(AS17828)->NC(AS17480) via Equinix
  Sydney -- fourth confirmation of AS18200<->AS17480 (after MP, PF,
  CK). RIS agrees exactly (1,665). Backlog: 678 -> 605.
- docs(analysis): PG(AS17828)->PW(AS17893) fourth confirmation of
  the AS174(Cogent)<->AS17893 adjacency (after GU, GU-reproduction,
  VU), via a new intermediate carrier (Telia). RIS agrees exactly
  (1,333). Backlog: 605 -> 603.
- docs(analysis): PG(AS17828)->WS(AS17993) new candidate peering --
  AS4826 (Vocus Connect, PNG DataCo's own upstream) reaches AS17993
  directly at Equinix Sydney, but RIS disagrees. A second distinct
  carrier now shown crossing that exchange for this target (after
  VU/AS38442). Kept as candidate. Backlog: 603 -> 597.
- docs(analysis): PG(AS17828)->TV(AS23917) seventh corroboration of
  AS9241(FINTEL)<->AS23917 (after TV, GU, MP, VU, PF, CK). RIS
  agrees exactly (1,009), via a new carrier (Telia). Checked raw
  hops against the known loop zone given FINTEL's history --
  genuinely clean. Backlog: 597 -> 595.
- feat(analysis): confirm PG(AS17828)->FJ(AS24390) via AARNet --
  fourth confirmation of AS7575<->AS24390 (after MP, PF, CK). RIS
  agrees exactly (337). Backlog: 595 -> 554.
- ops: PG(AS17828)->MH(AS24439) skipped -- two consecutive
  measurements stuck at Scheduled with zero probes ever assigned, a
  new failure mode distinct from the known slow-participant-count
  pattern. Probe and credit balance both checked healthy. Flagged
  to the project owner per the standing anomaly rule; not marked
  tested, left genuinely open for a future retry.
- feat(analysis): confirm PG(AS17828)->TO(AS38198) via Telstra
  domestic -- sixth confirmation of AS45355<->AS38198 (after GU, MP,
  VU, PF, CK), and the first instance not crossing AS132528. RIS
  agrees exactly (1,321). Confirms the earlier scheduling failure
  was transient/isolated. Backlog: 554 -> 550.
- feat(analysis): confirm PG(AS17828)->MH(AS24439) via GTT/Tata --
  the retried corridor from the earlier scheduling anomaly, now
  confirming that failure was transient. Sixth confirmation of
  AS6453<->AS24439 (after GU, MP, VU, PF, CK). RIS agrees exactly
  (997). Geolocated correctly from the start (Los Angeles, then
  Piti/Guam). Backlog: 550 -> 548.
- docs(analysis): PG(AS17828)->FM(AS38875) fifth source economy for
  the FSM sibling-substitution corridor (after GU, MP, PF, CK). RIS
  disagrees as expected; crosses Any2West again. Kept as candidate.
  Backlog: 548 -> 547.
- feat(analysis): confirm PG(AS17828)->FM(AS45193) via Any2West --
  third confirmation of the direct AS139759<->AS45193 relationship
  (after PF, CK). RIS agrees exactly (1,681). Backlog: 547 -> 514.
- feat(analysis): confirm PG(AS17828)->WF(AS45879) via Cogent/Orange,
  now geolocated to Los Angeles -- sixth confirmation of
  AS5511<->AS45879 (after GU, MP, VU, PF, CK), and the first time
  this corridor has real geographic evidence (Cogent's own
  "orange.lax05" router hostname) rather than an inherited Tokyo
  guess. RIS agrees exactly (1,665). Added an "sjc" pattern to
  hop_geolocation.py. Backlog: 514 -> 513.
- feat(analysis): confirm PG(AS17828)->SB(AS45891) via Telstra --
  sixth confirmation of AS139609<->AS45891 (after GU, MP, VU, PF,
  CK). RIS agrees exactly (1,652). Also surfaced a fourth distinct
  routing-loop location this session, inside SISCC's own network --
  did not affect this measurement's own RIS agreement, which
  resolved before the loop. Backlog: 513 -> 504.
- docs(analysis): PG(AS17828)->NR(AS55722) fifth corroboration of
  AS7131's transit-waypoint role for Nauru (after MP, VU, PF, CK),
  via a new intermediate carrier (OneQode) crossing NSW-IX Sydney.
  RIS agrees exactly (1,528). Backlog: 504 -> 503. AS17893 (Palau)
  now also appearing as a new source ASN.
- docs(analysis): PG(AS17828)->NU(AS55885) eighth corroboration of
  ONATI's Niue relationship (after NU, GU, MP, VU, PF, CK, and
  GU-reproduction). Same sibling-ASN basis. Caught and fixed a
  source-economy count error before committing (sixth -> seventh).
  Backlog: 503 -> 501.
- docs(analysis): PG(AS17828)->PW(AS58932) third corroboration of
  AS3605<->AS58932 (after the original entry and VU). RIS agrees
  exactly (664), first time crossing a named exchange (Any2West).
  Backlog: 501 -> 500. PG now fully exhausted; source moves to
  AS17893 (Palau NCC).
- docs(analysis): PG(AS17828)->KI(AS132486) seventh reproduction of
  the Kiribati Starlink chain. RIS agrees exactly (362). Backlog:
  500 -> 499. AS17828 genuinely exhausted now.
- docs(analysis): PG(AS17828)->PW(AS133897) third corroboration of
  AS3605<->AS133897 (after the original entry and VU). RIS agrees
  exactly (662), first time crossing Equinix Singapore. Backlog:
  499 -> 498.
- docs(analysis): PG(AS17828)->KI(AS134783) sixth corroboration of
  AS154100<->AS134783. RIS agrees exactly (1,392). Backlog:
  498 -> 497. Now fully into AS17893 (Palau NCC).
- docs(analysis): PG(AS17828)->NR(AS140504) new candidate peering --
  AS1221 (Telstra domestic) reaches the target directly for the
  first time via anything other than its two confirmed relationships
  (AS132528, AS12684). RIS disagrees; both Telstra-operated ASNs but
  distinct. Kept as candidate. Backlog: 497 -> 494.
- docs(analysis): PG(AS17828)->KI(AS154100) seventh confirmation of
  the direct AS154100<->AS14593 relationship. RIS agrees exactly
  (361). Backlog: 494 -> 493. AS17828 fully exhausted; AS17893
  (Palau NCC) is the sole source.
- docs(analysis): PW(AS17893)->FJ(AS4638) inconclusive -- sixth hit
  on the known 202.137.178.x gap zone this session, first firing
  sourced from Palau, via a new carrier chain involving FINTEL. RIS
  disagrees; AS4638's only real neighbor remains AS45349. Not filed.
  Backlog: 493 -> 492.
- docs(analysis): PW(AS17893)->FJ(AS9241) fifth reproduction of the
  FINTEL routing loop (202.170.33.17/.11, both AS9241 itself), after
  MP, PF, CK, PG. Not filed. Backlog: 492 -> 491.
- feat(analysis): confirm PW(AS17893)->AS(AS9751) via Cogent,
  geolocated to Portland from the start -- fifth confirmation of
  AS174<->AS9751 (after GU, VU, PF, CK). RIS agrees exactly (1,055).
  Backlog: 491 -> 489.
- feat(analysis): confirm PW(AS17893)->NC(AS17480) via BBIX Tokyo --
  fifth confirmation of AS18200(OPT NC)<->AS17480 (after MP, PF, CK,
  PG), first of the five crossing Tokyo instead of Sydney. Dead-end
  final hop resolved via RIS BGP lookup on the second-to-last hop
  (target ASN itself, PTR canl.nc) rather than the unresponsive
  destination IP. RIS agrees exactly (1,665). Backlog: 489 -> 468.
- feat(analysis): confirm PW(AS17893)->WS(AS17993) via Cogent --
  second confirmation of AS174<->AS17993 (after GU). First hop-level
  geolocation of this corridor's hub: Cogent's syd01 hostnames
  confirm Sydney, validating the earlier GU entry's carrier-facility
  guess. Added a new `syd` pattern to hop_geolocation.py. RIS agrees
  exactly (1,455). Backlog: 468 -> 462.
- docs(analysis): PW(AS17893)->TV(AS23917), eighth corroboration of
  AS9241(FINTEL)<->AS23917. First appearance of GSL/Global Secure
  Layer, GSL Networks, and Starlink as transit toward Tuvalu
  specifically. RIS agrees exactly (1,009). Extended existing entry,
  no new entry. Backlog: 462 -> 460.
- docs(analysis): PW(AS17893)->VU(AS23959) inconclusive -- traceroute
  reached the destination IP directly, but hops 9-13 went dark first,
  so the true immediate upstream is unknown. RIS shows AS23959 as
  single-homed to AS4785 only; AS2497 (IIJ) never appears. Not filed
  (gap disqualifies it from CandidatePeering's "clean" bar). Backlog:
  460 -> 459.
- feat(analysis): confirm PW(AS17893)->FJ(AS24390) via AARNet --
  fifth confirmation of AS7575<->AS24390 (after MP, PF, CK, PG).
  AARNet's own hostnames (nsw, then suv on the next hop) give the
  first real hop-level confirmation that "Sydney" was correct all
  along, not just a carrier-facility guess. Added a new `nsw`
  pattern to hop_geolocation.py. RIS agrees exactly (337). Backlog:
  459 -> 444.
- feat(analysis): confirm PW(AS17893)->MH(AS24439) via Tata, seventh
  confirmation of AS6453<->AS24439 (after GU, MP, VU, PF, CK, PG).
  Tata's tv2-tokyo hostnames show this source economy's real
  external touchpoint is Tokyo, not Los Angeles like the other
  source economies on this same adjacency -- a genuine geographic
  difference, not a correction. Added a new `tokyo` pattern to
  hop_geolocation.py. RIS agrees exactly (997). Backlog: 444 -> 442.
- feat(reports): add "Findings: Transit Supplier Concentration"
  section to both report formats, before sub-optimal routes. New
  `TransitSupplier` computation in reports/data.py, ranking carriers
  by confirmed immediate-upstream reach (ground-truthed against
  persisted triangulation JSON, not free-text detour_ix_name).
  Top finding: AS6453 (Tata) touches 9/20 in-scope economies (45%);
  AS9241 (FINTEL) and AS9471 (ONATI) are each reconfirmed 8
  independent times as the sole path into Tuvalu and Niue
  respectively.
- feat(analysis): confirm PW(AS17893)->PG(AS38009) via Hurricane
  Electric -- first-ever confirmation of this target ASN (Telikom
  PNG). PNG DataCo (AS17828) confirmed as its domestic upstream.
  Geolocated hops show a coherent Seattle->Portland->Sydney chain to
  PNG DataCo's own HE switch port; an earlier BBIX Tokyo netixlan
  match was judged a coincidental subnet overlap, not a real
  touchpoint. RIS agrees exactly (1,875). Backlog: 442 -> 414.
- docs(analysis): PW(AS17893)->TO(AS38198), seventh confirmation of
  AS45355(Digicel Fiji)<->AS38198 (after GU, MP, VU, PF, CK, PG),
  still the target's only real RIS neighbor. Telia is a new
  intermediate carrier for this adjacency; Telstra Global's own hop
  reconfirms Sydney directly. RIS agrees exactly (1,321). Backlog:
  414 -> 410.
- docs(analysis): PW(AS17893)->VU(AS45495) inconclusive -- only
  touched BBIX Tokyo's fabric ASN, then went dark with no other ASN
  ever resolving, target never reached. AS45495's real RIS neighbor
  (AS15830, Equinix) never appeared. Not filed. Backlog: 410 -> 409.
- feat(reports): add "Findings: Satellite Operator Pathways" section
  to both report formats, after transit supplier concentration. New
  SatellitePathway computation in reports/data.py, three-tier
  evidence (RIS-visible / traceroute-confirmed / candidate-only) for
  a small hand-curated set of satellite operators. Confirms Starlink
  (KI, TV) and SES ASTRA (CK/KI/NR/PG) both have real relationships
  with in-scope economies; Kacific (AS135409) has real RIS
  relationships to PG/TO/SB but has never appeared in any traceroute
  this project has run -- the explicit gap requested.
- feat(analysis): confirm PW(AS17893)->WF(AS45879) via Orange,
  seventh confirmation of AS5511<->AS45879 (after GU, MP, VU, PF, CK,
  PG). Reconfirms Los Angeles via the same orange.lax05.atlas hop
  seen on the PG entry. RIS agrees exactly (1,665). Backlog: 409 ->
  408.
- feat(analysis): confirm PW(AS17893)->SB(AS45891) via SISCC,
  seventh confirmation of AS139609<->AS45891 (after GU, MP, VU, PF,
  CK, PG). Touched the known loop address 103.142.98.131 once, then
  went cleanly dark -- no loop this time. Telstra Global's own hops
  reconfirm Sydney. RIS agrees exactly (1,652). Backlog: 408 -> 399.
- feat(analysis): confirm PW(AS17893)->VU(AS45935) via BBIX Tokyo,
  first-ever confirmation of this target. Fully contiguous to the
  target itself; resolves the earlier AS45495 inconclusive result --
  AS45495 (Interchange) confirmed as AS45935's (Wantok) real domestic
  Vanuatu upstream, reached via BBIX Tokyo + Equinix. RIS agrees
  exactly (1,664). Backlog: 399 -> 392.
- feat(analysis): new CandidatePeering, PW(AS17893)->NR(AS55722) at
  Guam IX -- clean, contiguous, direct hop into Cenpac Net's own
  registered LAN prefix, both ends independently claiming Guam IX
  membership in PeeringDB. RIS disagrees (AS55722's only real
  neighbor is AS7131). Distinct from the already-confirmed
  AS7131<->AS55722 relationship. Kept as a candidate. Backlog:
  392 -> 388.
- docs(analysis): PW(AS17893)->NU(AS55885), ninth corroboration of
  AS9471(ONATI)<->AS55885 (after NU, GU, MP, VU, PF, CK, PG), same
  sibling-ASN basis as always (resolved via AS55943). Extended
  existing entry, no new entry. Backlog: 388 -> 386.
- docs(analysis): PW(AS17893)->KI(AS132486), eighth reproduction of
  the Kiribati/Starlink downstream chain (after FSM, GU, MP, VU, PF,
  CK, PG). Reproduced the known Starlink routing loop
  (206.224.66.23); not separately escalated since it's an already-
  known location. RIS agrees exactly (362). Backlog: 386 -> 385.
- docs(analysis): PW(AS17893)->KI(AS134783), seventh corroboration
  of the sibling BNL Tarawa chain (after GU, MP, VU, PF, CK, PG).
  Another Starlink routing-loop reproduction, different address
  (206.224.66.25), same known location. RIS agrees exactly (1,392).
  Backlog: 385 -> 384.
- docs(analysis): PW(AS17893)->KI(AS154100), eighth confirmation of
  the direct AS154100<->AS14593 (Starlink) relationship (after GU,
  MP, VU, PF, CK, PG). Third Starlink routing-loop reproduction in
  this same tranche (206.224.66.27). RIS agrees exactly (361).
  Backlog: 384 -> 383.
- feat(analysis): confirm TV(AS23917)->GU(AS9246) via Hurricane
  Electric/Any2West -- first-ever confirmation with AS9246 as the
  actual target (previously only an intermediate hop). Crosses
  Equinix Sydney then Any2West (Los Angeles). Tuvalu's own path
  transits FINTEL first. RIS agrees exactly (71). Backlog: 383 -> 377.
- fix(reports): split transit supplier concentration into dependent
  vs vantage-only economies. SISCC was misreading as a 7-economy
  concentration risk when 6 of those were just vantage points
  testing paths to Solomon Islands, its only real dependent. Now
  ranked by dependent-economy count: Hurricane Electric and Cogent
  (4 dependents each) surface as the genuine broad-reach carriers;
  Tata drops from a misleading 9 to an accurate 2 (MH, NR); SISCC
  drops out of the top 8 entirely.
- feat(analysis): confirm TV(AS23917)->AS(AS9751) via Wave Broadband,
  fourth confirmation of AS11404<->AS9751 (after MP, VU, PG). Crosses
  Equinix Sydney -- a different real exchange than the prior three
  entries' San Jose, plus real Portland evidence deeper in Wave
  Broadband's own backbone. RIS agrees exactly (267). Backlog:
  377 -> 375.
- feat(analysis): confirm TV(AS23917)->NC(AS17480), sixth
  confirmation of AS18200<->AS17480 (after MP, PF, CK, PG, PW).
  Cleanest confirmation on record -- both AS6939 and AS18200 resolve
  via peeringdb_netixlan at Equinix Sydney, no gap. RIS agrees
  exactly (1,665). Backlog: 375 -> 358.
- feat(analysis): confirm TV(AS23917)->WS(AS17993), fourth
  confirmation of AS6939<->AS17993 (after MP, PF, CK). Same clean,
  no-gap peeringdb_netixlan match at Equinix Sydney as the AS17480
  entry this same tranche. RIS agrees exactly (150). Backlog:
  358 -> 352.
- feat(reports): add "Findings: Regional Hub Concentration" section
  to both report formats, between transit suppliers and satellite
  pathways. New RegionalHub computation in reports/data.py, ranking
  detour_hub cities by confirmed-detour count and distinct-carrier
  count. Top 3: Sydney (43 entries, 51%, 13 carriers), Tokyo (24,
  28%, 9 carriers), Los Angeles (13, 15%, 6 carriers) -- together 94%
  of all 85 confirmed detours.
- fix(reports): redefine "Findings: Regional Hub Concentration" to
  be genuinely in-fishbowl. detour_hub is always external
  (Sydney/Tokyo/LA); the section was mislabeled. Rebuilt from
  ConfirmedLocalTransit cross-economy relationships instead. Top 3:
  French Polynesia (serves CK, NU), Fiji (serves TV, VU), Northern
  Mariana Islands (serves GU, NR).
- feat(reports): restore the external-city version as a new
  "Findings: External Hub Concentration" section, positioned right
  after the corrected regional-hub section and before satellite
  pathways -- both cuts kept, per direct request.
- feat(reports): add a "Subregions reached" column (Melanesia/
  Polynesia/Micronesia) to External Hub Concentration in both report
  formats. Finding: Sydney, Tokyo, and Los Angeles all reach all
  three subregions -- none is a subregion-specific gateway.
- feat(analysis): first 3-corridors-per-firing tranche (TV/AS23917
  source). AS23959(VU) inconclusive, not filed. AS24439(MH) eighth
  Tata confirmation, Los Angeles hub matching prior evidence, RIS
  agrees exactly (997). AS38009(PG) second PNG DataCo confirmation,
  fully contiguous this time, RIS agrees exactly (1,875). Backlog:
  352 -> 321.
- feat(reports): add "Subregions" columns to Regional Hub
  Concentration and Satellite Operator Pathways, same technique as
  External Hub Concentration's. Finding: in-fishbowl regional hubs
  stay almost entirely within their own subregion (unlike the
  pan-regional external hubs); SES ASTRA reaches all three
  subregions, the broadest satellite footprint.
- feat(analysis): TV(AS23917) tranche corridors 2-3. AS38875(FSM
  sibling) candidate peering, new via Any2West rather than the
  in-fishbowl MARIIX prior GU entries used. AS45193(FSM sibling)
  fourth confirmation of the direct AS139759<->AS45193 adjacency,
  genuinely RIS-confirmed unlike corridor 2's sibling substitution.
  Backlog: 321 -> 311.
- feat(analysis): TV(AS23917) tranche - AS45495(VU) first-ever
  confirmation as target (AS15830/Equinix, exact match 336), AS45879
  (WF) eighth Orange confirmation, AS45891(SB) eighth SISCC
  confirmation via MegaIX Sydney. Backlog: 311 -> 293.
- fix(analysis): correct AS3257(GTT)<->AS55943 detour_hub from
  "Tokyo" (a carrier-facility guess) to "Los Angeles" on all four
  entries (GU, MP, VU retroactively + new TV entry), after real GTT
  hop evidence (cr10-lax2.ip4.gtt.net) surfaced on the TV-sourced
  fourth confirmation. Same mislabeling pattern already fixed for
  Cogent/Tata earlier this session. Also: TV->AS55722(NR) sixth PTI
  Pacifica corroboration, TV->AS55885(NU) tenth ONATI corroboration.
  Backlog: 293 -> 286.
- feat(analysis): TV(AS23917) tranche - AS58932(PW) and AS133897(PW)
  fourth AS3605 corroborations, both crossing JPNAP Tokyo directly;
  AS132486(KI) ninth Starlink-fronted downstream reproduction, noted
  honestly as weaker evidence (went dark before AS154100, ris_agrees
  false on the direct AS14593 comparison). Backlog: 286 -> 283.
- feat(analysis): TV(AS23917) tranche - AS134783(KI) eighth Starlink-
  chain corroboration, AS141368(NR) second Cenpac Net corroboration,
  AS140504(NR) third SES Astra confirmation (retry reached the target
  address directly for the first time this project has recorded).
  Backlog: 283 -> 279.
- chore(backlog): routine regeneration, 279 candidates, 0 new probes,
  0 new RIS relationships, no anomalies.
- feat(analysis): TV(AS23917) tranche - AS152093(CK) fourth NextHop
  confirmation, AS154100(KI) ninth direct Starlink confirmation
  (exhausts TV as source); FJ(AS24390) tranche debut - AS9751(AS)
  fifth Wave-Broadband confirmation via AARNet. Backlog: 279 -> 275.
- feat(analysis): FJ(AS24390) tranche - AS24439(MH) ninth Tata
  confirmation (new NTT intermediate carrier), AS38198(TO) ninth
  Digicel Fiji confirmation; AS38201(TO) first-ever confirmation,
  a second satellite operator (Kacific) for this project. Backlog:
  275 -> 269.
- feat(analysis): FJ(AS24390) tranche - AS38875(FM) seventh candidate
  (FSM sibling, RIS disagrees), AS45193(FM) fifth confirmed (direct
  target reached), AS45879(WF) ninth Orange confirmation (new NTT
  carrier). Backlog: 269 -> 249 (larger drop: same-economy-pair dedup
  pruned other untested FJ->FM/WF candidates, not an anomaly).
- feat(analysis): FJ(AS24390) tranche - AS45891(SB) ninth SISCC
  confirmation, AS55722(NR) seventh PTI Pacifica corroboration,
  AS55885(NU) eleventh ONATI corroboration (new AS1299 first-leg
  carrier). Backlog: 249 -> 237 (same-economy-pair dedup again).
- feat(analysis): FJ(AS24390) tranche - AS132486(KI) tenth and
  AS134783(KI) ninth Starlink-chain reproductions; AS140504(NR)
  retry reached the target via Telstra(AS1221), a path RIS shows no
  trace of at all -- flagged to and reviewed with the project owner,
  filed as CandidatePeering per their direction. Backlog: 237 -> 234.
- fix(viz): CandidatePeering entries with a non-fishbowl upstream_cc
  (a real external carrier, e.g. Telstra/AU) crashed the geographic
  map with a KeyError; skip plotting that candidate's line instead of
  crashing -- it still appears in text/HTML reports.
- feat(analysis): FJ(AS24390) tranche - AS141368(NR) third Cenpac Net
  corroboration, AS154100(KI) tenth direct Starlink confirmation
  (exhausts FJ as source); AS152706(NR) logged inconclusive, ordinary
  dead-end not matching the established Tata relationship. Backlog:
  234 -> 231.
- feat(analysis): first NC(AS45345) tranche - AS9751(AS) sixth Wave-
  Broadband confirmation, AS23657(AS) first-ever confirmation
  (AS17993<->AS23657), AS17993(WS) candidate (real Equinix Sydney
  signal, RIS disagrees). A routing loop found on corridors 2-3 was
  initially flagged as a new anomaly but corrected: the address sits
  inside this project's own already-registered Equinix Sydney IXP LAN
  prefix, not a new location. Backlog: 231 -> 215.
- chore(cadence): tranche size bumped 3 -> 5 corridors per /loop
  firing, effective next tranche, per project owner direction after
  confirming a healthy RIPE Atlas credit balance (~95.8M).
- feat(analysis): second NC(AS45345) tranche - AS24439(MH) tenth Tata
  confirmation, AS38198(TO) tenth Digicel Fiji confirmation,
  AS38201(TO) second Kacific confirmation. All 3 corridors showed
  routine, already-recognized IXP-fabric/intra-carrier loops, not
  escalated. Backlog: 215 -> 203.
- fix(reports): satellite section's "Kacific gap" callout was a
  hardcoded, never-updated paragraph claiming Kacific had zero
  traceroute confirmations -- false since two tranches ago. Replaced
  with `describe_satellite_pathway()`, computed fresh from current
  data every regeneration. Also fixed a real conflation in
  `SatellitePathway.traceroute_confirmed_economies`: source/vantage
  economies were being mixed into the same set as the actual
  served/target economies. Added `traceroute_vantage_economies` as a
  separate field, wired through both renderers with a new table
  column. Both `report.txt`/`report.html` regenerated and spot-checked.
- feat(analysis): first 5-corridor NC(AS45345) tranche - AS38875(FM)
  eighth candidate (new BBIX Tokyo crossing), AS45193(FM) sixth
  confirmed, AS45879(WF) tenth confirmed (new GTT carrier), AS45891
  (SB) tenth confirmed (SISCC loop reproduced, already-documented),
  AS55722(NR) eighth corroboration. Backlog: 203 -> 157 (large drop
  expected at 5/tranche from the economy-pair dedup policy).
- feat(analysis): bulk clear-out, FM(AS139759) batch (29 corridors) -
  16 confirmed (5 first-ever: Cogent<->AS17993, SISCC<->AS132468,
  Cogent<->AS132579, Telstra Global<->SISCC itself, Vodafone
  Samoa<->AS150321, AS18400<->AS153053), 2 candidates, 3 local-
  transit extensions, 7 logged inconclusive. Backlog: 157 -> 127.
- fix(analysis): caught and corrected a `has_routing_loop(..., target=
  None)` bug mid-batch that produced false-positive loop flags by
  skipping the function's target-reached exemption; redid the check
  with correct target IPs before filing anything.
- feat(analysis): bulk clear-out, GU(AS152735) + NC(AS45345/AS56089)
  batches (19 corridors) - all corroborations of already-established
  relationships (Starlink downstream chain, direct AS154100<->
  AS14593, ONATI/AS55885, PTI Pacifica, Tata) plus one new
  ConfirmedDetour entry (NC<->AS152706). All loop flags matched
  already-documented locations. FM/GU/NC now fully exhausted as
  sources; every remaining candidate is NU(AS55885). Backlog: 127 ->
  105.
- docs(analysis): "global transit" -> "international transit" in
  detour_ix_name labels (owner directive), then a follow-up to drop
  ", not a named exchange crossing" entirely. Two commits, 65
  instances each.
- feat(analysis): bulk clear-out, NU(AS55885) sub-batch 1 of ~6 (21
  corridors) - 14 confirmed (5 first-ever-as-target: FINTEL,
  Vodafone Fiji, OPT-NC, plus a second independent AS9751 relationship
  via Cogent), 1 local-transit extension, 4 candidates (3 one-hop-off
  from a directly-checked real relationship), 1 inconclusive. Backlog:
  105 -> 28 (large drop from economy-pair dedup across 9 economies
  touched in one batch, not an anomaly).
- feat(analysis): bulk clear-out, NU(AS55885) final sub-batch (28
  corridors) - 16 confirmed (7 first-ever, including two SISCC
  relationships FM had left inconclusive), 6 local-transit
  extensions, 4 candidates, 1 inconclusive. Fixed 6 measurement-ID
  transcription errors caught before committing. **Corridor backlog
  is now empty (0 candidates)** -- closes out the full 157-corridor
  bulk clear-out.
- feat(analysis): migrate all 188 findings (157 detour, 13
  local-transit, 18 candidate) from the three hand-written dataclass
  modules into a new SQLite store (`analysis/store.py`) - one
  `findings`+`corroborations` schema replacing three divergent
  presentation conventions. Migration surfaced and fixed real
  duplicate-entry bugs in the legacy corpus (8 CandidatePeering rows
  for one GU/AS38875 relationship, folded into 1). Legacy `.py` files
  are now frozen historical archives (header notes added); every
  consumer (`reports/data.py`, `corridor_backlog.py`,
  `viz/geographic.py`, `reports/probe_gap_report.py`) rewired to load
  from the store - caught and fixed 3 of these still importing the
  legacy files directly, which would have hidden every future
  SQLite-only finding from the backlog dedup. `findings_export.jsonl`
  (repo root, committed, sorted JSON Lines) is the new git-tracked
  source of truth; the `.db` itself stays local/gitignored.
- feat(analysis): add `known_anomalies.py` (CIDR registry of 6
  already-investigated routing-loop locations) and `auto_classify.py`
  (`pacific-peering-auto-classify`) - the full uv-script pipeline
  replacing LLM-driven per-corridor classification: pull next
  candidate -> fire -> triangulate -> classify via a fixed mechanical
  rule order (loop-vs-known-anomaly, IXP-hub detour, RIS-confirmed
  local transit, unconfirmed candidate, retry-then-inconclusive) ->
  file/extend a finding -> mark tested -> regenerate every artifact.
  Genuine escalations (unrecognized loop, unclassified "TBA" IXP,
  external upstream with no known hub) write to a new `escalations.md`
  instead of being guessed at. Validated against two real historical
  measurements (GU->PG detour, FM->PW candidate) before any live use;
  backlog was empty at build time so no corridor has been fired
  through it yet.
- feat(ops): move both standing loops from Claude's session-scoped
  `CronCreate` onto real system cron - `scripts/weekly_discovery_refresh.sh`
  (Sun 1am, free-API pipeline + backlog regen, no LLM/Atlas credits)
  and `scripts/nightly_corridor_testing.sh` (Mon-Sat 1am, 2-hour
  budget). Both commit+push their own git-tracked outputs when
  something changes; both smoke-tested for real before being trusted
  unattended.
- feat(analysis): add `auto_classify.run_batch()` - the concurrent,
  time-boxed corridor scheduler (`pacific-peering-auto-classify-batch
  --hours H --max-concurrent N`), applying the parallel-across-probes
  insight from earlier this session for real: one source ASN in
  flight per worker thread, fast local writes (SQLite/tested-pairs/
  escalations) serialized under a lock, the slow Atlas wait left
  unlocked so concurrency actually helps. `classify_corridor()`
  gained an optional `lock`/`regenerate` pair to support this without
  changing single-shot behavior. Retired the two old session-scoped
  cron jobs (8-hourly backlog-only regen, 10-minute pull-and-test)
  now redundant with the two scripts above.
- feat(analysis): add rolling reverification - the oldest-verified 1/4
  of all findings staged weekly (`pacific-peering-reverify-enqueue`,
  called from the Sunday discovery refresh) into
  `data/analysis/reverify_queue.json`, drained by the nightly batch
  before it looks for new corridors. Full rotation roughly every 4
  weeks. Deliberately bypasses the backlog's economy-pair dedup
  (which is correct for new-corridor discovery but would permanently
  block reverifying anything that already has a finding) by
  reconstructing a firable candidate straight from each finding's
  most recent corroboration. Caught and fixed a real data gap this
  surfaced: every migrated legacy finding has no recorded
  vantage-point ASN, only a vantage economy - fixed with a
  currently-connected-probe fallback rather than silently dropping
  all ~157 legacy findings from ever being reverifiable. Verified
  against the live 188-finding database (47 staged, 5 real
  candidates spot-checked, a same-source-ASN collision case
  confirmed correctly blocked) before being wired into the weekly
  script and smoke-tested end-to-end.
- docs: mark the per-source-ASN scheduler and probe-churn deferred
  items resolved (built as `run_batch()`/the weekly pipeline refresh,
  respectively - see `task_plan.md`), and add a consolidated
  "current open items" list, including a queued full code review of
  Phases 6-8's fast-shipped code.
- fix(fj): reclassify AS141695 (Pacific Community) as Fiji, not New
  Caledonia - its only connected probe (60575) live-geolocates to
  Suva and its own Atlas description reads "Pacific Community, Suva,
  Fiji"; both RIS-observed neighbors are Fiji ASNs, none in NC.
  Relabeled the two `confirmed_detour` findings (FJ->KI via AS134783
  and AS154100) fired from this probe, previously attributed to NC.
  Removed the now-stale Zscaler `KNOWN_ISSUES` note on Fiji's probe in
  `probe_gap_report.py` (the probe moved off Zscaler on 2026-09-17),
  and added a Local IXP Presence section to that report (real
  same-country exchanges this project's tracked ASNs belong to, e.g.
  Fiji-IXP/Suva - a different question from Atlas probe coverage).
- feat(analysis): opt-in domestic corridor testing
  (`DOMESTIC_TEST_ECONOMIES` in `corridor_backlog.py`, starting with
  FJ) - `enumerate_candidate_corridors` had excluded every
  same-economy pair unconditionally, so a domestic detour (two ASNs
  in the same country routing through an external hub) could never be
  found automatically: 0 of 160 confirmed detours were domestic,
  project-wide, not just Fiji.
- feat(analysis): flag implausibly high latency on local IXP
  crossings - a hop crossing a known, in-fishbowl exchange should show
  fiber-propagation-scale RTT (~10 microseconds/km round-trip), not
  international-detour-scale RTT. Surfaced `min_rtt_ms` on every
  `ixp_crossings` entry in `traceroute_topology.py` and added a new
  `auto_classify.py` escalation above `LOCAL_IXP_LATENCY_THRESHOLD_MS`
  (10ms for now - a physically-grounded engineering margin, not a
  fitted statistic; expect to tighten once real local-IXP RTT data
  accumulates).
- fix(corridor-backlog): trust each connected probe's own live
  `country_code` for *source* selection instead of the ASN registry -
  confirmed via two probes' own Atlas descriptions ("Pacific
  Community, Suva, Fiji"; "USP Tonga Campus"), both matching their
  live location exactly, neither matching what the ASN registry alone
  would have implied. `_probe_live_cc_by_asn` in `corridor_backlog.py`
  now groups each ASN's connected probes by live economy; a single ASN
  can produce candidates for more than one economy if its probes sit
  in different countries (e.g. AS7131/Docomo Pacific: Guam and the
  Northern Mariana Islands). Real capability gain, not just a bugfix:
  AS24390 (University of the South Pacific) is now a correct Tonga
  source rather than an excluded mislabeled-Fiji one - Tonga had zero
  usable sources before this. `atlas/probe_geo_audit.py` (new) is a
  standalone, persisted audit of every tracked probe's live location
  against the ASN registry, wired into `pacific-peering-pipeline` as
  its final step; no longer consulted at runtime by corridor_backlog.py
  (superseded by trusting live location directly).
- fix(discovery): add `discovery/reclassified_asns.py`
  (`RECLASSIFIED_ASNS`), applied last in `build_registry()` - a
  regenerated `asn_registry.json` was silently reverting the AS141695
  NC->FJ fix back to NC on every discovery refresh, since that file is
  rebuilt fresh from live APNIC delegation data each time. Scoped
  narrowly to AS141695 specifically, not a general mechanism: unlike
  AS24390 (a genuinely multi-country regional network whose *core*
  identity/aggregate gateway address is still correctly Fiji - its one
  Tonga probe is a real but narrow exception, already handled on the
  source side), AS141695's entire visible footprint (its one probe,
  both RIS-observed neighbors) points to Fiji, not just one data point
  among several.
- fix(findings): retract finding 25 (FJ->VU via AS9249, USP
  inter-campus corridor) - its raw hop data (measurement 212236337)
  showed private IPs followed by Zscaler-range addresses, meaning it
  was measured while probe 60575 was still behind the Zscaler
  corporate VPN; the AS-path narrative in its `legacy_note` doesn't
  reflect real network behavior. Removed the finding and its
  corroboration, and un-marked `(24390, 9249)` as tested so a genuine
  retest can happen (now correctly sourced from whichever economy
  AS24390's probe actually reports).
- docs(atlas): note in `atlas/targets.py` that a target IP needs the
  same care as a source probe before trusting its economy label - a
  single ASN can announce geographically-separate prefixes (confirmed
  live: AS24390's `144.120.0.0/16` spans multiple countries). Checked
  the one live case this project has (AS24390's five existing
  target-side findings, all landing on the identical deterministic
  `144.120.0.1` since `pick_target_ip` always returns the same address
  per ASN): correctly Fiji, per that address's own route-object
  `descr` ("Laucala Bay Campus", USP's real Fiji HQ) - not a bug, but
  worth checking again for the next multi-prefix target ASN rather
  than assumed safe by default.
- fix(critical): the AS141695 "fix" didn't fix anything - its probe's
  egress is still Zscaler, every new finding fired from it was invalid.
  Ran all 14 queued FJ-FJ domestic tests; the first 6 to complete
  (before the run was stopped) all resolved `AS53813` (Zscaler) as
  their literal first hop - the probe's LAN-level ASN metadata change
  (NC->FJ, 2026-09-17) never actually took it off the Zscaler proxy it
  was already known to sit behind, it just changed which ASN reports
  that LAN. Retracted all 6 (findings 197-202). Re-verifying in the
  same pass caught a second, independent error: findings 195/196 (the
  two NC->KI detours "corrected" to FJ in the prior session entry)
  were never sourced from this probe at all - the actual parsed
  measurement data proves both fired from genuine New Caledonia probes
  (AS45345, AS56089); the `source_asn=141695` on those candidates was
  only "which ASN just gained a probe, triggering this candidate's
  generation," never a claim about which probe really fired the
  traceroute. Reverted both back to NC, their original, correct
  attribution. Added AS141695 to `EXTERNAL_NON_CANDIDATE_ASNS` outright
  (excluded as both source and target) until a probe on one of Fiji's
  real commercial ISPs comes online - Fiji is back to zero usable
  sources, an accurate reflection of reality, not a false positive.
- feat(analysis): add a proxy/VPN egress check as classification rule
  0, ahead of the loop/IXP/RIS checks - a resolved AS-path starting
  with a known corporate proxy ASN (`KNOWN_PROXY_ASNS`, currently just
  `{53813: "Zscaler"}`) means every hop after it describes the proxy's
  own network, not the source's real path, so that probe is dropped
  from classification and corroboration-writing entirely
  (`clean_probes`, not the raw triangulation list); if every probe in a
  measurement is proxy-corrupted, that's a genuine escalation
  ("this source's probe currently can't produce a real result"), not a
  target-IP retry. Validated by re-analyzing the six already-fired,
  already-retracted measurements from cached data (no new Atlas
  credits): confirms the new check would have caught the corruption on
  the very first corridor instead of six findings later. The general
  lesson, not just this one probe: a probe's metadata changing (ASN,
  status, reconnection) is a reason to regression-test its next real
  path, never a reason to assume a previously-known issue is resolved.
- `atlas/starlink_anchors.py` + `pacific-peering-starlink-anchors` CLI
  (2026-09-24): traces every Connected AS14593 (Starlink) probe in the
  probe listing to `1.1.1.1`/`8.8.8.8`, one measurement per anchor, and
  summarizes each probe's result (reached the anchor, first public hop,
  last responding hop). Only prints the plan unless `--fire` is given.
  IPv4 only; IPv6 anchors wait on project-wide IPv6 testing. Implements
  the 2026-09-23 DNS-anchor TODO. Not fired yet.
- Starlink anchor traces (2026-09-24): primary→secondary anchor fallback
  on Atlas's 25-concurrent-per-target cap; one refused anchor no longer
  aborts the run; Atlas's hop-255 gap-limit reply is reported as
  `gap_limited` instead of a real hop. Fired measurements 214951531 and
  214953366: all 4 Starlink probes reached both anchors.
- IPv6 support, first step (2026-09-24): `create_traceroute_measurement`
  takes `af` (default 4); `pacific-peering-starlink-anchors --af 6`
  traces IPv6 anchors (`2606:4700:4700::1111`/`2001:4860:4860::8888`,
  with secondary fallbacks) from Starlink probes that have IPv6; the probe
  listing now records `asn_v6` and Atlas's `system-ipv6-*` tags. Corridor
  testing is unchanged and still IPv4-only. Not fired yet.
- Weekly IPv6 fleet check (2026-09-24): `pacific-peering-ipv6-fleet`
  traces the IPv6 DNS anchors from every connected probe with an IPv6 ASN
  and records per-probe measured IPv6 access plus per-economy IPv6
  deployment to `outputs/reports/ipv6_fleet.txt` and
  `ipv6_fleet_history.jsonl`. Runs Wednesdays from
  `nightly_corridor_testing.sh`; failure doesn't abort the nightly commit.
- IPv6 fleet report: per-anchor (Cloudflare/Google) reach, RTT and dark
  hop per probe, with per-service week-over-week changes (2026-09-24).
  Baseline snapshot rebuilt from cached results to include it.
- Fixed finding `NU -> WS (AS150349)` to `NU -> SB` (2026-09-24):
  AS150349 is a Solomon Islands network (APNIC SB), mislabelled by hand
  in a 2026-09-16 legacy entry. This was what made AS139609 (SISCC) show a
  false Samoa dependent. New test checks every finding's economy labels
  against the ASN registry.
- Cloudflare ROV test (2026-09-24): `pacific-peering-rov-cloudflare`
  traces Cloudflare's RPKI-valid and RPKI-invalid test prefixes (IPv4 and
  IPv6) from every connected probe and reports, per probe, whether the
  invalid prefix is filtered and the last ASN the invalid trace reached.
  Checks the targets' RPKI state before firing. Runs Wednesdays from the
  nightly script. New `ris.ripestat.fetch_rpki_status`.
- Cloudflare ROV baseline (2026-09-24): New Caledonia filters RPKI-invalid
  routes on every conclusive probe (drop point AS18200/OPT-NC); most other
  economies' paths carry the invalid prefix. Classifier: an invalid trace
  reaching AS13335 counts as not filtered; per-probe valid/invalid path
  split recorded.
- Reports: new "ROV enforcement" section right after ASPA (2026-09-24),
  from the latest weekly Cloudflare ROV test. Wednesday nightly run now
  regenerates the reports after its weekly checks.
- Fixed finding `NU -> SB (AS136996)` to `NU -> VU` (2026-09-24): Pacific
  Networks is Vanuatu-only (owner-confirmed; APNIC VU).
- Excluded AS136996 (Pacific Networks) as `offshore_hosted` and removed its
  one finding (2026-09-24): a Vanuatu Starlink reseller whose announced
  space is hosted in Sydney, so corridors toward it measured an Australian
  host. In-scope ASNs 162 -> 161; findings 243 -> 242.
- Offshore-hosting check (2026-09-24): `pacific-peering-offshore-check`
  pings in-scope ASNs' addresses from AU/NZ/US/JP probes and flags any
  that answer faster than fibre allows from their economy. Runs nightly,
  scheduling itself (full sweep monthly, new ASNs as they appear); new
  flags go to `escalations.md`. New `create_ping_measurement` in the client.
- Atlas pre-flight check (2026-09-24): `atlas/rate_limit.py` waits for room
  under the account's 100-concurrent-measurement cap before any traceroute
  (`_fire_and_persist`) or offshore-check ping batch fires. Fails open if
  Atlas can't be asked.
- Excluded AS23959 (Owl Limited, VU) as `offshore_hosted` and removed its
  two findings (2026-09-24): its space is served from Tokyo (sole upstream
  AS4785 xTom JP). In-scope ASNs 161 -> 160; findings 242 -> 240.
- Offshore check: an address is flagged only when probes on 2+ different
  networks beat physics; one network's evidence is reported as
  `unconfirmed` and not escalated (2026-09-24). Today's run re-judged:
  AS58932 (mislocated probe) is now unconfirmed.
- Targeting (2026-09-25): `EXCLUDED_TARGET_PREFIXES` keeps two
  Sydney-hosted blocks (AS10131 `202.65.33.0/24`, AS132468
  `103.188.182.0/23`) out of traceroute targets while their ASNs stay in
  scope; `list_target_ips` now also de-duplicates addresses.
- Reports: new appendix listing in-scope probes not placed optimally for
  regional testing and why (2026-09-25), generated from the candidacy
  exclusions, proxy list and probe geo-audit.
- FM probe 62046 counted as an FSM Telecom (AS139759) source via
  `PROBE_ASN_OVERRIDES` (2026-09-25): a dual-uplink site whose Atlas label is
  Starlink but whose measurements leave via FSM. Corridor classification now
  drops any probe whose measured path starts at Starlink (AS14593).
- Removed 8 corroborations sourced from GU's Starlink probe 65337
  (2026-09-25): Starlink paths recorded as Guam evidence. Every affected
  finding keeps 2+ clean corroborations; no finding removed.
- Website (2026-09-25): `reports/site.py` builds `site/dist/` (report as
  index.html, charts, text reports) for Cloudflare Pages' GitHub
  integration, which rebuilds on every push.
- Website live at https://pacific-peering.ieisi.org (2026-09-25): served by a
  Cloudflare Worker with static assets (`wrangler.jsonc`, custom domain only,
  workers.dev and preview URLs off), not Pages. Build variables
  `PYTHON_VERSION=3.13.3` and `SKIP_DEPENDENCY_INSTALL=1` cut builds from about
  5 min to about 34 s. Cron commits republish the site whenever they carry a
  regenerated report.
- Zero-probe escalations now report the measurement's live Atlas status
  (2026-09-28). `Scheduled`/`Failed`/`No suitable probes` means the source
  probe never ran it; only an empty `Stopped` is still called a fetch race.
  Prompted by 7 Cook Islands (probe 22761) reverifications that Atlas marked
  Failed but were escalated as fetch races. The 180s result wait was checked
  and left alone: all 60 measurements that night had the same result count at
  the partial fetch as in Atlas's final results.
- Reverification now re-fires from where the original measurement's probes
  actually are (`auto_classify._original_vantage`), not the stored
  `vantage_point_cc` label. Seven legacy FJ-labelled findings (#31, 74, 89,
  100, 109, 119, 131) were fired from probe 11691 (USP Tonga Campus), and
  re-firing `country=FJ` hit the Zscaler-bound SPC probe 60575, escalating
  every time. They now reverify from TO. MP findings measured only from
  Guam-sited AS7131 probes (#12, 27, 34, 69, 181) now reverify from GU. The
  stored label is kept whenever any original probe is still in it.
- `pacific-peering-probe-watch` (`atlas/probe_watch.py`), nightly before the
  batch: diffs every probe's economy, ASN and status against a git-tracked
  snapshot. It fires a one-measurement egress traceroute (1.1.1.1) from any
  probe whose economy or ASN changed, and on Wednesdays from every probe on
  a proxy-flagged network (SPC AS141695, Zscaler, Owl VPN). It escalates
  metadata changes and first-hop changes, and never un-excludes anything.
  Prompted by SPC planning to take probe 60575 off its Zscaler VPN link.
  The nightly probe-gap step moved ahead of the batch, and is now
  failure-tolerant.
- Validation Rule 2 (latency feasibility) now runs on every automatically
  filed detour. `feasibility.check_detour_trace` checks the RTT at the hub
  IXP hop against the source->hub fibre floor, and the RTT where the trace
  reached its target against the source->hub->target floor. Every distance
  is shrunk by a per-economy spread (`ECONOMY_SPREAD_KM`), ECMP hops are
  skipped, and only probes that crossed the hub are used. An impossible
  detour is escalated, not filed; a mixed one is filed and escalated.
  Previously the check existed only as a one-off CLI, used once on
  2026-09-13.
- `pacific-peering-feasibility-sweep`: a report-only Rule 2 pass over all
  existing confirmed detours (`outputs/reports/feasibility_sweep.txt`). First
  run after the physics fix below: 102 ok, 70 unchecked, 1 mixed (#54),
  0 impossible. No findings changed by the sweep itself.
- Rule 2 target floor corrected: forward source->hub->target plus a direct
  return, not twice the detour. A reply needn't retrace the detour; #115's
  target is in Fiji (a Sydney probe pings it at 38.6ms).
- #170 FM->NR hub relabelled Los Angeles -> Tokyo, from hop geolocation
  (Tata `tv2-tokyo`, Telstra hops in Tokyo, back via Tata `pv4-piti` Guam).
- Both reports carry a "found a bug? open a GitHub issue" notice near the
  top (purple box in HTML).
- Retracted findings #226 and #228 (GU domestic "via Tokyo" detours whose
  only Tokyo crossing came from Starlink probe 65337); their corridors are
  un-marked for an honest retest.
- `IpResolutionCache.save()` is atomic; `resolve_traceroute_hops(persist=False)`
  re-resolves without writing the shared cache.
- Corridor tests fire from the source ASN's own connected probes in the
  source economy (`country=` only as a fallback); corroborations record
  each probe's ASN; candidate_peering files one finding per upstream.
  Measurement 216991839 (AS17456->AS9246) had run from AS7131/AS3605/
  Starlink probes only. Retested from probe 23039: direct AS17456->AS9246
  at 0.6ms, no IXP, filed as candidate #256.
- `docs/relabel_draft_2026-09-30.md`: proposed repairs to existing
  corroborations (10 moves, 7 new-finding proposals, 6 drops, 77 vantage
  relabels). Draft only, nothing applied.
- Applied the relabel draft: 10 corroborations moved to their correct
  finding, 6 new findings (#257-#262), 7 no-evidence rows dropped, 67
  vantage ASNs corrected, 4 probe_agreement values recomputed. Discarded
  #195, #196 (labelled AS141695, measured from AS45345/AS56089), #218 and
  #245; un-marked 7 NC corridors (AS45345/AS56089 to AS134783, AS154100,
  AS131995; AS56089 to AS136402) so they're retested over time.
- Loop check (2026-10-01): `has_routing_loop` only flags a repeat that
  comes after the trace's last new address. A hop answering twice and the
  trace then reaching new routers is no longer a loop. 13 stored
  corroborations had their loop flag cleared (findings #177, #263, #264,
  #266); verdicts unchanged.
- Excluded AS131995 (XL Programmation Micro SARL, NC) as `offshore_hosted`
  and removed finding #263 (2026-10-01): its only prefix is served from
  Brisbane (sole upstream AS9280 Servers Australia). In-scope ASNs
  160 -> 159; findings 247 -> 246.
- Excluded AS154410 (Marshall Telecom Ltd, MH) as `offshore_hosted` and
  removed finding #253 (2026-10-01): every prefix ends in Paris at Dyjix
  (AS212815), two of them IPXO-leased. In-scope ASNs 159 -> 158 (MH 2 -> 1);
  findings 246 -> 245.
- ASN quarantine (2026-10-01): new `discovery/quarantined_asns.py` for
  in-scope ASNs with no proof of routing. Quarantined ASNs stay in the
  registry and fishbowl but are skipped as corridor sources/targets and in
  reverification; their findings stay in findings.db and the export but are
  held out of report tallies and the map (`store.load_*(include_quarantined=
  False)`) and listed in a new report appendix. First entry: AS152093
  VakaNet (CK), holding findings #165-169. Report pathways 245 -> 240.
- Quarantined AS151647 Rural Tech Development (PG) (2026-10-01): sole
  upstream AS31732 Parsun (AU); every trace loops on Parsun's
  188.209.155.250 in Australia and no host in 103.98.52.0/24 answers. No
  findings held.
- Leasing-marker check (2026-10-01): `pacific-peering-leasing-check`
  (`discovery/leasing_check.py`) pulls RIPEstat WHOIS for every IPv4 prefix
  in-scope ASNs originate and flags leasing brokers (IPXO, Larus, Cloud
  Innovation, Interlir, Heficed), RIR registrations outside the economy, and
  RIPE/AFRINIC/LACNIC-held space. Monthly plus new ASNs, from the weekly
  discovery refresh; free; new flags to `escalations.md`; reviewed blocks in
  `ACKNOWLEDGED`. Report `outputs/reports/leasing_check.txt`. New
  `ris.ripestat.fetch_whois`. First run: 365 prefixes, 0 new flags.
- Unattended daily check support (2026-10-01): `pacific-peering-daily-facts`
  collects the day's facts read-only (cron runs and their problems, git state,
  new corroborations, escalations, scheduled-check reports, live site) as JSON;
  `pacific-peering-status-email` renders a status JSON as an email-safe HTML
  summary plus a text alternative. The wrapper and prompt that drive them are
  kept outside the repo.
- Reports (2026-10-01): new "Leased and foreign-registered address space"
  appendix in both formats, read from the leasing-marker check's latest
  complete full run (`leasing_check.latest_flagged`), with each reviewed
  prefix's verdict from `ACKNOWLEDGED`; unreviewed ones are marked.
- Reports (2026-10-01): closing legal notice in both formats (and so the
  public site): public data and sources, observations not judgements, no
  warranty, corrections and disputes only via a GitHub issue, CC BY-NC-SA 4.0.
  Shared text in `reports/data.py` (`LEGAL_NOTICE`). The leasing appendix
  table now has fixed, balanced column widths and labelled markers.
- Offshore check (2026-10-01): closes the silent-ASN blind spot. ASNs whose
  addresses don't answer are retried with addresses known to answer (cached
  traceroute hops in their prefixes, else an nmap ping sweep from the host,
  recording reverse DNS), then put through a RIS upstream screen (all
  upstreams foreign and none Tier 1 / regional transit / satellite /
  research) whose new leads are escalated once. Probes now also come from
  SG, HK and GB, and every answering address records its nearest vantage.
  New `atlas/offshore_alternates.py`. Against the 2026-09-24 silent set the
  screen flags 4: AS45495 and AS142269 (reviewed), AS151398 and AS56017 (new).
- Dead-end traces no longer file candidate peering
  (`analysis/auto_classify.py`): a probe counts toward `candidate_peering`
  only if its path actually reaches the target ASN. A trace that went dark
  short of the target, with RIS not listing the last-reached ASN as a
  neighbour, now falls through to inconclusive (rule 5). Caught 2026-10-02 on
  findings #270/#271 (NC probe 61210, dead at hop 5 inside its own AS141197).
  Existing findings are untouched: #10, #13, #194, #208, #216, #232, #234 and
  #254 have the same dead-end shape and await owner review.
- Dead ends now get the alternate-IP retry (`analysis/auto_classify.py`,
  `_is_decisive`): the retry used to fire only when no probe resolved any
  ASN, so a trace dying inside its own AS never tried the target's next
  cached prefix. A result is now decisive (no retry) only for proxy/satellite
  egress, the target reached, RIS corroborating the last-reached ASN, or an
  out-of-fishbowl IXP crossing; any other dead end retries once (at most one
  extra Atlas measurement per such corridor).
- Probe watch BOLO list (`atlas/probe_watch.py`, `BOLO_PROBES`): TCC's two
  2019 hardware probes in Tonga (51448, 21626; AS38201), possibly still
  cabled but unpowered per PacNOG 2026-10-02. If either returns to the
  nightly listing it is escalated straight away (and egress-traced once
  Connected), even on a clean local path -- before, a returning probe was
  only escalated if it egressed non-locally.
- Per-probe traceroute protocol override (`atlas/client.py`,
  `PROBE_PROTOCOL_OVERRIDES`): probe 1018023 (SPC Tonga, AS38198, software
  probe, online 2026-10-02) drops ICMP traceroute past hop 1 (measurement
  218132808) but reaches 1.1.1.1 over UDP via Digicel Tonga (218166491), so
  measurements sourced only from it now use UDP. Atlas sets protocol per
  measurement: mixed probe lists and country sourcing stay ICMP (logged),
  and the probe watch's egress trace fires overridden probes in their own
  measurement. Remove the entry once the host passes outbound ICMP.
- urllib3 2.7.0 -> 2.8.0 (`uv.lock` only; transitive via requests 2.34.2):
  fixes PYSEC-2026-4175/4176/4177 (CVE-2026-97687/97688/97689). The two
  that apply here are client-side DoS on streamed responses (infinite loop on
  chunked deflate, unbounded chunk-size line), relevant because the cron jobs
  fetch from external APIs unattended; the HTTPS-proxy TLS one doesn't apply
  (no proxy in use). pip-audit clean afterwards.
- Retired 8 dead-end `candidate_peering` findings after the 2026-10-03
  re-tests (owner): #13 and #232 superseded by detour evidence (corroborated
  #134 via Sydney, #160 via Los Angeles); #234 and #254 inconclusive after
  two target addresses; #194, #208, #270, #271 inconclusive on single-prefix
  targets. 17 corroborations removed; findings 250 -> 242, report pathways
  245 -> 237. Kept #216 (re-test reached the target) and #10 (corridor
  retries on its own). DB, export and tested_pairs backed up first.
- Probe listing economy overrides (`atlas/probes.py`, `PROBE_ECONOMY_OVERRIDES`):
  the listing was built only from Atlas `country_code` queries, so probes
  physically in an in-scope economy but registered under another country were
  never listed. Found 2026-10-03: the two Piti, Guam anchors 6923
  (gu-pit-as140627, OneQode AS140627) and 7662 (gu-pit-as141682-client, APIDT
  AS141682) are Atlas country US. Overrides are fetched by id, added to their
  physical economy with `atlas_country` recorded, and never duplicated once
  Atlas files them correctly. Hand-verified entries only, never inferred from
  self-reported coordinates.
- Probe watch BOLO: added Telecom Fiji's abandoned Suva probes 64611 (v5 GPON,
  live 2025-06-29 to 2026-06-16) and 32841 (v3, live 2017-18), AS4638. Fiji has
  no native vantage while SPC's 60575 egresses via Zscaler; owner follow-up at
  PITA 2026-10.
- Filed finding #272 (owner, 2026-10-03): confirmed_detour GU -> GU, GTA
  (AS9246) -> OneQode's Guam facility (AS140627) via BBIX Tokyo, measurement
  218411496 (probe 23039, 58.3ms; Rule 2 floor ~25.1ms, consistent). Mixed
  corridor: PTI and Guam Exchange reach the same anchor locally. Findings
  242 -> 243, report pathways 237 -> 238.
- Status email fixes (`reports/status_email.py`), from the first forced dry run
  of the unattended check (2026-10-03): the heading now shows the run's date on
  the host's clock instead of the UTC date (`run_at[:10]` showed the previous
  day for a 07:30 Brisbane run), and an empty "needs your attention" list
  prints `- nothing` in the text version instead of `- [] Nothing.`. New
  `tests/reports/test_status_email.py`. Also: the wrapper under
  ~/.config/pacific-peering/unattended was not executable, so the cron line
  would have failed daily; fixed with chmod u+x (outside the repo).
- SPC probe fixes confirmed by trace (owner, 2026-10-05), after SPC's host
  changes on 2026-10-04:
  - Fiji probe 60575 (AS141695) now egresses natively via Telecom Fiji:
    141695 -> 4638 -> 7474 (Optus, Sydney ~39ms) -> 13335, no Zscaler hop
    (measurement 218747738). SPC removed a load-balancing gateway across
    Telecom Fiji and Digicel Fiji and routes the probe via TFL only, "for
    now". AS141695 removed from `corridor_backlog.EXTERNAL_NON_CANDIDATE_ASNS`
    and `probe_placement.PLACEMENT_REASONS`; kept in
    `probe_watch.EGRESS_WATCH_ASNS` so a reversion is escalated. Backlog
    0 -> 18 candidates (FJ domestic and FJ -> NR from AS141695).
  - Tonga probe 1018023 now passes ICMP: the ICMP trace matches UDP hop for
    hop via Digicel Tonga (218747743 vs 218747746). `PROBE_PROTOCOL_OVERRIDES`
    is now empty.
  - Both traces recorded in `probe_watch_history.jsonl` so Wednesday's
    weekly egress check compares against the new baseline, not Zscaler.
- Per-finding holds (`discovery/quarantined_asns.py`, `HELD_FINDINGS`): hold
  one finding out of the report tallies, the map and reverification without
  quarantining its ASNs, keyed by (kind, source_asn, target_asn) rather than
  row id. `store.is_quarantined` covers both; the report's quarantine appendix
  lists held findings too. First entry, by owner direction 2026-10-05:
  #273 candidate_peering TO AS38198 -> NR AS140504 (measurement 218712900),
  held until latency and other evidence support it. The target answered one
  hop after Digicel's last visible router with +330ms and ittl=240 (forward
  TTL reset, ~15 routers hidden); RIS lists AS3605 (Guam) as AS140504's only
  neighbour. Report pathways 239 -> 238.
- Escalations resolved 2026-10-05: AS7131 -> AS24439 (218708330, late
  result, confirmed against Atlas); AS24390 -> AS9751 / AS24439 (09-27,
  fired via Zscaler, stale); #273 (held, above).
- Escalation review (owner, 2026-10-05): all nine remaining escalations
  resolved from cached traces plus one retry (218785315); none open.
  - Five MARIIX high-latency flags: ordinary. The hop after MARIIX answered
    faster every time (ICMP generation on the exchange router).
  - Two loop flags were not loops: 154.18.76.1 (AS7131) returned ICMP
    host-unreachable (213209039); 202.43.12.5 (AS38198) repeated once at the
    tail (216154286).
  - PG 213188745: a real loop, but inside the target AS55792 at 103.3.168.1;
    an alternate-prefix retry (218785315) goes dark at AS17828 with no loop.
    The AS17828 -> AS55792 finding stands.
  - Probe 23039 is dual-homed (GTA AS9246 + PDS AS17456) and egresses by
    destination. Three corroborations (217920667, 217921610, 217929821)
    relabelled vantage 9246 -> 17456 to match their own chains; DB and
    export backed up first. #272 checked and correctly labelled.
  - Classifier fixes for all three false-positive patterns queued in
    task_plan.md (after the trip).
- Reports: the ROV enforcement table gains ASNs and Probes columns between
  Name and IPv4 (2026-10-06): the probes tested per economy and the distinct
  networks hosting them, so e.g. NC's 5/0/0 reads as 5 probes in 2 networks.
- Nightly batch: slow corridor measurements are parked, not lost
  (2026-10-06, `analysis/pending_measurements.py`). When a status check
  errors, or the probe hasn't reported by the 180s cutoff, the corridor test
  parks the measurement in `data/analysis/pending_measurements.json` instead
  of failing (two measurements, 219075862 and 219075970, were lost this way
  on 2026-10-05). Each batch collects parked measurements at its start and
  end; anything still empty after 24h is dropped and the corridor is fired
  fresh later. Parked pairs are kept out of picks meanwhile. Opt-in
  (`wait_for_results(defer_if_unfinished=True)`), so the ROV, IPv6 and
  offshore checks are unchanged. The two lost measurements were parked by
  hand for the 2026-10-06 batch.
- Fix: classifying a collected parked measurement crashed
  (2026-10-07, `analysis/auto_classify.py`). The 2026-10-06 batch collected
  219075862 and 219075970, then hit `UnboundLocalError: target_ip` in the
  loop check: a parked measurement skips the firing loop, the only place
  `target_ip` was set. Both corridors were left untested and re-fired in the
  same batch (both `confirmed_local_transit`, so two duplicate measurements,
  no lost findings). The loop check now uses each probe's own recorded
  `target` from the parsed measurement, which is right for both paths.
  Regression test in `tests/analysis/test_pending_measurements.py`.
- Held four OneQode candidate_peering findings (2026-10-09, owner):
  #286/#288/#291/#294, AS140627 -> AS9241, AS45349 (FJ), AS139609, AS142279
  (SB), all from new NR probe 1018134 on 2026-10-08. Each trace reaches
  OneQode's Sydney router 103.151.64.7 at ~106ms, then dark hops, then the
  target at 236-254ms; 220522848's target reply TTL puts ~6 routers out of
  view, and RIPEstat lists no AS140627 neighbour for any target. Added to
  `HELD_FINDINGS` like #273. Report pathways 259 -> 255. Owner's read: the
  +130-147ms past Sydney is an around-the-world or scenic Pacific-rim leg
  hidden in the dark hops, not a OneQode handoff.
- Fix: the 202.170.33.0/24 known-loop entry credited the loop to Cogent
  (AS174); RIPEstat shows 202.170.32.0/20 originated by FINTEL (AS9241), as
  this log already recorded (and Cogent has no Pacific presence). Entry now asn=9241 with corrected text, and
  the four stored loop notes (findings #21, #275, #286) rewritten to match.
- Candidate peering now needs real hop data into the target (2026-10-09,
  owner: "a lack of real hop data is just inconclusive every time").
  `auto_classify` leaves a probe out of candidate_peering when unresolved or
  dark hops sit between the upstream and the target (`contiguous` was
  already required for local transit, never for peering), or when
  `analysis/hidden_hops.py` finds routers out of view on an all-answering
  step: an `ittl` on the target reply (forward TTL reset, #273), or a
  return-TTL jump of 5+ hops beyond the forward step (#291). The threshold
  is calibrated on 610 real final segments: 568 sit at -1..+1, and every
  segment at 5+ also jumps 40ms+ in one hop. If no probe is left, the
  corridor is inconclusive, with no escalation. Tests include 35 real-trace
  scenarios in `tests/analysis/fixtures/hidden_hops_scenarios.json`.
  Existing findings are untouched. Run against them, the rule flags all five
  held findings and nine others (#2, #210, #216, #221, #229, #255, #275,
  #277, #279), five of which (#210, #221, #275, #277, #279) rest only on
  failing corroborations.
- Known loops (2026-10-12, owner): 117.20.32.0/24 (AS45879, Orange Wallis &
  Futuna; every-other-hop loop to TTL 32, 221440472) and 202.43.12.0/23
  (AS38198, Digicel Tonga; consecutive-TTL double-answer, 221439393), both
  inside the target's own space.
- Retired `candidate_peering` #10 (AS7131 MP -> AS38198 TO, owner,
  2026-10-12): both corroborations were dead ends with chain `AS7131`, and
  the 2026-10-11 trace 221439393 shows the real path AS7131 -> AS6453 ->
  AS4637 -> AS45355 -> AS38198. 2 corroborations removed; findings 266 ->
  265, report pathways 256 -> 255. DB backed up first.
- #92 (MP -> TO detour) note extended with the 2026-10-12 Los Angeles route
  (Tata LA, Telstra Global, Digicel Fiji). It has no IXP crossing, so the
  run filed #295 (AS45355 -> AS38198 local transit) instead of corroborating
  #92; detour_hub stays Sydney.
- Detours with no IXP crossing (2026-10-12, owner): `classify_corridor` now
  files a confirmed detour when a probe passes a router whose hostname places
  it in an off-region hub city (`analysis/router_location.py`, via
  `hop_geolocation`'s curated patterns) and whose RTT clears the fibre floor
  from the source to that city. Prompted by 221439393 (MP -> TO via Tata Los
  Angeles), which the IXP-only rule filed as local transit (#295). Too-fast
  hostnames and cities with no hub coordinates escalate. The IXP rule still
  takes precedence; existing findings are untouched (see
  `outputs/reports/router_detour_sweep.txt`). Each PTR lookup is capped at
  2 seconds and counts as no PTR if it doesn't answer.
- README findings counts refreshed weekly (2026-10-15):
  `pacific-peering-readme-findings` regenerates the block between the
  `findings-summary` markers in README.md's "Findings so far" from
  findings.db and the IXP registry, leaving out quarantined and held
  findings as the public report does. The weekly discovery refresh runs it
  and commits README.md; a week with unchanged counts leaves the file
  alone. It is skipped if README.md has uncommitted edits, and refuses to
  write from a missing or empty findings.db. The worked examples around
  the block stay hand-written. Corrects
  the hand-written counts from earlier today, which had included the 10
  held findings (265 -> 255).
- `pacific-peering-corridor-backlog` is a read-only query by default: it
  reports the candidate count and writes nothing. `--write` regenerates
  `corridor_backlog.md` and the change-detection snapshot. Only the weekly
  discovery refresh and the nightly batch's post-classification artifact
  regeneration (`auto_classify._regenerate_artifacts`) pass it. The session-start check used to save
  the snapshot every run, which cleared the new-probe/new-RIS flags a real
  data change had just set. Even with `--write`, the file (and its "Last
  regenerated" timestamp) is only rewritten when its content changed, so a
  weekly re-fetch that returns the same data commits nothing.
- Probe watch (`pacific-peering-probe-watch --fire`) leaves
  `probe_watch.txt` and `probe_watch_snapshot.json` alone on a night with
  no metadata or status change, no egress trace, no pending trace and no
  escalation, so the nightly batch no longer commits a timestamp-only diff.
- The committed SVGs (`geographic_detours.svg`, `as_graph.svg`) render
  deterministically through `viz.save_svg`: no `<dc:date>` stamp and a fixed
  `svg.hashsalt` for element ids. Re-rendering an unchanged figure is now
  byte-identical; before, every regeneration rewrote ~1000 lines of the map.
  `geographic_detours.svg` is re-rendered once in the new form (same content).
- The weekly discovery refresh re-renders the AS dependency graph
  (`pacific-peering-viz-as-graph`) after the pipeline refreshes the fishbowl.
  Nothing regenerated it before, so the published graph had been frozen
  since 2026-09-14. It commits only when the graph changes.
- `findings_export.jsonl` no longer carries `aspa_checked_at`. It records
  when an ASPA lookup last ran, not a change to a finding, and exporting it
  made every weekly recheck commit a diff with zero promotions. It stays in
  `findings.db`; a database rebuilt from the export rechecks each candidate
  once (one cached Cloudflare Radar snapshot). Promotions still reach the
  export through `kind` and `aspa_confirmed`.
- `pacific-peering-auto-classify`, `pacific-peering-atlas-smoketest` and
  `pacific-peering-atlas-inbound-smoketest` parse their arguments and fire
  only with `--fire`. Without it they log what they would fire and exit;
  `--help` prints help and an unknown flag is an error. Before, none of the
  three had a parser, so `pacific-peering-auto-classify --help` ran a real
  classification pass (2026-10-17; the backlog was empty, so nothing fired).
  The nightly batch uses `pacific-peering-auto-classify-batch`, which is
  unchanged.
- A paid corridor measurement is no longer lost when classifying it fails.
  A parked measurement whose classification raises is re-parked with its
  original age, an `attempts` count and `last_attempt_at`
  (`pending_measurements.json`). A freshly fired measurement that fails
  before any finding, corroboration or escalation is written is parked the
  same way, so a later run classifies its results instead of firing the
  corridor again. A re-parked entry is retried from the cached results (no
  Atlas fetch, no 24h age limit) no sooner than 12h after its last failure,
  so one bad night can't use every attempt, and is dropped with a warning
  after `MAX_CLASSIFY_ATTEMPTS` (3) failures. A failure after writing has
  begun is never parked or re-parked, because re-classifying could file
  duplicate corroborations; `classify_corridor` marks the exception with
  `classify_writing_started` so `_classify_collected` can tell.
  `collect_ready` now returns the parked entries rather than (candidate,
  measurement id) pairs.
- Hand-verified IXP overrides (`discovery/ixp_overrides.py`, `IXP_OVERRIDES`,
  keyed by PeeringDB ix_id) correct stale PeeringDB records until the public
  record is fixed; the owner retires an entry by hand. A listed port resolves
  to its ASN (`ixp_override`) ahead of the IP-resolution cache, BGP and
  netixlan, and the answer is written back to the cache. Route servers
  resolve to no ASN (`ixp_route_server`) and log a warning if seen as a hop.
  Override LANs are added to an exchange's PeeringDB prefixes inside
  `classify_ixp_fabric` at lookup time, never saved to
  `ixp_lan_registry.json`, and only for exchanges already in the registry.
  First entry: Fiji-IXP (ix 3085) from its 2023 port plan, cross-checked by
  the 2026-10-17 traces: route servers .1/.2, Vodafone .10, Digicel .20,
  TFL .30, USP .40, FNU .50 (reserved), Walesi .60, FINTEL .70 (and ::N),
  plus 103.147.194.0/24 and 2001:df2:a280:333::/64. Before this, the cache
  held 103.147.194.10 as Digicel AS45355 from PeeringDB's 2020 record.
  A cached address inside an override LAN has its exchange context
  recomputed on lookup. Retiring an entry means deleting it and dropping its
  addresses from `ip_resolution_cache.json`.
- Finding #276 relabelled from Digicel AS45355 → Vodafone AS38442 to
  TFL AS45349 → Vodafone AS38442 (candidate peering, owner decision). It was
  filed from PeeringDB's stale netixlan entry for 103.147.194.10, which is
  Vodafone's Fiji-IXP port. Corroboration 549's chain and note updated; ASPA
  check state reset for the new pair.
- Per-prefix ASN overrides for unannounced infrastructure space
  (`discovery/prefix_asn_overrides.py`, `PREFIX_ASN_OVERRIDES`): an address
  inside a listed prefix resolves to its ASN (`prefix_override`) ahead of
  the IP-resolution cache and BGP. First entry: TFL's unannounced core
  202.137.178.0/24 -> AS45349 (owner, 2026-10-18), which closes the gap
  between AS4638 and every TFL exit in Fiji traces. #276's trace is frozen
  as a regression test.
- Findings #275, #279 and #296 relabelled from TFL AS4638 to TFL AS45349
  after the TFL core prefix override (owner, 2026-10-18). #275 (→ FINTEL
  AS9241) becomes confirmed local transit: RIS shows FINTEL as an upstream
  of AS45349 (314 observations), which the classifier's upstream-only RIS
  check had missed. #279 (Walesi) and #296 (USP) stay candidate peering.
- RIS agreement now sees an adjacency anywhere in an AS path. `fishbowl.json`
  gains an `adjacent` field per in-scope ASN (`peering.infer_adjacencies`:
  every ASN next to it in any RIS path, either side, including where it is
  transit), and `_bidirectional_ris_check` falls back to it after
  `neighbors`. `neighbors` keeps its origin-upstream meaning, so the
  backlog's new-RIS-relationship diff, the offshore upstream screen and the
  AS graph are unchanged. Found on #275: FINTEL AS9241 -> TFL AS45349 is
  only seen on paths to AS4638's prefixes, so it never reached `neighbors`.
  The field appears at the next fishbowl rebuild (weekly refresh).
- 2026-10-18 fix(ris): the weekly refresh refetches RIS AS paths. `build_fishbowl`
  now passes `use_cache=False` (new `refresh_ris=True` default), so
  `fishbowl.json` no longer reuses 2026-09-14's `data/ris/raw/` every Sunday.
  A failed per-ASN fetch now keeps that ASN's previous cached paths instead
  of writing `[]` over them, and is retried on the next run.
- 2026-10-18 fix(ris): `fetch_aspaths_for_asn` sorts an ASN's prefixes by
  address before applying `max_prefixes`, so the 5-prefix sample (and the
  `list_target_ips` targets drawn from it) only changes when the ASN's
  announcements do, not when RIPEstat reorders its list.
