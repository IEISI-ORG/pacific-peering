# Pacific Peering — session start

Run this check at the start of every session in this repo, before anything else:

```bash
uv run pacific-peering-corridor-backlog  # cheap, local, read-only -- reports the current candidate count
```

The real data-freshness and corridor-testing work now runs unattended via system cron
(`crontab -l`, not Claude's own session-scoped CronCreate), so don't re-derive it by hand
each session:

- **Weekly discovery refresh** — `scripts/weekly_discovery_refresh.sh`, Sunday 1am
  (`0 1 * * 0`). Free APIs only (APNIC/RIS/PeeringDB/IRR/probe-registry), no LLM, and no
  Atlas credits except the router location pings below. Regenerates the corridor backlog and the AS dependency graph (`outputs/viz/as_graph.svg`)
  against fresh data, runs the monthly WHOIS leasing-marker check (`pacific-peering-leasing-check`, self-scheduling; new
  flags to `escalations.md`), rebuilds the transit router convergence report
  (`pacific-peering-convergence` -> `outputs/reports/convergence.txt`, cached traces only), pings up to 15 newly busy routers
  outside the region that nothing places yet (`pacific-peering-router-locations --fire`, the only step here that spends Atlas credits;
  every result is kept in `findings.db` and `router_locations_export.jsonl`, with the detours each router is on in
  `outputs/reports/router_locations.txt`; without `--fire` it only lists), publishes the month's
  scenic routing edition if there isn't one (`pacific-peering-scenic-routing` -> `outputs/reports/scenic_routing/`, live at
  `/scenic-routing`; `--preview DIR` only looks, `--rebuild` replaces this month's), and commits+pushes `corridor_backlog.md`/`outputs/runs/*`/`escalations.md` if anything changed. Per the
  project owner: not expected to need to run more often than this.
- **Nightly corridor testing** — `scripts/nightly_corridor_testing.sh`, Mon–Sat 1am
  (`0 1 * * 1-6`, deliberately skips Sunday so it never races the discovery refresh).
  First stages tonight's reverification ration (`pacific-peering-reverify-enqueue`: the
  oldest-checked 1/12 of all findings, by latest corroboration or retest, skipping any still
  parked; full rotation roughly every 2 weeks, since 2026-10-24). Then
  runs `pacific-peering-auto-classify-batch --hours 2 --max-concurrent 5` — fits as many
  corridor tests as possible into a 2-hour budget, firing concurrently across different
  source-economy probes (see `auto_classify.run_batch()`'s docstring for why concurrency,
  not just a longer queue, is the actual throughput lever). Each worker drains the
  reverification queue first, then falls back to genuinely new corridors. A measurement whose
  results aren't in by the cutoff is parked (`data/analysis/pending_measurements.json`) and
  collected at the start or end of a later batch, up to 24h, instead of being lost or
  re-fired. Spends real Atlas credits, but only when a genuine untested/due-for-reverification corridor exists.
  Commits+pushes findings/reports/viz if anything changed; escalates anything it can't
  confidently resolve to `escalations.md` instead of guessing.
  **Wednesdays only**, it also runs the weekly IPv6 fleet check (`pacific-peering-ipv6-fleet --fire`,
  2 Atlas measurements): IPv6 DNS-anchor traces from every connected probe with an IPv6 ASN, with
  each probe's measured IPv6 access and fleet-wide IPv6 deployment recorded to
  `outputs/reports/ipv6_fleet.txt` + `ipv6_fleet_history.jsonl`. IPv6 is monitored, not
  corridor-tested, for now.
  Also Wednesdays: the Cloudflare ROV test (`pacific-peering-rov-cloudflare --fire`, 4 measurements),
  tracing Cloudflare's RPKI-valid/invalid test prefixes from every connected probe to see where
  invalid traces die (`outputs/reports/rov_cloudflare.txt` + `rov_cloudflare_history.jsonl`).
  Also Wednesdays: Globalping Solomon Islands corridors (`pacific-peering-globalping-sb --fire`, about 165
  Globalping tests, no Atlas credits). Atlas has no connected SB probe, so every Globalping probe in the in-scope
  economies traces SB corridors (`outputs/reports/globalping_sb.txt` + `globalping_sb_history.jsonl`). Report
  only, never findings.
  **Thursdays only**, it re-collects Wednesday's IPv6 fleet and ROV snapshots (`--recollect` on both, no
  Atlas credits): if results landed after Wednesday's run stopped waiting, that week's history line and report
  are replaced; a normal week is unchanged and nothing is written (since 2026-11-25, after the 11-24 Atlas outage).
  After the batch it drains the fleet-trace queue (`pacific-peering-fleet-trace --run-queued`): any
  target queued with `--enqueue IP --asn N --reason ...` is traced once from every connected probe
  and reported to `outputs/reports/fleet_traces.txt` (report only; usually the queue is empty).
  Every night it also runs the offshore-hosting check (`pacific-peering-offshore-check --fire`), which
  schedules itself: a full ping sweep of all in-scope ASNs monthly, plus any newly added ASN, otherwise
  nothing. If a full sweep leaves ASNs unmeasured, later nights retry only those (`retry` mode, since
  2026-11-26) instead of repeating the sweep. Probes come from AU/NZ/US/JP/SG/HK/GB; ASNs whose addresses don't answer get a second chance
  (cached-traceroute or nmap-sweep addresses, with rDNS) and then a RIS upstream screen. Flags go to
  `outputs/reports/offshore_check.txt` and `escalations.md`, never auto-excluded.

The public site https://pacific-peering.ieisi.org rebuilds on every push (Cloudflare Worker with static
assets, `wrangler.jsonc`; build = `python3 src/pacific_peering/reports/site.py` → `site/dist/`), so the
cron commits republish it with no deploy step here.

Both scripts log to `logs/cron.log` (gitignored). If you want to run either by hand mid-session
rather than wait for its schedule, just invoke the script directly — same as cron does.

Read `task_plan.md` for the full narrative history and `CHANGELOG.md` for the terse log
before picking up new work.
