#!/bin/bash
# Weekly discovery refresh -- runs unattended via system cron, no LLM involved.
#
# Per the project owner: a full discovery refresh (APNIC/RIS/PeeringDB/IRR/
# probe-registry -- all free APIs) once a week is enough; this isn't expected
# to change more often than that. Firing it more often risks the PeeringDB
# rate-limiting this project has already hit once on a single run.
#
# Scope, deliberately: only re-derives the free-API-backed registries and
# regenerates the corridor backlog against them. Never fires an Atlas
# traceroute itself (that costs real account credits and needs a real
# candidate to exist first -- the nightly job,
# scripts/nightly_corridor_testing.sh, does that on its own cadence).
# The one step that spends credits is the router location check below: at
# most 15 pings a week (owner, 2026-12-03).
#
# The reverification ration used to be staged here, a quarter of all
# findings each Sunday. Since 2026-10-24 the nightly job stages a twelfth
# each night instead (owner's choice; see that script).
#
# Also re-checks every candidate_peering finding against Cloudflare Radar's
# ASPA data (an ASPA record is the target AS's own cryptographically-signed
# statement of its authorized providers -- see analysis/cloudflare_radar and
# auto_classify.recheck_aspa_candidates()), promoting any newly-confirmed
# ones to confirmed_local_transit. Unlike reverification this needs no Atlas
# credits at all (one cached snapshot lookup), so it isn't rationed across
# nightly runs -- it just re-checks anything not already checked in the
# last 30 days, every time this script runs.
#
# cron runs with a minimal environment (no ~/.local/bin on PATH, no shell
# profile), so this uses uv's full path and cd's into the repo before
# anything else -- secrets.yaml and pyproject.toml are both resolved
# relative to cwd.

set -euo pipefail

REPO_DIR="/home/terry/pacific-peering"
UV="/home/terry/.local/bin/uv"

cd "$REPO_DIR"

echo "=== weekly discovery refresh: $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="

"$UV" run pacific-peering-pipeline
"$UV" run pacific-peering-corridor-backlog --write
# AS dependency graph (viz/as_graph.py) from the fishbowl the pipeline just
# refreshed. Nothing else regenerates it. SVGs render deterministically
# (viz.save_svg), so an unchanged graph leaves outputs/viz/as_graph.svg
# byte-identical and nothing is committed for it.
"$UV" run pacific-peering-viz-as-graph || echo "AS-graph render failed (see above); continuing."
"$UV" run pacific-peering-aspa-recheck
# Leasing-marker check (discovery/leasing_check.py): schedules itself --
# a full WHOIS scan monthly, plus any newly added ASN, otherwise nothing.
# Free (RIPEstat WHOIS only). New flags go to escalations.md.
"$UV" run pacific-peering-leasing-check || echo "Leasing-marker check failed (see above); continuing."
# Router convergence report (analysis/convergence.py, owner 2026-11-06):
# off-region routers shared by >= 3 source and >= 3 target economies, from
# the cached traces. No Atlas credits; bgp.tools table + PTR lookups only.
# Writes outputs/reports/convergence.txt (tracked below via outputs/reports).
"$UV" run pacific-peering-convergence || echo "Convergence report failed (see above); continuing."
# Router locations (atlas/router_locations.py, owner 2026-12-03): pings up to
# 15 routers outside the region that turn up in many corridor traces and that
# neither a name nor an earlier ping places, from eight cities. Files each
# result in findings.db, then rewrites router_locations_export.jsonl and
# outputs/reports/router_locations.txt. Spends Atlas credits. Runs before the
# scenic routing page, which counts stops from the confirmed ones.
"$UV" run pacific-peering-router-locations --fire || echo "Router location check failed (see above); continuing."
# Scenic routing page (reports/scenic_routing.py, owner 2026-12-03): one tube
# map edition a month at /scenic-routing. Does nothing once this month's
# exists, so the first Sunday builds it and a failed month is retried the next.
# No Atlas credits. A count under half the last edition's goes to escalations.md.
"$UV" run pacific-peering-scenic-routing || echo "Scenic routing page failed (see above); continuing."
# README "Findings so far" counts (reports/readme_findings.py): regenerates
# only the marked block from findings.db + the IXP registry, after the
# pipeline and ASPA recheck above have updated both. Leaves README.md
# untouched when the counts haven't changed. `git add` stages the whole
# file, so this only runs (and README.md is only tracked below) when
# README.md has no uncommitted edits beforehand -- an unattended job must
# never publish someone's half-finished README changes.
README_CLEAN=0
if git diff --quiet HEAD -- README.md; then
    README_CLEAN=1
    "$UV" run pacific-peering-readme-findings || echo "README findings update failed (see above); continuing."
else
    echo "README.md has uncommitted edits; skipping the findings-count refresh this week."
fi

# Git-tracked outputs of the steps above -- data/* (the registries and the
# SQLite store itself) is gitignored by design. A promoted ASPA finding
# touches findings_export.jsonl and the reports/viz derived from it, same
# as the nightly job's own tracked-paths list; a recheck with zero
# promotions changes nothing tracked (aspa_checked_at stays in findings.db,
# and the backlog/SVGs keep their content when unchanged), so a quiet
# week commits nothing. Scoped `git add`, not `-A`, so this
# unattended job can never sweep in unrelated in-progress work sitting in
# the tree.
TRACK_PATHS=(corridor_backlog.md outputs/runs findings_export.jsonl outputs/reports outputs/viz)
[ -f router_locations_export.jsonl ] && TRACK_PATHS+=(router_locations_export.jsonl)
[ -f escalations.md ] && TRACK_PATHS+=(escalations.md)
[ "$README_CLEAN" = 1 ] && TRACK_PATHS+=(README.md)
if [ -n "$(git status --porcelain -- "${TRACK_PATHS[@]}")" ]; then
    git add "${TRACK_PATHS[@]}"
    # Only these paths, so anything already staged by hand stays out of it.
    git commit -m "$(cat <<EOF
chore(pipeline): weekly discovery refresh ($(date -u +%Y-%m-%dT%H:%M:%SZ))

Unattended system cron, no LLM involved -- see scripts/weekly_discovery_refresh.sh.
EOF
)" -- "${TRACK_PATHS[@]}"
    git push
    echo "Committed and pushed."
else
    echo "No git-tracked changes (backlog and run manifest unchanged)."
fi

echo "=== done: $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="
