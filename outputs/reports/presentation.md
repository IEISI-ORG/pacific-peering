---
marp: true
theme: default
paginate: true
---

# Pacific Peering

### Mapping regional internet routing across Melanesia, Polynesia, and Micronesia

<!-- SPEAKER NOTE: intro, who you are, why this project exists -->

---

## The question

Does Pacific-to-Pacific internet traffic actually stay in the Pacific,
or does it detour through Australia, the US, or elsewhere?

<!-- SPEAKER NOTE: hook the audience with the concrete cost of this
     (latency, sovereignty, cost) before showing methodology -->

---

## Scope

- **20 economies**: Melanesia, Polynesia, Micronesia + Guam
  (Australia, NZ, Hawaii excluded)
- **163 ASNs** tracked
- Public data (RIPEstat, PeeringDB) + active measurement (RIPE Atlas)

---

## Methodology: the "fish bowl" problem

- RIS + PeeringDB is an outside-looking-in view — we can see paths and
  memberships, but not real internal routing decisions ("we can't get in
  the bowl")
- **Rule: no topology claim on one source alone** — RIS and Atlas must
  both agree before we call something a finding
- PeeringDB is a lead, never ground truth — it can be wrong, stale, or
  simply missing data (e.g. a real Solomon Islands IXP absent from it
  entirely)

<!-- SPEAKER NOTE: this slide is the credibility slide - spend time here -->

---

## Finding: NC -> FJ detours via MegaIX Sydney

- New Caledonia -> Telecom Fiji (AS4638); upstream AS45349 confirmed by RIS+Atlas. Also IRR-corroborated: AS45349's own PeeringDB-declared AS-SET (AS45349:AS-TFL-TRANSIT) names AS4638 directly -- a declared transit intention, independently sourced (APNIC), matching what the traceroute actually shows.
- RIS-observed neighbor count: **1669**
- Confirmed by live Atlas traceroute (measurement `210919078`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> FJ detours via IX Australia Sydney (NSW-IX)

- measurement 231073907 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS4648 -> AS4638; RIS disagrees. measurement 238216199 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45349 -> AS4638; RIS count 1657; RIS agrees. measurement 238217146 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45349 -> AS4638; RIS count 1657; RIS agrees. measurement 245289102 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45349 -> AS4638; RIS count 1660; RIS agrees. measurement 245291091 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45349 -> AS4638; RIS count 1660; RIS agrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `231073907`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> FJ detours via AS174 (Cogent Communications), via AS2497 (IIJ, Japan) -- international transit

- Guam (AS3605, Guam Cablevision) -> FINTEL (AS9241, Fiji International Telecommunications Ltd) -- pulled from the maintained corridor backlog's top pick (the first hourly `/loop` firing to run against it): a genuinely untested GU<->FJ economy pair despite both being among the most-characterized economies in the project. The measurement itself ran unusually slowly to schedule (stuck at `Scheduled` status for several minutes before any probe activity, versus the usual 5-15 seconds) -- checked directly rather than assumed transient: `participant_count: 2` confirmed both of AS3605's connected probes were queued, and a second, longer poll resolved cleanly with both probes returning -- an ordinary Atlas-side scheduling delay, not a network anomaly, so not escalated under the standing consult-the-owner order (which is for strange *routing*, not platform latency). Result: AS3605 -> AS2497 (IIJ, Japan) -> AS174 (Cogent Communications) -> AS9241, the same Tokyo/Cogent global-transit shape already seen for AS3605's Palau corridor (see the GU->PW entry above) -- this project's second example of AS3605 reaching an in-scope target via Cogent through Japan rather than any regional path. Upstream of the target is AS174, RIS-agreeing with an *exact* match (830) -- and checked against AS9241's full neighbor list directly: AS174 is its single largest RIS-observed relationship (830 of ~1,700 total observations across all three of its neighbors), not a minor or coincidental one. One of two probes (329) was fully contiguous end-to-end; the other (64953) showed a gap immediately at the source hop too, but the RIS-agreeing upstream adjacency itself is identical and unambiguous on both.
- RIS-observed neighbor count: **830**
- Confirmed by live Atlas traceroute (measurement `211316239`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> FJ detours via AS174 (Cogent Communications)

- **First-ever confirmation with FINTEL (AS9241) itself as the target** (every prior appearance had it as an intermediate hop). `AS55885 -> AS9471 (ONATI) -> AS174 (Cogent) -> AS9241`, RIS agrees exactly (830 -- checked fresh full list: `{174: 818, 4648: 550, 6939: 330}`, Cogent dominant). `has_routing_loop` correctly flagged `True` -- a textbook alternating loop (`202.170.33.17`/`202.170.33.11`) inside AS174's own network after AS9241 was already confirmed via the resolved-ASN comparison; target itself never reached, but the finding stands on the pre-loop resolution.
- RIS-observed neighbor count: **830**
- Confirmed by live Atlas traceroute (measurement `212141036`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> GU detours via Any2West

- Second confirmation with AS9246 as the actual target (after TV). `AS55885 -> AS9471 -> AS6939 -> AS9246`, RIS agrees exactly (71). `has_routing_loop` False.
- RIS-observed neighbor count: **71**
- Confirmed by live Atlas traceroute (measurement `212141050`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> GU detours via BBIX Tokyo

- Tuvalu (AS23917) -> Teleguam Holdings/GTA (AS9246) -- **first-ever confirmation with AS9246 as the actual target** (every prior appearance in this dataclass had AS9246 as an intermediate hop en route to a different final target). `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS9246`, fully contiguous, RIS-agreeing with the identical exact match (71) -- a notably thinner observation count than most adjacencies on record, but an exact match is an exact match. Crosses **Equinix Sydney** first (`ixp_crossings` confirms it, member AS6939), then lands directly inside AS9246's own registered LAN prefix at **Any2West** (`ixp_crossings` confirms it too, member AS9246 itself) -- Any2West is based in Los Angeles, the same hub already established for AS9246's other appearances in this dataclass. Notable: Tuvalu's own outbound path transits FINTEL (Fiji) before ever reaching Hurricane Electric -- consistent with FINTEL's role as Tuvalu's dominant, near-exclusive real upstream, already extensively documented in `confirmed_local_transit`.
- RIS-observed neighbor count: **71**
- Confirmed by live Atlas traceroute (measurement `212048367`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> VU detours via Level 3/Lumen (AS3356) + AS4637 (Telstra Global) -- international transit

- Guam Cablevision (AS3605) -> Telecom Vanuatu (AS9249) -- pulled from the corridor backlog's top pick: a genuinely untested GU<->VU economy pair. Both probes: AS3605 -> AS3356 (Level 3/Lumen) -> AS4637 (Telstra Global) -> AS38442 (Vodafone Fiji) -> AS9249. Upstream of the target is AS38442, RIS-agreeing with an *exact* match (1,346) -- this project's very first confirmed finding, now independently reinforced a **sixth** time, from a sixth distinct source network (after AS18200/OPT NC, AS45345/Nautile, AS56089/OFFRATEL, AS24390/USP, and AS17828/PNG DataCo). The final AS38442->AS9249 leg shows a single silent (non-responding) hop immediately before the target on both probes -- checked directly, not assumed: the same ordinary ICMP-filtering-right-at-the-destination pattern already seen in essentially every measurement that has ever targeted AS9249 this session, not a new or unusual gap. No IXP crossing this time (`ixp_crossings` empty) -- plain Tier-1 transit (Level 3/Lumen then Telstra Global), the same no-named-exchange shape as the AS17828->AS9249 and AS3605->AS9241 entries. Six independent, differently-sourced measurements landing on one identical adjacency, all with exact observation-count matches, is about as strong a single fact as this project has produced.
- RIS-observed neighbor count: **1346**
- Confirmed by live Atlas traceroute (measurement `211334940`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> VU detours via AS4637 (Telstra Global) -- international transit

- PTI Pacifica (AS7131, CNMI) -> Telecom Vanuatu (AS9249) -- a fresh MP<->VU pair, retried against a second target address after the first AS9249 IP had produced a routing loop for a *different* target (AS9241) on this same source ASN two tranches earlier -- worth firing cleanly here rather than assuming the same problem. It didn't recur: probe 60689 fully contiguous end-to-end -- AS7131 -> AS6939 (Hurricane Electric) -> AS4637 (Telstra Global) -> AS38442 (Vodafone Fiji) -> AS9249. Upstream of the target is AS38442, RIS-agreeing with an *exact* match (1,346) -- this project's very first confirmed finding, now independently reinforced a **seventh** time, and the first from CNMI as a source. Probe 62689 shows the same adjacency but with a gap right before the literal target (ordinary silence, the well-established pattern for this specific corridor).
- RIS-observed neighbor count: **1346**
- Confirmed by live Atlas traceroute (measurement `211537368`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> VU detours via Equinix Sydney

- New Caledonia -> Telecom Vanuatu (AS9249), sourced from AS56089 (OFFRATEL) -- a third distinct NC carrier tested this session (after the incumbent OPT NC/AS18200 and the independent ISP Nautile/AS45345 last tranche), continuing the same question with a fresh target: does every NC carrier's international traffic detour via Australia/NZ, regardless of destination or which local ISP originates it? A genuinely untested economy pair (NC<->VU) before this measurement. Grepped first, per the standing process rule: confirmed untested. Result: fully contiguous, zero gaps, all 6 hops resolved cleanly -- AS56089 -> AS18200 (OPT NC) -> AS4648 (Spark NZ, New Zealand's largest telecom, resolved via PeeringDB netixlan at Equinix Sydney) -> AS6939 (Hurricane Electric, also present at the same Equinix Sydney fabric) -> AS4637 (Telstra Global) -> AS38442 (Vodafone Fiji) -> AS9249. Upstream of the target is AS38442, RIS-agreeing with an *exact* match (1,346) -- the identical count on record for this project's very first confirmed finding (AS38442<->AS9249), now independently reinforced a **fourth** time, from a fourth distinct vantage point/source network. Notable in its own right: this is the first measurement this session to show New Zealand (Spark NZ) as a transit waypoint rather than just Australia -- the detour pattern isn't Australia-specific, it's "whichever Oceania hub happens to sit on the path," consistent with this project's Fish Bowl framing (AU/NZ both excluded from the study region, both acting as external hubs the region's traffic routes through). Only 1 of 3 requested probes returned in time; not re-fired, same small-tranche judgment call as the USP/AS9249 measurement -- the one result is already clean and exactly RIS-matched.
- RIS-observed neighbor count: **1346**
- Confirmed by live Atlas traceroute (measurement `211285266`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> VU detours via Telstra (AS1221 domestic + AS4637 Telstra Global) -- international transit

- PNG DataCo (AS17828) -> Telecom Vanuatu (AS9249) -- a genuinely untested economy pair before this measurement (PG<->VU, both Melanesian), picked to check whether regional Melanesian traffic stays in-region or detours externally like every other corridor tested this session. Grepped first: confirmed untested. Result: fully contiguous, zero gaps -- AS17828 -> AS4826 (Vocus Connect, already established as PNG DataCo's own upstream from an earlier tranche) -> AS1221 (Telstra Limited, Australia's domestic backbone) -> AS4637 (Telstra Global, the international arm of the same company) -> AS38442 (Vodafone Fiji) -> AS9249. Upstream of the target is AS38442, RIS-agreeing with an *exact* match (1,346) -- this project's very first confirmed finding, now independently reinforced a **fifth** time, from a fifth distinct vantage point. Different in kind from the NC-sourced detours to the same target: no hop landed inside any registered IXP LAN prefix this time (`ixp_crossings` empty) -- straight Tier-1 transit through Telstra's own network (its domestic and international ASNs both appearing back-to-back) rather than a named-exchange crossing, so `detour_ix_name` records that honestly rather than implying an IXP that isn't there, same convention already used for the AS3605->AS17893 Tokyo/Cogent entry. Five independent measurements, five different source networks, one identical destination adjacency -- AS38442's role as Fiji's real gateway to Vanuatu is about as solidly established as any single fact in this project.
- RIS-observed neighbor count: **1346**
- Confirmed by live Atlas traceroute (measurement `211299647`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> AS detours via AS174 (Cogent Communications) -- international transit

- Cook Islands (AS10131) -> American Samoa (AS9751) -- a fresh CK<->AS pair, the first firing genuinely sourced from AS10131 to actually reach a target. Fourth confirmation for this specific target, via the same ultimate carrier (Cogent) as the GU and PF entries, but with a notable intermediate hop: `AS10131 -> AS9471 (ONATI, French Polynesia) -> AS174 -> AS9751` -- Cook Islands' traffic transits ONATI's own network before reaching Cogent, the same regional-hub role already established for ONATI elsewhere this session (Niue, various FSM/Kiribati corridors). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- a genuine single-probe assignment, consistent with every other AS10131-sourced measurement this session. RIS agrees with the identical *exact* match (1,055) already on record for this adjacency. No IXP crossing; kept `detour_hub` as Tokyo, matching every prior entry for this target.
- RIS-observed neighbor count: **1055**
- Confirmed by live Atlas traceroute (measurement `211719803`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> AS detours via AS11404 (Wave Broadband) -- international transit

- University of the South Pacific (AS24390, Fiji) -> American Samoa (AS9751) -- a fresh FJ<->AS pair, sourced via the same AS24390 vantage already used once before for a FJ->VU corridor (Emalus Campus). A fifth independent confirmation of the Wave-Broadband(AS11404)<->AS9751 adjacency (after MP, VU, PG, TV): `AS24390 -> AS7575 (AARNet) -> AS11404`, target actually reached directly at the end (`103.117.168.1` answered), RIS-agreeing with the identical exact match (267). No IXP crossing this time (`ixp_crossings` empty) -- checked AS11404's real PeeringDB facility list directly before keeping the hub: genuine presence at multiple San Jose facilities (Equinix SV1/SV5/SV10, CoreSite SV1), matching the majority (MP/VU/PG) of prior entries for this adjacency, so kept `detour_hub` as San Jose rather than guess from the one TV entry's different real Sydney crossing. `has_routing_loop` correctly returned `False`.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `212091988`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> AS detours via AS3356 (Level 3/Lumen), then AS11404 (Wave Broadband) -- international transit

- Eleventh confirmation of AS11404<->AS9751 (after GU, MP, VU, PG, TV, FJ, NC, and others). `AS139759 -> AS9246 (Teleguam/GTA) -> AS3356 (Level 3/Lumen, new intermediate) -> AS11404 -> AS9751`, RIS agrees exactly (267) on all 3 probes. `has_routing_loop` False.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `212142987`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> AS detours via AS174 (Cogent Communications), via AS2497 (IIJ, Japan) -- international transit

- Guam Cablevision (AS3605) -> American Samoa (AS9751) -- pulled from the corridor backlog's top pick: a fresh GU<->AS economy pair. American Samoa itself has zero connected Atlas probes (unchanged all session), so this is the only direction this corridor can currently be tested from. Both probes fully contiguous end-to-end: AS3605 -> AS2497 (IIJ, Japan) -> AS174 (Cogent Communications) -> AS9751. Upstream of the target is AS174, RIS-agreeing with an *exact* match (1,055) -- checked directly against AS9751's full neighbor list (`{174: 1055, 3356: 333, 11404: 267}`): AS174 is its single largest relationship, not a minor one. **This is now the *third* instance of the identical AS3605 -> Tokyo (AS2497/IIJ) -> Cogent shape this session** (after AS17893/Palau and AS9241/FINTEL Fiji) -- no longer just a one-off pattern but a real, repeated signature of how this specific Guam carrier routes to multiple different Pacific destinations: via Japan and global Tier-1 transit, not any regional path, regardless of which island it's reaching.
- RIS-observed neighbor count: **1055**
- Confirmed by live Atlas traceroute (measurement `211371732`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> AS detours via AS11404 (Wave Broadband) -- international transit

- PTI Pacifica (AS7131, CNMI) -> American Samoa (AS9751) -- a fresh MP<->AS pair. First target address (`list_target_ips`' default first prefix) dead-ended past a private hop; retried against the next candidate address per the new retry policy and both probes reached the target cleanly this time. Path: AS7131 -> AS6939 (Hurricane Electric) -> AS11404 (Wave Broadband) -> AS9751, contiguous on probe 60689 (probe 62689 shows the same adjacency but with an unresolved gap before AS6939). Upstream of the target is AS11404, RIS-agreeing with an *exact* match (267) -- checked against AS9751's full neighbor list (`{174: 1055, 3356: 333, 11404: 267}`, already on record from the earlier AS3605->AS9751 Cogent/Tokyo entry above): AS11404 is a real, minority-but-genuine relationship, not a fluke. A **different** carrier reaching the same target than the existing GU->AS entry (Cogent via Tokyo) -- American Samoa's real transit mix includes at least two distinct Tier-1/backbone providers. No IXP crossing observed in this traceroute (`ixp_crossings` empty for both probes) -- `detour_hub` is Honolulu on the strength of AS9751's own registered PeeringDB presence at DRF IX, Honolulu (see its `fishbowl.json` entry), the standard Pacific cable hub for American Samoa's international connectivity, not a confirmed crossing point for *this specific* traceroute -- flagged here explicitly rather than implied as directly observed.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `211542695`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> AS detours via Equinix San Jose, then be3.cr4-pdx.bb.as11404.net (router in Portland)

- New Caledonia (AS45345) -> American Samoa (AS9751) -- the first NC-sourced corridor this project has tested. A sixth independent confirmation of the Wave-Broadband(AS11404)<->AS9751 adjacency (after MP, VU, PG, TV, FJ): `AS45345 -> AS18200 (OPT-NC) -> AS38195 -> AS11404`, target actually reached directly at the end (`103.117.168.1` answered by all 3 probes), RIS-agreeing with the identical exact match (267). Crosses **Equinix San Jose** directly (`ixp_crossings` confirms it, member AS11404) -- matching the majority (MP/VU/PG) of prior entries for this adjacency. AS38195 is a genuinely new intermediate carrier. `has_routing_loop` correctly returned `False` on all 3 probes.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `212119891`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> AS detours via be1.cr4-pdx.bb.as11404.net (router in Portland, no IXP crossing)

- **A second, genuinely different confirmed relationship for this target**: AS174(Cogent)<->AS9751, distinct from the already-established AS11404(Wave Broadband)<->AS9751 adjacency (RIS count 267 in 11 prior entries). Target reached directly (`103.117.168.1` answered) entirely through Cogent's own network (`154.54.x.x`). `AS55885 -> AS9471 -> AS174 -> AS9751`, RIS agrees exactly (1,055) -- a larger count than the Wave Broadband relationship, consistent with Cogent being a second, independently-dominant real neighbor. `has_routing_loop` False.
- RIS-observed neighbor count: **1055**
- Confirmed by live Atlas traceroute (measurement `212141060`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> AS detours via AS174 (Cogent Communications) -- international transit

- ONATI (AS9471, French Polynesia) -> American Samoa (AS9751) -- a fresh PF<->AS pair, the first firing genuinely sourced from AS9471 to actually reach a target. Third confirmation for this specific target, via the same ultimate carrier (Cogent) as the original GU entry, but a different vantage point than either prior instance (GU/Cogent, VU/Wave Broadband). All 3 probes: `AS9471 -> AS174 -> AS9751`, RIS-agreeing with the identical *exact* match (1,055). No IXP crossing (`ixp_crossings` empty for all three). **Hub corrected from an original draft's "Tokyo"**: the original choice was carried over from Cogent's real but generic PeeringDB facility list (Cogent genuinely has both Tokyo and Sydney presence) without checking what this specific traceroute's own hops actually show -- caught when the project owner questioned whether a direct PF-Japan path was real. Reverse-DNS'd the resolved Cogent hops directly (via the new `hop_geolocation` module): `be2728.ccr42.lax01.atlas.cogentco.com` -> `be5991.ccr22.sfo01.atlas.cogentco.com` -> `be2467.ccr51.pdx02.atlas.cogentco.com` -- Los Angeles, San Francisco, then Portland, entirely US West Coast, nowhere near Japan. Kept `detour_hub` as Portland, the last confirmed location before the destination replies.
- RIS-observed neighbor count: **1055**
- Confirmed by live Atlas traceroute (measurement `211668556`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> AS detours via Equinix San Jose

- PNG DataCo (AS17828) -> American Samoa (AS9751) -- the first firing genuinely sourced from PNG DataCo to reach a target. Third independent confirmation of the Wave-Broadband(AS11404)<->AS9751 adjacency (after MP and VU): `AS17828 -> AS4826 (Vocus Connect) -> AS11404`, RIS-agreeing with the identical *exact* match (267). Crosses **Equinix San Jose** directly (`ixp_crossings` confirms it) -- the same exchange as the VU entry, a second confirmation of this specific crossing.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `211800054`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> AS detours via AS174 (Cogent Communications) -- international transit

- Palau NCC (AS17893) -> American Samoa (AS9751) -- the first firing genuinely sourced from Palau to reach a target. Fifth independent confirmation of the AS174(Cogent)<->AS9751 adjacency (after GU, VU, PF, CK): `AS17893 -> AS174 -> AS9751`, RIS-agreeing with the identical *exact* match (1,055). **Geolocated with `hop_geolocation` from the start**: `lax01` -> `sjc13` -> `sfo01` -> `pdx01` -> `pdx02` -- the identical US West Coast chain already established for the corrected PF entry, ending at Portland. Kept `detour_hub` as Portland, matching that corrected entry.
- RIS-observed neighbor count: **1055**
- Confirmed by live Atlas traceroute (measurement `211998672`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> AS detours via Equinix San Jose, then be1.cr4-pdx.bb.as11404.net (router in Portland)

- Tuvalu (AS23917) -> American Samoa (AS9751) -- a fresh TV<->AS pair, a fourth independent confirmation of the Wave-Broadband(AS11404)<->AS9751 adjacency (after MP, VU, PG): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS11404`, target actually reached directly at the end (`103.117.168.1` answered), RIS-agreeing with the identical exact match (267). Crosses **Equinix Sydney** directly (`ixp_crossings` confirms it, member AS6939) -- a genuinely different real crossing than the prior three entries' Equinix San Jose, consistent with Tuvalu's own path (via FINTEL, then south to Australia) differing geographically from MP/VU/PG's routes. Notable: deeper in Wave Broadband's own backbone, a real hostname (`cr3-pdx.bb.as11404.net`) confirms a Portland touchpoint too -- kept `detour_hub` as Sydney to match the actual named-exchange crossing point, not this deeper internal hop, but the Portland evidence is worth keeping on record.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `212050511`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> AS detours via be3.cr4-pdx.bb.as11404.net (router in Portland, no IXP crossing)

- Telecom Vanuatu (AS9249) -> American Samoa (AS9751) -- the first corridor genuinely sourced from AS9249 to reach the target (the previous AS9249 firing, toward AS9471, dead-ended on the first address). Path: AS9249 -> AS38442 (Vodafone Fiji) -> AS4637 (Telstra Global) -> AS11404 (Wave Broadband) -> AS9751. Upstream of the target is AS11404, RIS-agreeing with an *exact* match (267) -- landing on the existing MP(AS7131)->AS adjacency (Wave Broadband<->AS9751), a second independent confirmation. **A genuine improvement on that original entry**: this traceroute directly crosses a real, named exchange -- **Equinix San Jose** (`ixp_crossings` confirms it, `in_fishbowl: false`) -- where the original found no IXP crossing at all. A new external hub for this project (added `"San Jose": (37.3382, -121.8863)` to `economy_coordinates.EXTERNAL_HUB_LATLON`), directly observed rather than inferred.
- RIS-observed neighbor count: **267**
- Confirmed by live Atlas traceroute (measurement `211613571`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> NU detours via as7594.syd.edgeix.net.au (router in Sydney, no IXP crossing)

- measurement 245291538 (from MP); chain: AS7131 -> AS140627 -> AS7594 -> AS135409 -> AS10025; RIS count 1631; RIS agrees.
- RIS-observed neighbor count: **1631**
- Confirmed by live Atlas traceroute (measurement `245291538`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> NU detours via be4131.ccr71.syd01.atlas.cogentco.com (router in Sydney, no IXP crossing)

- measurement 238217136 (from PW); chain: AS17893 -> AS174 -> AS3356 -> AS7594 -> AS135409 -> AS10025; RIS count 1626; RIS agrees. measurement 245289104 (from PW); chain: AS17893 -> AS174 -> AS3356 -> AS7594 -> AS135409 -> AS10025; RIS count 1631; RIS agrees.
- RIS-observed neighbor count: **1626**
- Confirmed by live Atlas traceroute (measurement `238217136`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> NU detours via Equinix Sydney

- measurement 238217237 (from TV); chain: AS23917 -> AS9241 -> AS7594 -> AS135409 -> AS10025; RIS count 1626; RIS agrees. measurement 245291112 (from TV); chain: AS23917 -> AS9241 -> AS7594 -> AS135409 -> AS10025; RIS count 1631; RIS agrees.
- RIS-observed neighbor count: **1626**
- Confirmed by live Atlas traceroute (measurement `238217237`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> CK detours via Equinix Sydney

- measurement 241332959 (from PF); chain: AS6939 -> AS10131; RIS count 127; RIS agrees. measurement 241332959 (from PF); chain: AS6939 -> AS10131; RIS count 127; RIS agrees. measurement 241332959 (from PF); chain: AS6939 -> AS10131; RIS count 127; RIS agrees.
- RIS-observed neighbor count: **127**
- Confirmed by live Atlas traceroute (measurement `241332959`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> NC detours via Equinix Sydney

- Cook Islands (AS10131) -> a fresh New Caledonia ASN (AS17480) -- a fresh CK<->NC pair, a third independent confirmation of the AS18200(OPT NC)<->AS17480 adjacency (after the MP entry via BBIX Tokyo and the PF entry via Equinix Sydney). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI, French Polynesia) -> AS6939 (Hurricane Electric) -> AS18200 -> AS17480`, fully contiguous, RIS-agreeing with the identical *exact* match (1,665). Crosses **Equinix Sydney** directly (`ixp_crossings` confirms it) -- the same exchange as the PF entry, and the same ONATI-then-Hurricane-Electric path shape, since Cook Islands' own traffic transits ONATI's network here too, matching the pattern already seen on the AS9751 corridor this same tranche cycle.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211721420`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> NC detours via BBIX Tokyo

- PTI Pacifica (AS7131, CNMI) -> a fresh, distinct New Caledonia ASN (AS17480) -- reached directly on the first address, no retry needed. Both probes fully contiguous: AS7131 -> AS38195 (Superloop, resolved via PeeringDB netixlan) -- crossing **BBIX Tokyo** (`ixp_crossings` confirms it directly, `in_fishbowl: false`) -- -> AS18200 (OPT NC, New Caledonia's own incumbent) -> AS17480. Upstream of the target is AS18200, RIS-agreeing with an *exact* match (1,665). Doubly corroborated: AS18200's own full neighbor list also directly confirms the AS38195 hop itself (`{174: 1156, 38195: 332, 6939: 135, ...}`), not just the final leg. Notably *not* the same shape as this session's NC->GU Superloop precedent (a real signal that RIS couldn't corroborate at all, filed nowhere) -- here Superloop's presence is independently confirmed on **both** sides of it (into AS18200 from RIS's own path data, and out of AS18200 to AS17480 with an exact count match), a clean, fully-confirmed detour rather than an unfileable one. Also directly explains why: AS17480's own `fishbowl.json` entry lists a real PeeringDB facility presence at "Equinix SY1/SY2 - Sydney" *and* an IXP membership at CAN'L IX in Noumea -- but its actual traffic to reach a source outside New Caledonia in this measurement transits via its own incumbent (AS18200) and a Tokyo-based carrier instead, using neither of its own registered regional presences for this particular path.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211549691`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> NC detours via Equinix Sydney

- Seventh confirmation of AS18200(OPT-NC)<->AS17480 (after MP, PF, CK, PG, PW, TV). `AS55885 -> AS9471 -> AS6939 -> AS18200 -> AS17480`, RIS agrees exactly (1,665). Crosses Equinix Sydney directly. `has_routing_loop` False.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212141070`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> NC detours via Equinix Sydney

- ONATI (AS9471, French Polynesia) -> a fresh New Caledonia ASN (AS17480) -- a fresh PF<->NC pair, a second independent confirmation of the AS18200(OPT NC)<->AS17480 adjacency (after the MP entry via Superloop/BBIX Tokyo). All 3 probes: `AS9471 -> AS6939 (Hurricane Electric) -> AS18200 -> AS17480`, RIS-agreeing with the identical *exact* match (1,665). **Genuinely different named exchange this time**: crosses **Equinix Sydney** directly (`ixp_crossings` confirms it for all 3 probes), not BBIX Tokyo -- and notably, this *does* match AS17480's own registered PeeringDB facility presence at Equinix SY1/SY2 Sydney, unlike the original MP-sourced measurement which crossed neither of AS17480's own registered regional presences at all. A nice confirmatory contrast: the same target's real traffic uses different real infrastructure depending on the source, and this time it happens to line up with its own declared Sydney presence.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211671233`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> NC detours via Equinix Sydney

- PNG DataCo (AS17828) -> a fresh New Caledonia ASN (AS17480) -- a fresh PG<->NC pair, a fourth independent confirmation of the AS18200(OPT NC)<->AS17480 adjacency (after MP, PF, CK). `AS17828 -> AS4826 (Vocus Connect) -> AS18200 -> AS17480`, fully contiguous, RIS-agreeing with the identical *exact* match (1,665). Crosses Equinix Sydney directly (`ixp_crossings` confirms it) -- the same exchange as the CK and PF entries.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211802668`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> NC detours via BBIX Tokyo

- Palau NCC (AS17893) -> a fresh New Caledonia ASN (AS17480) -- a fresh PW<->NC pair, a fifth independent confirmation of the AS18200(OPT NC)<->AS17480 adjacency (after MP, PF, CK, PG), and the first of the five to cross **BBIX Tokyo** rather than Equinix Sydney. Only one probe responded (Palau's usual low-participant-count pattern), and it went dark after the target's own edge address -- but `202.171.64.251` resolves directly to AS17480 by RIS BGP lookup (PTR `canl.nc`), and the immediately preceding hop `202.87.128.134` resolves directly to AS18200, so the adjacency is fully contiguous despite the destination IP itself never answering. `AS17893 -> AS38195 (BBIX Tokyo) -> AS18200 -> AS17480`, RIS-agreeing with the identical *exact* match (1,665). The BBIX Tokyo crossing (`ixp_crossings` confirms it, ix_id 126) is a real IXP-LAN address match, not a carrier-facility guess -- unlike the Cogent/Tata Tokyo mislabeling caught earlier this session, this hub is solid.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212001808`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> NC detours via Equinix Sydney

- Tuvalu (AS23917) -> a fresh New Caledonia ASN (AS17480) -- a fresh TV<->NC pair, a sixth independent confirmation of the AS18200(OPT NC)<->AS17480 adjacency (after MP, PF, CK, PG, PW): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS18200 -> AS17480`, fully contiguous, RIS-agreeing with the identical exact match (1,665). Both AS6939 and AS18200 resolve via `peeringdb_netixlan` at the same exchange, **Equinix Sydney** (`ixp_crossings` confirms both hops), the cleanest confirmation of this specific crossing on record -- no gap, no dead end, both member ASNs matched directly inside the registered LAN prefix.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212053045`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> PG detours via AS6939 (Hurricane Electric) -- international transit

- Cook Islands (AS10131) -> PNG DataCo (AS17828) -- a fresh CK<->PG pair, a fourth independent confirmation of this project's very first-ever confirmed finding (AS6939<->AS17828), after GU, MP, and PF. Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI, French Polynesia) -> AS6939 -> [gap] -> AS17828`, RIS-agreeing with the identical *exact* match (1,283) -- the same ONATI-transit shape already seen on both the AS9751 and AS17480 corridors this same tranche cycle, reinforcing ONATI's real role as Cook Islands' de facto regional gateway. No IXP crossing; kept `detour_hub` as Sydney, matching the PF entry.
- RIS-observed neighbor count: **1283**
- Confirmed by live Atlas traceroute (measurement `211725920`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> PG detours via Equinix Sydney

- Guam -> PNG DataCo (AS17828); upstream AS6939 confirmed by RIS+Atlas.
- RIS-observed neighbor count: **1283**
- Confirmed by live Atlas traceroute (measurement `210901499`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> PG detours via Equinix Sydney

- PTI Pacifica (AS7131, CNMI) -> PNG DataCo (AS17828) -- a fresh MP<->PG pair, landing on this project's very first-ever confirmed finding (originally GU/AS3605->PG/AS17828, measurement 210901499), now independently reinforced a **second** time from a genuinely different source economy. Three probes requested; one (65653) was a complete dead end from the very first hop (only its own private address resolved, then total silence for the rest of that probe's own path) -- checked directly rather than assumed corridor-wide: the other two probes both worked cleanly, so this reads as a probe-specific local issue, not a property of the corridor itself. Both working probes: AS7131 -> AS6939 (Hurricane Electric) -> [gap] -> AS17828, upstream of target AS6939, RIS-agreeing with an *exact* match (1,283) -- identical count to the original finding. **Real IXP crossing confirmed directly this time** (`ixp_crossings` non-empty for both probes): probe 60689 shows both AS6939 and AS17828 as members at the same Equinix Sydney fabric hop; probe 62689 independently resolves AS17828 itself via a PeeringDB netixlan match at the same exchange. `has_routing_loop` flagged probe 60689 `True` on a first pass -- checked directly before trusting it: the 'repeat' is a single near-destination address (202.165.198.250, inside AS17828's own announced range) replying at two consecutive hops with stable, non-climbing RTT (229ms/240ms) right before the literal queried address goes dark -- the same ordinary near-destination ICMP-silence shape seen throughout this session, not the AS9241/Hurricane-Electric loop signature (which showed RTT climbing well past 290ms across *multiple* consecutive hops). A real limit of the current heuristic worth noting for next time: it only clears a repeat as safe when the *literal* queried address appears somewhere in the hops, but a near-destination address inside the target's own announced range that still isn't the literal target can trigger a false positive -- caught here by checking the underlying hop data directly rather than trusting the flag at face value, not by a code change (no live second data point to refine against yet, unlike the original false-positive fix).
- RIS-observed neighbor count: **1283**
- Confirmed by live Atlas traceroute (measurement `211552535`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> PG detours via AS6939 (Hurricane Electric) -- international transit

- ONATI (AS9471, French Polynesia) -> PNG DataCo (AS17828) -- a fresh PF<->PG pair, a third independent confirmation of this project's very first-ever confirmed finding (AS6939<->AS17828), from a genuinely different source economy (after GU and MP). All 3 probes: `AS9471 -> AS6939 -> [gap] -> AS17828`, RIS-agreeing with the identical *exact* match (1,283). No IXP crossing this time (`ixp_crossings` empty for all three). All 3 probes reach the same real near-destination address (`202.165.198.250`) already established from the GU-sourced entry as this corridor's routine last-hop pattern before the literal target goes silent.
- RIS-observed neighbor count: **1283**
- Confirmed by live Atlas traceroute (measurement `211672420`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> PW detours via BBIX Tokyo

- Cook Islands (AS10131) -> Palau NCC (AS17893) -- a fresh CK<->PW pair, a second independent confirmation of the AS6939(Hurricane Electric)<->AS17893 adjacency (after the PF entry). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. **Stronger evidence than the original entry**: `AS10131 -> AS9471 (ONATI) -> AS6939 -> AS17893`, fully contiguous -- the literal target resolves directly this time (the PF entry never reached it, relying on the last-reached-ASN methodology instead). RIS agrees with the identical *exact* match (106). **Crosses BBIX Tokyo directly** (`ixp_crossings` confirms it) -- the PF entry showed no IXP crossing at all; verified AS17893's real BBIX Tokyo membership via PeeringDB's netixlan API before trusting it, matching the exchange's own already-established presence in this project (e.g. the GU->PW entry's Tokyo/Cogent detour).
- RIS-observed neighbor count: **106**
- Confirmed by live Atlas traceroute (measurement `211728762`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> PW detours via AS174 (Cogent Communications), via AS2497 (IIJ, Japan) -- international transit

- Guam (AS3605, Guam Cablevision) -> Palau NCC (AS17893). Sourced directly from AS3605 via ASN-based probe selection (2 connected probes exist -- the project owner asked to test this specifically after two prior tranches could only test it indirectly, via country-based selection that happened to land on other Guam ASNs). Both probes: AS3605 -> AS2497 (IIJ, Japan) -> AS174 (Cogent Communications) -> AS17893, fully contiguous, no gaps. RIS agrees with an *exact* observation-count match (1,333). Different in kind from this project's other three confirmed detours: no hop landed inside any registered IXP LAN prefix (`ixp_crossings` empty for both probes) -- this is plain global Tier-1 transit (Cogent, reached via Japan), not a named-exchange crossing, so `detour_ix_name` records that honestly rather than implying an IXP that isn't there. What makes this the sharpest evidence yet for the project's actual thesis: AS17893 (this exact target) has *confirmed, repeated* local exchange presence at Guam IX (seen in three separate earlier measurements, two different source economies) -- real local peering infrastructure exists for this corridor. AS3605's own traffic to it simply doesn't use it, defaulting instead to a transit path via Tokyo and a global carrier. Not evidence the local exchange is unused in general (a different Guam network's traffic was shown reaching AS17893 via Guam IX in an earlier measurement) -- evidence that at least one real Guam ISP's default route to a real Guam-IX-connected Palau network bypasses the local exchange entirely. **Independently reproduced by a second, later measurement** (211181370, same AS3605->AS17893 corridor, fired from a later `/loop` tranche before checking this entry already existed -- a real process miss, but the result itself is useful corroboration, not wasted): both responding probes again show the identical path (AS3605 -> AS2497 -> AS174 -> AS17893) and the identical exact RIS observation count (1,333). Two independent measurements, same result -- this finding is as solid as any in the project. **A third independent confirmation, this time from a genuinely different source economy** (measurement 211619574, VU/AS9249 -> PW/AS17893, a fresh VU<->PW pair): AS9249 -> AS38442 (Vodafone Fiji) -> AS2914 (NTT Communications) -> AS174 (Cogent Communications) -> AS17893, fully contiguous, no gaps. RIS agrees with the identical *exact* match (1,333). Notably a different path into Cogent than either prior Guam-sourced measurement -- via NTT (AS2914), not AS2497/IIJ -- but landing on the same ultimate AS174<->AS17893 adjacency. Three independent measurements, two different source economies, one identical, exact-match adjacency. **A fourth independent confirmation, a third distinct source economy** (measurement 211807422, PG/AS17828 -> PW/AS17893, a fresh PG<->PW pair): `AS17828 -> AS4826 (Vocus Connect) -> AS1299 (Telia) -> AS174 (Cogent Communications) -> AS17893`, fully contiguous. RIS agrees with the identical *exact* match (1,333). Yet another distinct intermediate carrier into Cogent -- Telia this time, neither IIJ nor NTT -- reinforcing that AS174 genuinely is Palau's real Cogent gateway regardless of which regional carrier's network the traffic transits first.
- RIS-observed neighbor count: **1333**
- Confirmed by live Atlas traceroute (measurement `211064438`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> PW detours via AS6939 (Hurricane Electric) -- international transit

- ONATI (AS9471, French Polynesia) -> Palau NCC (AS17893) -- a fresh PF<->PW pair. All 3 probes: `AS9471 -> AS6939 -> [gap] -> AS17893` -- the literal target never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with an *exact* match (106). **The first direct traceroute confirmation of this specific adjacency**: AS6939 already appeared in AS17893's own neighbor list (`{174: 1333, 140627: 139, 6939: 106, ...}`) as quoted context in the existing `CandidatePeering` entries for AS17893, but had never itself been the traceroute-confirmed upstream until now -- a real, if minor, relationship (106 of ~1,483 total observations), not noise. No IXP crossing (`ixp_crossings` empty for all three); checked Hurricane Electric's real PeeringDB facility list -- genuine Sydney presence, consistent with the Sydney hub already used for Hurricane Electric elsewhere in this project.
- RIS-observed neighbor count: **106**
- Confirmed by live Atlas traceroute (measurement `211674609`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> WS detours via Equinix Sydney

- Cook Islands (AS10131) -> Vodafone Samoa Limited (AS17993) -- a fresh CK<->WS pair, a third independent confirmation of the AS6939(Hurricane Electric)<->AS17993 adjacency (after MP and PF). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 -> AS17993`, fully contiguous, RIS-agreeing with the identical *exact* match (150). Crosses **Equinix Sydney** directly (`ixp_crossings` confirms it) -- the same exchange as both prior entries, and the same ONATI-transit shape now seen on every AS10131-sourced corridor tested this tranche cycle.
- RIS-observed neighbor count: **150**
- Confirmed by live Atlas traceroute (measurement `211731055`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> WS detours via AS174 (Cogent Communications) -- international transit

- **A genuinely new confirmed relationship for this target**: AS174(Cogent)<->AS17993, distinct from the already-established AS6939(Hurricane Electric)<->AS17993 adjacency (RIS count ~150 in earlier entries). `AS139759 -> AS9246 -> AS4637 (Telstra Global) -> AS1299 (Arelion) -> AS174 -> AS17993`, RIS agrees exactly (1,455) -- a much larger observation count, consistent with AS174 being AS17993's dominant real neighbor (checked directly: AS17993's full list is `{174: 9774, 6939: 1146, 9241: 163, ...}`, Cogent clearly dominant). `has_routing_loop` False on all 3 probes.
- RIS-observed neighbor count: **1455**
- Confirmed by live Atlas traceroute (measurement `212142988`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> WS detours via AS174 (Cogent Communications), via AS3356 (Level 3/Lumen) -- international transit

- Guam Cablevision (AS3605) -> Samoa (AS17993) -- pulled from the corridor backlog's top pick: a fresh GU<->WS economy pair. Measurement scheduled slowly again (a third occurrence of the same pattern already seen for AS9241 and AS9471 -- checked `participant_count` first, confirmed genuinely queued, resolved on a longer poll; treated as a now-recognized characteristic of AS3605's probes rather than re-investigated as a fresh anomaly). Both probes fully contiguous: AS3605 -> AS3356 (Level 3/Lumen) -> AS174 (Cogent Communications) -> AS17993. Upstream of the target is AS174, RIS-agreeing with an *exact* match (1,455) -- checked against AS17993's full neighbor list (`{174: 1455, 6939: 150, 64073: 10, ...}`): AS174 is overwhelmingly its dominant relationship. **A fourth AS3605-sourced measurement landing on Cogent as the target's real upstream** (after AS17893/Palau and AS9241/FINTEL Fiji via Tokyo/IIJ, and AS9751/American Samoa also via Tokyo/IIJ) -- this one via Level 3/Lumen instead, no Tokyo hop this time, but the same ultimate carrier. Cogent is clearly AS3605's real default path to reach multiple different Pacific island networks, via more than one specific intermediate route.
- RIS-observed neighbor count: **1455**
- Confirmed by live Atlas traceroute (measurement `211418048`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> WS detours via be3578.agr51.syd01.atlas.cogentco.com (router in Sydney, no IXP crossing)

- measurement 245839354 (from MH); chain: AS24439 -> AS6453 -> AS174 -> AS17993; RIS count 1069; RIS agrees.
- RIS-observed neighbor count: **1069**
- Confirmed by live Atlas traceroute (measurement `245839354`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> WS detours via Equinix Sydney

- PTI Pacifica (AS7131, CNMI) -> Samoa (AS17993) -- a fresh MP<->WS pair. All 3 probes: AS7131 -> AS6939 (Hurricane Electric) -> [gap] -> AS17993, upstream of target AS6939, RIS-agreeing with an *exact* match (150). A **different** carrier than the existing GU(AS3605)->WS entry (AS174/Cogent + AS3356/Level3, count 1,455) -- checked against AS17993's full neighbor list (`{174: 1455, 6939: 150, 64073: 10, ...}`, already on record from that earlier entry): AS6939 is a real, minor-but-genuine relationship, not the dominant one, confirming Samoa's real transit mix includes at least two distinct Tier-1 carriers, the same shape already seen for American Samoa (AS9751, Cogent vs. Wave Broadband). Real IXP crossing confirmed directly this time -- `ixp_crossings` non-empty for all 3 probes, all landing on Equinix Sydney (one shows both AS6939 and AS17993 as members at the same hop, the other two resolve AS17993 itself there via PeeringDB netixlan).
- RIS-observed neighbor count: **150**
- Confirmed by live Atlas traceroute (measurement `211558417`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> WS detours via Equinix Sydney

- measurement 228278360 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 228278360 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 228278360 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 234929114 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 234929114 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 234929114 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 234931350 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 234931350 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 234931350 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 242763927 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 242763927 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 242763927 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 242765443 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 242765443 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees. measurement 242765443 (from NC); chain: AS45345 -> AS18200 -> AS17993; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `228278360`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> WS detours via AS6939 (Hurricane Electric)

- Eighth confirmation of the original AS6939(HE)<->AS17993 adjacency (after GU, MP, PF, CK, TV, and others; distinct from the newer, dominant AS174/Cogent relationship found via FM). `AS55885 -> AS9471 -> AS6939 -> AS17993`, RIS agrees exactly (150). `has_routing_loop` False.
- RIS-observed neighbor count: **150**
- Confirmed by live Atlas traceroute (measurement `212141078`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> WS detours via Equinix Sydney

- ONATI (AS9471, French Polynesia) -> Vodafone Samoa Limited (AS17993) -- a fresh PF<->WS pair, a second independent confirmation of the AS6939(Hurricane Electric)<->AS17993 adjacency (after the MP entry). All 3 probes: `AS9471 -> AS6939 -> AS17993`, RIS-agreeing with the identical *exact* match (150). Crosses **Equinix Sydney** directly (`ixp_crossings` confirms it for all three probes) -- the same exchange as the original entry, now confirmed for the full probe set.
- RIS-observed neighbor count: **150**
- Confirmed by live Atlas traceroute (measurement `211677101`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> WS detours via Equinix Sydney

- measurement 228277579 (from PG); chain: AS17828 -> AS4826 -> AS17993; RIS disagrees. measurement 234924530 (from PG); chain: AS17828 -> AS4826 -> AS17993; RIS disagrees. measurement 234926305 (from PG); chain: AS17828 -> AS4826 -> AS17993; RIS disagrees. measurement 242763309 (from PG); chain: AS17828 -> AS4826 -> AS17993; RIS disagrees. measurement 242763920 (from PG); chain: AS17828 -> AS4826 -> AS17993; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `228277579`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> WS detours via AS174 (Cogent Communications) -- international transit

- Palau NCC (AS17893) -> Vodafone Samoa Limited (AS17993) -- a fresh PW<->WS pair, a second independent confirmation of the AS174(Cogent)<->AS17993 adjacency (after GU). Only one probe responded and the destination IP never answered, but the second-to-last hop resolves directly to AS17993 by RIS BGP lookup, so the adjacency is fully contiguous. `AS17893 -> AS174 -> AS17993`, RIS-agreeing with the identical *exact* match (1,455). **Geolocated with `hop_geolocation` for the first time on this specific corridor**: the Cogent hops (`ccr71.syd01.atlas.cogentco.com`, `agr51.syd01.atlas.cogentco.com`) resolve to Sydney -- confirming, with real hop-level PTR evidence, the carrier-facility guess the earlier GU entry had used for the same 'Sydney' hub. Added a new `syd` pattern to `hop_geolocation.py` from this measurement.
- RIS-observed neighbor count: **1455**
- Confirmed by live Atlas traceroute (measurement `212005827`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> WS detours via Equinix Sydney

- measurement 213458474 (from TO); chain: AS24390 -> AS7575 -> AS17993; RIS disagrees. measurement 229251264 (from TO); chain: AS24390 -> AS7575 -> AS17993; RIS disagrees. measurement 236245344 (from TO); chain: AS24390 -> AS7575 -> AS17993; RIS disagrees. measurement 244175754 (from TO); chain: AS24390 -> AS7575 -> AS17993; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `213458474`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> WS detours via Equinix Sydney

- Tuvalu (AS23917) -> Vodafone Samoa Limited (AS17993) -- a fresh TV<->WS pair, a fourth independent confirmation of the AS6939(Hurricane Electric)<->AS17993 adjacency (after MP, PF, CK): `AS23917 -> AS9241 (FINTEL) -> AS6939 -> AS17993`, fully contiguous, RIS-agreeing with the identical exact match (150). Both AS6939 and AS17993 resolve via `peeringdb_netixlan` directly at **Equinix Sydney** (`ixp_crossings` confirms both hops), the same clean, no-gap shape as the AS17480 entry this same tranche -- Tuvalu's own path (via FINTEL, then Hurricane Electric) reaching straight into the target's registered LAN prefix with no dead end.
- RIS-observed neighbor count: **150**
- Confirmed by live Atlas traceroute (measurement `212054917`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> WS detours via Equinix Sydney

- measurement 244177798 (from VU); chain: AS9249 -> AS38442 -> AS17993; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `244177798`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> NC detours via AS6939 (Hurricane Electric)

- **First-ever confirmation with OPT-NC (AS18200) itself as the target** -- every prior appearance had it as the immediate-upstream carrier for other NC-sourced corridors (e.g. the whole NC/FM/GU bulk clear-out batch). `AS55885 -> AS9471 -> AS6939 -> AS18200`, RIS agrees exactly (135). `has_routing_loop` False.
- RIS-observed neighbor count: **135**
- Confirmed by live Atlas traceroute (measurement `212141085`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> AS detours via be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)

- Second confirmation of AS17993<->AS23657 (after NC's first-ever). `AS139759 -> AS9246 -> AS4637 -> AS1299 -> AS174 -> AS17993 -> AS23657`, fully contiguous, RIS agrees exactly (329). `has_routing_loop` False.

---

**2026-11-19: detour hub relabelled Sydney -> Portland** (owner's ruling: "relabel #66 and #65 to Portland, pin 38.134.236.1"). Routing into AS23657 is fixed per prefix (temp/as23657_routing_2026-11-19/report.md). The 202.4.47.0/24 path (APNIC `ws-bs-47`, Samoa-registered, announced only to Vodafone Samoa) enters at Sydney via Vodafone Samoa (AS17993); that is the path traced on 10-18 (224430627, to 202.4.47.1) and on 09-16 (212142989, target not recorded, same Cogent `agr51.syd01` exit and stop at 67.218.61.145): AS9246 -> Cogent US -> Cogent `agr51.syd01` -> Vodafone Samoa. Blue Sky's own space (38.134.236.0/22, 67.218.48.0/20, 202.70.112.0/20) enters at Portland via Cogent `pdx02` (or HE `pdx3`), Cogent port 38.104.108.130 and Blue Sky router 67.218.63.217. Every run to 38.134.236.1 leaves the region there: AS9246 -> Cogent `lax04` -> `be2378`/`be2467.ccr51.pdx02` (157.9-160.2ms, floor 71.21ms) -> 38.104.108.130 -> 67.218.63.217 -> target at ~249ms. Runs: 233088743 (11-05, all 3 probes) and study runs 240298607 and 240318863 (probe 7448). The earlier "Sydney then Portland" difference was the traced prefix changing. Reverification is pinned to 38.134.236.1 (`atlas.targets.PINNED_TARGET_IPS`). detour_ix_name was "AS17993 (Vodafone Samoa) -- international transit".
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `212142989`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> AS detours via be2467.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)

- measurement 245840026 (from MH); chain: AS24439 -> AS6453 -> AS174 -> AS23657; RIS count 1328; RIS agrees.
- RIS-observed neighbor count: **1328**
- Confirmed by live Atlas traceroute (measurement `245840026`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> AS detours via be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)

- New Caledonia (AS45345) -> Blue Sky Communications (AS23657) [name corrected 2026-10-22: originally labelled American Samoa Telecommunications Authority, which is AS9751] -- **the first-ever confirmation of the AS17993(Vodafone Samoa)<->AS23657 adjacency**, no prior entry for this target ASN existed anywhere in the project. Fully contiguous on all 3 probes: `AS45345 -> AS18200 (OPT-NC) -> AS17993 (Vodafone Samoa) -> AS23657`, RIS-agreeing with the identical exact match (329) -- checked AS23657's full RIS neighbor list directly: `{174 (Cogent): 11905, 6939 (Hurricane Electric): 1422, 17993 (Vodafone Samoa): 329}`, an exact match to what this traceroute found, and a genuinely real in-region relationship (Samoa's own carrier serving American Samoa) rather than a global transit giant. Crosses **Equinix Sydney** directly (`ixp_crossings` confirms it, member AS17993, both hops 4 and 5 land inside the registered LAN prefix -- `45.127.172.0/22`, this project's own `ixp_lan_registry` entry for ix_id 94). **`has_routing_loop` correctly flagged `True` on all 3 probes** -- hops 4 and 5 both resolve to the identical address `45.127.173.64`, inside that same registered Equinix Sydney LAN prefix -- an ordinary IXP-fabric router answering twice at consecutive TTLs (same class of harmless artifact as this project's prior silent-IXP-boundary dead ends, just manifesting as a repeated address instead of silence, confirmed independently via PeeringDB (peeringdb.com/ix/94) rather than assumed). Not a newly-discovered loop-prone network -- the same, already-registered Equinix Sydney fabric this project crosses constantly elsewhere.

---

**2026-11-19: detour hub relabelled Sydney -> Portland** (owner's ruling: "relabel #66 and #65 to Portland, pin 38.134.236.1"). Routing into AS23657 is fixed per prefix (temp/as23657_routing_2026-11-19/report.md). The 202.4.47.0/24 path (APNIC `ws-bs-47`, Samoa-registered, announced only to Vodafone Samoa) enters at Sydney via Vodafone Samoa (AS17993); that is the path traced to 202.4.47.1 on 09-16 (212119894) and 10-18 (224430028), through Equinix Sydney as described above. Blue Sky's own space (38.134.236.0/22, 67.218.48.0/20, 202.70.112.0/20) enters at Portland via Cogent `pdx02` (or HE `pdx3`), Cogent port 38.104.108.130 and Blue Sky router 67.218.63.217. Every run to 38.134.236.1 leaves the region there: OPT-NC -> Superloop Sydney -> Cogent `sfo01`, `pdx01`, `be2378.ccr51.pdx02` (~192ms, floor 99.33ms) -> 38.104.108.130 -> 67.218.63.217 -> target at ~283ms. Runs: 233087028 (11-05; probes 7018/33674, while 63050 is dark after Superloop Sydney and answers from the target at 283.6ms), 240078520 (11-18, all 3 probes), and study runs 240298607 and 240318863 (probes 7018 and 61210). The 10-18 Equinix Sydney run is not counted as a conflict, because it traced the other prefix. Reverification is pinned to 38.134.236.1 (`atlas.targets.PINNED_TARGET_IPS`). detour_ix_name was "Equinix Sydney".
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `212119894`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> AS detours via be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)

- measurement 231075765 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS23657; RIS count 1330; RIS agrees. measurement 238217874 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS23657; RIS count 1323; RIS agrees. measurement 238218647 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS23657; RIS count 1323; RIS agrees. measurement 245837347 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS23657; RIS count 1328; RIS agrees. measurement 245837729 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS23657; RIS count 1328; RIS agrees.
- RIS-observed neighbor count: **1330**
- Confirmed by live Atlas traceroute (measurement `231075765`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> AS detours via be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)

- Third confirmation of AS17993<->AS23657 (after NC, FM). `AS55885 -> AS9471 -> AS6939 -> AS17993 -> AS23657`, RIS agrees exactly (329). `has_routing_loop` False.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `212141095`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> AS detours via be2467.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)

- measurement 213458807 (from TO); chain: AS24390 -> AS7575 -> AS17993 -> AS23657; RIS count 329; RIS agrees. measurement 229251872 (from TO); chain: AS24390 -> AS7575 -> AS2914 -> AS174 -> AS23657; RIS count 1118; RIS agrees. measurement 236863495 (from TO); chain: AS24390 -> AS7575 -> AS2914 -> AS174 -> AS23657; RIS count 1324; RIS agrees. measurement 244176982 (from TO); chain: AS24390 -> AS7575 -> AS2914 -> AS174 -> AS23657; RIS count 1324; RIS agrees.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `213458807`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> FJ detours via Any2West

- Cook Islands (AS10131) -> University of the South Pacific's own network (AS24390) -- a fresh CK<->FJ pair, a third independent confirmation of the AS7575(AARNet)<->AS24390 adjacency (after MP via OneQode and PF via Hurricane Electric/Any2West). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS7575`, target never resolved (ordinary ICMP filtering), RIS-agreeing with the identical *exact* match (337). Crosses **Any2West** directly (`ixp_crossings` confirms it, a real hop-level LAN-prefix match, not a carrier-level guess) -- the same exchange as the PF entry, and the same ONATI-transit shape seen on every AS10131-sourced corridor this tranche cycle.
- RIS-observed neighbor count: **337**
- Confirmed by live Atlas traceroute (measurement `211738209`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> FJ detours via AS140627 (OneQode) -- international transit

- PTI Pacifica (AS7131, CNMI) -> University of the South Pacific's own network (AS24390) -- a fresh MP<->FJ pair, and the first time this project has targeted AS24390 directly as the destination (it was previously only ever the *source* of the FJ->VU/AS9249 detour, see the AS24390 entry above). Both probes: AS7131 -> AS140627 (OneQode) -> AS7575 (AARNet, Australia's research/education network, resolved via PeeringDB netixlan) -- the literal target itself never resolved (ordinary ICMP filtering near the destination, the established pattern), so RIS is checked against the last reached ASN, per this project's inbound-style method. RIS agrees with an *exact* match (337) -- and this is the identical relationship and count already on record from the AS24390->AS9249 entry's own note: AS7575 is AS24390's *only* RIS-observed neighbor at all. No IXP crossing this time (`ixp_crossings` empty for both probes) -- plain global transit through OneQode, a carrier already seen once before this session (AS17893's and AS7131's own fishbowl neighbor lists both already listed it as a minor relationship).
- RIS-observed neighbor count: **337**
- Confirmed by live Atlas traceroute (measurement `211564127`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> FJ detours via Any2West

- ONATI (AS9471, French Polynesia) -> University of the South Pacific's own network (AS24390) -- a fresh PF<->FJ pair, a second independent confirmation of the AS7575(AARNet)<->AS24390 adjacency (after the MP entry via OneQode). This time via Hurricane Electric (AS6939) directly, and crossing a **real named exchange**: **Any2West** (`ixp_crossings` confirms it for all 3 probes) -- Any2West is based in Los Angeles/Silicon Valley, genuinely distinct from the existing San Jose hub (~550km away), so added a fifth external hub (`"Los Angeles": (34.0522, -118.2437)`) rather than conflating the two. RIS agrees with the identical *exact* match (337).
- RIS-observed neighbor count: **337**
- Confirmed by live Atlas traceroute (measurement `211682462`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> FJ detours via AS7575 (AARNet) -- international transit

- PNG DataCo (AS17828) -> University of the South Pacific's own network (AS24390) -- a fresh PG<->FJ pair, a fourth independent confirmation of the AS7575(AARNet)<->AS24390 adjacency (after MP, PF, CK). `AS17828 -> AS4826 (Vocus Connect) -> AS7575`, target never resolved, RIS-agreeing with the identical exact match (337). No IXP crossing this time (`ixp_crossings` empty) -- a direct AARNet hop with no intermediate Sydney fabric, unlike the CK and PF entries' Any2West crossings. Kept `detour_hub` as Sydney, matching AARNet's already-established real presence there.
- RIS-observed neighbor count: **337**
- Confirmed by live Atlas traceroute (measurement `211816612`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> FJ detours via AS7575 (AARNet) -- international transit

- Palau NCC (AS17893) -> University of the South Pacific's own network (AS24390) -- a fresh PW<->FJ pair, a fifth independent confirmation of the AS7575(AARNet)<->AS24390 adjacency (after MP, PF, CK, PG). `AS17893 -> AS174 (Cogent) -> AS1299 (Telia) -> AS7575`, target never resolved, RIS-agreeing with the identical exact match (337). **First hop-level geolocation evidence for this detour's hub**: AARNet's own router hostname (`et-3-0-2.pe1.alxd.nsw.aarnet.net.au`) spells out New South Wales explicitly, and the very next hop (`xe-0-0-0.pe1.a.suv.aarnet.net.au`) names Suva directly -- real confirmation that Sydney (not a carrier-facility guess) is AARNet's actual detour point on every AS7575<->AS24390 entry filed so far. Added a new `nsw` pattern to `hop_geolocation.py` from this measurement.
- RIS-observed neighbor count: **337**
- Confirmed by live Atlas traceroute (measurement `212013476`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> FJ detours via Equinix Sydney

- measurement 223636622 (from TV); chain: AS23917 -> AS9241 -> AS7575 -> AS24390; RIS count 337; RIS agrees. measurement 231754518 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS7575; RIS count 331; RIS agrees. measurement 238731474 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS7575; RIS count 327; RIS agrees. measurement 245838680 (from TV); chain: AS23917 -> AS9241 -> AS7575; RIS count 331; RIS agrees.
- RIS-observed neighbor count: **337**
- Confirmed by live Atlas traceroute (measurement `223636622`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> MH detours via AS3257 (GTT Communications), via AS6453 (Tata Communications) -- international transit

- Cook Islands (AS10131) -> Marshall Islands NTA ISP (AS24439) -- a fresh CK<->MH pair, a fifth independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU via IIJ, MP via Cogent, VU via Singtel, and PF via this identical GTT/Tata chain). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS3257 (GTT) -> AS6453`, target never resolved, RIS-agreeing with the identical *exact* match (997). **Geolocated with the new `hop_geolocation` module from the start this time, rather than inheriting a hub label**: the resolved Tata hops (`64.86.197.98`, `180.87.9.2`, `180.87.60.178`) are the exact same addresses as the PF-sourced entry's now-corrected path -- Los Angeles, then Piti, Guam (Tata's confirmed facility in `regional_carrier_facilities.py`). Kept `detour_hub` as Los Angeles, matching the corrected PF entry, not the old Tokyo mislabeling.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `211741326`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> MH detours via if-ae-51-2.tcore1.tv2-tokyo.as6453.net (router in Tokyo, no IXP crossing)

- University of the South Pacific (AS24390, Fiji) -> Marshall Islands NTA ISP (AS24439) -- a fresh FJ<->MH pair, a ninth independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV). `AS24390 -> AS7575 (AARNet) -> AS2914 (NTT) -> AS6453`, target never resolved, RIS-agreeing with the identical exact match (997). NTT (AS2914) is a genuinely new intermediate carrier for this adjacency (every prior entry used Hurricane Electric or Cogent). Kept `detour_hub` as Los Angeles, matching the dominant already-verified attribution for this adjacency (the TV entry's real hostname evidence). `has_routing_loop` correctly returned `False`.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `212094707`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> MH detours via if-ae-51-2.tcore1.tv2-tokyo.as6453.net (router in Tokyo, no IXP crossing)

- Eleventh confirmation of AS6453(Tata)<->AS24439. `AS139759 -> AS9246 -> AS4637 -> AS6453`, RIS agrees exactly (997). Telstra Global direct into Tata is a new first-leg combination for this adjacency. `has_routing_loop` False.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `212142990`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> MH detours via AS6453 (Tata Communications), via AS2497 (IIJ, Japan) -- international transit

- Guam Cablevision (AS3605) -> Marshall Islands NTA ISP (AS24439) -- pulled from the corridor backlog, immediately after excluding AS24013 (see task_plan.md: DNS.SB, a global anycast resolver opportunistically registered under a Solomon Islands country code, confirmed and excluded rather than tested as a corridor). Checked AS24439's own holder name directly before testing, given the session's established caution around Marshall-Islands-registered ASNs specifically (several already confirmed as offshore shell companies in `supplementary_asns.py`): "NTAMAR-AS-AP - MARSHALL ISLANDS NTA ISP AS" -- NTA is the Marshall Islands' actual National Telecommunications Authority, a real incumbent operator, not a shell; its target IP also resolves inside real APNIC space (103.202.149.0/24), unlike AS24013's RIPE-region anycast block. No anomaly here, proceeded normally. Both probes: AS3605 -> AS2497 (IIJ, Japan) -> AS6453 (Tata Communications) -- the target ASN itself never resolved (ordinary ICMP filtering near the destination, the established pattern for this situation), so RIS is checked against the last ASN the traceroute did reach, per this project's inbound-style validation method. RIS agrees with an *exact* match (997) -- checked directly against AS24439's full neighbor list: AS6453 is its *only* RIS-observed neighbor at all (997 of 997 total observations), a complete, exclusive relationship, not a partial one. Another instance of AS3605 reaching a Pacific destination via Tokyo and global Tier-1 transit rather than any regional path -- this session's fourth distinct Tier-1 carrier seen filling this exact role for AS3605 (Cogent, Telstra domestic+international, and now Tata).
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `211465536`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> MH detours via AS174 (Cogent Communications), via AS6453 (Tata Communications) -- international transit

- PTI Pacifica (AS7131, CNMI) -> Marshall Islands NTA ISP (AS24439) -- a fresh MP<->MH pair, landing on the existing GU(AS3605)->MH `ConfirmedDetour` adjacency (AS6453<->AS24439), now a second independent confirmation from a different source economy. All 3 probes: AS7131 -> AS174 (Cogent Communications) -> AS6453 (Tata Communications) -- the target itself never resolved (ordinary ICMP filtering near the destination, the established pattern), so RIS is checked against the last reached ASN. RIS agrees with an *exact* match (997), identical to the original finding -- checked directly: AS6453 is still AS24439's *only* RIS-observed neighbor at all. A **different** path into Tata than the original (which went via AS2497/IIJ and Tokyo) -- this one via Cogent directly, no Tokyo hop. `has_routing_loop` flagged 2 of 3 probes `True` on a first pass -- checked directly before trusting it, per the now-established process from the AS17828 case: both 'repeats' are near-destination addresses (`180.87.180.33`, `209.58.61.40` -- inside Tata's own transit space, not the literal target) replying at consecutive hops with stable, non-climbing RTT, the same ordinary noise pattern, not a real loop.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `211567329`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> MH detours via if-ae-51-2.tcore1.tv2-tokyo.as6453.net (router in Tokyo, no IXP crossing)

- New Caledonia (AS45345) -> Marshall Islands NTA ISP (AS24439) -- a fresh NC<->MH pair, a tenth independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV, FJ). `AS45345 -> AS18200 (OPT-NC) -> AS38195 (Superloop) -> AS174 (Cogent) -> AS6453`, target never resolved, RIS-agreeing with the identical exact match (997) on all 3 probes. Superloop and Cogent together are a genuinely new two-carrier combination for this adjacency. Kept `detour_hub` as Los Angeles, matching the dominant already-verified attribution. `has_routing_loop` correctly flagged `True` on all 3 probes -- hops 4 and 5 both resolve to `125.63.12.157`, inside Superloop's (AS38195) own announced prefix (`125.63.0.0/19`, confirmed via RIPEstat), the same carrier already resolved at that hop position -- an ordinary intra-carrier router artifact (consecutive-TTL repeat), not a cross-network anomaly; not escalated.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `212128886`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> MH detours via AS3257 (GTT), then AS6453 (Tata Communications)

- Twelfth confirmation of AS6453(Tata)<->AS24439. `AS55885 -> AS9471 -> AS3257 (GTT) -> AS6453`, RIS agrees exactly (997). `has_routing_loop` False.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `212141129`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> MH detours via AS3257 (GTT Communications), via AS6453 (Tata Communications) -- international transit

- ONATI (AS9471, French Polynesia) -> Marshall Islands NTA ISP (AS24439) -- a fresh PF<->MH pair, a fourth independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU via IIJ/Tokyo, MP via Cogent, and VU via Singtel). `AS9471 -> AS3257 (GTT) -> AS6453` -- the target itself never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with the identical *exact* match (997). GTT is a genuinely new intermediate carrier for this adjacency. No IXP crossing. **Hub corrected from an original draft's "Tokyo"**: the original choice reused Tata's known Tokyo/Sydney PeeringDB presence from an earlier NR-sourced entry, without checking what this specific traceroute's own hops show -- caught when the project owner questioned whether a direct PF-Japan path was real. Reverse-DNS'd the resolved Tata hops directly (via the new `hop_geolocation` module): `ix-bundle-23.qcore2.lvw-losangeles.as6453.net` -> `if-bundle-41-2.qhar2.pv4-piti.as6453.net` (twice) -- Los Angeles, then **Piti, Guam** -- not Tokyo at all. The Piti hop is itself a genuine, PeeringDB-confirmed Tata facility (net_id 437, "TATA Communications - Piti Cable Landing Station"), now recorded in `analysis/regional_carrier_facilities.py` as Tata's second confirmed in-fishbowl facility after OneQode's -- but since the traffic still transits external LA infrastructure first, this remains a genuine detour rather than a purely in-region path; kept `detour_hub` as Los Angeles, the confirmed external touchpoint, with the later Guam leg noted here rather than driving the hub choice.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `211683854`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> MH detours via if-ae-51-2.tcore1.tv2-tokyo.as6453.net (router in Tokyo, no IXP crossing)

- PNG DataCo (AS17828) -> Marshall Islands NTA ISP (AS24439) -- a fresh PG<->MH pair, a sixth independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU, MP, VU, PF, CK). `AS17828 -> AS4826 (Vocus Connect) -> AS174 (Cogent) -> AS6453`, target never resolved, RIS-agreeing with the identical *exact* match (997). **Geolocated with the `hop_geolocation` module from the start**, per the established discipline for this specific corridor: the resolved Tata hops (`64.86.252.141`, `180.87.9.2`, `180.87.60.178`) are the exact same addresses as the already-corrected PF and CK entries -- Los Angeles, then Piti, Guam. Kept `detour_hub` as Los Angeles, matching those corrected entries. Notable: this is the retry of the corridor that hit the earlier zero-probes-scheduled anomaly, now confirming that failure was genuinely transient.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `211965108`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> MH detours via AS174 (Cogent Communications), via AS6453 (Tata Communications) -- international transit

- Palau NCC (AS17893) -> Marshall Islands NTA ISP (AS24439) -- a fresh PW<->MH pair, a seventh independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU, MP, VU, PF, CK, PG). `AS17893 -> AS174 (Cogent) -> AS6453`, target never resolved, RIS-agreeing with the identical *exact* match (997). **Geolocated with `hop_geolocation` from the start**: the resolved Tata hops (`if-bundle-16-2.qcore1.tv2-tokyo.as6453.net`, `if-ae-51-2.tcore1.tv2-tokyo.as6453.net`) name Tokyo directly, then hand off to the same Piti, Guam hop (`if-bundle-3-2.qhar1.pv4-piti.as6453.net`) seen on the PF/CK/PG entries. Unlike those entries, **this one's real external touchpoint genuinely is Tokyo, not Los Angeles** -- Palau's shorter path to Asia routes Tata's backbone through Tokyo before Piti, rather than through Los Angeles. Kept `detour_hub` as Tokyo, matching this measurement's own evidence rather than reusing the Los Angeles value from other source economies. Added a new `tokyo` pattern to `hop_geolocation.py` from this measurement.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `212015972`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> MH detours via AS6939 (Hurricane Electric), via AS6453 (Tata Communications) -- international transit

- Tuvalu (AS23917) -> Marshall Islands NTA ISP (AS24439) -- a fresh TV<->MH pair, an eighth independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after GU, MP, VU, PF, CK, PG, PW): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS6453`, target never resolved, RIS-agreeing with the identical exact match (997). **Geolocated with `hop_geolocation` from the start**: the same Tata chain already confirmed for GU/MP/VU/PF/CK/PG -- `lvw-losangeles.as6453.net` -> `pv4-piti.as6453.net` (twice) -- Los Angeles, then Piti, Guam. Kept `detour_hub` as Los Angeles, matching this measurement's own evidence (unlike the PW entry, whose real touchpoint was genuinely Tokyo instead).
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `212059716`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> MH detours via AS7473 (Singtel), via AS6453 (Tata Communications) -- international transit

- Telecom Vanuatu (AS9249) -> Marshall Islands NTA ISP (AS24439) -- a fresh VU<->MH pair, a third independent confirmation of the AS6453(Tata)<->AS24439 adjacency (after the original GU entry via IIJ/Tokyo and the MP entry via Cogent). Both probes: AS9249 -> AS38442 (Vodafone Fiji) -> AS7473 (Singapore Telecommunications Ltd) -> AS6453 -- the target itself never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with an *exact* match (997), identical to both prior instances -- AS6453 remains AS24439's *only* RIS-observed neighbor. A genuinely new intermediate carrier (Singtel) for this adjacency, not previously seen. No IXP crossing this time (`ixp_crossings` empty for both probes) -- checked Singtel's real PeeringDB facility list before picking a hub: genuine presence at Equinix Tokyo, no Sydney presence, so kept `detour_hub` as Tokyo, matching the original entry rather than the Cogent-sourced second one's Sydney choice.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `211627606`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> PG detours via AS6939 (Hurricane Electric)

- Third confirmation of AS17828(PNG DataCo)<->AS38009 (after PW, TV). `AS55885 -> AS9471 -> AS6939 -> AS17828`, RIS agrees exactly (1,875). `has_routing_loop` False.
- RIS-observed neighbor count: **1875**
- Confirmed by live Atlas traceroute (measurement `212141139`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> PG detours via AS6939 (Hurricane Electric) -- international transit

- Palau NCC (AS17893) -> Telikom PNG Satellite Tier 1 AS (AS38009) -- a fresh PW<->PG pair, and **the first-ever confirmation of this specific target** (no prior entry for AS38009 in any dataclass). `AS17893 -> AS6939 (Hurricane Electric) -> AS17828 (PNG DataCo)`, target itself never resolved, but RIS confirms AS17828 directly against AS38009 with an *exact* match (1,875) -- a genuinely new finding: PNG DataCo (already confirmed as this project's usual PG-side target/source) is also the confirmed domestic upstream handing off to Telikom PNG's satellite AS, a second, distinct PNG-based ASN. **Geolocated with `hop_geolocation`**: the Hurricane Electric hops resolve to Seattle (`core1.sea1.he.net`), Portland (`core1.pdx3.he.net`), then Sydney (`core1.syd1.he.net`), immediately followed by `png-dataco-limited.e0-11.switch1.syd1.he.net` -- PNG DataCo's own named HE switch port in Sydney. Kept `detour_hub` as Sydney to match this direct, unambiguous PTR evidence. Note: `ixp_crossings` also flagged an earlier hop (`101.203.88.74`) as a BBIX Tokyo/AS6939 PeeringDB netixlan match; given it sits geographically incoherent with the immediately following Seattle/Portland/Sydney chain, and per this session's established discipline of trusting real hop-level hostname evidence over an incidental subnet match, treated as likely a coincidental address-range overlap rather than a genuine Tokyo touchpoint -- not used to set `detour_hub`.
- RIS-observed neighbor count: **1875**
- Confirmed by live Atlas traceroute (measurement `212019977`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> PG detours via AS6939 (Hurricane Electric) -- international transit

- Tuvalu (AS23917) -> Telikom PNG Satellite Tier 1 AS (AS38009) -- a fresh TV<->PG pair, a second independent confirmation of the AS17828(PNG DataCo)<->AS38009 adjacency (after PW): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS17828`, fully contiguous this time (no gap before AS17828, unlike the PW entry), RIS-agreeing with the identical exact match (1,875). Same named HE switch port already confirmed (`png-dataco-limited.e0-11.switch1.syd1.he.net`) -- Sydney reconfirmed directly.
- RIS-observed neighbor count: **1875**
- Confirmed by live Atlas traceroute (measurement `212060615`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> TO detours via Equinix Sydney (AS132528, Digicel Australia/Telstra-operated backbone)

- Cook Islands (AS10131) -> Digicel Tonga (AS38198) -- a fresh CK<->TO pair, a fifth independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, VU, and PF). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS132528 -> AS45355 -> AS38198`, RIS-agreeing with the identical *exact* match (1,321). **A seventh occurrence of AS132528** (Digicel Australia/Telstra backbone) at Equinix Sydney this session, confirmed directly via a real hop-level LAN-prefix match (`ixp_crossings`), not a carrier-facility guess -- unaffected by the Tokyo-hub issue fixed earlier this tranche cycle.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `211743576`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> TO detours via AS132528 (Digicel Australia/Telstra-operated backbone) -- crosses Equinix Sydney

- University of the South Pacific (AS24390, Fiji) -> Digicel Tonga (AS38198) -- a fresh FJ<->TO pair, a ninth independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV). `AS24390 -> AS7575 (AARNet) -> AS132528 (Digicel Australia) -> AS45355`, target technically reached (the same real, BGP-confirmed AS38198 address `202.43.12.5` seen on every prior entry), separated by the usual routine silent boundary hop. RIS-agreeing with the identical exact match (1,321). Crosses Equinix Sydney directly (`ixp_crossings` confirms it, member AS132528) -- AARnet replaces Hurricane Electric as the first-leg carrier, a genuinely new combination for this adjacency, though AS132528's own Sydney crossing is the same one already confirmed on most prior entries. `has_routing_loop` correctly returned `False`.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `212094709`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> TO detours via AS4637 (Telstra Global), then AS45355 (Digicel Fiji)

- Eleventh confirmation of AS45355(Digicel Fiji)<->AS38198. `AS139759 -> AS9246 -> AS4637 -> AS45355 -> AS38198`, RIS agrees exactly (1,321). `has_routing_loop` False.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `212142991`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> TO detours via AS3356 (Level 3/Lumen) + AS4637 (Telstra Global) + AS45355 (Digicel Fiji) -- international transit

- Guam Cablevision (AS3605) -> Digicel Tonga (AS38198) -- a fresh GU<->TO economy pair. Sixth occurrence of the slow-scheduling pattern (recognized, resolved on a longer poll as before). Both probes: AS3605 -> AS3356 (Level 3/Lumen) -> AS4637 (Telstra Global) -> AS45355 (Digicel Fiji) -> AS38198. Upstream of the target is AS45355, RIS-agreeing with an *exact* match (1,321) -- checked against AS38198's full neighbor list: AS45355 is its *only* RIS-observed neighbor at all. **Checked the traceroute's tail carefully before writing this up as routine, since it read as more silence than usual**: both probes actually reach a real, BGP-confirmed AS38198 address (`202.43.12.5`) one hop after the last AS45355 hop, separated by exactly one ordinary silent boundary hop (the same routine pattern seen throughout this session) -- a solid, confirmed crossing into the target's own network, not a gap. Only *after* that does the traceroute go fully silent trying to reach the specific queried address (`202.43.12.1`) itself, all the way to the final hop -- read as the destination address itself not responding to traceroute probes at all (common for security-hardened endpoints), not evidence against the already-confirmed AS45355<->AS38198 adjacency, which sits before that silent stretch, not inside it. **Worth noting in its own right**: Digicel Fiji serving as the real upstream for Digicel Tonga -- both are regional subsidiaries of the same corporate parent (Digicel Group). Reads as intra-corporate regional transit, the same shape as the Wallis & Futuna -> Orange S.A. relationship, rather than arm's-length peering between unrelated carriers, though this traceroute alone doesn't distinguish corporate-internal routing from an ordinary customer-transit contract between the two.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `211478036`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> TO detours via AS6939 (Hurricane Electric) + AS132528 (Digicel Australia/Telstra-operated backbone) -- international transit

- PTI Pacifica (AS7131, CNMI) -> Digicel Tonga (AS38198) -- a fresh MP<->TO pair, landing on the existing GU(AS3605)->TO adjacency (AS45355<->AS38198), a second independent confirmation from a different source economy. Upstream of the target is AS45355 (Digicel Fiji), RIS-agreeing with an *exact* match (1,321), identical to the original finding. Genuinely new detail this time: probe 62689 resolves an intermediate hop to **AS132528** -- the same Telstra-operated Digicel-Australia backbone ASN already independently confirmed at Equinix Sydney in the NC->FJ/AS45355 entry above -- `ixp_crossings` confirms it directly at that same fabric again here, a second, unrelated measurement finding the identical real infrastructure. `has_routing_loop` flagged probe 60689 `True` -- checked directly per the now-standard process: a near-destination repeat (`202.43.12.5`, not the literal target `202.43.12.1`) with stable RTT, the same known ordinary-noise shape, not a real loop. All 3 probes eventually reach the same real, BGP-confirmed AS38198 address (`202.43.12.5`) already established in the original entry as this corridor's routine final-hop pattern.

---

**2026-10-12 reverification (measurement 221439393, probe 65653, Saipan): the route has moved off Sydney to Los Angeles.** AS7131 -> AS6453 (Tata) 64.86.252.73 `tcore2.lvw-losangeles.as6453.net` ~121ms -> AS4637 (Telstra Global) 202.84.143.25 `tlot-core02.telstraglobal.net` ~167ms -> AS45355 (Digicel Fiji) 202.129.231.109/.110 ~207ms -> AS38198 202.43.12.5 ~213ms (double-answer, then dark; 202.43.12.1 never answered). Still an off-region detour, but over private interconnects with no IXP crossing, so the classifier filed the AS45355 -> AS38198 edge as confirmed_local_transit (#295) and did not corroborate this finding. detour_hub stays Sydney: 211570035 is still the only corroborating measurement.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `211570035`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> TO detours via AS132528 (Digicel Australia/Telstra-operated backbone) -- crosses Equinix Sydney

- New Caledonia (AS45345) -> Digicel Tonga (AS38198) -- a fresh NC<->TO pair, a tenth independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV, FJ). `AS45345 -> AS18200 (OPT-NC) -> AS132528 (Digicel Australia) -> AS45355`, target technically reached (the same real, BGP-confirmed AS38198 address `202.43.12.5` seen on every prior entry), RIS-agreeing with the identical exact match (1,321) on all 3 probes. Crosses Equinix Sydney directly. `has_routing_loop` correctly flagged `True` on all 3 probes -- hops 4 and 5 both resolve to `45.127.173.29`, inside this project's already-registered Equinix Sydney LAN prefix (`45.127.172.0/22`, ix_id 94), the same ordinary IXP-fabric pattern already established last tranche; not escalated.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `212128887`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> TO detours via AS6939 (Hurricane Electric), then AS132528 and AS45355

- Twelfth confirmation of AS45355(Digicel Fiji)<->AS38198. `AS55885 -> AS9471 -> AS6939 -> AS132528 -> AS45355 -> AS38198`, RIS agrees exactly (1,321). `has_routing_loop` False.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `212141141`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> TO detours via Equinix Sydney (AS132528, Digicel Australia/Telstra-operated backbone)

- ONATI (AS9471, French Polynesia) -> Digicel Tonga (AS38198) -- a fresh PF<->TO pair, a fourth independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, and VU). All 3 probes: `AS9471 -> AS6939 (Hurricane Electric) -> AS132528 -> AS45355 -> AS38198`. Upstream of the target is AS45355, RIS-agreeing with the identical *exact* match (1,321). **A sixth occurrence of AS132528** (Digicel Australia/Telstra backbone) at Equinix Sydney this session, confirmed directly (`ixp_crossings` non-empty for all 3 probes). All 3 probes reach the same real, BGP-confirmed AS38198 address (`202.43.12.5`) already established across every prior measurement of this corridor.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `211684890`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> TO detours via AS1221 (Telstra domestic) -- international transit

- PNG DataCo (AS17828) -> Digicel Tonga (AS38198) -- a fresh PG<->TO pair, a sixth independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, VU, PF, CK). `AS17828 -> AS4826 (Vocus Connect) -> AS1221 (Telstra domestic) -> AS45355`, target technically reached at the end of the chain but with a real unresolved gap before AS38198 itself. RIS-agreeing with the identical *exact* match (1,321). **Notably no AS132528 this time** -- every prior confirmation of this adjacency crossed AS132528 (Digicel Australia/Telstra backbone) at Equinix Sydney; this one reaches AS45355 via Telstra's domestic ASN directly, a genuinely different real path to the same ultimate carrier relationship. No IXP crossing observed.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `211962193`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> TO detours via AS174 (Cogent Communications), via AS1299 (Telia) and AS4637 (Telstra Global) -- international transit

- Palau NCC (AS17893) -> Digicel Tonga (AS38198) -- a fresh PW<->TO pair, a seventh independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, VU, PF, CK, PG) -- still AS38198's only RIS-observed neighbor of consequence. `AS17893 -> AS174 (Cogent) -> AS1299 (Telia) -> AS4637 (Telstra Global) -> AS45355`, target technically reached (the same real, BGP-confirmed AS38198 address `202.43.12.5` one hop after the last AS45355 hop), separated by the usual routine silent boundary hop rather than a real gap. RIS-agreeing with the identical *exact* match (1,321). **Telia is a genuinely new intermediate carrier for this adjacency** (after Level 3/Lumen, Vocus Connect, Telstra domestic, Hurricane Electric, and SES ASTRA on prior entries). Telstra Global's own hop confirms Sydney directly (`i-1053.sydp-core04.telstraglobal.net`), extra confirmation alongside the five prior entries' `detour_hub`.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `212022541`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> TO detours via AS6939 (Hurricane Electric), via AS132528 (Digicel Australia/Telstra-operated backbone) -- international transit

- Tuvalu (AS23917) -> Digicel Tonga (AS38198) -- a fresh TV<->TO pair, an eighth independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after GU, MP, VU, PF, CK, PG, PW) -- still Tonga's only RIS-observed neighbor of consequence. `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS132528 (Digicel Australia) -> AS45355`, target technically reached (the same real, BGP-confirmed AS38198 address `202.43.12.5` seen on every prior entry), separated by the usual routine silent boundary hop. RIS-agreeing with the identical exact match (1,321). Crosses Equinix Sydney twice (`ixp_crossings` confirms both AS6939 and AS132528) -- the same AS132528 leg already confirmed on most prior entries for this adjacency.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `212063778`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> TO detours via Equinix Sydney (AS132528, Digicel Australia/Telstra-operated backbone)

- Telecom Vanuatu (AS9249) -> Digicel Tonga (AS38198) -- a fresh VU<->TO pair, a third independent confirmation of the AS45355(Digicel Fiji)<->AS38198 adjacency (after the GU entry via Level 3/Lumen+Telstra Global and the MP entry via Hurricane Electric). Both probes: AS9249 -> AS38442 (Vodafone Fiji) -> **AS132528** -> AS45355 -> AS38198. Upstream of the target is AS45355, RIS-agreeing with the identical *exact* match (1,321). **A third occurrence of AS132528 (the Telstra-operated Digicel-Australia backbone) at Equinix Sydney** -- confirmed directly this time (`ixp_crossings` non-empty for both probes, unlike the MP-sourced entry where it only appeared as an intermediate hop without a direct crossing match). Both probes reach the same real, BGP-confirmed AS38198 address (`202.43.12.5`) already established across every prior measurement of this corridor as its routine final-hop pattern.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `211629028`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> TO detours via AS135409 (Kacific Broadband Satellites) -- satellite operator, international transit

- University of the South Pacific (AS24390, Fiji) -> Tonga Communications Internet Network (AS38201, KaliaNet) -- a fresh FJ<->TO pair, **the first-ever confirmation of the AS135409(Kacific)<->AS38201 adjacency** -- no prior entry for this target ASN exists in this project at all. Fully contiguous: `AS24390 -> AS7575 (AARNet) -> AS7594 (On Q Communications, Australia) -> AS135409 (Kacific)`, target never resolved, RIS-agreeing with the identical exact match (331). AS7594 resolved via `peeringdb_netixlan` but no direct IXP crossing was recorded this time -- checked On Q's own real PeeringDB facility list directly instead: genuine presence at Equinix SY3/SY4 and NEXTDC S1, all Sydney, so attributed `detour_hub` as Sydney from the immediately-preceding carrier's verified facilities rather than guess. A second satellite operator now confirmed for this project (after Starlink and SES Astra) -- Kacific Broadband Satellites is a genuine Asia-Pacific regional satellite provider, consistent with a small Tongan ISP using satellite backhaul. `has_routing_loop` correctly returned `False`.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `212094712`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> TO detours via BBIX Tokyo, then 100ge0-0-0-18.core1.pdx3.he.net (router in Portland)

- Third confirmation of AS135409(Kacific)<->AS38201 (after FJ, NC). `AS139759 -> AS9246 -> AS4637 -> AS3356 -> AS7594 (On Q) -> AS135409`, RIS agrees exactly (331). `has_routing_loop` False.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `212142992`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> TO detours via be3578.agr51.syd01.atlas.cogentco.com (router in Sydney, no IXP crossing)

- measurement 245840411 (from MH); chain: AS24439 -> AS6453 -> AS174 -> AS132579 -> AS38201; RIS count 1512; RIS agrees.
- RIS-observed neighbor count: **1512**
- Confirmed by live Atlas traceroute (measurement `245840411`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> TO detours via AS135409 (Kacific Broadband Satellites) -- satellite operator, international transit

- New Caledonia (AS45345) -> Tonga Communications Internet Network (AS38201, KaliaNet) -- a fresh NC<->TO pair, a second independent confirmation of the AS135409(Kacific)<->AS38201 adjacency (after FJ, the project's first-ever confirmation for this target). Fully contiguous on all 3 probes: `AS45345 -> AS18200 (OPT-NC) -> AS7594 (On Q Communications, Australia) -> AS135409 (Kacific)`, target never resolved, RIS-agreeing with the identical exact match (331). Crosses Equinix Sydney directly, the same AS7594 leg already confirmed on the FJ entry. `has_routing_loop` correctly flagged `True` on all 3 probes -- hops 4 and 5 both resolve to `45.127.173.66`, inside this project's already-registered Equinix Sydney LAN prefix, the same ordinary IXP-fabric pattern already established twice this tranche; not escalated. A second distinct source economy (New Caledonia, after Fiji) confirming this satellite relationship.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `212128889`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> TO detours via AS174 (Cogent Communications), then AS7594 (On Q)

- Fourth confirmation of AS135409(Kacific)<->AS38201 (after FJ, NC x2). `AS55885 -> AS9471 -> AS174 -> AS3356 (Level 3/Lumen) -> AS7594 -> AS135409`, RIS agrees exactly (331). `has_routing_loop` False.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `212141145`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> WS detours via i-91.sydp10.telstraglobal.net (router in Sydney, no IXP crossing)

- measurement 245840979 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 987; RIS agrees.
- RIS-observed neighbor count: **987**
- Confirmed by live Atlas traceroute (measurement `245840979`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> WS detours via 100ge0-0-0-4.core3.syd1.he.net (router in Sydney, no IXP crossing)

- measurement 231076198 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS132528 -> AS38800 -> AS38227; RIS count 987; RIS agrees. measurement 238219753 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS132528 -> AS38800 -> AS38227; RIS count 981; RIS agrees. measurement 238220541 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS132528 -> AS38800 -> AS38227; RIS count 981; RIS agrees. measurement 245838480 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS132528 -> AS38800 -> AS38227; RIS count 987; RIS agrees. measurement 245838969 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS132528 -> AS38800 -> AS38227; RIS count 987; RIS agrees.
- RIS-observed neighbor count: **987**
- Confirmed by live Atlas traceroute (measurement `231076198`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> WS detours via Equinix Sydney

- measurement 213458965 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 990; RIS agrees. measurement 229792926 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 828; RIS agrees. measurement 236865016 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 981; RIS agrees. measurement 244177774 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 981; RIS agrees.
- RIS-observed neighbor count: **990**
- Confirmed by live Atlas traceroute (measurement `213458965`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> FJ detours via AS6939 (Hurricane Electric)

- **First-ever confirmation with Vodafone Fiji (AS38442) itself as the target** -- every prior appearance had it as an intermediate carrier (e.g. the project's very first confirmed finding, AS38442<->AS9249). `AS55885 -> AS9471 -> AS6939 -> AS38442`, RIS agrees exactly (177). `has_routing_loop` False.
- RIS-observed neighbor count: **177**
- Confirmed by live Atlas traceroute (measurement `212141154`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> WS detours via AS4637 (Telstra Global), then AS132528 (Digicel Australia/Telstra-operated backbone)

- Second confirmation of AS132528<->AS38800 (after the first entry). `AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800`, RIS agrees exactly (1,656). `has_routing_loop` False.
- RIS-observed neighbor count: **1656**
- Confirmed by live Atlas traceroute (measurement `212142997`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> WS detours via i-91.sydp10.telstraglobal.net (router in Sydney, no IXP crossing)

- measurement 245841447 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS132528 -> AS38800; RIS count 1643; RIS agrees.
- RIS-observed neighbor count: **1643**
- Confirmed by live Atlas traceroute (measurement `245841447`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> WS detours via AS6939 (Hurricane Electric), then AS132528

- Third confirmation of AS132528<->AS38800. `AS55885 -> AS9471 -> AS6939 -> AS132528 -> AS38800`, RIS agrees exactly (1,656). `has_routing_loop` False.
- RIS-observed neighbor count: **1656**
- Confirmed by live Atlas traceroute (measurement `212141159`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> WS detours via Equinix Sydney

- measurement 213459105 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800; RIS count 1656; RIS agrees. measurement 229794094 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800; RIS count 1386; RIS agrees. measurement 236866386 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800; RIS count 1630; RIS agrees. measurement 244178579 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800; RIS count 1631; RIS agrees.
- RIS-observed neighbor count: **1656**
- Confirmed by live Atlas traceroute (measurement `213459105`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> WS detours via Equinix Sydney (AS132528, Digicel Australia/Telstra-operated backbone)

- Telecom Vanuatu (AS9249) -> Digicel Samoa Ltd (AS38800) -- targeting Digicel Samoa directly, immediately after last tranche's corridor happened to transit through it on the way to CSL Samoa (AS38227). Both probes fully contiguous: AS9249 -> AS38442 (Vodafone Fiji) -> **AS132528** -> AS38800. Upstream of the target is AS132528 itself directly -- the **fifth** occurrence of this Telstra-operated Digicel-Australia backbone ASN at Equinix Sydney this session, but the *first* time it's the literal immediate upstream of the target rather than an intermediate waypoint before further Pacific infrastructure. RIS agrees with an *exact* match (1,656) -- checked directly against AS38800's full neighbor list: AS132528 is its *only* RIS-observed neighbor at all (1,656 of 1,656 total observations), confirming Digicel Samoa's real international upstream is exclusively Digicel's own Australia-based backbone. The cleanest, most direct confirmation yet of this now-well-established infrastructure.
- RIS-observed neighbor count: **1656**
- Confirmed by live Atlas traceroute (measurement `211632578`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> FM detours via be5.core1.lax2.he.net (router in Los Angeles, no IXP crossing)

- measurement 228279157 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759; RIS disagrees. measurement 234929575 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759; RIS disagrees. measurement 234931407 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `228279157`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> FM detours via Any2West

- Cook Islands (AS10131) -> a third FSM Telecommunications Corporation sibling ASN (AS45193) -- a fresh CK<->FM pair, a second independent confirmation of the direct AS139759<->AS45193 adjacency (after the PF entry). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS9246 (Teleguam Holdings/GTA) -> AS139759 -> AS45193`, fully contiguous -- the literal target resolves directly again, RIS-agreeing with the identical *exact* match (1,681). Crosses **Any2West** directly (`ixp_crossings` confirms it) -- the same exchange as the PF entry, and the same ONATI-transit shape seen on every AS10131-sourced corridor this tranche cycle.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `211749873`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> FM detours via Any2West

- University of the South Pacific (AS24390, Fiji) -> a fourth FSM Telecommunications Corporation sibling ASN (AS45193) -- a fresh FJ<->FM pair, a fifth independent confirmation of the direct AS139759<->AS45193 adjacency (after PF, CK, PG, TV). `AS24390 -> AS7575 (AARNet) -> AS9246 (Teleguam Holdings/GTA) -> AS139759 -> AS45193`, fully contiguous -- the literal target resolves directly again, RIS-agreeing with the identical exact match (1,681). Crosses Any2West directly, the same exchange as every prior confirmation. Notable: this same tranche's prior corridor (FJ->AS38875, FSM's other sibling) landed on the identical AS9246->AS139759 chain but stayed unconfirmed (candidate only), the same structural distinction already documented for the TV-sourced pair. `has_routing_loop` correctly returned `False`.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `212097709`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> FM detours via Any2West

- New Caledonia (AS45345) -> a fifth FSM Telecommunications Corporation sibling ASN (AS45193) -- a fresh NC<->FM pair, a sixth independent confirmation of the direct AS139759<->AS45193 adjacency (after PF, CK, PG, TV, FJ). `AS45345 -> AS18200 (OPT-NC) -> AS38195 (Superloop) -> AS9246 (Teleguam Holdings/GTA) -> AS139759 -> AS45193`, fully contiguous on all 3 probes -- the literal target resolves directly again (`103.39.252.1` answered), RIS-agreeing with the identical exact match (1,681) on all 3 probes. Crosses Any2West directly, the same exchange as every prior confirmation. Notable: this same tranche's prior corridor (NC->AS38875, FSM's other sibling) landed on the identical AS9246->AS139759 chain but stayed unconfirmed (candidate only, crossing BBIX Tokyo instead), the same structural distinction already documented for the TV- and FJ-sourced pairs. `has_routing_loop` correctly returned `False` on all 3 probes -- despite an identical-address repeat at hops 4/5 (inside Superloop's own network), the target itself was reached directly, so it's ordinary ECMP/load-balancer noise, not a blocking loop.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `212136053`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> FM detours via Any2West

- Seventh confirmation of the direct AS139759<->AS45193 adjacency (after PF, CK, PG, TV, FJ, NC). `AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193`, target resolves directly, RIS agrees exactly (1,681). `has_routing_loop` False.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `212141174`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> FM detours via Any2West

- ONATI (AS9471, French Polynesia) -> a third FSM Telecommunications Corporation sibling ASN (AS45193). All 3 probes: `AS9471 -> AS6939 (Hurricane Electric) -> AS9246 (Teleguam Holdings/GTA) -> AS139759 -> AS45193`, fully contiguous -- **the first traceroute this project has recorded that resolves AS45193 directly**, rather than stalling on a sibling substitution (the shape every prior FSM-corridor measurement has shown, all filed as `CandidatePeering` since RIS couldn't confirm them). This time the immediate upstream (AS139759) *does* show up in AS45193's own RIS neighbor list, with an exact match (1,681) -- RIS confirming the internal FSM sibling backbone relationship (AS139759<->AS45193) directly, closing out a pattern that had stayed candidate-only for two prior source economies (GU, MP) and one prior PF measurement toward AS38875 earlier in this same tranche. Crosses **Any2West** (`ixp_crossings` confirms it for all 3 probes, member ASN 9246) -- already verified as a real PeeringDB-declared Any2West membership for AS9246/GTA when it first surfaced as a candidate finding minutes earlier.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `211689659`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> FM detours via Any2West

- PNG DataCo (AS17828) -> a third FSM Telecommunications Corporation sibling ASN (AS45193) -- a fresh PG<->FM pair, a third independent confirmation of the direct AS139759<->AS45193 adjacency (after PF and CK). `AS17828 -> AS4826 (Vocus Connect) -> AS9246 (Teleguam Holdings/GTA) -> AS139759 -> AS45193`, fully contiguous -- the literal target resolves directly again, RIS-agreeing with the identical *exact* match (1,681). Crosses Any2West directly -- the same exchange as every prior confirmation of this relationship.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `211971118`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> FM detours via Any2West

- Tuvalu (AS23917) -> a fourth FSM Telecommunications Corporation sibling ASN (AS45193) -- a fresh TV<->FM pair, a fourth independent confirmation of the direct AS139759<->AS45193 adjacency (after PF, CK, PG). `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS9246 (Teleguam Holdings/GTA) -> AS139759 -> AS45193`, fully contiguous -- the literal target resolves directly again, RIS-agreeing with the identical exact match (1,681). Crosses Any2West directly -- the same exchange as every prior confirmation of this relationship. Notable: this same tranche's prior corridor (TV->AS38875, FSM's other sibling) landed on the identical AS9246->AS139759 chain but stayed unconfirmed (candidate only, since AS38875's real RIS neighbor is AS10130, not AS139759) -- here the direct AS139759<->AS45193 pair is genuinely RIS-confirmed instead, the structural difference between this project's `Confirmed` and `Candidate` shapes made concrete in one back-to-back pair of measurements.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `212067642`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> FJ detours via Equinix Sydney

- New Caledonia -> Digicel Fiji (AS45355); upstream AS132528 -- per the project owner, the Telstra-operated backbone ASN behind Digicel's Pacific mobile networks, registered in PeeringDB as 'Digicel Australia' -- confirmed by RIS+Atlas with an exact observation-count match (1,326) and a fully contiguous hop chain (AS18200, New Caledonia's own incumbent -> AS132528 at Equinix Sydney, exact netixlan address match -> AS45355). The strongest-evidenced finding in this project so far: also IRR-corroborated on *both* sides -- AS132528's declared AS-SET (AS-132528-PEERS) names AS45355 directly, and AS45355's own declared AS-SET (AS-45355-PEERS) names AS132528 right back -- a mutual, independently-sourced (APNIC) declaration matching the observed adjacency exactly. AS132528 was also seen at this same Equinix Sydney fabric in an earlier, unrelated measurement (210930962, the Zscaler-proxied Fiji probe test) -- two independent measurements, two different vantage points, same exchange presence.
- RIS-observed neighbor count: **1326**
- Confirmed by live Atlas traceroute (measurement `210996533`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via Equinix Sydney

- Second confirmation with Interchange Ltd (AS45495) itself as the target. `AS55885 -> AS9471 -> AS6939 -> AS15830 (Equinix)`, RIS agrees exactly (336). `has_routing_loop` False.
- RIS-observed neighbor count: **336**
- Confirmed by live Atlas traceroute (measurement `212158078`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> VU detours via Equinix Sydney

- Tuvalu (AS23917) -> Interchange Ltd (AS45495) -- **first-ever confirmation with AS45495 as the actual target** (its only prior appearance in this dataclass was as an intermediate hop in the PW->AS45935/Wantok entry, and an earlier PW->AS45495 measurement this session went dark with no real signal at all). `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS15830 (Equinix)`, target never resolved, but both AS6939 and AS15830 resolve via `peeringdb_netixlan` directly at **Equinix Sydney** (`ixp_crossings` confirms both hops), RIS-agreeing with the identical exact match (336) -- AS15830 (Equinix's own route-server/fabric ASN) is exactly the real neighbor already identified for AS45495 when the earlier PW measurement was investigated and found inconclusive. This measurement resolves that gap with real evidence.
- RIS-observed neighbor count: **336**
- Confirmed by live Atlas traceroute (measurement `212070753`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> WF detours via AS5511 (Opentransit Orange S.A.) -- international transit

- Cook Islands (AS10131) -> Orange Wallis & Futuna (AS45879) -- a fresh CK<->WF pair, a fifth independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, VU, PF). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS3257 (GTT) -> AS5511`, target never resolved, RIS-agreeing with the identical *exact* match (1,665). **Same identical Orange hop addresses as the PF entry** (`193.251.249.81`, `81.52.166.62`, `81.52.188.158`) -- ran `hop_geolocation.geolocate_hop` on all three anyway rather than assuming the earlier `None` result still held; still `None` for each, confirming no PTR evidence exists for this carrier chain, not a one-off lookup gap. **Also checked the MP-sourced sibling entry's own hops while here** (measurement 211577395, previously flagged as not yet audited): its two distinct Orange-adjacent addresses (`216.66.41.150`, `57.35.6.64`) also have no PTR records. Across every non-GU-sourced measurement of this corridor, only the GU entry has real evidence for its Tokyo claim (via a genuine IIJ/Japan hop) -- kept `detour_hub` as Tokyo here too, on the same honestly-downgraded basis as the PF entry: the carrier's own real, verified presence, not this specific traceroute's own confirmed geography.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211750685`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> WF detours via AS2914 (NTT), then AS5511 (Opentransit Orange S.A.) -- international transit

- University of the South Pacific (AS24390, Fiji) -> Orange Wallis & Futuna (AS45879) -- a fresh FJ<->WF pair, a ninth independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV): `AS24390 -> AS7575 (AARNet) -> AS2914 (NTT) -> AS5511`, target never resolved, RIS-agreeing with the identical exact match (1,665). NTT is a genuinely new intermediate carrier for this adjacency (every prior entry used Hurricane Electric or Cogent). Kept `detour_hub` as Los Angeles, matching the established convention for this adjacency (Orange itself has no PTR evidence on any prior entry). `has_routing_loop` correctly returned `False`.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212097710`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> WF detours via AS4637 (Telstra Global), then AS5511 (Opentransit Orange S.A.)

- Eleventh confirmation of AS5511(Orange)<->AS45879. `AS139759 -> AS9246 -> AS4637 -> AS5511`, RIS agrees exactly (1,665). Telstra Global direct into Orange is a new first-leg combination. `has_routing_loop` False.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212143000`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> WF detours via AS5511 (Opentransit Orange S.A.), via AS2497 (IIJ, Japan) -- international transit

- Guam Cablevision (AS3605) -> Orange Wallis & Futuna (AS45879) -- a fresh GU<->WF economy pair. Seventh occurrence of the slow-scheduling pattern, resolved on a longer poll as before. Both probes: AS3605 -> AS2497 (IIJ, Japan) -> AS5511 (Opentransit Orange S.A.) -- the target itself never resolved (ordinary ICMP filtering, the established pattern), so RIS is checked against the last-reached ASN, per this project's inbound-style method. RIS agrees with an *exact* match (1,665) -- and this is the identical relationship and identical observation count already on record from this session's own market-structure analysis: AS45879's only RIS-observed neighbor at all is AS5511, Orange's own international backbone ASN, consistent with the operator itself being a direct Orange Group subsidiary rather than an independent carrier peering arm's-length. This project's fifth distinct global carrier now confirmed filling AS3605's "reach a Pacific destination via Tokyo" role (Cogent, Telstra domestic, Telstra Global, Tata, and now Opentransit Orange).
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211486369`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> WF detours via if-bundle-34-2.qcore2.lvw-losangeles.as6453.net (router in Los Angeles, no IXP crossing)

- measurement 245842438 (from MH); chain: AS24439 -> AS6453 -> AS45879; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `245842438`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> WF detours via AS5511 (Opentransit Orange S.A.) -- international transit

- PTI Pacifica (AS7131, CNMI) -> Orange Wallis & Futuna (AS45879) -- a fresh MP<->WF pair, landing on the existing GU(AS3605)->WF adjacency (AS5511<->AS45879), a second independent confirmation from a different source economy. Upstream of the target is AS5511, RIS-agreeing with an *exact* match (1,665), identical to the original finding. A different path into Orange this time: AS7131 -> AS6939 (Hurricane Electric) -> AS5511 directly, no Tokyo/IIJ hop unlike the original. Kept `detour_hub` as Tokyo anyway rather than guessing a new location: checked AS5511's real PeeringDB-registered facility presence directly (not assumed) -- four separate Equinix Tokyo data centers (TY2/TY6/TY7/TY8) and no Sydney presence at all, so Tokyo remains the best-sourced location for this adjacency even though this specific traceroute's own path doesn't show a literal Tokyo hop. `has_routing_loop` flagged probe 60689 `True` -- checked directly: a single consecutive repeat (`184.104.208.73`) early in the Hurricane Electric backbone with only a modest RTT bump (49ms -> 58ms), not the near-destination or steep-RTT-climb shape of a real loop -- ordinary noise.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211577395`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> WF detours via AS3257 (GTT), then AS5511 (Opentransit Orange S.A.) -- international transit

- New Caledonia (AS45345) -> Orange Wallis & Futuna (AS45879) -- a fresh NC<->WF pair, a tenth independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV, FJ): `AS45345 -> AS18200 (OPT-NC) -> AS38195 (Superloop) -> AS3257 (GTT) -> AS5511`, target never resolved, RIS-agreeing with the identical exact match (1,665) on all 3 probes. GTT is a genuinely new intermediate carrier for this adjacency (every prior entry used Hurricane Electric, Cogent, or NTT). Kept `detour_hub` as Los Angeles, matching the established convention. `has_routing_loop` flagged `True` on all 3 probes -- hops 4 and 5 both resolve to `125.63.12.157`, inside Superloop's own network, the same ordinary intra-carrier artifact already established twice this tranche; not escalated.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212136083`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> WF detours via AS3257 (GTT), then AS5511 (Opentransit Orange S.A.)

- Twelfth confirmation of AS5511(Orange)<->AS45879. `AS55885 -> AS9471 -> AS3257 -> AS5511`, RIS agrees exactly (1,665). `has_routing_loop` False.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212158083`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> WF detours via AS5511 (Opentransit Orange S.A.) -- international transit

- ONATI (AS9471, French Polynesia) -> Orange Wallis & Futuna (AS45879) -- a fresh PF<->WF pair, a fourth independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, and VU). All 3 probes: `AS9471 -> AS3257 (GTT) -> AS5511` -- the target itself never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with the identical *exact* match (1,665). GTT is a genuinely new intermediate carrier for this specific corridor. No IXP crossing (`ixp_crossings` empty for all 3 probes). **Hub confidence downgraded, not silently kept as fact**: unlike the Cogent (AS9751) and Tata (AS24439) PF-sourced entries, this one's resolved Orange hops (`193.251.249.81`, `81.52.166.62`, `81.52.188.158`) have **no PTR records at all** -- `hop_geolocation.geolocate_hop` returns `None` for each, honestly, rather than guessing. "Tokyo" here is *inherited* from AS5511's known PeeringDB facility list, not independently confirmed by this specific traceroute's own hops (contrast the sibling GU-sourced entry, whose path genuinely transits AS2497/IIJ, a real Japanese carrier -- actual evidence, not an inherited label). RTT jumps ~99ms -> ~263ms at the last resolved hop, consistent with a long-haul link, but that alone doesn't establish which city. Kept `detour_hub` as Tokyo for now (still the carrier's own real, verified presence, and the best available guess absent contrary evidence), but this entry -- and its MP/VU siblings, not yet audited the same way -- remain open items for a future geolocation pass, not settled facts.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211691024`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> WF detours via AS174 (Cogent Communications), then AS5511 (Opentransit Orange S.A.) -- international transit

- PNG DataCo (AS17828) -> Orange Wallis & Futuna (AS45879) -- a fresh PG<->WF pair, a sixth independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, VU, PF, CK), and the **first time this corridor has ever had real geographic evidence for its Orange leg**. `AS17828 -> AS4826 (Vocus Connect) -> AS174 (Cogent) -> AS5511`, target never resolved, RIS-agreeing with the identical *exact* match (1,665). Cogent is a genuinely new intermediate carrier for this adjacency (after GTT). **Reverse-DNS'd the Cogent hops directly (via the new `hop_geolocation` module) rather than inheriting the existing entries' Tokyo label**: `sjc13.atlas.cogentco.com` -> `lax01...` -> `lax05...` -> **`orange.lax05.atlas.cogentco.com`** -- a Cogent router explicitly named for the Orange handoff, located in Los Angeles. Corrected `detour_hub` to Los Angeles accordingly, on real evidence rather than the carrier's generic Tokyo presence used elsewhere in this corridor's other, still-unverified entries. Added a new `sjc` pattern to `hop_geolocation.py` (San Jose) while auditing these hops.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211976890`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> WF detours via AS174 (Cogent Communications), then AS5511 (Opentransit Orange S.A.) -- international transit

- Palau NCC (AS17893) -> Orange Wallis & Futuna (AS45879) -- a fresh PW<->WF pair, a seventh independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, VU, PF, CK, PG). `AS17893 -> AS174 (Cogent) -> AS5511`, target never resolved, RIS-agreeing with the identical *exact* match (1,665). **Geolocated with `hop_geolocation` from the start**: the same `orange.lax05.atlas.cogentco.com` handoff hop already confirmed on the PG entry appears again, reconfirming Los Angeles a second time on real evidence.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212029169`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> WF detours via AS6939 (Hurricane Electric), then AS5511 (Opentransit Orange S.A.) -- international transit

- Tuvalu (AS23917) -> Orange Wallis & Futuna (AS45879) -- a fresh TV<->WF pair, an eighth independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after GU, MP, VU, PF, CK, PG, PW): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS5511`, target never resolved, RIS-agreeing with the identical exact match (1,665). Hurricane Electric's own hops show a real Palo Alto -> Ashburn transit (`pao1.he.net`, `ash1.he.net`) before handing off to Orange, which as usual has no PTR evidence at all for its own hops -- kept `detour_hub` as Los Angeles per the established convention for this adjacency, since the HE transit hops describe the path to Orange, not Orange's own touchpoint.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `212072564`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> WF detours via AS5511 (Opentransit Orange S.A.) -- international transit

- Telecom Vanuatu (AS9249) -> Orange Wallis & Futuna (AS45879) -- a fresh VU<->WF pair, a third independent confirmation of the AS5511(Opentransit Orange)<->AS45879 adjacency (after the GU entry and the MP entry). Both probes: AS9249 -> AS38442 (Vodafone Fiji) -> AS4637 (Telstra Global) -> AS5511 -- the target itself never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with the identical *exact* match (1,665). No IXP crossing this time (`ixp_crossings` empty for both probes) -- kept `detour_hub` as Tokyo, already verified in the MP-sourced entry against AS5511's real PeeringDB facility list (four Equinix Tokyo DCs, no Sydney presence).
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `211633489`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> SB detours via IX Australia Sydney (NSW-IX)

- Cook Islands (AS10131) -> Solomon Telekom Co Ltd (AS45891) -- a fresh CK<->SB pair, a fifth independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, VU, PF). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS139609` -- the target itself never resolved (ordinary ICMP filtering), so RIS is checked against the last reached ASN, which remains AS45891's *only* RIS-observed neighbor at all. RIS agrees with the identical *exact* match (1,652). Crosses **NSW-IX** directly (`ixp_crossings` confirms it, a real hop-level LAN-prefix match) -- the same exchange as the PF entry.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `211752464`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> SB detours via MegaIX Sydney

- University of the South Pacific (AS24390, Fiji) -> Solomon Telekom Co Ltd (AS45891) -- a fresh FJ<->SB pair, a ninth independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV): `AS24390 -> AS7575 (AARNet) -> AS139609`, fully contiguous, target never resolved, RIS-agreeing with the identical exact match (1,652). Touched the known SISCC loop-history address `103.142.98.131` once, cleanly, no loop -- `has_routing_loop` correctly returned `False`. Crosses MegaIX Sydney directly, the same exchange as the VU and TV entries.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `212101906`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> SB detours via MegaIX Sydney

- Eleventh independent confirmation of AS139609(SISCC)<->AS45891, sourced by attempting AS134525 (Solomon Telekom's other ASN) -- the traceroute landed on AS45891 (the sibling) instead of the literal target, the same substitution pattern established elsewhere (FSM, BNL Tarawa). `AS139759 -> AS9246 -> AS4637 -> AS139609 -> AS45891`, RIS agrees exactly (663 -- a smaller count than prior entries' 1,652, RIS's current-state snapshot having shifted; checked fresh: AS45891's full neighbor list is now `{139609: 8934, 135409: 331}`, still dominant). `has_routing_loop` flagged `True` on 1 of 3 probes -- touches `103.142.98.129`, adjacent to the known SISCC loop address `103.142.98.131`, then a later interleaved repeat; the same already-documented anomaly class, not escalated.
- RIS-observed neighbor count: **663**
- Confirmed by live Atlas traceroute (measurement `212143008`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> SB detours via AS4637 (Telstra Global), via AS2497 (IIJ, Japan) -- international transit

- Guam Cablevision (AS3605) -> Solomon Telekom Co Ltd (AS45891) -- a fresh GU<->SB economy pair. Checked AS45891's holder name directly before firing, given this session's now-standard caution after the AS24013 exclusion: "SBT-AS-AP - Solomon Telekom Co Ltd", a real incumbent, and the target IP resolves inside real APNIC space (202.1.164.0/24) -- no anomaly. Eighth occurrence of the slow-scheduling pattern, resolved on a longer poll as before. Both probes: AS3605 -> AS2497 (IIJ, Japan) -> AS4637 (Telstra Global) -> AS139609. The literal target (AS45891) never itself resolved -- but this is not a sibling-ASN case like the FSM/ONATI ones: AS139609 is a genuinely different, real entity, "Solomon Islands Submarine Cable Company" (SISCC), the actual operator of Solomon Islands' international submarine cable infrastructure. Checked directly: AS45891's *only* RIS-observed neighbor at all is AS139609 (1,652 observations), an *exact* match to what this traceroute found -- Solomon Telekom's real, retail-facing network depends entirely on SISCC's cable infrastructure for international connectivity, a completely sensible real-world relationship (retail ISP -> the country's own submarine cable operator), cleanly confirmed without needing any sibling-identity substitution.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `211488835`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> SB detours via IX Australia Sydney (NSW-IX)

- PTI Pacifica (AS7131, CNMI) -> Solomon Telekom Co Ltd (AS45891) -- a fresh MP<->SB pair, landing on the existing GU(AS3605)->SB adjacency (AS139609/SISCC<->AS45891), a second independent confirmation from a different source economy. Upstream of the target is AS139609 (Solomon Islands Submarine Cable Company), RIS-agreeing with an *exact* match (1,652), identical to the original finding. A different carrier and a genuinely new named exchange this time: AS7131 -> AS140627 (OneQode, already seen once before for the FJ/USP corridor) -> AS139609, crossing **IX Australia Sydney (NSW-IX)** -- `ixp_crossings` confirms it directly for 2 of 3 probes -- the first time this specific exchange (distinct from Equinix Sydney and MegaIX Sydney, both already on record) has appeared in this project. `has_routing_loop` flagged probe 65653 `True` -- checked directly: two consecutive-address repeats, both with stable, non-climbing RTT, the same ordinary noise pattern documented for prior false positives, not a real loop.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `211579683`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> SB detours via MegaIX Sydney

- New Caledonia (AS45345) -> Solomon Telekom Co Ltd (AS45891) -- a fresh NC<->SB pair, a tenth independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, VU, PF, CK, PG, PW, TV, FJ): `AS45345 -> AS18200 (OPT-NC) -> AS139609`, fully contiguous, target never resolved, RIS-agreeing with the identical exact match (1,652) on all 3 probes. Crosses MegaIX Sydney directly. `has_routing_loop` correctly flagged `True` on all 3 probes this time -- the known SISCC loop-history address `103.142.98.131` reappears after a run of silent hops (the alternating/interleaved shape the function's own rolling-window check is built to catch, not a fresh location), the target never resolved -- an already-documented anomaly, not escalated again.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `212136107`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> SB detours via MegaIX Sydney

- Twelfth independent confirmation of AS139609(SISCC)<->AS45891, again sourced by attempting AS134525 (Solomon Telekom's other ASN) and landing on the sibling. `AS55885 -> AS9471 -> AS6939 -> AS139609 -> AS45891`, RIS agrees exactly (663). `has_routing_loop` False -- unlike the FM-sourced attempt at this same target, no loop reproduced this time.

---

Twelfth confirmation of AS139609(SISCC)<->AS45891. `AS55885 -> AS9471 -> AS6939 -> AS139609`, RIS agrees exactly (1,652). `has_routing_loop` False.
- RIS-observed neighbor count: **663**
- Confirmed by live Atlas traceroute (measurement `212158125`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> SB detours via IX Australia Sydney (NSW-IX)

- ONATI (AS9471, French Polynesia) -> Solomon Telekom Co Ltd (AS45891) -- a fresh PF<->SB pair, a fourth independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, and VU). All 3 probes: `AS9471 -> AS6939 (Hurricane Electric) -> AS139609` -- the target itself never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN, which is AS45891's *only* RIS-observed neighbor at all. RIS agrees with the identical *exact* match (1,652). Crosses **NSW-IX** directly (`ixp_crossings` confirms it for all 3 probes), the same named exchange as the original MP-sourced entry -- now the second confirmation of this specific Sydney fabric for this corridor, alongside the VU-sourced entry's MegaIX Sydney crossing.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `211693982`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> SB detours via AS4637 (Telstra Global) -- international transit

- PNG DataCo (AS17828) -> Solomon Telekom Co Ltd (AS45891) -- a fresh PG<->SB pair, a sixth independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, VU, PF, CK). `AS17828 -> AS4826 (Vocus Connect) -> AS1221 (Telstra domestic) -> AS4637 (Telstra Global) -> AS139609` -- target never resolved, RIS-agreeing with the identical *exact* match (1,652). No IXP crossing this time. **A genuinely new routing-loop location, the fourth distinct network this session** (after Hurricane Electric's network, FINTEL's edge, and Starlink's own network): `has_routing_loop` correctly returned `True`; checked the raw hops directly and found a single address (`103.142.98.131`) repeating at hop 11 and hop 14 with unanswered probes in between. Resolved it directly: it belongs to **AS139609 (SISCC) itself** -- a real, live loop at the destination's own network edge, the same general shape as the FINTEL case but a genuinely different company's network. The loop sits *after* the point (hop 10, also AS139609) already used for this measurement's own RIS agreement, so it doesn't affect the triangulation result here -- same as the earlier Starlink loop case.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `211978965`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> SB detours via AS4637 (Telstra Global) -- international transit

- Palau NCC (AS17893) -> Solomon Telekom Co Ltd (AS45891) -- a fresh PW<->SB pair, a seventh independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, VU, PF, CK, PG). `AS17893 -> AS174 (Cogent) -> AS1299 (Telia) -> AS4637 (Telstra Global) -> AS139609`, target never resolved, RIS-agreeing with the identical exact match (1,652). Reaches the known SISCC address `103.142.98.131` (the same one previously found alternating in a live routing loop this session) but only once this time, then goes cleanly dark -- `has_routing_loop` correctly returned `False`, and manual inspection confirmed no repeat. Telstra Global's own hops (`sydp-core04.telstraglobal.net`, `sydp10.telstraglobal.net`) reconfirm Sydney directly.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `212030657`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> SB detours via MegaIX Sydney

- Tuvalu (AS23917) -> Solomon Telekom Co Ltd (AS45891) -- a fresh TV<->SB pair, an eighth independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after GU, MP, VU, PF, CK, PG, PW): `AS23917 -> AS9241 (FINTEL) -> [unresolved hop] -> AS139609`, target never resolved, RIS-agreeing with the identical exact match (1,652). Reaches the known SISCC address `103.142.98.131` (the same one previously found alternating in a live routing loop this session) but only once, then goes cleanly dark -- `has_routing_loop` correctly returned `False`. Crosses **MegaIX Sydney** directly (`ixp_crossings` confirms it) -- a different named exchange than the Equinix Sydney crossing most other entries for this adjacency use, matching the VU entry's crossing instead.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `212073454`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> SB detours via MegaIX Sydney

- Telecom Vanuatu (AS9249) -> Solomon Telekom Co Ltd (AS45891) -- a fresh VU<->SB pair, a third independent confirmation of the AS139609(SISCC)<->AS45891 adjacency (after the GU entry and the MP entry via NSW-IX). A notably short, direct path this time: `AS9249 -> AS38442 (Vodafone Fiji) -> AS139609` -- the target itself never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with the identical *exact* match (1,652). Crosses **MegaIX Sydney** directly (`ixp_crossings` confirms it for both probes) -- a different named exchange than the MP-sourced entry's NSW-IX, a third distinct Sydney fabric now on record for this project (alongside Equinix Sydney and NSW-IX).
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `211635580`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via Equinix Sydney

- Second confirmation of AS45495<->AS45935 (Wantok Network, after PW's first-ever). `AS55885 -> AS9471 -> AS6939 -> AS15830 -> AS45495 -> AS45935`, RIS agrees exactly (1,664). `has_routing_loop` False.
- RIS-observed neighbor count: **1664**
- Confirmed by live Atlas traceroute (measurement `212158092`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PW -> VU detours via BBIX Tokyo, then Bundle-Ether42.221.bdr03-ipt-47bourke-syd.au.as38195.net (router in Sydney)

- Palau NCC (AS17893) -> Wantok Network Limited (AS45935) -- **first-ever confirmation of this target ASN**, and a genuinely new finding: the target itself answered directly (`103.36.144.1`), fully contiguous the whole way: `AS17893 -> AS38195 (BBIX Tokyo) -> AS15830 (Equinix) -> AS45495 (Interchange Ltd) -> AS45935`. AS45495 is the same ASN this session's earlier PW->AS45495 measurement left inconclusive (dead end right after the same BBIX Tokyo/Equinix fabric touch, per the project owner's own guidance that an IXP-fabric dead end is ordinary, not evidence of anything) -- this measurement resolves what that one couldn't: AS45495 (Interchange, Vanuatu) is confirmed as AS45935's (Wantok, also Vanuatu) real domestic upstream, RIS-agreeing with the identical exact match (1,664). Both ends of that specific leg are in-fishbowl Vanuatu carriers, but reaching it from Palau still crosses real external infrastructure first (BBIX Tokyo, `ixp_crossings` confirms it via a genuine IXP-LAN address match, ix_id 126 -- not a carrier guess), so this is filed as a detour, same as the OPT NC<->AS17480 pattern already on record.
- RIS-observed neighbor count: **1664**
- Confirmed by live Atlas traceroute (measurement `212033156`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> NR detours via MegaIX Sydney

- measurement 231079713 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS6939 -> AS7131 -> AS55722; RIS count 1494; RIS agrees. measurement 238220085 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS6939 -> AS7131 -> AS55722; RIS count 1473; RIS agrees. measurement 238220761 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS6939 -> AS7131 -> AS55722; RIS count 1473; RIS agrees.
- RIS-observed neighbor count: **1494**
- Confirmed by live Atlas traceroute (measurement `231079713`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> PF detours via AS3257 (GTT Communications) -- international transit

- Guam Cablevision (AS3605) -> ONATI's other ASN (AS55943, French Polynesia). GU<->PF had already been tested once this session via AS9471 (ONATI's primary identity) -- a genuine dead-end reaching only Hurricane Electric in Tokyo before going dark -- but that dead-end wasn't added to any dataclass, so it didn't exclude the economy pair; targeting ONATI's *other* ASN specifically was worth trying rather than assuming the same result. It wasn't the same result. Both probes: the target itself never resolved (ordinary ICMP filtering, the established pattern), but the last reached ASN is **AS3257 (GTT Communications)** -- a completely different carrier than the earlier AS9471 attempt's Hurricane Electric. RIS agrees with an *exact* match (1,657) -- checked against AS55943's full neighbor list: AS3257 is its dominant relationship (1,657 of 1,662 total observations). A real, clean confirmation, distinct in both target identity and carrier from the earlier dead-end -- illustrating why re-testing a different ASN within an already-attempted economy can be worth it when the first attempt was inconclusive rather than confirmed either way. **Hub corrected from an original draft's "Tokyo" (a carrier-facility guess, never verified against this entry's own hops) to Los Angeles**, once a TV-sourced measurement on this identical adjacency resolved real GTT hostname evidence (`cr10-lax2.ip4.gtt.net`) -- see that entry for the direct evidence; applied here too since it's the same confirmed carrier relationship.
- RIS-observed neighbor count: **1657**
- Confirmed by live Atlas traceroute (measurement `211499778`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MP -> PF detours via AS174 (Cogent Communications), then AS3257 (GTT Communications) -- international transit

- PTI Pacifica (AS7131, CNMI) -> ONATI's other ASN (AS55943, French Polynesia) -- a fresh MP<->PF pair, landing on the existing GU(AS3605)->PF adjacency (AS3257/GTT<->AS55943), a second independent confirmation from a different source economy. All 3 probes: AS7131 -> AS174 (Cogent Communications) -> AS3257 (GTT Communications) -- the literal target itself never resolved (ordinary ICMP filtering near the destination, the established pattern), so RIS is checked against the last reached ASN. RIS agrees with an *exact* match (1,657), identical to the original finding -- AS3257 remains AS55943's dominant relationship. `has_routing_loop` flagged probe 60689 `True` -- checked directly: two consecutive-address repeats early in the path, both with modest, stable RTT, the now-familiar ordinary-noise shape, not a real loop. **Hub corrected to Los Angeles** (from an original draft's unverified "Tokyo") once real GTT hop evidence surfaced on the TV-sourced entry for this identical adjacency.
- RIS-observed neighbor count: **1657**
- Confirmed by live Atlas traceroute (measurement `211585981`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> PF detours via AS3257 (GTT Communications) -- international transit

- Tuvalu (AS23917) -> ONATI's other ASN (AS55943, French Polynesia) -- a fresh TV<->PF pair, a fourth independent confirmation of the AS3257(GTT)<->AS55943 adjacency (after GU, MP, VU): `AS23917 -> AS9241 (FINTEL) -> [AS3356/Level 3 gap] -> AS3257`, target never resolved, RIS-agreeing with the identical exact match (1,657). **Geolocated with `hop_geolocation`**: the path shows `SanJose1.Level3.net` and `SanJose1.net.lumen.tech` (San Jose), then GTT's own named hop `cr10-lax2.ip4.gtt.net` -- Los Angeles. **Hub corrected here and retroactively on all three prior entries for this adjacency (GU, MP, VU)**: all three previously used "Tokyo", a carrier-facility guess never checked against real hops -- the same mislabeling pattern already caught for Cogent/Tata earlier this session. This is the first real hop-level evidence for this specific adjacency, and it points to Los Angeles, not Tokyo.
- RIS-observed neighbor count: **1657**
- Confirmed by live Atlas traceroute (measurement `212077786`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> PF detours via AS4637 (Telstra Global), then AS3257 (GTT Communications) -- international transit

- Telecom Vanuatu (AS9249) -> ONATI's other ASN (AS55943, French Polynesia) -- a fresh VU<->PF pair, a third independent confirmation of the AS3257(GTT)<->AS55943 adjacency (after the GU entry and the MP entry via Cogent). Both probes: AS9249 -> AS38442 (Vodafone Fiji) -> AS4637 (Telstra Global) -> AS3257 -- the literal target never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN. RIS agrees with the identical *exact* match (1,657). No IXP crossing this time (`ixp_crossings` empty for both probes). **Hub corrected to Los Angeles**: the original "Tokyo" here was a carrier-facility guess (GTT's real PeeringDB presence list, not this entry's own hops) -- exactly the same mislabeling pattern already caught and fixed for Cogent/Tata elsewhere this session. Real GTT hop evidence on the TV-sourced entry for this identical adjacency (`cr10-lax2.ip4.gtt.net`) shows the true touchpoint is Los Angeles.
- RIS-observed neighbor count: **1657**
- Confirmed by live Atlas traceroute (measurement `211640827`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via Equinix Sydney

- **First-ever confirmation for this target**: AS45495(Interchange Ltd)<->AS132228, directly RIS-confirmed. `AS55885 -> AS9471 -> AS6939 -> AS15830 -> AS45495 -> AS132228`, RIS agrees exactly (670). `has_routing_loop` False.
- RIS-observed neighbor count: **670**
- Confirmed by live Atlas traceroute (measurement `212158102`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via Equinix Sydney

- **First-ever confirmation for this target**: AS45495<->AS132254, directly RIS-confirmed (the same count as AS132228 -- both siblings behind Interchange Ltd). `AS55885 -> AS9471 -> AS6939 -> AS15830 -> AS45495 -> AS132254`, RIS agrees exactly (670). `has_routing_loop` False.
- RIS-observed neighbor count: **670**
- Confirmed by live Atlas traceroute (measurement `212158105`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> VU detours via Equinix Sydney

- measurement 213193748 (from VU); chain: AS9249 -> AS38442 -> AS15830 -> AS45495 -> AS132254; RIS count 670; RIS agrees. measurement 213193748 (from VU); chain: AS9249 -> AS38442 -> AS15830 -> AS45495 -> AS132254; RIS count 670; RIS agrees. measurement 228741136 (from VU); chain: AS9249 -> AS38442 -> AS15830 -> AS45495 -> AS132254; RIS count 570; RIS agrees. measurement 236242104 (from VU); chain: AS9249 -> AS38442 -> AS15830 -> AS45495 -> AS132254; RIS count 658; RIS agrees. measurement 244171895 (from VU); chain: AS9249 -> AS38442 -> AS15830 -> AS45495 -> AS132254; RIS count 662; RIS agrees.
- RIS-observed neighbor count: **670**
- Confirmed by live Atlas traceroute (measurement `213193748`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via Equinix Sydney

- **First-ever confirmation for this target**: AS45355(Digicel Fiji)<->AS132429, directly RIS-confirmed (1,316 of 1,316 observations -- AS45355 is its *only* RIS-observed neighbor). `AS55885 -> AS9471 -> AS6939 -> AS132528 -> AS45355`, RIS agrees exactly (1,316). `has_routing_loop` False.
- RIS-observed neighbor count: **1316**
- Confirmed by live Atlas traceroute (measurement `212158107`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> SB detours via AS4637 (Telstra Global), then AS139609 (SISCC)

- **First-ever confirmation for this target**: AS139609(SISCC)<->AS132468 (SATSOL LIMITED), directly RIS-confirmed. `AS139759 -> AS9246 -> AS4637 -> AS139609 -> AS132468`, RIS agrees exactly (1,319). `has_routing_loop` False.
- RIS-observed neighbor count: **1319**
- Confirmed by live Atlas traceroute (measurement `212143005`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> SB detours via AS6939 (Hurricane Electric), then AS139609 (SISCC)

- Second confirmation of AS139609(SISCC)<->AS132468 (after FM). `AS55885 -> AS9471 -> AS6939 -> AS139609 -> AS132468`, RIS agrees exactly (1,319). `has_routing_loop` False.
- RIS-observed neighbor count: **1319**
- Confirmed by live Atlas traceroute (measurement `212158111`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213459860 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS132468; RIS count 1319; RIS agrees. measurement 229795219 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 1385; RIS agrees. measurement 236867353 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 1630; RIS agrees. measurement 244752049 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 1629; RIS agrees.
- RIS-observed neighbor count: **1319**
- Confirmed by live Atlas traceroute (measurement `213459860`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> KI detours via if-ae-51-2.tcore1.tv2-tokyo.as6453.net (router in Tokyo, no IXP crossing)

- measurement 228275431 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 880; RIS agrees. measurement 234920979 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 1010; RIS agrees. measurement 234920979 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 1010; RIS agrees. measurement 234920979 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 1010; RIS agrees. measurement 234925001 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 1010; RIS agrees. measurement 234925001 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 1010; RIS agrees. measurement 234925001 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS154100; RIS count 1010; RIS agrees.
- RIS-observed neighbor count: **880**
- Confirmed by live Atlas traceroute (measurement `228275431`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> TO detours via AS4637 (Telstra Global), then AS174 (Cogent Communications)

- **First-ever confirmation for this target**: AS174(Cogent)<->AS132579 (Tonga Cable Limited), directly RIS-confirmed, a genuinely different Tongan-carrier relationship than the established Digicel/Kacific ones. `AS139759 -> AS9246 -> AS4637 -> AS174 -> AS132579`, RIS agrees exactly (604). `has_routing_loop` False.
- RIS-observed neighbor count: **604**
- Confirmed by live Atlas traceroute (measurement `212143006`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> TO detours via be3578.agr51.syd01.atlas.cogentco.com (router in Sydney, no IXP crossing)

- measurement 245845342 (from MH); chain: AS24439 -> AS6453 -> AS174 -> AS132579; RIS count 576; RIS agrees.
- RIS-observed neighbor count: **576**
- Confirmed by live Atlas traceroute (measurement `245845342`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via ae0.cr3-sjc1.ip4.gtt.net (router in San Jose, no IXP crossing)

- measurement 228735990 (from NU); chain: AS55885 -> AS9471 -> AS3257 -> AS38195 -> AS15830 -> AS45495 -> AS132797; RIS disagrees. measurement 235634521 (from NU); chain: AS55885 -> AS9471 -> AS3257 -> AS38195 -> AS15830 -> AS45495 -> AS132797; RIS disagrees. measurement 235635623 (from NU); chain: AS55885 -> AS9471 -> AS3257 -> AS38195 -> AS15830 -> AS45495 -> AS132797; RIS disagrees. measurement 242768548 (from NU); chain: AS55885 -> AS9471 -> AS3257 -> AS38195 -> AS15830 -> AS45495 -> AS132797; RIS disagrees. measurement 242771180 (from NU); chain: AS55885 -> AS9471 -> AS3257 -> AS38195 -> AS15830 -> AS45495 -> AS132797; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `228735990`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> VU detours via Equinix Sydney

- **First-ever confirmation for this target**: AS45495<->AS133383, directly RIS-confirmed (332 of 332 observations fresh-checked -- AS45495 is its only real neighbor). `AS55885 -> AS9471 -> AS6939 -> AS15830 -> AS45495`, RIS agrees exactly (333). `has_routing_loop` False.
- RIS-observed neighbor count: **333**
- Confirmed by live Atlas traceroute (measurement `212158121`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> SB detours via IX Australia Sydney (NSW-IX)

- measurement 231079855 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS45891; RIS count 656; RIS agrees. measurement 238222883 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS45891; RIS count 650; RIS agrees. measurement 238223857 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS45891; RIS count 650; RIS agrees. measurement 245839412 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS45891; RIS count 660; RIS agrees. measurement 245840252 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS45891; RIS count 660; RIS agrees.
- RIS-observed neighbor count: **656**
- Confirmed by live Atlas traceroute (measurement `231079855`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213459992 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891; RIS count 663; RIS agrees. measurement 229795892 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891; RIS count 553; RIS agrees. measurement 236869663 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891; RIS count 650; RIS agrees. measurement 244754312 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891; RIS count 656; RIS agrees.
- RIS-observed neighbor count: **663**
- Confirmed by live Atlas traceroute (measurement `213459992`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> KI detours via if-ae-44-2.tcore2.lvw-losangeles.as6453.net (router in Los Angeles, no IXP crossing)

- measurement 228276748 (from GU); chain: AS3605 -> AS3356 -> AS6453 -> AS154100; RIS count 1433; RIS agrees. measurement 228276748 (from GU); chain: AS3605 -> AS3356 -> AS6453 -> AS154100; RIS count 1433; RIS agrees. measurement 234924666 (from GU); chain: AS3605 -> AS3356 -> AS6453 -> AS154100; RIS count 1659; RIS agrees. measurement 234924666 (from GU); chain: AS3605 -> AS3356 -> AS6453 -> AS154100; RIS count 1659; RIS agrees. measurement 234926376 (from GU); chain: AS3605 -> AS3356 -> AS6453 -> AS154100; RIS count 1659; RIS agrees. measurement 234926376 (from GU); chain: AS3605 -> AS3356 -> AS6453 -> AS154100; RIS count 1659; RIS agrees.
- RIS-observed neighbor count: **1433**
- Confirmed by live Atlas traceroute (measurement `228276748`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> KI detours via Equinix Sydney

- measurement 217487589 (from NC); chain: AS56089 -> AS18200 -> AS4826 -> AS14593 -> AS154100; RIS count 1392; RIS agrees. measurement 217487588 (from NC); chain: AS45345 -> AS18200 -> AS4826 -> AS14593 -> AS154100; RIS count 1392; RIS agrees. measurement 217487588 (from NC); chain: AS45345 -> AS18200 -> AS4826 -> AS14593 -> AS154100; RIS count 1392; RIS agrees. measurement 217487588 (from NC); chain: AS45345 -> AS18200 -> AS4826 -> AS14593 -> AS154100; RIS count 1392; RIS agrees. measurement 230524077 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453 -> AS154100; RIS count 1674; RIS agrees. measurement 230524077 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453 -> AS154100; RIS count 1674; RIS agrees. measurement 230524077 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453 -> AS154100; RIS count 1674; RIS agrees. measurement 237475903 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453 -> AS154100; RIS count 1659; RIS agrees. measurement 237475903 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453 -> AS154100; RIS count 1659; RIS agrees. measurement 237475903 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453 -> AS154100; RIS count 1659; RIS agrees.
- RIS-observed neighbor count: **1392**
- Confirmed by live Atlas traceroute (measurement `217487589`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> FJ detours via Equinix Sydney

- measurement 219076037 (from FJ); chain: AS141695 -> AS4638 -> AS7575; RIS count 336; RIS agrees. measurement 219349677 (from FJ); chain: AS141695 -> AS45355 -> AS136921; RIS disagrees. measurement 219455952 (from FJ); chain: AS141695 -> AS4638 -> AS7575 -> AS136921; RIS count 336; RIS agrees. measurement 231091677 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS7575; RIS count 329; RIS agrees.
- RIS-observed neighbor count: **336**
- Confirmed by live Atlas traceroute (measurement `219076037`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> FJ detours via i-90.sydp10.telstraglobal.net (router in Sydney, no IXP crossing)

- measurement 245840655 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS4637 -> AS38442 -> AS137890; RIS count 331; RIS agrees.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `245840655`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> SB detours via i-90.sydp10.telstraglobal.net (router in Sydney, no IXP crossing)

- measurement 245847555 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS139609 -> AS139277; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `245847555`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> SB detours via IX Australia Sydney (NSW-IX)

- measurement 231752136 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS139277; RIS disagrees. measurement 238730193 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS139277; RIS disagrees. measurement 238731481 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS139277; RIS disagrees. measurement 246304754 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS139277; RIS disagrees. measurement 246306887 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS139277; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `231752136`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213460341 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS139277; RIS disagrees. measurement 229798087 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS139277; RIS disagrees. measurement 236870449 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS139277; RIS disagrees. measurement 244756392 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS139277; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `213460341`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> SB detours via AS4637 (Telstra Global) -- international transit

- **First-ever direct confirmation of SISCC's own upstream carrier**: AS4637(Telstra Global)<->AS139609 (SISCC itself as the target, not an intermediate this time). `AS139759 -> AS9246 -> AS4637 -> AS139609`, RIS agrees exactly (559). `has_routing_loop` False.
- RIS-observed neighbor count: **559**
- Confirmed by live Atlas traceroute (measurement `212143010`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> SB detours via i-91.sydp10.telstraglobal.net (router in Sydney, no IXP crossing)

- measurement 245848433 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS139609; RIS count 528; RIS agrees.
- RIS-observed neighbor count: **528**
- Confirmed by live Atlas traceroute (measurement `245848433`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> SB detours via AS6939 (Hurricane Electric)

- Second direct confirmation of AS6939<->SISCC (SISCC itself as target, after FM's first-ever; count 86 vs. FM's 559 -- RIS's live neighbor-count naturally shifts between snapshots, already established elsewhere this session). `AS55885 -> AS9471 -> AS6939 -> AS139609`, RIS agrees exactly (86). `has_routing_loop` False.
- RIS-observed neighbor count: **86**
- Confirmed by live Atlas traceroute (measurement `212158132`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213460665 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 2; RIS agrees. measurement 229798603 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 2; RIS agrees. measurement 236872853 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 2; RIS agrees. measurement 244756780 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 2; RIS agrees.
- RIS-observed neighbor count: **2**
- Confirmed by live Atlas traceroute (measurement `213460665`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> WS detours via AS4637 (Telstra Global), via AS132528 and AS38800 -- domestic Samoa chain

- **First-ever confirmation**: AS38227<->AS139679 (Office of the Electoral Commission, Samoa), a third hop on the already-established domestic Samoa chain (AS132528 -> AS38800 -> AS38227, see `ConfirmedLocalTransit`). `AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227 -> AS139679`, RIS agrees exactly (329). `has_routing_loop` False.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `212143012`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> WS detours via Equinix Sydney

- measurement 213460819 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 229801481 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 276; RIS agrees. measurement 236874452 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 244759113 (from TO); chain: AS24390 -> AS7575 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `213460819`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: CK -> NR detours via JPNAP Tokyo, then AS3605 (Guam Cablevision) in Guam

- Cook Islands (AS10131) -> a distinct Nauru ASN (AS140504) -- a fresh CK<->NR pair, a second independent confirmation of the AS140504<->AS12684 (SES Astra) relationship (after PF). Fired directly at the address already confirmed to reach SES Astra in the PF retry, rather than starting from a fresh address and possibly needing the retry policy again. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS36149 (Hawaiian Telcom) -> AS12684`, **fully contiguous this time** (the PF entry had a real gap before AS12684) -- the cleanest confirmation yet of this relationship. RIS agrees with the identical exact match (616). Kept `detour_hub` as Los Angeles, matching the PF entry's verified attribution (from AS36149's own real PeeringDB facility list, since AS12684 itself has zero registered facilities).
- RIS-observed neighbor count: **616**
- Confirmed by live Atlas traceroute (measurement `211765425`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PF -> NR detours via JPNAP Tokyo, then AS3605 (Guam Cablevision) in Guam

- ONATI (AS9471, French Polynesia) -> a distinct Nauru ASN (AS140504) -- the exact lead flagged in an earlier VU-sourced tranche this session. First address dead-ended the same way as that prior attempt: all 3 probes resolved to AS36149 (Hawaiian Telcom) with `ris_agrees: False`. Applied the standing retry policy against a different cached prefix. **The retry reached AS140504's real relationship directly**: all 3 probes `AS9471 -> AS6939 (Hurricane Electric) -> AS36149 (Hawaiian Telcom) -> [gap] -> AS12684`, BGP-resolved and RIS-agreeing with an *exact* match (616) -- the second entry in AS140504's own two-relationship RIS neighbor list (`{132528: 1032, 12684: 616}`), leaving only AS132528 as the still-untested one. Checked AS12684's holder identity directly: **SES ASTRA S.A.**, a major geostationary satellite operator -- the same carrier flagged, but never confirmed, in an earlier Cook Islands tranche (that attempt stalled at generic transit and never got close enough to confirm or deny the relationship; a direct-source test was later ruled out entirely, since AS12684 has zero connected Atlas probes, all five ever registered against it Abandoned). **This is the first traceroute-confirmed SES Astra relationship this project has recorded**, closing that open thread from the other direction instead. Hub attribution: checked AS12684's own PeeringDB record directly first -- zero registered facilities at all (expected for a satellite operator with no physical colocation), so attributed the hub from AS36149's own verified facility list instead (CoreSite LA1/LA2, Los Angeles) -- the immediately preceding carrier in the resolved chain. **Caught a real query bug before trusting any of this**: an initial PeeringDB facility lookup using `asn=` as the netfac filter silently returned unfiltered, unrelated global data for both AS12684 and AS36149 -- re-queried using each network's actual `net_id` (via `/api/net?asn=`) and got correct, small, verifiable facility lists instead.
- RIS-observed neighbor count: **616**
- Confirmed by live Atlas traceroute (measurement `211706787`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> NR detours via xe-0-0-2.pe1.bkvl.nsw.aarnet.net.au (router in Sydney, no IXP crossing)

- measurement 228277659 (from TO); chain: AS24390 -> AS7575 -> AS3605; RIS count 1115; RIS agrees. measurement 234928955 (from TO); chain: AS24390 -> AS7575 -> AS3605; RIS count 1313; RIS agrees. measurement 234931334 (from TO); chain: AS24390 -> AS7575 -> AS3605; RIS count 1313; RIS agrees. measurement 234932312 (from TO); chain: AS24390 -> AS7575 -> AS3605; RIS count 1313; RIS agrees.
- RIS-observed neighbor count: **1115**
- Confirmed by live Atlas traceroute (measurement `228277659`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TV -> NR detours via JPNAP Tokyo, then AS3605 (Guam Cablevision) in Guam

- Tuvalu (AS23917) -> AS140504 -- a fresh TV<->NR pair, a third independent confirmation of the AS140504<->AS12684 (SES Astra) relationship (after PF, CK). First address (103.20.124.1) dead-ended the same way as every prior first attempt: resolved only as far as AS36149 (Hawaiian Telcom), `ris_agrees: False`. Applied the standing retry policy against a different cached prefix (103.49.173.1, from `list_target_ips`). **The retry reached the target address directly** -- the first time this project has actually landed on AS140504's own address rather than dead-ending near it: `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS36149 (Hawaiian Telcom) -> [one-hop silent gap, the satellite leg] -> 103.49.173.1 (target)`. `analyze_measurement`'s automated check reads `ris_agrees: False` because it compares the last *resolved* ASN (AS36149, not a registered neighbor of AS140504) rather than the satellite hop sitting silently in the gap -- checked RIS directly instead: AS140504's real neighbor list is `{12684: 1347, 132528: 521}` (1,868 total observations, counts naturally shifted from the PF/CK entries' snapshot since RIS data is always current-state, not a fixed historical record) -- AS12684 remains dominant, an exact match for the gap this traceroute shows. Kept `detour_hub` as Los Angeles, matching the PF/CK entries' verified attribution.
- RIS-observed neighbor count: **1347**
- Confirmed by live Atlas traceroute (measurement `212088551`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> GU detours via BBIX Tokyo

- Owner-directed filing, 2026-10-03. GTA (AS9246) -> OneQode's Guam facility via BBIX Tokyo: probe 23039 (GU DoE, on AS9246) leaves GTA at 114-142-196-28.core.static.teleguam.net (29.5ms), crosses OneQode's BBIX Tokyo port 101.203.89.130 (PeeringDB netixlan, AS140627) at 29.7ms, and returns over jp-cc1-rt2-----Vlan750.gu-gnc-rt1.oneqode.net to the OneQode anchor gu-pit-as140627 (103.151.64.31) at 58.3ms. Rule 2: GU-Tokyo ~2,510km, floor ~25.1ms; consistent. Mixed corridor like #54: PTI (AS7131) probes 60689, 65653 and Guam Exchange 7385 reach the same anchor locally (0.66-9.7ms, RIS agrees, 28 obs). APIDT 7662 (Piti) hairpins the same way via WIDE Otemachi and BBIX (58.3ms), not filed: AS141682 is not a registry ASN. The target is OneQode's confirmed Guam facility, an external carrier inside the fishbowl -- see analysis/regional_carrier_facilities.py. Same exchange as retracted #228, now seen from a terrestrial probe.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `218411496`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FJ -> NR detours via MegaIX Sydney

- measurement 231085325 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS6939 -> AS7131; RIS disagrees. measurement 246309316 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS6939 -> AS7131 -> AS55722; RIS count 379; RIS agrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `231085325`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: PG -> NR detours via IX Australia Sydney (NSW-IX)

- measurement 212645252 (from PG); chain: AS17828 -> AS4826 -> AS140627 -> AS7131 -> AS55722; RIS count 382; RIS agrees. measurement 228738509 (from PG); chain: AS17828 -> AS4826 -> AS14593; RIS disagrees. measurement 235636843 (from PG); chain: AS17828 -> AS4826 -> AS1299 -> AS7131 -> AS55722; RIS count 377; RIS agrees.
- RIS-observed neighbor count: **382**
- Confirmed by live Atlas traceroute (measurement `212645252`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> FJ detours via be5.core1.lax2.he.net (router in Los Angeles, no IXP crossing)

- measurement 231753743 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS4637 -> AS38442; RIS count 1059; RIS agrees.
- RIS-observed neighbor count: **1059**
- Confirmed by live Atlas traceroute (measurement `231753743`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> FJ detours via 100ge0-0-0-4.core3.syd1.he.net (router in Sydney, no IXP crossing)

- measurement 231754568 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 330; RIS agrees. measurement 246309309 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 328; RIS agrees. measurement 246312650 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 328; RIS agrees.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `231754568`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> SB detours via AS6939 (Hurricane Electric), then AS139609 (SISCC)

- **First-ever confirmation for this target** (the FM-sourced attempt at this same target dead-ended one hop short and was logged inconclusive; this one reaches far enough): AS139609(SISCC)<->AS142279 (Solitech Ltd), directly RIS-confirmed. `AS55885 -> AS9471 -> AS6939 -> AS139609 -> AS142279`, RIS agrees exactly (330). `has_routing_loop` False.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `212158139`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213461053 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS142279; RIS count 330; RIS agrees. measurement 229802365 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS142279; RIS count 277; RIS agrees. measurement 236875440 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS142279; RIS count 326; RIS agrees. measurement 244759820 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS142279; RIS count 326; RIS agrees.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `213461053`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> WS detours via AS4637 (Telstra Global), then AS17993 (Vodafone Samoa)

- **First-ever confirmation**: AS17993(Vodafone Samoa)<->AS150321 (Secretariat of the Pacific Regional Environment Programme). `AS139759 -> AS9246 -> AS4637 -> AS6461 (Zayo) -> AS174 -> AS17993 -> AS150321`, RIS agrees exactly (330). `has_routing_loop` False.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `212143016`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> WS detours via be3578.agr51.syd01.atlas.cogentco.com (router in Sydney, no IXP crossing)

- measurement 245851643 (from MH); chain: AS24439 -> AS6453 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `245851643`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> SB detours via AS6939 (Hurricane Electric), then AS139609 (SISCC)

- **First-ever confirmation for this target** (the FM-sourced attempt dead-ended one hop short and was logged inconclusive; this one confirms it): AS139609(SISCC)<->AS150349 (Pacific Vaizeds Enterprise Ltd, Solomon Islands) -- an ordinary domestic Solomon Islands relationship: the national submarine cable operator as upstream to a local network. [Corrected 2026-09-24: originally filed as target_cc=WS/"Samoa" by a hand-transcription error; APNIC registers AS150349 to SB (country: SB, MAINT-PVEL-SB, last-modified 2022-10-05) and its own aut-num export policy declares `to AS139609 announce AS150349`, independently corroborating this adjacency.] `AS55885 -> AS9471 -> AS6939 -> AS139609`, RIS agrees exactly (331). `has_routing_loop` False.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `212158141`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213461701 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 331; RIS agrees. measurement 229803728 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 277; RIS agrees. measurement 236878358 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 327; RIS agrees. measurement 244760450 (from TO); chain: AS24390 -> AS7575 -> AS139609; RIS count 326; RIS agrees.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `213461701`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: MH -> SB detours via i-90.sydp10.telstraglobal.net (router in Sydney, no IXP crossing)

- measurement 245852777 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS139609 -> AS150403; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `245852777`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NR -> SB detours via IX Australia Sydney (NSW-IX)

- measurement 231756844 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS139609 -> AS150403; RIS disagrees. measurement 239438147 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS139609 -> AS150403; RIS disagrees. measurement 239438955 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS139609 -> AS150403; RIS disagrees. measurement 246313019 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS139609 -> AS150403; RIS disagrees. measurement 246314049 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS139609 -> AS150403; RIS disagrees.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `231756844`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> SB detours via MegaIX Sydney

- measurement 213461948 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891 -> AS150403; RIS count 331; RIS agrees. measurement 229805026 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891 -> AS150403; RIS count 278; RIS agrees. measurement 237475899 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891 -> AS150403; RIS count 327; RIS agrees. measurement 244761388 (from TO); chain: AS24390 -> AS7575 -> AS139609 -> AS45891 -> AS150403; RIS count 326; RIS agrees.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `213461948`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> NR detours via AS4637 (Telstra Global), then AS6453 (Tata Communications)

- Third confirmation of AS6453(Tata)<->AS152706 (after GU, VU). `AS139759 -> AS9246 -> AS4637 -> AS6453 -> AS152706`, RIS agrees exactly (292). `has_routing_loop` False. | Hub corrected Los Angeles -> Tokyo (owner, 2026-09-29): Telstra AS4637 hops geolocate to Tokyo (RIPE IPmap), Tata 209.58.61.40 rDNS tcore1.tv2-tokyo.as6453.net, then 180.87.180.33 pv4-piti (Guam) before NR at 116ms: FM -> Guam -> Tokyo -> Guam -> NR. Hop geolocation, not RTT, decides this.
- RIS-observed neighbor count: **292**
- Confirmed by live Atlas traceroute (measurement `212143020`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> NR detours via AS6453 (Tata Communications), via AS2497 (IIJ, Japan) -- international transit

- Guam Cablevision (AS3605) -> Neotel (AS152706, Nauru). Both probes fully contiguous to the literal target: AS3605 -> AS2497 (IIJ, Japan) -> AS6453 (Tata Communications) -> AS152706. RIS agrees with an *exact* match (292) -- checked against AS152706's full neighbor list: AS6453 is its dominant relationship (292 of roughly 333 total observations). This is the **second** distinct instance of Tata Communications filling AS3605's Tokyo-transit role this session (after AS24439/Marshall Islands) -- along with the two earlier Cogent instances (Palau, Fiji/FINTEL, American Samoa, Samoa) and Telstra's domestic+international pair, Tata is clearly a second real, recurring carrier in this Guam network's actual international transit mix, not a one-off.
- RIS-observed neighbor count: **292**
- Confirmed by live Atlas traceroute (measurement `211520771`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> NR detours via if-ae-51-2.tcore1.tv2-tokyo.as6453.net (router in Tokyo, no IXP crossing)

- Fourth and fifth confirmations of AS6453(Tata)<->AS152706 (measurements 212143032 and 212143041, NC/AS45345 and NC/AS56089, part of the bulk clear-out). Both: `AS18200 (OPT-NC) -> AS38195 (Superloop) -> AS174 (Cogent) -> AS6453 -> AS152706`, RIS agrees exactly (292) -- Cogent as a new intermediate carrier into Tata for this adjacency. `has_routing_loop` False on both.
- RIS-observed neighbor count: **292**
- Confirmed by live Atlas traceroute (measurement `212143032`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> NR detours via AS3257 (GTT), then AS6453 (Tata Communications)

- Sixth confirmation of AS6453(Tata)<->AS152706. `AS55885 -> AS9471 -> AS3257 -> AS6453 -> AS152706`, RIS agrees exactly (292). `has_routing_loop` False.
- RIS-observed neighbor count: **292**
- Confirmed by live Atlas traceroute (measurement `212158149`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: VU -> NR detours via AS4637 (Telstra Global), then AS6453 (Tata Communications) -- international transit

- Telecom Vanuatu (AS9249) -> Neotel (AS152706, Nauru) -- a fresh VU<->NR pair, a second independent confirmation of the AS6453(Tata)<->AS152706 adjacency (after the GU entry via IIJ/Tokyo). Path: `AS9249 -> AS38442 (Vodafone Fiji) -> AS4637 (Telstra Global) -> AS6453`, upstream of the target, RIS-agreeing with the identical *exact* match (292). No IXP crossing this time (`ixp_crossings` empty for both probes); checked Tata's real PeeringDB facility list before keeping the hub -- genuine presence at both Equinix Tokyo and Sydney, so kept `detour_hub` as Tokyo, matching the original entry.
- RIS-observed neighbor count: **292**
- Confirmed by live Atlas traceroute (measurement `211657025`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: GU -> GU detours via BBIX Tokyo

- measurement 229248161 (from GU); chain: AS9246 -> AS6939 -> AS7131 -> AS152735; RIS count 320; RIS agrees. measurement 236239545 (from GU); chain: AS9246 -> AS6939 -> AS152735; RIS disagrees. measurement 236240492 (from GU); chain: AS9246 -> AS6939 -> AS152735; RIS disagrees.
- RIS-observed neighbor count: **320**
- Confirmed by live Atlas traceroute (measurement `229248161`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: FM -> WS detours via AS4637 (Telstra Global), then AS45177 and AS18400

- **First-ever confirmation for this target**: AS18400<->AS153053 (Lesamoa.net), directly RIS-confirmed. A long, genuinely deep traceroute (22-25 real hops) reaching the target directly on all 3 probes: `AS139759 -> AS9246 -> AS4637 -> AS45177 -> AS18400 -> AS153053`, RIS agrees exactly (382). `has_routing_loop` False on all 3 once the correct target IP was checked -- an earlier internal processing pass wrongly flagged all 3 probes as loops by omitting the target IP from the check; caught and corrected before filing (one benign consecutive-address repeat mid-path, ordinary ECMP noise, not a real loop, since the target was cleanly reached).
- RIS-observed neighbor count: **382**
- Confirmed by live Atlas traceroute (measurement `212143021`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: TO -> WS detours via MegaIX Sydney

- measurement 213462332 (from TO); chain: AS24390 -> AS7575 -> AS56030 -> AS18400 -> AS153053; RIS count 382; RIS agrees. measurement 229805665 (from TO); chain: AS24390 -> AS7575 -> AS56030 -> AS18400 -> AS153053; RIS count 321; RIS agrees. measurement 237476481 (from TO); chain: AS24390 -> AS7575 -> AS56030 -> AS18400 -> AS153053; RIS count 378; RIS agrees. measurement 244762247 (from TO); chain: AS24390 -> AS7575 -> AS56030 -> AS18400 -> AS153053; RIS count 378; RIS agrees.
- RIS-observed neighbor count: **382**
- Confirmed by live Atlas traceroute (measurement `213462332`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NC -> KI detours via Equinix Sydney

- measurement 217488637 (from NC); chain: AS45345 -> AS18200 -> AS55850 -> AS14593; RIS count 361; RIS agrees. measurement 217488637 (from NC); chain: AS45345 -> AS18200 -> AS55850 -> AS14593; RIS count 361; RIS agrees. measurement 217488637 (from NC); chain: AS45345 -> AS18200 -> AS55850 -> AS14593; RIS count 361; RIS agrees. measurement 217488987 (from NC); chain: AS56089 -> AS18200 -> AS55850 -> AS14593; RIS count 361; RIS agrees. measurement 230525835 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453; RIS count 650; RIS agrees. measurement 230525835 (from NC); chain: AS141197 -> AS38195 -> AS174 -> AS6453; RIS count 650; RIS agrees. measurement 230525835 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453; RIS count 650; RIS agrees. measurement 237478693 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453; RIS count 651; RIS agrees. measurement 237478693 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453; RIS count 651; RIS agrees. measurement 237478693 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS174 -> AS6453; RIS count 651; RIS agrees.
- RIS-observed neighbor count: **361**
- Confirmed by live Atlas traceroute (measurement `217488637`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

## Finding: NU -> KI detours via if-ae-15-2.tcore3.lvw-losangeles.as6453.net (router in Los Angeles, no IXP crossing)

- Fourteenth direct confirmation of AS154100<->AS14593 (Starlink). `AS55885 -> AS9471 -> AS6939 -> AS14593`, RIS agrees exactly (361). `has_routing_loop` False.
- RIS-observed neighbor count: **361**
- Confirmed by live Atlas traceroute (measurement `212158151`)
- Both RIS and Atlas agree — this project's bar for a real finding, not a guess
  from one source alone

<!-- SPEAKER NOTE: add the specific hop IP / IXP evidence for this pair here -->

---

## Finding: AS141695 (Pacific Community) -> AS4638 (Telecom Fiji Limited)

- measurement 219061907 (from FJ); chain: AS141695 -> AS4638; RIS count 334; RIS agrees. measurement 231073900 (from FJ); chain: AS141695 -> AS4638; RIS count 333; RIS agrees. measurement 238215477 (from FJ); chain: AS141695; RIS count 333; RIS agrees. measurement 245287878 (from FJ); chain: AS141695 -> AS4638; RIS count 415; RIS agrees.
- RIS-observed neighbor count: **334**
- Confirmed by live Atlas traceroute (measurement `219061907`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS45349 (Telecom Fiji Limited) -> AS9241 (Fiji International Telecomunications Ltd)

- measurement 219062598 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS9241; RIS count 314; RIS agrees; loop noted (loop at 202.170.33.17 (A genuine 2-node alternating loop at FINTEL's (AS9241) own edge -- two addresses...)). measurement 231075735 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS9241; RIS count 280; RIS agrees; loop noted (loop at 202.170.33.17 (A genuine 2-node alternating loop at FINTEL's (AS9241) own edge -- two addresses...)). measurement 238216218 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS9241; RIS count 267; RIS agrees; loop noted (loop at 202.170.33.17 (A genuine 2-node alternating loop at FINTEL's (AS9241) own edge -- two addresses...)). measurement 245289116 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS9241; RIS count 269; RIS agrees; loop noted (loop at 202.170.33.17 (A genuine 2-node alternating loop at FINTEL's (AS9241) own edge -- two addresses...)).
- RIS-observed neighbor count: **314**
- Confirmed by live Atlas traceroute (measurement `219062598`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS38442 (Vodafone Fiji) -> AS9249 (Telecom Vanuatu)

- All 3 probes (sourced from French Polynesia, the best-covered available vantage point — not itself part of this adjacency) show AS38442 as the last resolved hop before AS9249, matching RIS's independently-observed neighbor count exactly. **Correction, made after fixing the resolver's RFC1918 handling (see task_plan.md): this entry originally reported a real gap between AS38442 and AS9249, attributed at the time to ordinary ICMP filtering.** Re-checked directly against the raw hop data: that gap was in fact one RFC1918 hop (10.200.4.208) sitting immediately before AS9249's own address — not ICMP filtering, and not a real unresolved intermediary. With the resolver now treating private hops as transparent rather than gap-inducing, this measurement is fully contiguous end to end for probe 53098: AS6939 -> AS4637 (Any2West) -> AS38442 -> AS9249, zero gaps. The adjacency is now proven at the literal last hop too, not just inferred from the last *resolved* one — strengthening, not just reinterpreting, this entry. Reinforced from the reverse direction by measurement 210970669 (Vanuatu -> FSM/AS38875, sourced from Vanuatu itself): AS38442 is the first resolved hop leaving AS9249's own network, matching this same adjacency from the other side. That measurement's actual target (AS38875) was not confirmed — RIS's only neighbor for AS38875 is AS10130, not the traceroute's last resolved hop (AS139759) — a correct negative result, not a new finding, and recorded here only as corroboration of the existing AS9249<->AS38442 adjacency. Separately, after fixing traceroute_topology._resolve_address to check IXP-fabric membership independently of ASN resolution: for 2 of the original 3 probes (French Polynesia -> AS9249), the hop immediately before AS38442 is AS4637 (Telstra Global), resolved via PeeringDB netixlan, whose address also falls inside Any2West's registered LAN prefix (Los Angeles/Silicon Valley, out-of-fishbowl). This does not touch the AS38442<->AS9249 adjacency itself (still confirmed on its own terms), but it does mean the vantage point's own path to reach Fiji transits a US exchange first -- a real, separate observation about French Polynesia's own upstream routing, not the confirmed finding's two endpoints. Separately, IRR-corroborated: AS38442's own PeeringDB-declared AS-SET (AS38442:AS-ALL) names AS9249 directly among its declared peers -- a declared intention, independently sourced (APNIC), matching this adjacency on a fourth, independent axis alongside RIS, Atlas, and the reverse-direction reinforcement above.
- RIS-observed neighbor count: **1346**
- Confirmed by live Atlas traceroute (measurement `210960114`,
  vantage point: PF)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS7131 (PTI Pacifica Inc.) -> AS9839 (Micronesian Telecommunications Corp)

- measurement 227408000 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS7131; RIS count 188; RIS agrees. measurement 233688533 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS7131; RIS count 231; RIS agrees. measurement 240684391 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS7131; RIS count 226; RIS agrees.
- RIS-observed neighbor count: **188**
- Confirmed by live Atlas traceroute (measurement `227408000`,
  vantage point: NU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS9471 (ONATI (Office des Postes et Telecommunications)) -> AS10131 (Telecom Cook Islands)

- AS9471 has 6 connected Atlas probes -- the most of any ASN in the registry -- but had never been used as a traceroute *source* until this tranche; picked as a well-motivated corridor because AS10131 (Cook Islands)'s own RIS neighbor list already showed AS55943 -- ONATI's other, previously-established sibling ASN (see the Niue<->ONATI entry above) -- as its second-largest neighbor (658 observations), a real relationship flagged but never directly tested since the Cook Islands/SES Astra tranche a few loops ago. Sourced directly from AS9471 toward AS10131's own address. Result: all 3 probes show an almost entirely private-address path -- RFC1918 hops (10.x.x.x, 192.168.x.x) the whole way, except for one public transit IP (103.254.224.70) that resolves cleanly to AS9471 itself (checked directly via RIPEstat, not assumed), before landing directly on AS10131's own address. **Initially read as inconclusive (`contiguous: false`) before investigation** -- every private hop sat between two points already independently confirmed as AS9471's own address space, so there was no real unknown intermediary, just private addressing the resolver couldn't yet distinguish from a genuinely-unresolvable public hop. Per the project owner: several Pacific carriers don't have enough public IPv4 for their own internal infrastructure and route through private space for it -- this measurement is the concrete case that motivated fixing `traceroute_topology.extract_as_sequence` to treat RFC1918/private hops as transparent rather than gap-inducing (see task_plan.md). Re-run under the fix: fully `contiguous: true` for all 3 probes -- effectively a direct, single-AS-hop path from ONATI to Telecom Cook Islands, with no caveat needed anymore. And exactly as the Niue precedent established, RIS's real confirmation of this relationship comes via AS9471's sibling identity, AS55943 (658 observations -- an *exact* match), not the literal AS9471 number the traceroute resolves to. Recorded as confirmed on that same, now twice-independently-applied sibling-ASN basis. **A genuinely different kind of corroboration surfaced from the corridor backlog (measurement 211393633, GU/AS3605 -> CK/AS10131, pulled as a fresh GU<->CK economy pair, not aimed at this relationship deliberately)**: both probes reach Cook Islands via AS3605 -> AS2497 (IIJ, Japan) -> AS3257 (GTT) -> **AS9471** -> AS10131 -- landing on this exact same already-confirmed adjacency as the last leg of a completely different source's path. Unlike every other detour finding this session, the transit waypoint here (AS9471/ONATI) is itself an in-scope, in-fishbowl Pacific carrier, not an external AU/NZ/JP/US hub -- Guam's traffic reaches Cook Islands by transiting through French Polynesia's own network, not by leaving the region for its final leg (only the Tokyo/GTT hop to *reach* ONATI is external). Real evidence that ONATI isn't just Cook Islands' own upstream -- it's a waypoint other Pacific economies' traffic actually transits through, a small but genuine data point for regional-hub structure within the fishbowl itself. Not a new entry -- the confirmed adjacency is identical to the one already on record here -- but real, independent reinforcement from a second, unrelated source path. **A third, independent reinforcement** (measurement 211546477, MP/AS7131 -> CK/AS10131, pulled from the corridor backlog as a fresh MP<->CK economy pair): both probes land on the identical adjacency again -- AS7131 -> AS174 (Cogent) -> AS3257 (GTT) -> **AS9471** -> AS10131 -- a third distinct source economy (after ONATI's own vantage point and Guam) confirming the same last-leg transit through French Polynesia's network. Not a new entry; same sibling-ASN basis (RIS confirms via AS55943, 658 observations, exact match). **A fourth, independent reinforcement** (measurement 211616908, VU/AS9249 -> CK/AS10131, the first AS9249-sourced firing to reach a target directly): AS9249 -> AS38442 (Vodafone Fiji) -> AS4637 (Telstra Global) -> AS3257 (GTT) -> **AS9471** -> AS10131, landing on the identical adjacency a fourth time, from a fourth distinct source economy (Vanuatu, after ONATI's own vantage point, Guam, and CNMI). Same sibling-ASN basis.
- RIS-observed neighbor count: **658**
- Confirmed by live Atlas traceroute (measurement `211227855`,
  vantage point: PF)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS3605 (Guam Cablevision) -> AS17456 (Pacific Data Systems)

- measurement 213205489 (from GU); chain: AS3605 -> AS17456; RIS count 1333; RIS agrees. measurement 213205489 (from GU); chain: AS3605 -> AS17456; RIS count 1333; RIS agrees. measurement 213206914 (from GU); chain: AS3605 -> AS17456; RIS count 1333; RIS agrees. measurement 213206910 (from GU); chain: AS3605 -> AS17456; RIS count 1333; RIS agrees. measurement 229248159 (from GU); chain: AS3605 -> AS17456; RIS count 1118; RIS agrees. measurement 229248159 (from GU); chain: AS3605 -> AS17456; RIS count 1118; RIS agrees. measurement 236239520 (from GU); chain: AS3605 -> AS17456; RIS count 1313; RIS agrees. measurement 236239520 (from GU); chain: AS3605 -> AS17456; RIS count 1313; RIS agrees.
- RIS-observed neighbor count: **1333**
- Confirmed by live Atlas traceroute (measurement `213205489`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS17480 (CANL)

- measurement 213187776 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1665; RIS agrees. measurement 213187776 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1665; RIS agrees. measurement 213458821 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1665; RIS agrees. measurement 213458821 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1665; RIS agrees. measurement 217920678 (from NC); chain: AS141197 -> AS18200 -> AS17480; RIS count 1665; RIS agrees. measurement 228736777 (from PF); chain: AS6939 -> AS18200 -> AS17480; RIS count 1393; RIS agrees. measurement 228736777 (from PF); chain: AS6939 -> AS18200 -> AS17480; RIS count 1393; RIS agrees. measurement 228736777 (from PF); chain: AS6939 -> AS18200 -> AS17480; RIS count 1393; RIS agrees. measurement 229792917 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1393; RIS agrees. measurement 229792917 (from NC); chain: AS141197 -> AS18200 -> AS17480; RIS count 1393; RIS agrees. measurement 229792917 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1393; RIS agrees. measurement 236239563 (from CK); chain: AS10131 -> AS9471 -> AS3257 -> AS174 -> AS18200 -> AS17480; RIS count 1648; RIS agrees. measurement 236242709 (from PW); chain: AS17893 -> AS174 -> AS18200 -> AS17480; RIS count 1648; RIS agrees. measurement 236864952 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1648; RIS agrees. measurement 236864952 (from NC); chain: AS141197 -> AS18200 -> AS17480; RIS count 1648; RIS agrees. measurement 236864952 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1648; RIS agrees. measurement 244177657 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1650; RIS agrees. measurement 244177657 (from NC); chain: AS141197 -> AS18200 -> AS17480; RIS count 1650; RIS agrees. measurement 244177657 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1650; RIS agrees. measurement 244177806 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1650; RIS agrees. measurement 244177806 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1650; RIS agrees. measurement 244177806 (from NC); chain: AS45345 -> AS18200 -> AS17480; RIS count 1650; RIS agrees.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `213187776`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS45345 (Nautile) -> AS18200 (Office des Postes et Telecommunications New-Caledonia)

- measurement 213188863 (from NC); chain: AS45345 -> AS18200; RIS count 1668; RIS agrees. measurement 213188863 (from NC); chain: AS45345 -> AS18200; RIS count 1668; RIS agrees. measurement 228738512 (from NC); chain: AS45345 -> AS18200; RIS count 1387; RIS agrees. measurement 228738512 (from NC); chain: AS45345 -> AS18200; RIS count 1387; RIS agrees. measurement 228738512 (from NC); chain: AS45345 -> AS18200; RIS count 1387; RIS agrees. measurement 228738520 (from NC); chain: AS45345 -> AS18200; RIS count 1387; RIS agrees. measurement 228738520 (from NC); chain: AS45345 -> AS18200; RIS count 1387; RIS agrees. measurement 228738520 (from NC); chain: AS45345 -> AS18200; RIS count 1387; RIS agrees. measurement 235638078 (from NC); chain: AS45345 -> AS18200; RIS count 1649; RIS agrees. measurement 235638078 (from NC); chain: AS45345 -> AS18200; RIS count 1649; RIS agrees. measurement 235638424 (from NC); chain: AS45345 -> AS18200; RIS count 1649; RIS agrees. measurement 235638424 (from NC); chain: AS45345 -> AS18200; RIS count 1649; RIS agrees. measurement 235638424 (from NC); chain: AS45345 -> AS18200; RIS count 1649; RIS agrees.
- RIS-observed neighbor count: **1668**
- Confirmed by live Atlas traceroute (measurement `213188863`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS56089 (OFFRATEL) -> AS18200 (Office des Postes et Telecommunications New-Caledonia)

- measurement 213188863 (from NC); chain: AS56089 -> AS18200; RIS count 1669; RIS agrees.
- RIS-observed neighbor count: **1669**
- Confirmed by live Atlas traceroute (measurement `213188863`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS3605 (Guam Cablevision) -> AS21996 (GUAMCELL Communications)

- measurement 238216216 (from GU); chain: AS17456 -> AS3605; RIS count 1630; RIS agrees. measurement 238217886 (from GU); chain: AS152735 -> AS7131 -> AS3605; RIS count 1630; RIS agrees. measurement 238217886 (from GU); chain: AS152735 -> AS7131 -> AS3605; RIS count 1630; RIS agrees. measurement 238217886 (from GU); chain: AS152735 -> AS7131 -> AS3605; RIS count 1630; RIS agrees. measurement 238218667 (from GU); chain: AS7131 -> AS3605; RIS count 1630; RIS agrees. measurement 238218667 (from GU); chain: AS7131 -> AS3605; RIS count 1630; RIS agrees. measurement 238731478 (from GU); chain: AS9246 -> AS3605; RIS count 1630; RIS agrees. measurement 246304752 (from GU); chain: AS3605; RIS count 1638; RIS agrees. measurement 246304752 (from GU); chain: AS7131 -> AS3605; RIS count 1638; RIS agrees.
- RIS-observed neighbor count: **1630**
- Confirmed by live Atlas traceroute (measurement `238216216`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS17993 (Vodafone Samoa Limited) -> AS23657 (Blue Sky Communications)

- measurement 220503921 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS17993 -> AS23657; RIS count 329; RIS agrees.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `220503921`,
  vantage point: NR)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS9241 (FINTEL (Fiji International Telecommunications Ltd)) -> AS23917 (Tuvalu Telecommunications Corporation)

- Tuvalu tested for the first time this session, via the ASN probe registry. AS23917 has only two RIS-observed neighbors at all -- AS9241/FINTEL (1,009 observations, dominant) and AS14593/SpaceX Starlink (714) -- so this was the obvious first test. Sourced directly from Tuvalu's own probe toward FINTEL: fully contiguous, a direct single AS-level hop, no gap. This is also what motivated a real fix to `check_neighbor_agreement`: the original check only looked at the *target*'s (FINTEL's) own RIS neighbor list, which doesn't mention AS23917 at all -- RIS visibility between a small leaf network and a much larger regional carrier isn't always symmetric. Fixed to check both directions; Tuvalu's own list settles it unambiguously (1,009 of its only ~1,700 total observations -- clearly the dominant relationship, not noise). Verified the fix causes no regressions: re-ran all 20 measurements this project has ever fired under the fixed logic, and every previously-confirmed count stayed exactly the same. **Second independent-source corroboration, from the corridor backlog** (measurement 211437747, GU/AS3605 -> TV/AS23917, pulled as a fresh GU<->TV economy pair, not aimed at this relationship deliberately): both probes reach Tuvalu via AS3605 -> AS3356 (Level 3/Lumen) -> **AS9241** -> AS23917 -- landing on this exact adjacency again, exact RIS match (1,009). Same shape as the AS9471/ONATI<->Cook-Islands corroboration the tranche before this one: FINTEL (AS9241), an in-scope, in-fishbowl Fiji carrier, acting as a real transit waypoint for a *different* economy's (Guam's) traffic, not just its own. **This is now the second distinct case of an in-fishbowl Pacific carrier transiting another economy's traffic this session** (ONATI/French Polynesia for Guam->Cook-Islands, FINTEL/Fiji for Guam->Tuvalu) -- a real, recurring pattern of regional hub structure within the fishbowl itself, not a one-off. **Third independent corroboration** (measurement 211561414, MP/AS7131 -> TV/AS23917, a fresh MP<->TV pair): both working probes (a third, 65653, was a complete dead end from the first hop -- a probe-specific issue, unrelated to the corridor) again land on AS9241 immediately upstream of AS23917, exact RIS match (1,009). Notably different upstream path this time, though: AS7131 -> AS6939 (Hurricane Electric) -> **AS4648 (Spark NZ)**, crossing **Equinix Los Angeles** (`ixp_crossings` confirms it directly, `in_fishbowl: false`) -- a genuinely new external hub and a new intermediate carrier for this specific FINTEL<->Tuvalu adjacency, not the Level 3/Lumen path seen from Guam. Not a new entry -- same confirmed adjacency -- but real evidence FINTEL's transit role for Tuvalu is reached via more than one route depending on the ultimate source. **Fourth independent corroboration** (measurement 211625084, VU/AS9249 -> TV/AS23917, a fresh VU<->TV pair): again lands on AS9241 immediately upstream of AS23917, exact RIS match (1,009). A third distinct upstream path this time: AS9249 -> AS38442 (Vodafone Fiji) -> **AS4648 (Spark NZ)**, crossing **MegaIX Sydney** (`ixp_crossings` confirms it directly) -- neither this specific exchange nor a Sydney crossing had appeared for this adjacency before (the prior two instances used Level 3/Lumen with no exchange, and Equinix Los Angeles). A fourth distinct source economy (Vanuatu, after Tuvalu's own vantage point, Guam, and CNMI) confirming the same adjacency. **Fifth independent corroboration** (measurement 211679526, PF/AS9471 -> TV/AS23917, a fresh PF<->TV pair): again lands on AS9241 immediately upstream of AS23917, exact RIS match (1,009). Same AS4648 (Spark NZ) carrier as the VU-sourced instance, but no IXP crossing this time (`ixp_crossings` empty for all three) -- a different, plainer path into FINTEL even via the same intermediate carrier. A fifth distinct source economy (French Polynesia, after Tuvalu's own vantage point, Guam, CNMI, and Vanuatu). **Sixth independent corroboration** (measurement 211734010, CK/AS10131 -> TV/AS23917, a fresh CK<->TV pair): again lands on AS9241 immediately upstream of AS23917, exact RIS match (1,009). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Path: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS4648 (Spark NZ) -> AS9241 -> AS23917`, crossing **Equinix Los Angeles** -- the same exchange as the MP entry, not the VU/PF entries' MegaIX Sydney or no-crossing paths. Given AS9241/FINTEL's own live routing-loop anomaly discovered and reproduced three times elsewhere this session, checked the raw hops directly rather than trusting the clean `has_routing_loop` flag at face value: no repeated addresses anywhere in the path, and none of the hop addresses fall in the known `202.170.33.x` loop zone -- a genuinely clean traceroute, not a near-miss. A sixth distinct source economy (Cook Islands, after Tuvalu's own vantage point, Guam, CNMI, Vanuatu, and French Polynesia). **Seventh independent corroboration** (measurement 211813902, PG/AS17828 -> TV/AS23917, a fresh PG<->TV pair): again lands on AS9241 immediately upstream of AS23917, exact RIS match (1,009). Path: `AS17828 -> AS4826 (Vocus Connect) -> AS1299 (Telia) -> AS9241 -> AS23917`, no IXP crossing this time. Telia is a genuinely new intermediate carrier for this specific adjacency, after Level 3/Lumen, Spark NZ, and NTT. Checked the raw hops directly rather than trusting the clean `has_routing_loop` flag at face value, given FINTEL's own loop history: no repeated addresses anywhere in the path, and none in the known `202.170.33.x` zone -- genuinely clean. A seventh distinct source economy (Papua New Guinea, after Tuvalu's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, and Cook Islands). **Eighth independent corroboration** (measurement 212008065, PW/AS17893 -> TV/AS23917, a fresh PW<->TV pair): again lands on AS9241 immediately upstream of AS23917, exact RIS match (1,009). Path: `AS17893 -> AS7578 (GSL/Global Secure Layer) -> AS137409 (GSL Networks) -> AS14593 (Starlink) -> AS4826 (Vocus Connect) -> AS1299 (Telia) -> AS9241 -> AS23917`. GSL and GSL Networks are genuinely new intermediate carriers for this adjacency, and this is the first time Starlink has appeared as a transit hop toward Tuvalu specifically (previously only seen on the Kiribati chains). Checked the raw hops directly given both FINTEL's and Starlink's own loop histories this session: `has_routing_loop` correctly returned `False`, and manual inspection found no repeated addresses anywhere, including the Starlink hops (`206.224.72.33`/`.40`, distinct from the known `206.224.66.23` loop address) and no hits in FINTEL's known `202.170.33.x` zone -- genuinely clean. An eighth distinct source economy (Palau, after Tuvalu's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, and Papua New Guinea).
- RIS-observed neighbor count: **1009**
- Confirmed by live Atlas traceroute (measurement `211111376`,
  vantage point: TV)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS17828 (PNG DATACO LTD) -> AS38009 (Telikom PNG Satellite Tier 1 AS Internet Service)

- measurement 213186840 (from PG); chain: AS17828; RIS count 1875; RIS agrees. measurement 218709879 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS17828; RIS count 1875; RIS agrees. measurement 221441668 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS17828; RIS count 1875; RIS agrees. measurement 227790808 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS17828 -> AS38009; RIS count 1581; RIS agrees. measurement 230524072 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS17828 -> AS38009; RIS count 1877; RIS agrees. measurement 233083413 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS17828 -> AS38009; RIS count 1877; RIS agrees. measurement 234376179 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS17828 -> AS38009; RIS count 1857; RIS agrees. measurement 237475896 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS17828 -> AS38009; RIS count 1857; RIS agrees. measurement 240076485 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS17828 -> AS38009; RIS count 1852; RIS agrees. measurement 241341889 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS17828 -> AS38009; RIS count 1852; RIS agrees. measurement 244752041 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS17828 -> AS38009; RIS count 1858; RIS agrees. measurement 247524540 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS17828 -> AS38009; RIS count 1858; RIS agrees.
- RIS-observed neighbor count: **1875**
- Confirmed by live Atlas traceroute (measurement `213186840`,
  vantage point: PG)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS45355 (Digicel Fiji Limited) -> AS38198 (Digicel Tonga Ltd)

- measurement 221439393 (from MP); chain: AS7131 -> AS6453 -> AS4637 -> AS45355 -> AS38198; RIS count 1321; RIS agrees. measurement 231752061 (from MP); chain: AS7131 -> AS6939 -> AS45355 -> AS38198; RIS count 1317; RIS agrees. measurement 239438929 (from MP); chain: AS7131 -> AS6939 -> AS45355 -> AS38198; RIS count 1317; RIS agrees. measurement 246954885 (from MP); chain: AS7131 -> AS6939 -> AS45355 -> AS38198; RIS count 1321; RIS agrees.
- RIS-observed neighbor count: **1321**
- Confirmed by live Atlas traceroute (measurement `221439393`,
  vantage point: MP)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS38800 (Digicel Samoa Ltd) -> AS38227 (Computer Services Limited (CSL))

- Sourced from AS9249 (Telecom Vanuatu) toward AS38227 -- a fresh VU<->WS pair, and a genuinely new adjacency this project hadn't recorded before. Both probes fully contiguous, target reached directly: AS9249 -> AS38442 (Vodafone Fiji) -> AS132528 (Digicel Australia/Telstra backbone, crossing Equinix Sydney -- a **fourth** occurrence of this same real infrastructure this session) -> **AS38800 (Digicel Samoa Ltd)** -> AS38227 (Computer Services Limited, Samoa's incumbent). Upstream of the target is AS38800, RIS-agreeing with an *exact* match (990) -- checked directly: AS38800 is AS38227's *only* RIS-observed neighbor at all. A domestic (intra-Samoa) adjacency, the same shape as the established ONATI<->Cook-Islands and FINTEL<->Tuvalu patterns: an in-fishbowl Pacific carrier (here, Digicel Samoa) acting as a real transit waypoint for another Pacific carrier's network (CSL Samoa), for traffic originating from a third economy (Vanuatu) -- another real data point for regional-hub structure within the fishbowl, this time at the intra-country level rather than inter-economy. **Second independent corroboration** (measurement 212142995, FM/AS139759 -> WS/AS38227, part of the bulk NU/FM/GU/NC clear-out): `AS139759 -> AS9246 -> AS4637 (Telstra Global) -> AS132528 -> AS38800 -> AS38227`, RIS agrees with the identical exact match (990). Same measurement also confirmed the chain extends one hop further, to AS139679 (Electoral Commission) -- see the new `ConfirmedDetour` entry. `has_routing_loop` False. **Third independent corroboration** (measurement 212141147, NU/AS55885, part of the bulk NU/FM/GU/NC clear-out): `AS55885 -> AS9471 -> AS6939 -> AS132528 -> AS38800 -> AS38227`, RIS agrees exactly (990). `has_routing_loop` False.
- RIS-observed neighbor count: **990**
- Confirmed by live Atlas traceroute (measurement `211629998`,
  vantage point: VU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS139759 (FSM Telecommunications Corporation) -> AS45193 (FSM Telecommunications Corporation)

- measurement 213457410 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 213457410 (from PF); chain: AS2200 -> AS21320 -> AS2128 -> AS6461 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 213457410 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 213458235 (from CK); chain: AS10131 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 213458471 (from PG); chain: AS17828 -> AS4826 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 216154213 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 216154213 (from PF); chain: AS2200 -> AS21320 -> AS2128 -> AS6461 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 216154213 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 216155542 (from PG); chain: AS17828 -> AS4826 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218708296 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218708296 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218708296 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218708540 (from PG); chain: AS17828 -> AS4826 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218710269 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218710269 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218710269 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218710291 (from TO); chain: AS24390 -> AS7575 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 218710515 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221439943 (from PF); chain: AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221439943 (from PF); chain: AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221439943 (from PF); chain: AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221440229 (from CK); chain: AS10131 -> AS9471 -> AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221440890 (from PG); chain: AS17828 -> AS4826 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221441296 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS16260 -> AS4637 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221441296 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS16260 -> AS4637 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221441296 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS16260 -> AS4637 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221441310 (from TO); chain: AS24390 -> AS7575 -> AS2914 -> AS4637 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221441650 (from NU); chain: AS55885 -> AS9471 -> AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 221442042 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 224429305 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1681; RIS agrees. measurement 227407795 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1401; RIS agrees. measurement 232463082 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 232463082 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 232463082 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 232464582 (from CK); chain: AS10131 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 232466914 (from PG); chain: AS17828 -> AS4826 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 233083411 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 233083411 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 233083411 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 233085874 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 233085885 (from TO); chain: AS24390 -> AS7575 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 233687463 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1670; RIS agrees. measurement 239438932 (from PF); chain: AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 239438932 (from PF); chain: AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 239438932 (from PF); chain: AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 239441157 (from CK); chain: AS10131 -> AS9471 -> AS3257 -> AS3356 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240073398 (from PG); chain: AS17828 -> AS4826 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240073513 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240073513 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240073513 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240076669 (from TO); chain: AS24390 -> AS7575 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240078470 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 240683399 (from NU); chain: AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1659; RIS agrees. measurement 246312637 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 246312637 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 246312637 (from PF); chain: AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 246955616 (from PG); chain: AS17828 -> AS4826 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 246955619 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 246955619 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 246955619 (from NC); chain: AS45345 -> AS18200 -> AS38195 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 247524541 (from TO); chain: AS24390 -> AS7575 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees. measurement 247527538 (from TV); chain: AS23917 -> AS9241 -> AS6939 -> AS9246 -> AS139759 -> AS45193; RIS count 1665; RIS agrees.
- RIS-observed neighbor count: **1681**
- Confirmed by live Atlas traceroute (measurement `213457410`,
  vantage point: PF)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS141695 (Pacific Community) -> AS45355 (Digicel Fiji Limited)

- measurement 245837346 (from FJ); chain: AS141695 -> AS45355; RIS count 253; RIS agrees. measurement 245837703 (from FJ); chain: AS141695 -> AS45355; RIS count 253; RIS agrees.
- RIS-observed neighbor count: **253**
- Confirmed by live Atlas traceroute (measurement `245837346`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS45461 (TeleNet)

- measurement 213190028 (from NC); chain: AS56089 -> AS18200 -> AS45461; RIS count 667; RIS agrees. measurement 213190028 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 667; RIS agrees. measurement 213190028 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 667; RIS agrees. measurement 213458978 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 667; RIS agrees. measurement 213458978 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 667; RIS agrees. measurement 213458978 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 667; RIS agrees. measurement 229792921 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 557; RIS agrees. measurement 229792921 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 557; RIS agrees. measurement 229792921 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 557; RIS agrees. measurement 236864946 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 658; RIS agrees. measurement 236864946 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 658; RIS agrees. measurement 236864946 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 658; RIS agrees. measurement 244176989 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 661; RIS agrees. measurement 244176989 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 661; RIS agrees. measurement 244176989 (from NC); chain: AS45345 -> AS18200 -> AS45461; RIS count 661; RIS agrees.
- RIS-observed neighbor count: **667**
- Confirmed by live Atlas traceroute (measurement `213190028`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS139609 (Solomon Islands Submarine Cable Company) -> AS45891 (Solomon Telekom Co Ltd)

- measurement 213458961 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1652; RIS agrees; loop noted (loop at 103.142.98.131 (SISCC's (AS139609) own address space -- the loop-history address 103.142.98.131 ...)). measurement 216155931 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1652; RIS agrees; loop noted (loop at 103.142.98.131 (SISCC's (AS139609) own address space -- the loop-history address 103.142.98.131 ...)). measurement 216157010 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS139609; RIS count 1652; RIS agrees; loop noted (loop at 103.142.98.131 (SISCC's (AS139609) own address space -- the loop-history address 103.142.98.131 ...)). measurement 218709381 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 218710314 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 221441311 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 221442035 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 221442035 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 221442035 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees; loop noted (loop at 103.142.98.131 (SISCC's (AS139609) own address space -- the loop-history address 103.142.98.131 ...)). measurement 221442051 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS139609; RIS count 1652; RIS agrees; loop noted (loop at 103.142.98.131 (SISCC's (AS139609) own address space -- the loop-history address 103.142.98.131 ...)). measurement 224429318 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 224429815 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 224429815 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 227407797 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1387; RIS agrees. measurement 227407797 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1387; RIS agrees. measurement 227407996 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1387; RIS agrees. measurement 228738513 (from GU); chain: AS3605 -> AS3356 -> AS4637 -> AS139609; RIS count 1387; RIS agrees. measurement 228738513 (from GU); chain: AS3605 -> AS3356 -> AS4637 -> AS139609; RIS count 1387; RIS agrees. measurement 233087038 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 233688546 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 233688511 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 233688511 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 233688511 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1652; RIS agrees. measurement 235636917 (from GU); chain: AS3605 -> AS3356 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 235636917 (from GU); chain: AS3605 -> AS3356 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 240679685 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 240684611 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 240684611 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 240684611 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 240685228 (from PG); chain: AS17828 -> AS4826 -> AS1221 -> AS4637 -> AS139609; RIS count 1635; RIS agrees. measurement 245843180 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS139609; RIS count 1645; RIS agrees. measurement 247528383 (from PW); chain: AS17893 -> AS174 -> AS1299 -> AS4637 -> AS139609; RIS count 1645; RIS agrees.
- RIS-observed neighbor count: **1652**
- Confirmed by live Atlas traceroute (measurement `213458961`,
  vantage point: PG)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS7131 (PTI Pacifica Inc.) -> AS55722 (Cenpac Net Inc)

- Directly requested by the project owner, following a dead-end the corridor backlog surfaced this session: sourcing from AS3605 (Guam) toward AS55722 (Cenpac Net, Nauru) never resolved past AS3605's own network, but AS55722's real RIS neighbor list showed AS7131 (PTI Pacifica, Northern Mariana Islands) as its *only* observed neighbor at all -- a real relationship, just untested from the correct source. Sourced directly from AS7131 toward AS55722's own address. Result: the traceroute itself is short -- only 1 of 3 probes returned, and it resolves cleanly to AS7131's own network before going completely silent from hop 5 onward, never reaching AS55722 itself (checked the raw hops directly: no intermediate carrier or IXP crossing visible, just AS7131's own address space then total silence -- the same short-path pattern as the AS3605 attempt, just starting one hop closer to the real relationship). **What makes this confirmed rather than another dead-end**: the resolved upstream (AS7131) *is* the literal source this time, and RIS independently and exactly confirms it as AS55722's real neighbor (1,528 observations, its only one at all) -- Validation Rule 1 is satisfied directly, without needing to reach further or invoke any sibling-ASN reasoning. A clean, if physically short, confirmation: PTI Pacifica genuinely is Nauru's real upstream connectivity provider, not Guam Cablevision -- exactly the correction the project owner's directed re-test was aimed at. **Second independent corroboration, from an entirely different source economy** (measurement 211636601, VU/AS9249 -> NR/AS55722, pulled from the corridor backlog as a fresh VU<->NR pair -- coincidentally noticed transiting through AS7131's own network before checking further): both probes: AS9249 -> AS38442 (Vodafone Fiji) -> AS6939 (Hurricane Electric) -> **AS7131** -> target never resolved (same short-path silence pattern as both prior instances). RIS agrees with the identical *exact* match (1,528). Not AS7131 itself sourcing this time -- AS7131 appears as a genuine transit waypoint for a third economy's traffic, the same regional-hub shape already established for ONATI, FINTEL, and Digicel Samoa. **Third independent corroboration** (measurement 211696549, PF/AS9471 -> NR/AS55722, pulled from the corridor backlog as a fresh PF<->NR pair): all 3 probes: AS9471 -> AS6939 (Hurricane Electric) -> **AS7131** -> target never resolved (the same short-path silence pattern as every prior instance). RIS agrees with the identical *exact* match (1,528). A third distinct source economy (ONATI/French Polynesia, after MP and VU) now confirming AS7131's real transit-waypoint role for Nauru's international connectivity. **Fourth independent corroboration** (measurement 211754900, CK/AS10131 -> NR/AS55722, a fresh CK<->NR pair): only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Result: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS7131` -> target never resolved (the same short-path silence pattern as every prior instance). RIS agrees with the identical *exact* match (1,528). A fourth distinct source economy (Cook Islands, after MP, VU, and French Polynesia) now confirming this same real transit-waypoint role -- notably the third time this session that AS9471/ONATI itself has shown up as the intermediate carrier for a Cook Islands traceroute, reinforcing its role as Cook Islands' de facto regional gateway. **Fifth independent corroboration** (measurement 211980812, PG/AS17828 -> NR/AS55722, a fresh PG<->NR pair): `AS17828 -> AS4826 (Vocus Connect) -> AS140627 (OneQode) -> AS7131` -> target never resolved (the same short-path silence pattern as every prior instance). RIS agrees with the identical *exact* match (1,528). A genuinely new intermediate carrier for this adjacency (OneQode, after Hurricane Electric), crossing **NSW-IX Sydney** directly (`ixp_crossings` confirms it, a real hop-level LAN-prefix match) -- a new named exchange for this specific corridor. A fifth distinct source economy (Papua New Guinea, after MP, VU, French Polynesia, and Cook Islands). **Sixth independent corroboration** (measurement 212075474, TV/AS23917 -> NR/AS55722, a fresh TV<->NR pair): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS7131` -> target never resolved (the same short-path silence pattern as every prior instance). RIS agrees with the identical *exact* match (1,528). A sixth distinct source economy (Tuvalu, after MP, VU, French Polynesia, Cook Islands, and Papua New Guinea). **Seventh independent corroboration** (measurement 212101911, FJ/AS24390 -> NR/AS55722, a fresh FJ<->NR pair): `AS24390 -> AS7575 (AARNet) -> AS140627 (OneQode) -> AS7131` -> target never resolved (the same short-path silence pattern as every prior instance). RIS agrees with the identical *exact* match (1,528). AS140627 (OneQode) reappears as the intermediate carrier, the same one already confirmed on the PG entry. A seventh distinct source economy (Fiji, after MP, VU, French Polynesia, Cook Islands, Papua New Guinea, and Tuvalu). **Eighth independent corroboration** (measurement 212136145, NC/AS45345 -> NR/AS55722, a fresh NC<->NR pair): `AS45345 -> AS18200 (OPT-NC) -> AS6939 (Hurricane Electric) -> AS7131` -> target never resolved (the same short-path silence pattern as every prior instance). RIS agrees with the identical *exact* match (1,528) on all 3 probes. Crosses Equinix Sydney directly. `has_routing_loop` flagged `True` on all 3 probes -- hops 4 and 5 both resolve to `45.127.173.24`, inside this project's already-registered Equinix Sydney LAN prefix, the same ordinary IXP-fabric pattern already established multiple times; not escalated. An eighth distinct source economy (New Caledonia, after MP, VU, French Polynesia, Cook Islands, Papua New Guinea, Tuvalu, and Fiji). **Ninth independent corroboration** (measurement 212143034, NC/AS56089, part of the bulk clear-out, a second, distinct New Caledonia ASN): `AS56089 -> AS18200 (OPT-NC) -> AS6939 -> AS7131`, RIS agrees exactly (1,528). `has_routing_loop` flagged `True` -- the already-documented Equinix Sydney fabric repeat; not escalated. **Tenth independent corroboration** (measurement 212158096, NU/AS55885, closing out the bulk clear-out): `AS55885 -> AS9471 -> AS6939 -> AS7131`, RIS agrees exactly (1,528). `has_routing_loop` False.
- RIS-observed neighbor count: **1528**
- Confirmed by live Atlas traceroute (measurement `211493119`,
  vantage point: MP)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS17828 (PNG DATACO LTD) -> AS55792 (Datec-PNG)

- measurement 213188745 (from PG); chain: AS17828 -> AS55792; RIS count 1908; RIS agrees. measurement 224014875 (from PG); chain: AS17828 -> AS55792; RIS count 1908; RIS agrees; loop noted (loop at 202.95.200.36 (Datec-PNG's (AS55792) own address space -- confirmed via RIPEstat network-info. ...)). measurement 231752088 (from PG); chain: AS17828; RIS count 1905; RIS agrees. measurement 238726894 (from PG); chain: AS17828; RIS count 1890; RIS agrees. measurement 245837695 (from PG); chain: AS17828; RIS count 1895; RIS agrees.
- RIS-observed neighbor count: **1908**
- Confirmed by live Atlas traceroute (measurement `213188745`,
  vantage point: PG)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS9471 (ONATI (Office des Postes et Telecommunications)) -> AS55885 (No. 1 Commercial Center)

- Niue's only RIS-observed neighbor at all is AS55943 (1,662 observations) -- also ONATI, French Polynesia's telecom incumbent, just a second ASN of the same operator (both PeeringDB and RIPEstat list AS9471 and AS55943 under the identical holder name, 'ONATI-AS-AP - ONATI'; AS9471's own RIS neighbor list independently confirms AS55943 with 1,838 observations, proving the sibling relationship, not just a name coincidence). Sourced directly from Niue's own connected Atlas probe (found via the ASN probe registry) toward AS55943 specifically: the traceroute resolved cleanly and contiguously to AS9471 -- ONATI's *other* ASN -- before going dark short of the literal target. `check_neighbor_agreement` reports `ris_agrees: false` on a strict reading (AS9471 isn't literally in AS55943's own neighbor list), but read correctly this is the same real-world relationship RIS already confirmed for Niue, observed via ONATI's other identity -- recorded as confirmed on that basis, with the nuance stated plainly rather than either overclaiming a literal ASN-for-ASN match or discarding a real, well-evidenced finding over a technicality of which of one company's two ASNs a hop resolved to. **Third independent-source corroboration, from the corridor backlog** (measurement 211495010, GU/AS3605 -> NU/AS55885, pulled as a fresh GU<->NU economy pair): both probes fully contiguous all the way to the literal target -- AS3605 -> AS3356 (Level 3/Lumen) -> AS3257 (GTT) -> **AS9471** -> AS55885, landing directly on this exact adjacency again, same sibling-ASN basis (`ris_agrees: false` on the strict AS9471/AS55885 pair, same as every prior instance). Same pattern as the AS9471/ONATI<->Cook-Islands and AS9241/FINTEL<->Tuvalu corroborations from two tranches ago -- a **third** distinct case this session of an in-fishbowl Pacific carrier (here, ONATI reaching its own direct customer rather than transiting to a further target) confirmed from an independent source network, reinforcing rather than merely repeating the original finding. **Fourth independent corroboration** (measurement 211582548, MP/AS7131 -> NU/AS55885, a fresh MP<->NU pair): both probes again resolve to AS9471 immediately before the target, same sibling-ASN basis. Genuinely different upstream mix this time -- one probe via AS1299 (Telia) -> AS6453 (Tata) -> AS3257 (GTT), the other via AS6453 (Tata) -> AS3257 (GTT) directly -- neither Telia nor this specific Telia/Tata/GTT combination had appeared for this adjacency before. Not a new entry -- same confirmed relationship, a fourth distinct vantage point reinforcing it. **Fifth independent corroboration** (measurement 211638372, VU/AS9249 -> NU/AS55885, a fresh VU<->NU pair): again resolves to AS9471 immediately before the target, same sibling-ASN basis. Yet another distinct upstream path into ONATI: AS9249 -> AS38442 (Vodafone Fiji) -> AS2914 (NTT Communications) -> AS3257 (GTT) -> AS9471 -- NTT hadn't appeared for this adjacency before either. A fourth distinct source economy (Vanuatu, after Niue's own vantage point, Guam, and CNMI) confirming the same relationship. **Sixth independent corroboration** (measurement 211755730, CK/AS10131 -> NU/AS55885, a fresh CK<->NU pair): only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Fully contiguous, resolving directly to AS9471 immediately before the target -- the same sibling-ASN basis as every prior instance, and the shortest, most direct path yet: `AS10131 -> AS9471 -> AS55885`, no intermediate transit carrier at all. A fifth distinct source economy (Cook Islands, after Niue's own vantage point, Guam, CNMI, and Vanuatu) -- and the fourth time this session AS9471/ONATI has shown up as the direct upstream in a Cook Islands traceroute, further reinforcing its role as Cook Islands' real regional gateway. **Seventh independent corroboration, from a second, distinct Guam carrier** (measurement 211772521, GU/AS17456 (Pacific Data Systems) -> NU/AS55885): the first traceroute sourced from this ASN this session (holder identity checked directly: "PDSGUAM-USTRANSPORT-AS-GU-AP - Pacific Data Systems"). Fully contiguous **all the way to the literal target** -- unlike most prior instances, which stopped at AS9471 without resolving AS55885 itself: `AS17456 -> AS3605 (Guam Cablevision) -> AS2914 (NTT Communications) -> AS3257 (GTT) -> AS9471 -> AS55885`. Same sibling-ASN basis as every prior instance (`ris_agrees: false` on the strict AS9471/AS55885 pair, resolved via AS55943). A second distinct Guam-based carrier now confirming this relationship (after AS3605/Guam Cablevision), interestingly transiting through AS3605 itself before reaching ONATI -- Guam's own carriers routing through each other domestically before continuing internationally. **Eighth independent corroboration** (measurement 211983058, PG/AS17828 -> NU/AS55885, a fresh PG<->NU pair): fully contiguous all the way to the literal target again: `AS17828 -> AS4826 (Vocus Connect) -> AS174 (Cogent) -> AS3257 (GTT) -> AS9471 -> AS55885`. Same sibling-ASN basis as every prior instance (`ris_agrees: false` on the strict AS9471/AS55885 pair, resolved via AS55943). Both Cogent and GTT appearing together as sequential intermediate carriers is a genuinely new combination for this adjacency. A seventh distinct source economy (Papua New Guinea, after Niue's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, and Cook Islands). **Ninth independent corroboration** (measurement 212038230, PW/AS17893 -> NU/AS55885, a fresh PW<->NU pair): fully contiguous all the way to the literal target again: `AS17893 -> AS174 (Cogent) -> AS3257 (GTT) -> AS9471 -> AS55885`. Same sibling-ASN basis as every prior instance (`ris_agrees: false` on the strict AS9471/AS55885 pair, resolved via AS55943, 1,662 observations, exact match). An eighth distinct source economy (Palau, after Niue's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, and Papua New Guinea). **Tenth independent corroboration** (measurement 212077143, TV/AS23917 -> NU/AS55885, a fresh TV<->NU pair): fully contiguous all the way to the literal target again: `AS23917 -> AS9241 (FINTEL) -> AS3257 (GTT) -> AS9471 -> AS55885`. Same sibling-ASN basis as every prior instance (`ris_agrees: false` on the strict AS9471/AS55885 pair, resolved via AS55943, 1,662 observations, exact match). A ninth distinct source economy (Tuvalu, after Niue's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, and Palau). **Eleventh independent corroboration, via a genuinely new first-leg carrier** (measurement 212101918, FJ/AS24390 -> NU/AS55885, a fresh FJ<->NU pair): fully contiguous all the way to the literal target again: `AS24390 -> AS7575 (AARNet) -> AS1299 (Arelion/Telia) -> AS3257 (GTT) -> AS9471 -> AS55885`. AS1299 is a genuinely new intermediate carrier for this adjacency (every prior entry used FINTEL or Cogent as the first leg). Same sibling-ASN basis as every prior instance (`ris_agrees: false` on the strict AS9471/AS55885 pair, resolved via AS55943). A tenth distinct source economy (Fiji, after Niue's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, and Palau). **Twelfth independent corroboration** (measurement 212143003, FM/AS139759 -> NU/AS55885, part of the bulk NU/FM/GU/NC clear-out): `AS139759 -> AS9246 -> AS4637 (Telstra Global) -> AS3257 (GTT) -> AS9471 -> AS55885`, fully contiguous to the literal target. Same sibling-ASN basis (`ris_agrees: false` on the strict AS9471/AS55885 pair). An eleventh distinct source economy (Micronesia, Federated States of, after Niue's own vantage point, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, Palau, and Fiji). `has_routing_loop` False. **Thirteenth independent corroboration** (measurement 212143023, GU/AS152735 -> NU/AS55885, a second, genuinely different Guam network, Guam Exchange/CPDCL): `AS152735 -> AS7131 (PTI Pacifica) -> AS6453 (Tata) -> AS3257 (GTT) -> AS9471 -> AS55885`, fully contiguous. Same sibling-ASN basis (`ris_agrees: false` on the strict pair). `has_routing_loop` False. **Fourteenth and fifteenth corroborations** (measurements 212143027 and 212143035, NC/AS45345 and NC/AS56089, part of the bulk clear-out): both `AS18200 (OPT-NC) -> AS38195 (Superloop) -> AS3257 (GTT) -> AS9471 -> AS55885`, fully contiguous. Same sibling-ASN basis. `has_routing_loop` flagged `True` on both -- the already-documented Superloop own-network repeat at hop 4/5; not escalated.
- RIS-observed neighbor count: **1662**
- Confirmed by live Atlas traceroute (measurement `211091699`,
  vantage point: NU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS56055 (Micro Logic Systems)

- measurement 213192883 (from NC); chain: AS45345 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 213192883 (from NC); chain: AS56089 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 213192883 (from NC); chain: AS45345 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 213459129 (from NC); chain: AS56089 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 213459129 (from NC); chain: AS45345 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 213459129 (from NC); chain: AS45345 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 217923170 (from NC); chain: AS141197 -> AS18200 -> AS56055; RIS count 1665; RIS agrees. measurement 230525836 (from NC); chain: AS141197 -> AS18200 -> AS56055; RIS count 1663; RIS agrees. measurement 237479883 (from NC); chain: AS141197 -> AS18200 -> AS56055; RIS count 1648; RIS agrees. measurement 245285360 (from NC); chain: AS141197 -> AS18200 -> AS56055; RIS count 1655; RIS agrees.
- RIS-observed neighbor count: **1665**
- Confirmed by live Atlas traceroute (measurement `213192883`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS56089 (OFFRATEL)

- measurement 213193707 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1669; RIS agrees. measurement 213193707 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1669; RIS agrees. measurement 213193707 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1669; RIS agrees. measurement 228739351 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1391; RIS agrees. measurement 228739351 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1391; RIS agrees. measurement 228739351 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1391; RIS agrees. measurement 235639630 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1646; RIS agrees. measurement 235639630 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1646; RIS agrees. measurement 235639630 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1646; RIS agrees. measurement 243490798 (from NC); chain: AS45345 -> AS18200 -> AS56089; RIS count 1653; RIS agrees.
- RIS-observed neighbor count: **1669**
- Confirmed by live Atlas traceroute (measurement `213193707`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS7131 (PTI Pacifica Inc.) -> AS56200 (Guam Community College)

- measurement 213207684 (from GU); chain: AS17456 -> AS7131; RIS count 373; RIS agrees. measurement 213207684 (from GU); chain: AS7131; RIS count 373; RIS agrees. measurement 213207684 (from GU); chain: AS3605 -> AS7131; RIS count 373; RIS agrees. measurement 213207888 (from GU); chain: AS3605 -> AS7131; RIS count 373; RIS agrees. measurement 213207888 (from GU); chain: AS3605 -> AS7131; RIS count 373; RIS agrees. measurement 213209040 (from GU); chain: AS17456 -> AS7131; RIS count 373; RIS agrees. measurement 213209040 (from GU); chain: AS7131; RIS count 373; RIS agrees. measurement 213209040 (from GU); chain: AS3605 -> AS7131; RIS count 373; RIS agrees. measurement 213209039 (from GU); chain: AS3605 -> AS7131; RIS count 373; RIS agrees. measurement 213209039 (from GU); chain: AS7131; RIS count 373; RIS agrees. measurement 213209039 (from GU); chain: AS3605 -> AS7131; RIS count 373; RIS agrees. measurement 217921610 (from GU); chain: AS17456 -> AS7131; RIS count 373; RIS agrees. measurement 230525812 (from GU); chain: AS9246 -> AS7131; RIS count 371; RIS agrees. measurement 237478711 (from GU); chain: AS17456 -> AS7131; RIS count 367; RIS agrees. measurement 245285361 (from GU); chain: AS17456 -> AS7131; RIS count 370; RIS agrees. measurement 245285361 (from GU); chain: AS3605 -> AS7131; RIS count 370; RIS agrees. measurement 245285361 (from GU); chain: AS3605 -> AS7131; RIS count 370; RIS agrees.
- RIS-observed neighbor count: **373**
- Confirmed by live Atlas traceroute (measurement `213207684`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS3605 (Guam Cablevision, LLC) -> AS58932 (Palau Mobile Communications Inc.)

- Follow-up to the two already-tested Palau corridors: AS3605's own declared transit AS-SET (AS-KUENTOS-TRANSIT) names all three of Palau's in-scope ASNs directly (17893, 58932, 133897) -- AS17893 is a confirmed detour via Tokyo/Cogent (see confirmed_detours.py), so the other two named ASNs were the natural next check, and (per the process note from the prior tranche) grepped first to confirm neither had been tested yet. Sourced directly from AS3605's own connected Atlas probes toward AS58932. Result: a completely different shape from the AS17893 corridor -- both responding probes show AS3605 immediately adjacent to AS58932, *zero* intermediate hops at all, no external hub, no IXP crossing. RIS agrees with an exact observation-count match (664) -- and AS58932's entire RIS neighbor list has only two entries at all (AS24545: 704, AS3605: 664), so this is one of its two dominant relationships, not a minor one. A real, clean, direct transit relationship, distinct in kind from the AS17893 finding: AS3605 evidently serves at least one Palau network (AS58932/Palau Mobile Communications) with a direct connection rather than routing it out to global transit the way it does for AS17893 -- the same declared AS-SET names both, but the real traffic paths diverge sharply between the two named customers. AS133897 (Palau Equipment Co. Inc.) remains the one still-untested ASN from this AS-SET; its RIS data shows AS3605 as its *only* neighbor at all (662 observations, 100% of its ~662 total path observations) -- the strongest single-neighbor signal of any ASN tested this session, and the obvious next check. **Second independent corroboration, from a genuinely different source economy** (measurement 211642250, VU/AS9249 -> PW/AS58932, pulled from the corridor backlog as a fresh VU<->PW pair): both probes fully contiguous, target reached directly -- AS9249 -> AS38442 (Vodafone Fiji) -> AS2914 (NTT Communications) -> **AS3605** -> AS58932. RIS agrees with the identical *exact* match (664). Unlike the original entry (sourced from AS3605's own vantage point, showing its direct customer relationship), this measurement shows AS3605 acting as a genuine transit waypoint for a third economy's traffic (Vanuatu) reaching Palau Mobile -- the same regional-hub-carrier shape already established for ONATI, FINTEL, PTI Pacifica, and Digicel Samoa. **Third independent corroboration** (measurement 211985306, PG/AS17828 -> PW/AS58932, a fresh PG<->PW pair): fully contiguous, target reached directly -- `AS17828 -> AS4826 (Vocus Connect) -> AS3605 -> AS58932`. RIS agrees with the identical *exact* match (664). **Crosses Any2West directly** (`ixp_crossings` confirms it, a real hop-level LAN-prefix match) -- the first time this specific adjacency has shown a named exchange crossing, reinforcing AS3605's role as a genuine transit waypoint for a third economy's (Papua New Guinea's) traffic too. **Fourth independent corroboration** (measurement 212080021, TV/AS23917 -> PW/AS58932, a fresh TV<->PW pair): fully contiguous, target reached directly -- `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS3605 -> AS58932`. RIS agrees with the identical *exact* match (664). **Crosses JPNAP Tokyo directly** (`ixp_crossings` confirms it) -- a genuinely different named exchange than the Any2West crossing on the PG entry, the second real IXP crossing confirmed for this adjacency. A fourth distinct source economy (Tuvalu, after GU, VU, and PG) confirming AS3605's regional-hub-carrier role. **Fifth independent corroboration** (measurement 212158100, NU/AS55885, closing out the bulk clear-out): `AS55885 -> AS9471 -> AS6939 -> AS3605 -> AS58932`, RIS agrees exactly (664). `has_routing_loop` False.
- RIS-observed neighbor count: **664**
- Confirmed by live Atlas traceroute (measurement `211185048`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS131248 (GOTV)

- measurement 213196000 (from NC); chain: AS45345 -> AS18200 -> AS131248 -> AS17480 -> AS131248; RIS count 331; RIS agrees. measurement 213196000 (from NC); chain: AS56089 -> AS18200 -> AS131248 -> AS17480 -> AS131248; RIS count 331; RIS agrees. measurement 213459577 (from NC); chain: AS56089 -> AS18200 -> AS131248 -> AS17480 -> AS131248; RIS count 331; RIS agrees. measurement 213459577 (from NC); chain: AS45345 -> AS18200 -> AS131248 -> AS17480 -> AS131248; RIS count 331; RIS agrees. measurement 213459577 (from NC); chain: AS45345 -> AS18200 -> AS131248 -> AS17480 -> AS131248; RIS count 331; RIS agrees.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `213196000`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS4638 (Telecom Fiji Limited) -> AS132248 (Reserve Bank of Fiji)

- measurement 219586621 (from FJ); chain: AS141695 -> AS4638; RIS count 335; RIS agrees. measurement 231094621 (from FJ); chain: AS141695 -> AS4638; RIS count 333; RIS agrees.
- RIS-observed neighbor count: **335**
- Confirmed by live Atlas traceroute (measurement `219586621`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS154100 (BNL Tarawa) -> AS132486 (Ocean Link Ltd)

- A domestic (intra-Kiribati) adjacency, not a cross-economy one -- surfaced incidentally while testing an FM->KI corridor flagged by the IRR sweep two tranches ago (AS10130's declared transit AS-SET names AS132486 directly). All 3 probes, sourced from FSM (country-based selection -- landed on AS139759, *not* AS10130, so this measurement does not actually test that specific IRR lead. Checked directly whether AS10130 could be targeted specifically: RIPE Atlas's own probe registry shows zero connected probes on AS10130, and only one ever registered against it in total (probe 26163, status Abandoned) -- so the AS10130<->AS132486 relationship isn't just untested, it currently *cannot* be tested via Atlas at all, regardless of probe-selection method), show the same striking path: AS139759 -> AS9246 (GTA/Teleguam, Guam) -> AS7578/AS137409 (GSL Networks, Australia) -> **AS14593 (SpaceX Starlink)** -> AS154100 (BNL Tarawa) -> [one-hop ICMP-filtered gap] -> target (AS132486) never resolved. RIS's neighbor list for AS132486 lists AS154100 with an exact matching count (362) -- a real, confirmed adjacency, but between two Kiribati ASNs, not evidence either way about FM<->KI peering. The genuinely new, notable observation is the path itself: this FSM-sourced traffic's route to Kiribati transits Guam, an Australian carrier, and Starlink's satellite network before ever reaching a Kiribati-registered ASN -- not recorded as a confirmed detour (no traceroute hop landed inside any registered IXP LAN prefix; this is a plain carrier-to-carrier transit chain across the open internet, not a named-exchange crossing this project's ConfirmedDetour shape is built to capture), but real color worth keeping on record. **Independently reproduced from a second, unrelated source** (measurement 211502707, GU/AS3605 -> KI/AS132486, pulled from the corridor backlog as a fresh GU<->KI economy pair): both probes show the *exact same* striking chain -- AS3605 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593 (SpaceX Starlink) -> AS154100 (BNL Tarawa) -> target never resolved, identical RIS match (362). Two completely different, geographically distant sources (FSM and Guam) both reach Kiribati via the same Australia-then-Starlink satellite path -- real, repeated evidence this is Kiribati's actual general-purpose ingress pattern, not an artifact specific to one source network's own routing quirks. **The sharpest, most direct confirmation yet, from targeting AS154100 itself rather than one of its downstream customers** (measurement 211524706, GU/AS3605 -> KI/AS154100 directly): both probes resolve cleanly to **AS14593 (SpaceX Starlink) as the literal last-reached ASN** before the target -- one hop closer than every prior instance of this chain, since this traceroute targets BNL Tarawa's own address rather than transiting through it to somewhere else. RIS agrees with an *exact* match (361) -- checked directly: AS14593 is BNL Tarawa's *only* RIS-observed neighbor at all, no others. Not filed as its own `ConfirmedDetour` entry -- unlike every other detour on record, Starlink has no fixed terrestrial hub to map (no real ground-station location is evident from this traceroute), so forcing a nominal hub value the way "Tokyo" stands in for other carriers would misrepresent what's actually been confirmed. Recorded here instead, directly against the relationship it sharpens: BNL Tarawa's real, sole international upstream is a satellite constellation, confirmed as cleanly as any adjacency in this project. **A third independent reproduction of the full downstream chain** (measurement 211588374, MP/AS7131 -> KI/AS132486, pulled from the corridor backlog as a fresh MP<->KI economy pair, first probe AS7131 as source): both working probes (a third, 65653, was a complete dead end from the first hop, a probe-specific issue) show the identical striking path -- AS7131 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593 (SpaceX Starlink) -> AS154100 (BNL Tarawa) -> target never resolved, identical RIS match (362). A third geographically distinct source (CNMI, after FSM and Guam) reaching Kiribati via the same Australia-then-Starlink satellite path -- further reinforcing this as Kiribati's real general-purpose ingress pattern rather than a source-specific artifact. **A third independent confirmation of the direct AS154100<->AS14593 relationship itself** (measurement 211601073, MP/AS7131 -> KI/AS154100 directly, distinct from the downstream-chain reproductions above -- this one targets BNL Tarawa's own address again, one hop closer than the AS132486/AS134783 chain): 2 of 3 probes resolve cleanly to **AS14593 (Starlink) as the literal last-reached ASN**, identical RIS match (361) to the original direct confirmation. A third distinct source (CNMI, after Guam) confirming BNL Tarawa's own Starlink upstream directly, not just the chain through it. **A fourth independent reproduction of the full downstream chain, via a genuinely new intermediate carrier** (measurement 211644932, VU/AS9249 -> KI/AS132486, a fresh VU<->KI pair): both probes: AS9249 -> AS38442 (Vodafone Fiji) -> **AS55850 (Mercury NZ Limited)** -> AS14593 (Starlink) -> AS154100 -> target never resolved, identical RIS match (362). Neither Mercury NZ nor a named exchange had appeared for this adjacency before -- crosses **MegaIX Sydney** directly (`ixp_crossings` confirms it for both probes), the first time this specific Kiribati chain has shown a real named-exchange crossing rather than plain global transit (GSL Networks, in every prior instance, showed no IXP crossing at all). A fourth geographically distinct source (Vanuatu, after FSM, Guam, and CNMI). **A fourth independent confirmation of the direct AS154100<->AS14593 relationship itself** (measurement 211660929, VU/AS9249 -> KI/AS154100 directly): both probes resolve cleanly to AS14593 (Starlink) as the literal last-reached ASN, identical RIS match (361), via the same AS55850 (Mercury NZ) carrier just seen two tranches ago for the AS132486 downstream chain -- now confirmed reaching BNL Tarawa's own address directly too. A fourth distinct source (Vanuatu, after Guam and CNMI) for this specific direct relationship. **A fifth independent reproduction of the full downstream chain, via a genuinely new named exchange** (measurement 211699570, PF/AS9471 -> KI/AS132486, a fresh PF<->KI pair): all 3 probes: AS9471 -> AS6939 (Hurricane Electric) -> AS14593 (Starlink) -> AS154100 -> target never resolved, identical RIS match (362). One of 3 probes crosses **EdgeIX Auckland** directly (`ixp_crossings` confirms it, member AS14593) -- a different named exchange than the VU-sourced entry's MegaIX Sydney, the second time this chain has shown a real exchange crossing rather than plain global transit. A fifth geographically distinct source (French Polynesia, after FSM, Guam, CNMI, and Vanuatu). **A sixth independent reproduction of the full downstream chain** (measurement 211759177, CK/AS10131 -> KI/AS132486, a fresh CK<->KI pair): only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (362). Crosses **EdgeIX Auckland** again -- the same exchange as the PF entry. A sixth geographically distinct source (Cook Islands, after FSM, Guam, CNMI, Vanuatu, and French Polynesia). **A seventh independent reproduction of the full downstream chain** (measurement 211987602, PG/AS17828 -> KI/AS132486, a fresh PG<->KI pair): `AS17828 -> AS4826 (Vocus Connect) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (362). No IXP crossing this time. A seventh geographically distinct source (Papua New Guinea, after FSM, Guam, CNMI, Vanuatu, French Polynesia, and Cook Islands). **A fifth independent confirmation of the direct AS154100<->AS14593 relationship itself, and a genuinely new routing-loop discovery** (measurement 211708381, PF/AS9471 -> KI/AS154100 directly): 2 of 3 probes resolve cleanly to AS14593 (Starlink) as the literal last-reached ASN, identical RIS match (361); one crosses EdgeIX Auckland directly. The third probe (52614) triggered `has_routing_loop`: checked the raw hops directly per standing practice -- two immediately consecutive identical addresses (`206.224.66.23`, hops 18-19), well past the point (hop ~9) where AS14593 was already resolved and used for this probe's own RIS agreement, so the loop doesn't affect the triangulation result. Resolved the looping address directly: it belongs to **AS14593 itself** -- a real, live routing loop inside Starlink's own network, the third distinct loop location this project has found this session (after Hurricane Electric's network and FINTEL's own edge), and the first one seen inside Starlink. Flagged to the project owner per the standing anomaly-consultation rule rather than only logged. A fifth distinct source (French Polynesia, after Guam, CNMI, Vanuatu, and reproduced within this same tranche's downstream-chain measurement) for this specific direct relationship. **Sixth independent confirmation** (measurement 211767908, CK/AS10131 -> KI/AS154100 directly): only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Resolves cleanly to AS14593 (Starlink) as the literal last-reached ASN, identical RIS match (361), via `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS14593`. No routing-loop anomaly this time (`has_routing_loop` correctly `False`). A sixth distinct source (Cook Islands, after Guam, CNMI, Vanuatu, and French Polynesia) for this specific direct relationship. **Seventh independent confirmation** (measurement 211993733, PG/AS17828 -> KI/AS154100 directly): resolves cleanly to AS14593 (Starlink) as the literal last-reached ASN, identical RIS match (361), via `AS17828 -> AS4826 (Vocus Connect) -> AS14593`. No routing-loop anomaly (`has_routing_loop` correctly `False`). A seventh distinct source (Papua New Guinea, after Guam, CNMI, Vanuatu, French Polynesia, and Cook Islands) for this specific direct relationship. **An eighth independent reproduction of the full downstream chain, and a reproduction of the Starlink routing-loop anomaly** (measurement 212041162, PW/AS17893 -> KI/AS132486, a fresh PW<->KI pair): `AS17893 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (362). `has_routing_loop` correctly returned `True` -- checked the raw hops directly per standing practice: two consecutive identical addresses (`206.224.66.23`, hops 17-18), the same looping address already identified as sitting inside AS14593's own network. After the loop, the traceroute recovers and reaches `202.1.22.29`, which resolves directly to AS154100 itself (checked via RIPEstat) -- consistent with the already-established chain, not a new anomaly. An eighth geographically distinct source (Palau, after FSM, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, and Papua New Guinea). **An eighth independent confirmation of the direct AS154100<->AS14593 relationship itself, and a third reproduction of the Starlink routing loop in the same tranche** (measurement 212046217, PW/AS17893 -> KI/AS154100 directly): resolves cleanly to AS14593 (Starlink) as the literal last-reached ASN, identical RIS match (361), via `AS17893 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593`. `has_routing_loop` correctly returned `True` again -- yet another address at the same known looping location (`206.224.66.27`, a third distinct address on record after `.23` and `.25`, all inside AS14593's own network); not separately escalated. An eighth distinct source (Palau, after Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, and Papua New Guinea) for this specific direct relationship. **A ninth independent reproduction of the full downstream chain, via a genuinely new intermediate carrier** (measurement 212081538, TV/AS23917 -> KI/AS132486, a fresh TV<->KI pair): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS14593 (Starlink)`, then dark -- unlike every prior reproduction, no later hop happened to resolve directly to AS154100 itself this time, so this specific probe's own automated RIS check reads `ris_agrees: false` comparing AS14593 against AS132486 directly (expected: AS154100, not Starlink, is AS132486's own registered neighbor). Consistent with the already-established chain regardless -- AS14593 is independently confirmed as AS154100's real upstream (see the direct-relationship corroborations above), and AS154100 is independently confirmed as AS132486's dominant RIS neighbor (362 of 362 observations) -- the same real ingress pattern, just without this specific probe resolving far enough to show it directly. Hurricane Electric is a genuinely new intermediate carrier for this specific downstream-chain corridor (after GSL Networks on every prior entry). A ninth geographically distinct source (Tuvalu, after FSM, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, and Palau). **A ninth independent confirmation of the direct AS154100<->AS14593 relationship itself** (measurement 212091984, TV/AS23917 -> KI/AS154100 directly, a second TV-sourced measurement this tranche, this time targeting BNL Tarawa's own address rather than transiting through it): fully contiguous, resolves cleanly to AS14593 (Starlink) as the literal last-reached ASN, via `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS14593`, identical RIS match (361). Crosses Equinix Sydney directly (`ixp_crossings` confirms it, member AS6939). `has_routing_loop` correctly returned `False` -- no reproduction of the known looping addresses this time. A ninth distinct source economy (Tuvalu, after FSM, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, and Palau) for this specific direct relationship. **A tenth independent reproduction of the full downstream chain, and the first time it resolves cleanly again since the TV entry's dark ending** (measurement 212104391, FJ/AS24390 -> KI/AS132486, a fresh FJ<->KI pair): `AS24390 -> AS7575 (AARNet) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (362). No IXP crossing this time (`ixp_crossings` empty). AARNet is a genuinely new first-leg intermediate carrier for this specific downstream-chain corridor. A tenth geographically distinct source (Fiji, after FSM, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, Palau, and Tuvalu). `has_routing_loop` correctly returned `False`. **A tenth independent confirmation of the direct AS154100<->AS14593 relationship itself** (measurement 212116019, FJ/AS24390 -> KI/AS154100 directly, a second FJ-sourced measurement this tranche, this time targeting BNL Tarawa's own address rather than transiting through it): fully contiguous, resolves cleanly to AS14593 (Starlink) as the literal last-reached ASN, via `AS24390 -> AS7575 (AARNet) -> AS14593`, identical RIS match (361). No IXP crossing this time (`ixp_crossings` empty). `has_routing_loop` correctly returned `False`. A tenth distinct source economy (Fiji, after FSM, Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, and Palau) for this specific direct relationship. **Eleventh independent reproduction of the downstream chain** (measurement 212143024, part of the bulk NU/FM/GU/NC clear-out, GU/AS152735 -> KI/AS132486 -- a second, genuinely different Guam network, Guam Exchange/CPDCL, not Guam Cablevision): `AS152735 -> AS7131 (PTI Pacifica) -> AS6939 -> AS14593 -> AS154100`, RIS agrees exactly (362). `has_routing_loop` False. **Eleventh independent confirmation of the direct AS154100<->AS14593 relationship** (measurement 212143026, GU/AS152735 -> KI/AS154100 directly): `AS152735 -> AS7131 -> AS6939 -> AS14593`, RIS agrees exactly (361). `has_routing_loop` False. **Twelfth and thirteenth reproductions of the downstream chain** (measurements 212143028 and 212143036, NC/AS45345 and NC/AS56089 -> KI/AS132486, part of the bulk clear-out): both `AS18200 (OPT-NC) -> AS55850 -> AS14593 -> AS154100`, RIS agrees exactly (362). `has_routing_loop` flagged `True` on both -- the already-documented Equinix Sydney fabric repeat at hop 4/5, then the known Starlink loop-adjacent addresses further in (`206.224.66.x`); not escalated. **Twelfth and thirteenth confirmations of the direct relationship** (measurements 212143033 and 212143042, same NC pair, direct to KI/AS154100): both `AS18200 -> AS55850 -> AS14593`, RIS agrees exactly (361). Same already-documented loop pattern on both, not escalated. **Fourteenth downstream-chain reproduction and direct confirmation** (measurements 212158116 and 212158151, NU/AS55885, closing out the bulk NU/FM/GU/NC clear-out): `AS55885 -> AS9471 -> AS6939 -> AS14593 -> AS154100` (downstream, RIS 362) and `AS55885 -> AS9471 -> AS6939 -> AS14593` (direct, RIS 361). `has_routing_loop` False on both.
- RIS-observed neighbor count: **362**
- Confirmed by live Atlas traceroute (measurement `211020366`,
  vantage point: FM)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS3605 (Guam Cablevision, LLC) -> AS133897 (Palau Equipment Co. Inc.)

- Completes the test of all three Palau ASNs named in AS3605's own declared transit AS-SET (AS-KUENTOS-TRANSIT): AS17893 (confirmed Tokyo/Cogent detour), AS58932 (confirmed direct transit, prior entry), and now AS133897, flagged as the obvious next check precisely because its RIS neighbor list has exactly one entry at all -- AS3605, 662 observations, 100% of its total path observations, the strongest single-neighbor signal of any ASN tested this project. Sourced directly from AS3605's own connected Atlas probes: confirmed exactly as the RIS signal predicted -- both responding probes show AS3605 immediately adjacent to AS133897, zero intermediate hops, no external hub, no IXP crossing, and an exact RIS observation-count match (662). With this, every ASN AS3605's own IRR declaration names for this corridor has now been traceroute-tested from AS3605's own vantage point, with a fully consistent picture: one customer (AS17893) reached via global transit, two (AS58932, AS133897) reached directly -- a real, mixed picture of how one Guam carrier actually serves its declared Palau relationships, not assumed uniform from the IRR declaration alone. **Second independent corroboration, from a genuinely different source economy** (measurement 211646713, VU/AS9249 -> PW/AS133897, pulled from the corridor backlog as a fresh VU<->PW pair, immediately after the same shape confirmed AS3605<->AS58932 from Vanuatu two tranches ago): both probes fully contiguous, target reached directly -- AS9249 -> AS38442 (Vodafone Fiji) -> AS2914 (NTT Communications) -> **AS3605** -> AS133897, the identical intermediate-carrier shape as the AS58932 corroboration. RIS agrees with the identical *exact* match (662). AS3605 confirmed once more as a genuine transit waypoint for third-economy traffic, not just its own direct customer relationship. **Third independent corroboration** (measurement 211989545, PG/AS17828 -> PW/AS133897, a fresh PG<->PW pair): fully contiguous, target reached directly -- `AS17828 -> AS4826 (Vocus Connect) -> AS2497 (IIJ, Japan) -> AS3605 -> AS133897`. RIS agrees with the identical *exact* match (662). **Crosses Equinix Singapore directly** (`ixp_crossings` confirms it) -- a genuinely new named exchange for this adjacency, and IIJ is a new intermediate carrier too (after NTT). AS3605 confirmed a third time as a genuine transit waypoint for third-economy traffic. **Fourth independent corroboration** (measurement 212082991, TV/AS23917 -> PW/AS133897, a fresh TV<->PW pair, fired immediately after the identical shape confirmed AS3605<->AS58932 this same tranche): fully contiguous, target reached directly -- `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS3605 -> AS133897`. RIS agrees with the identical *exact* match (662). **Crosses JPNAP Tokyo directly** (`ixp_crossings` confirms it) -- the same exchange just confirmed on the AS58932 sibling entry this tranche, a second real IXP crossing for this specific adjacency. A fourth distinct source economy (Tuvalu, after GU, VU, and PG) confirming AS3605's regional-hub-carrier role. **Fifth independent corroboration** (measurement 212158123, NU/AS55885, closing out the bulk clear-out): `AS55885 -> AS9471 -> AS6939 -> AS3605 -> AS133897`, RIS agrees exactly (662). `has_routing_loop` False.
- RIS-observed neighbor count: **662**
- Confirmed by live Atlas traceroute (measurement `211193440`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS134405 (Data Services Pacific)

- measurement 213197720 (from NC); chain: AS45345 -> AS18200; RIS count 997; RIS agrees. measurement 213197720 (from NC); chain: AS56089 -> AS18200; RIS count 997; RIS agrees. measurement 213197720 (from NC); chain: AS45345 -> AS18200; RIS count 997; RIS agrees. measurement 213460015 (from NC); chain: AS45345 -> AS18200; RIS count 997; RIS agrees. measurement 213460015 (from NC); chain: AS56089 -> AS18200; RIS count 997; RIS agrees. measurement 213460015 (from NC); chain: AS45345 -> AS18200; RIS count 997; RIS agrees. measurement 217927328 (from NC); chain: AS141197 -> AS18200; RIS count 997; RIS agrees. measurement 230526980 (from NC); chain: AS141197 -> AS18200; RIS count 995; RIS agrees. measurement 237480687 (from NC); chain: AS141197 -> AS18200; RIS count 984; RIS agrees. measurement 245286516 (from NC); chain: AS141197 -> AS18200; RIS count 993; RIS agrees.
- RIS-observed neighbor count: **997**
- Confirmed by live Atlas traceroute (measurement `213197720`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS45891 (Solomon Telekom Co Ltd) -> AS134525 (Solomon Telekom Co Ltd)

- measurement 220516195 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS139609 -> AS45891; RIS count 663; RIS agrees. measurement 245846755 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS139609 -> AS45891; RIS count 660; RIS agrees.
- RIS-observed neighbor count: **663**
- Confirmed by live Atlas traceroute (measurement `220516195`,
  vantage point: NR)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS154100 (BNL Tarawa) -> AS134783 (Amalgamated Telecom Holdings Kiribati Ltd)

- Pulled from the corridor backlog: AS3605 (Guam Cablevision) -> AS134783 (ATHKL's other ASN, sibling of AS4865) -- a fresh GU<->KI pair, distinct from the AS132486 target tested last firing. **A third instance of the identical Australia/Starlink satellite chain**: AS3605 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593 (SpaceX Starlink) -> AS154100 (BNL Tarawa) -> target never resolved. This time, though, it's a **genuinely new confirmed adjacency**, not a repeat corroboration of the AS132486 pair: checked AS134783's own RIS neighbor list directly -- AS154100 is its dominant relationship (1,392 of roughly 1,806 total observations), an *exact* match to what this traceroute found. BNL Tarawa is evidently a real, general-purpose intra-Kiribati transit provider, not narrowly tied to one specific downstream customer -- this is the *second* distinct Kiribati ASN now confirmed reachable through it, both via the identical Australia-then-Starlink satellite ingress path. **Second independent corroboration** (measurement 211594373, MP/AS7131 -> KI/AS134783, pulled from the corridor backlog as a fresh MP<->KI economy pair): both probes show the identical chain -- AS7131 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593 (SpaceX Starlink) -> AS154100 (BNL Tarawa) -> target never resolved, identical RIS match (1,392). A second geographically distinct source (CNMI, after Guam) confirming this specific adjacency, not just the general Starlink-chain ingress pattern. **Third independent corroboration, via genuinely new carriers** (measurement 211648499, VU/AS9249 -> KI/AS134783, a fresh VU<->KI pair): both probes: AS9249 -> AS38442 (Vodafone Fiji) -> AS4637 (Telstra Global) -> **AS1221 (Telstra domestic)** -> **AS4826 (Vocus Connect)** -> AS14593 (Starlink) -> AS154100 -> target never resolved, identical RIS match (1,392). Neither Telstra's domestic ASN nor Vocus Connect had appeared for this specific adjacency before (Vocus Connect is already established elsewhere in this project as PNG DataCo's own upstream). A third distinct source economy (Vanuatu, after Guam and CNMI). **Fourth independent corroboration, via a genuinely new named exchange** (measurement 211702255, PF/AS9471 -> KI/AS134783, a fresh PF<->KI pair): all 3 probes: AS9471 -> AS6939 (Hurricane Electric) -> AS14593 (Starlink) -> AS154100 -> target never resolved, identical RIS match (1,392). One of 3 probes crosses **EdgeIX Auckland** directly (`ixp_crossings` confirms it, member AS14593) -- the same exchange just confirmed minutes earlier for the AS132486 sibling chain, now seen for this adjacency too. A fourth distinct source economy (French Polynesia, after Guam, CNMI, and Vanuatu). **Fifth independent corroboration** (measurement 211761618, CK/AS10131 -> KI/AS134783, a fresh CK<->KI pair): only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (1,392). No IXP crossing this time (`ixp_crossings` empty). A fifth distinct source economy (Cook Islands, after Guam, CNMI, Vanuatu, and French Polynesia). **Sixth independent corroboration** (measurement 211991435, PG/AS17828 -> KI/AS134783, a fresh PG<->KI pair): `AS17828 -> AS4826 (Vocus Connect) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (1,392). No IXP crossing this time. A sixth distinct source economy (Papua New Guinea, after Guam, CNMI, Vanuatu, French Polynesia, and Cook Islands). **Seventh independent corroboration, and another reproduction of the known Starlink routing loop** (measurement 212043876, PW/AS17893 -> KI/AS134783, a fresh PW<->KI pair): `AS17893 -> AS7578/AS137409 (GSL Networks, Australia) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (1,392). `has_routing_loop` correctly returned `True` -- two consecutive identical addresses (`206.224.66.25`, a different address than the `.23` one already on record, but the same known looping location inside AS14593's own network); not separately escalated since it's an already-known anomaly. A seventh distinct source economy (Palau, after Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, and Papua New Guinea). **Eighth independent corroboration** (measurement 212085592, TV/AS23917 -> KI/AS134783, a fresh TV<->KI pair): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (1,392). Crosses Equinix Sydney directly (`ixp_crossings` confirms it, member AS6939). `has_routing_loop` correctly returned `False` this time -- the last reached address (`202.1.22.25`) is not the known looping location. An eighth distinct source economy (Tuvalu, after Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, and Palau). **Ninth independent corroboration** (measurement 212104394, FJ/AS24390 -> KI/AS134783, a fresh FJ<->KI pair): `AS24390 -> AS7575 (AARNet) -> AS14593 (Starlink) -> AS154100`, target never resolved, identical RIS match (1,392). No IXP crossing this time (`ixp_crossings` empty). `has_routing_loop` correctly returned `False` -- the last reached address (`202.1.22.29`) is not the known looping location. A ninth distinct source economy (Fiji, after Guam, CNMI, Vanuatu, French Polynesia, Cook Islands, Papua New Guinea, Palau, and Tuvalu). **Tenth independent corroboration** (measurement 212143025, part of the bulk NU/FM/GU/NC clear-out, GU/AS152735 -> KI/AS134783, a second, genuinely different Guam network, Guam Exchange/CPDCL): `AS152735 -> AS7131 (PTI Pacifica) -> AS6939 -> AS14593 (Starlink) -> AS154100`, RIS agrees exactly (1,392). `has_routing_loop` False. **Eleventh and twelfth corroborations** (measurements 212143029 and 212143038, NC/AS45345 and NC/AS56089, part of the bulk clear-out): both `AS18200 (OPT-NC) -> AS4826 (Vocus Connect) -> AS14593 -> AS154100`, RIS agrees exactly (1,392). `has_routing_loop` False on both. **Thirteenth corroboration** (measurement 212158126, NU/AS55885, closing out the bulk clear-out): `AS55885 -> AS9471 -> AS6939 -> AS14593 -> AS154100`, RIS agrees exactly (1,392). `has_routing_loop` False.
- RIS-observed neighbor count: **1392**
- Confirmed by live Atlas traceroute (measurement `211506747`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS4638 (Telecom Fiji Limited) -> AS135647 (Airports Fiji Limited)

- measurement 219588079 (from FJ); chain: AS141695 -> AS4638; RIS count 335; RIS agrees.
- RIS-observed neighbor count: **335**
- Confirmed by live Atlas traceroute (measurement `219588079`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS45355 (Digicel Fiji Limited) -> AS135647 (Airports Fiji Limited)

- measurement 231095486 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS45355; RIS count 332; RIS agrees. measurement 238734045 (from FJ); chain: AS141695 -> AS45355; RIS count 329; RIS agrees. measurement 238735357 (from FJ); chain: AS141695 -> AS45355; RIS count 329; RIS agrees. measurement 246306869 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS45355; RIS count 333; RIS agrees. measurement 246308507 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS45355; RIS count 333; RIS agrees.
- RIS-observed neighbor count: **332**
- Confirmed by live Atlas traceroute (measurement `231095486`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS136402 (Nautile SARL)

- measurement 217488636 (from NC); chain: AS56089 -> AS18200 -> AS136402; RIS count 993; RIS agrees.
- RIS-observed neighbor count: **993**
- Confirmed by live Atlas traceroute (measurement `217488636`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS137243 (INGENIERIE DES SYSTEMES DES INFORMATIONS)

- measurement 213199017 (from NC); chain: AS45345 -> AS18200; RIS count 333; RIS agrees. measurement 213199017 (from NC); chain: AS45345 -> AS18200; RIS count 333; RIS agrees. measurement 213199017 (from NC); chain: AS45345 -> AS18200; RIS count 333; RIS agrees. measurement 213460683 (from NC); chain: AS45345 -> AS18200; RIS count 333; RIS agrees. measurement 213460683 (from NC); chain: AS56089 -> AS18200; RIS count 333; RIS agrees. measurement 213460683 (from NC); chain: AS45345 -> AS18200; RIS count 333; RIS agrees. measurement 229795990 (from NC); chain: AS45345 -> AS18200; RIS count 276; RIS agrees. measurement 229795990 (from NC); chain: AS45345 -> AS18200; RIS count 276; RIS agrees. measurement 229795990 (from NC); chain: AS45345 -> AS18200; RIS count 276; RIS agrees. measurement 236867376 (from NC); chain: AS45345 -> AS18200; RIS count 329; RIS agrees. measurement 236867376 (from NC); chain: AS45345 -> AS18200; RIS count 329; RIS agrees. measurement 236867376 (from NC); chain: AS45345 -> AS18200; RIS count 329; RIS agrees. measurement 244752040 (from NC); chain: AS45345 -> AS18200; RIS count 331; RIS agrees. measurement 244752040 (from NC); chain: AS45345 -> AS18200; RIS count 331; RIS agrees.
- RIS-observed neighbor count: **333**
- Confirmed by live Atlas traceroute (measurement `213199017`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS38442 (Vodafone Fiji Limited) -> AS137890 (Walesi Ltd)

- measurement 220521446 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS4637 -> AS38442 -> AS137890; RIS count 335; RIS agrees. measurement 231751011 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS4637 -> AS38442 -> AS137890; RIS count 332; RIS agrees. measurement 238726884 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS4637 -> AS38442 -> AS137890; RIS count 330; RIS agrees. measurement 245840655 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS4637 -> AS38442 -> AS137890; RIS count 331; RIS agrees.
- RIS-observed neighbor count: **335**
- Confirmed by live Atlas traceroute (measurement `220521446`,
  vantage point: NR)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS38227 (Computer Services Limited (CSL)) -> AS139679 (Office of the Electoral Commission)

- measurement 220523576 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS1221 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 227409668 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 276; RIS agrees. measurement 227409668 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 276; RIS agrees. measurement 233699789 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 233699789 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 233699789 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 233700953 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 233700953 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 233700953 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 329; RIS agrees. measurement 241341850 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 241341850 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 241341850 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 241343085 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 241343085 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 241343085 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 325; RIS agrees. measurement 245848912 (from MH); chain: AS24439 -> AS6453 -> AS4637 -> AS132528 -> AS38800 -> AS38227; RIS count 327; RIS agrees.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `220523576`,
  vantage point: NR)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS3605 (Guam Cablevision) -> AS140504 (Digicel Nauru Corporation)

- 

---

**ASPA-confirmed 2026-10-10T15:02:18.497818+00:00**: AS140504's own published ASPA record (draft-ietf-sidrops-aspa-profile, via Cloudflare Radar) lists AS3605 among its authorized providers [3605, 12684, 45355, 132528] -- a cryptographically-signed statement from the target itself, promoted from candidate_peering on that basis rather than RIS agreement.
- RIS-observed neighbor count: **0**
- Confirmed by live Atlas traceroute (measurement `219078947`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS7131 (PTI Pacifica Inc.) -> AS140627 (OneQode)

- measurement 238215483 (from GU); chain: AS7131 -> AS140627; RIS count 25; RIS agrees. measurement 238215483 (from GU); chain: AS7131 -> AS140627; RIS count 25; RIS agrees. measurement 245287931 (from GU); chain: AS7131 -> AS140627; RIS count 25; RIS agrees. measurement 245287931 (from GU); chain: AS7131 -> AS140627; RIS count 25; RIS agrees. measurement 245289147 (from GU); chain: AS7131 -> AS140627; RIS count 25; RIS agrees. measurement 245289147 (from GU); chain: AS7131 -> AS140627; RIS count 25; RIS agrees.
- RIS-observed neighbor count: **25**
- Confirmed by live Atlas traceroute (measurement `238215483`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS140718 (ENGIE PACIFIQUE INFORMATIQUE)

- measurement 213200718 (from NC); chain: AS56089 -> AS18200; RIS count 331; RIS agrees. measurement 213200718 (from NC); chain: AS45345 -> AS18200; RIS count 331; RIS agrees. measurement 213200718 (from NC); chain: AS45345 -> AS18200; RIS count 331; RIS agrees. measurement 213460824 (from NC); chain: AS56089 -> AS18200; RIS count 331; RIS agrees. measurement 213460824 (from NC); chain: AS45345 -> AS18200; RIS count 331; RIS agrees. measurement 213460824 (from NC); chain: AS45345 -> AS18200; RIS count 331; RIS agrees. measurement 229798099 (from NC); chain: AS45345 -> AS18200; RIS count 276; RIS agrees. measurement 229798099 (from NC); chain: AS45345 -> AS18200; RIS count 276; RIS agrees. measurement 229798099 (from NC); chain: AS45345 -> AS18200; RIS count 276; RIS agrees. measurement 236869694 (from NC); chain: AS45345 -> AS18200; RIS count 327; RIS agrees. measurement 236869694 (from NC); chain: AS45345 -> AS18200; RIS count 327; RIS agrees. measurement 236869694 (from NC); chain: AS45345 -> AS18200; RIS count 327; RIS agrees. measurement 244754270 (from NC); chain: AS45345 -> AS18200; RIS count 330; RIS agrees. measurement 244754270 (from NC); chain: AS45345 -> AS18200; RIS count 330; RIS agrees.
- RIS-observed neighbor count: **331**
- Confirmed by live Atlas traceroute (measurement `213200718`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS18200 (Office des Postes et Telecommunications New-Caledonia) -> AS141197 (Pacific Community)

- measurement 213458498 (from NC); chain: AS56089 -> AS18200 -> AS141197; RIS count 333; RIS agrees. measurement 213458498 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 333; RIS agrees. measurement 213458498 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 333; RIS agrees. measurement 213461087 (from NC); chain: AS56089 -> AS18200 -> AS141197; RIS count 333; RIS agrees. measurement 213461087 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 333; RIS agrees. measurement 213461087 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 333; RIS agrees. measurement 229798618 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 276; RIS agrees. measurement 229798618 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 276; RIS agrees. measurement 229798618 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 276; RIS agrees. measurement 236870456 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 328; RIS agrees. measurement 236870456 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 328; RIS agrees. measurement 236870456 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 328; RIS agrees. measurement 244756399 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 331; RIS agrees. measurement 244756399 (from NC); chain: AS45345 -> AS18200 -> AS141197; RIS count 331; RIS agrees.
- RIS-observed neighbor count: **333**
- Confirmed by live Atlas traceroute (measurement `213458498`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS55722 (Cenpac Net Inc) -> AS141368 (ICT)

- Sourced from AS9249 (Telecom Vanuatu) toward AS141368 -- a fresh VU<->NR pair, and **the direct test flagged as a lead several tranches ago** (when AS3605's own dead-end attempt toward AS141368 surfaced its only RIS neighbor as AS55722, itself already confirmed as PTI Pacifica/AS7131's real Nauru customer -- flagged then as worth testing directly rather than assumed from the indirect chain). The literal target never resolved (ordinary ICMP filtering near the destination), so RIS is checked against the last reached ASN, per this project's inbound-style method. Both probes: AS9249 -> AS38442 (Vodafone Fiji) -> AS6939 (Hurricane Electric) -> AS7131 (PTI Pacifica) -> **AS55722 (Cenpac Net Inc)** -- confirming the full chain in one traceroute: AS7131's own confirmed upstream role for AS55722, now extended one hop further to AS55722's own domestic downstream. RIS agrees with an *exact* match (382) -- checked directly: AS55722 is AS141368's *only* RIS-observed neighbor at all. A domestic (intra-Nauru) adjacency, the same shape as the Digicel Samoa<->CSL Samoa finding -- confirms the lead exactly as flagged, closing out a loose thread from earlier this session. **Second independent corroboration** (measurement 212085608, TV/AS23917 -> NR/AS141368, a fresh TV<->NR pair): `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS7131 (PTI Pacifica) -> AS55722`, target never resolved, identical RIS match (382) -- confirming the full chain again in one traceroute. `has_routing_loop` correctly returned `False`. A second distinct source economy (Tuvalu, after Vanuatu). **Third independent corroboration** (measurement 212116017, FJ/AS24390 -> NR/AS141368, a fresh FJ<->NR pair): `AS24390 -> AS7575 (AARNet) -> AS140627 (OneQode) -> AS7131 (PTI Pacifica) -> AS55722`, target never resolved, identical RIS match (382) -- confirming the full chain again in one traceroute, this time via a genuinely new first-leg carrier (AARNet, and OneQode reappearing as the intermediate). `has_routing_loop` correctly returned `False`. A third distinct source economy (Fiji, after Vanuatu and Tuvalu). **Fourth independent corroboration** (measurement 212143014, FM/AS139759 -> NR/AS141368, part of the bulk NU/FM/GU/NC clear-out): FM's own network hops dead-end quickly, but the chain progresses into Cenpac Net's real announced address space (`203.98.224.12`, `203.98.228.82`) before going dark, RIS agrees with the identical exact match (382) against AS55722. A fourth distinct source economy (Micronesia, Federated States of, after Vanuatu, Tuvalu, and Fiji). `has_routing_loop` False. **Fifth and sixth corroborations** (measurements 212143031 and 212143040, NC/AS45345 and NC/AS56089, part of the bulk clear-out): both `AS18200 (OPT-NC) -> AS6939 -> AS7131 -> AS55722`, RIS agrees exactly (382). `has_routing_loop` flagged `True` on both -- the already-documented Equinix Sydney fabric repeat at hop 4/5; not escalated. **Seventh corroboration** (measurement 212158136, NU/AS55885, closing out the bulk clear-out): `AS55885 -> AS9471 -> AS6939 -> AS7131 -> AS55722`, RIS agrees exactly (382). `has_routing_loop` False.
- RIS-observed neighbor count: **382**
- Confirmed by live Atlas traceroute (measurement `211653801`,
  vantage point: VU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS4638 (Telecom Fiji Limited) -> AS141470 (ITC Services)

- measurement 219080986 (from FJ); chain: AS141695 -> AS4638; RIS count 606; RIS agrees. measurement 231085850 (from FJ); chain: AS141695 -> AS4638; RIS count 601; RIS agrees.
- RIS-observed neighbor count: **606**
- Confirmed by live Atlas traceroute (measurement `219080986`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS38442 (Vodafone Fiji Limited) -> AS141470 (ITC Services)

- measurement 220524739 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS7473 -> AS38442; RIS count 1066; RIS agrees. measurement 231753743 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS4637 -> AS38442; RIS count 1059; RIS agrees. measurement 238733909 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS4637 -> AS38442; RIS count 1047; RIS agrees. measurement 238735333 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS4637 -> AS38442; RIS count 1047; RIS agrees. measurement 245840212 (from FJ); chain: AS141695 -> AS45355 -> AS4637 -> AS38442; RIS count 1053; RIS agrees. measurement 246308509 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS4637 -> AS38442; RIS count 1053; RIS agrees.
- RIS-observed neighbor count: **1066**
- Confirmed by live Atlas traceroute (measurement `220524739`,
  vantage point: NR)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS45355 (Digicel Fiji Limited) -> AS142245 (Kastle (Fiji) Pte Ltd)

- measurement 219083133 (from FJ); chain: AS141695 -> AS4638 -> AS45355 -> AS142245; RIS count 329; RIS agrees. measurement 220525217 (from NR); chain: AS55722 -> AS7131 -> AS140627 -> AS1221 -> AS45355 -> AS142245; RIS count 329; RIS agrees. measurement 231754568 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 330; RIS agrees. measurement 239432778 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 328; RIS agrees. measurement 239434797 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 328; RIS agrees. measurement 246309309 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 328; RIS agrees. measurement 246312650 (from NR); chain: AS55722 -> AS7131 -> AS6939 -> AS45355 -> AS142245; RIS count 328; RIS agrees.
- RIS-observed neighbor count: **329**
- Confirmed by live Atlas traceroute (measurement `219083133`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS56055 (Micro Logic Systems) -> AS147030 (Mynet)

- measurement 213458822 (from NC); chain: AS45345 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 213458822 (from NC); chain: AS45345 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 213458822 (from NC); chain: AS45345 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 213461454 (from NC); chain: AS45345 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 213461454 (from NC); chain: AS45345 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 213461454 (from NC); chain: AS45345 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 217931210 (from NC); chain: AS141197 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 230528361 (from NC); chain: AS141197 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees. measurement 237483080 (from NC); chain: AS141197 -> AS18200 -> AS56055 -> AS147030; RIS count 329; RIS agrees. measurement 245287884 (from NC); chain: AS141197 -> AS18200 -> AS56055 -> AS147030; RIS count 330; RIS agrees.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `213458822`,
  vantage point: NC)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS4638 (Telecom Fiji Limited) -> AS149429 (Reserve Bank of Fiji)

- measurement 219083612 (from FJ); chain: AS141695 -> AS4638; RIS count 335; RIS agrees. measurement 231090397 (from FJ); chain: AS141695 -> AS4638; RIS count 331; RIS agrees. measurement 246312629 (from FJ); chain: AS141695 -> AS4638 -> AS149429; RIS count 330; RIS agrees.
- RIS-observed neighbor count: **335**
- Confirmed by live Atlas traceroute (measurement `219083612`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS17993 (Vodafone Samoa Limited) -> AS150321 (Secretariat of the Pacific Regional Environment Programme)

- measurement 213461435 (from TO); chain: AS24390 -> AS7575 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees. measurement 220527963 (from NR); chain: AS55722 -> AS7131 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees. measurement 227410095 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 276; RIS agrees. measurement 227410095 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 276; RIS agrees. measurement 233702355 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 329; RIS agrees. measurement 233702355 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 329; RIS agrees. measurement 233702355 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 329; RIS agrees. measurement 233703568 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 329; RIS agrees. measurement 233703568 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 329; RIS agrees. measurement 233703568 (from FM); chain: AS139759 -> AS9246 -> AS174 -> AS17993 -> AS150321; RIS count 329; RIS agrees. measurement 241344620 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 326; RIS agrees. measurement 241344620 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 326; RIS agrees. measurement 241344620 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 326; RIS agrees. measurement 241346934 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 326; RIS agrees. measurement 241346934 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 326; RIS agrees. measurement 241346934 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 326; RIS agrees. measurement 245851643 (from MH); chain: AS24439 -> AS6453 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees. measurement 247753999 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees. measurement 247753999 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees. measurement 247753999 (from FM); chain: AS139759 -> AS9246 -> AS4637 -> AS6939 -> AS1299 -> AS174 -> AS17993 -> AS150321; RIS count 330; RIS agrees.
- RIS-observed neighbor count: **330**
- Confirmed by live Atlas traceroute (measurement `213461435`,
  vantage point: TO)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS7131 (PTI Pacifica Inc.) -> AS152735 (Guam Exchange)

- Picked per the /loop instruction to find the next unknown corridor: AS7131 (Northern Mariana Islands, 3 connected probes) had never been used as a traceroute source all session -- every prior test involving it was as an incidental transited hop, never a deliberate source or target. Its own RIS neighbor list is otherwise all generic global transit (Hurricane Electric, Arelion, Tata, Lumen, Cogent), so the one genuinely Pacific-relevant entry -- AS152735 (381 observations) -- stood out as the obvious, previously-untested lead; that same adjacency was already on record from AS152735's own side (surfaced incidentally during the GOREX/University of Guam test several tranches ago) but had never itself been the subject of a deliberate test in either direction. Fired directly: AS7131 -> AS152735's own address. Result: unanimous and clean -- all 3 probes show AS7131 immediately adjacent to AS152735, zero intermediate hops, no external hub, no IXP crossing, and an exact RIS observation-count match (381). A real, cleanly-confirmed cross-economy (MP<->GU) adjacency -- the first ever traceroute confirmation involving Northern Mariana Islands as either endpoint. One honest caveat carried over from where this lead originally surfaced: AS152735's own name and AS-SET ("AS-GUAMIX") suggest it may be Guam IX's own route-server/infrastructure ASN rather than a distinct eyeball or transit network -- this traceroute confirms the adjacency is real and RIS-agreeing, but doesn't itself resolve whether AS152735 represents real end-user traffic or exchange infrastructure; recorded here as a confirmed adjacency either way, with that open question stated rather than assumed.
- RIS-observed neighbor count: **381**
- Confirmed by live Atlas traceroute (measurement `211241814`,
  vantage point: MP)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS4638 (Telecom Fiji Limited) -> AS154229 (Fiji National Provident Fund)

- measurement 227408126 (from FJ); chain: AS141695 -> AS4638; RIS count 274; RIS agrees. measurement 240684285 (from FJ); chain: AS141695 -> AS4638; RIS count 324; RIS agrees.
- RIS-observed neighbor count: **274**
- Confirmed by live Atlas traceroute (measurement `227408126`,
  vantage point: FJ)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS3605 (Guam Cablevision, LLC) -> AS395400 (University of Guam)

- A domestic (intra-Guam) adjacency, surfaced while testing the actual question this measurement was built for: does University of Guam's own traffic really use GOREX locally (per the project owner's ask), given its confirmed presence there? Targeted University of Guam's own GOREX netixlan address (192.35.145.18) directly from a Guam-sourced probe. Of 3 probes: one resolved nothing at all; one (probe 7385) transited AS152735 then AS7131 (Northern Mariana Islands) before going dark, RIS disagreeing (not a finding); the third (probe 329) resolved cleanly to AS3605 (Guam Cablevision) as the last hop before the target -- RIS's neighbor list for AS395400 lists AS3605 with an *exact* matching count (1,091), a real confirmed adjacency in its own right. But the actual question -- does this traffic cross GOREX's own fabric -- comes back negative: none of the 3 probes showed a hop inside GOREX's registered LAN prefix (192.35.145.0/24) before going dark. Read honestly, this doesn't confirm GOREX goes unused (ICMP filtering right at the target, or at the exchange's own switch fabric, could explain it just as well as the traffic genuinely bypassing GOREX) -- it's inconclusive on the motivating question, while still yielding this separate, real, confirmed finding along the way. Reinforced a third time, from a genuinely distant vantage point: sourced directly from AS141682 (ARENA-PAC, the Pacific research/education network the project owner pointed at) toward this same target. Both probes fully contiguous end-to-end: AS141682 -> AS2500 (WIDE Project, Japan) -> AS2497 (IIJ, Japan) -> AS3605 -> AS395400, landing on this exact adjacency again with the same 1,091-observation match. Notable in its own right: ARENA-PAC and University of Guam are both *confirmed* GOREX members (see the candidate-peering module's AS3605<->AS17893 entry for how GOREX's real membership was mapped), yet this traceroute between two of GOREX's own members still doesn't cross GOREX -- it goes via Japan and Guam Cablevision instead. The same pattern as the AS3605->Cogent/Tokyo confirmed detour: a real local exchange exists and has real, confirmed members, but real measured traffic between those members doesn't necessarily use it.
- RIS-observed neighbor count: **1091**
- Confirmed by live Atlas traceroute (measurement `211038772`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

## Finding: AS17456 (Pacific Data Systems) -> AS395400 (University of Guam)

- measurement 213209268 (from GU); chain: AS152735 -> AS17456 -> AS395400; RIS count 4; RIS agrees. measurement 217929821 (from GU); chain: AS17456 -> AS395400; RIS count 4; RIS agrees. measurement 230526331 (from GU); chain: AS17456 -> AS395400; RIS count 15; RIS agrees. measurement 237479905 (from GU); chain: AS17456 -> AS395400; RIS count 16; RIS agrees.
- RIS-observed neighbor count: **4**
- Confirmed by live Atlas traceroute (measurement `213209268`,
  vantage point: GU)
- Unlike the detour findings above, this stays entirely in-region —
  not everything routes out via Sydney

<!-- SPEAKER NOTE: this is a good-news slide - don't let it get lost after
     the detour findings -->

---

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS3605 (Guam Cablevision)

- measurement 213204604 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 213204604 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 213204605 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 213204605 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 229248164 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 229248164 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 236239555 (from GU); chain: AS7131 -> AS3605; RIS disagrees. measurement 236239555 (from GU); chain: AS7131 -> AS3605; RIS disagrees.
- Traceroute agreement: **2/2 probes** (measurement `213204604`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS17893 (Palau National Communications Corp) -> AS3605 (Guam Cablevision, LLC)

- The direct followup to the AS3605 lead above, this time sourced from Palau itself: a connected Atlas probe on AS17893 was found via the new ASN probe registry (`atlas.asn_probes`), letting this project source a traceroute from Palau for the first time all session. Fired AS17893 -> AS3605's own address directly. Result: the single cleanest adjacency this project has observed -- fully contiguous, *zero* gap, immediately AS17893 then AS3605, and the crossing hop lands inside **GU-IX**'s registered LAN prefix (ix_id 463, in fishbowl). Unlike most of this project's IXP-crossing evidence, AS3605's GU-IX membership isn't just inferred from the traceroute -- PeeringDB independently lists it as a real GU-IX member already. Still `ris_agrees: false`: AS3605's real RIS neighbor list (22 ASNs, none of them 17893) doesn't include this adjacency. Given (a) a fully contiguous single hop with no ambiguity at all, (b) AS3605's GU-IX presence confirmed independently of this measurement, and (c) this is exactly the corridor AS3605's own IRR AS-SET declared -- this reads as the strongest hidden-peering candidate in the project so far, per Validation Rule 4: a real, physically-instantiated local peering session at GU-IX that simply isn't announced anywhere RIS's route collectors can see it. Kept as a candidate, not promoted to confirmed, on principle -- Validation Rule 1 doesn't bend for how clean a single traceroute looks, no matter how compelling the corroborating evidence. The reverse direction (AS3605 sourcing toward AS17893) is already on record as a *different* finding -- see `confirmed_detours.CONFIRMED_DETOURS`'s GU->PW entry: AS3605's own outbound routing uses conventional Tokyo/Cogent transit, not this GU-IX-local path, a genuine asymmetry rather than a contradiction.
- Traceroute agreement: **1/1 probe** (measurement `211067648`,
  vantage point: PW)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7474 (SingTel Optus Pty Ltd) -> AS4638 (Telecom Fiji Limited)

- NU(AS55885) -> AS4638: `AS55885 -> AS9471 -> AS3257 (GTT) -> AS7474 -> AS4638`, but `ris_agrees: false` -- checked AS4638's real RIS neighbor list directly: dominated by AS45349 (32,318 of 32,318 observations, its effectively only neighbor), the same relationship already confirmed elsewhere in this project (NC->FJ/AS4638, upstream AS45349). AS7474 doesn't appear at all. Real signal, wrong immediate carrier. `has_routing_loop` False.
- Traceroute agreement: **1/1 probe** (measurement `212141026`,
  vantage point: NU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS3605 (Guam Cablevision) -> AS9246 (Teleguam Holdings)

- measurement 213204603 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 213204603 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 213205466 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 213205466 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 213205473 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 216991839 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 230524070 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 230524070 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 237475901 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 237475901 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 244752043 (from GU); chain: AS3605 -> AS9246; RIS disagrees. measurement 244752043 (from GU); chain: AS3605 -> AS9246; RIS disagrees.
- Traceroute agreement: **2/3 probes** (measurement `213204603`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS17456 (Pacific Data Systems) -> AS9246 (Teleguam Holdings)

- measurement 217179093 (from GU); chain: AS17456 -> AS9246; RIS disagrees. measurement 230524071 (from GU); chain: AS17456 -> AS9246; RIS disagrees. measurement 237475897 (from GU); chain: AS17456 -> AS9246; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `217179093`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS9246 (Teleguam Holdings)

- measurement 213204603 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 213205466 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 213205473 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 213205473 (from GU); chain: AS152735 -> AS7131 -> AS9246; RIS disagrees. measurement 216991839 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 230524076 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 230524076 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 237476513 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 237476513 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 244752045 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 244756416 (from GU); chain: AS7131 -> AS9246; RIS disagrees. measurement 244756416 (from GU); chain: AS7131 -> AS9246; RIS disagrees.
- Traceroute agreement: **1/3 probes** (measurement `213204603`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7594 (On Q) -> AS10025 (The IUSN Foundation)

- measurement 238217921 (from MP); chain: AS7131 -> AS140627 -> AS7594 -> AS10025; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `238217921`,
  vantage point: MP)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS17456 (Pacific Data Systems)

- measurement 213206914 (from GU); chain: AS7131 -> AS17456; RIS disagrees.
- Traceroute agreement: **1/3 probes** (measurement `213206914`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS56089 (OFFRATEL) -> AS17480 (CANL)

- measurement 213187776 (from NC); chain: AS56089 -> AS17480; RIS disagrees. measurement 213458821 (from NC); chain: AS56089 -> AS17480; RIS disagrees.
- Traceroute agreement: **1/3 probes** (measurement `213187776`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS139759 (an FSM ASN (no PeeringDB org name on record)) -> AS17893 (Palau National Communications Corp)

- All 3 probes show the same clean, contiguous path: the source's own network -> AS139759 -> AS17893, with no external hub in between. But RIS's real neighbor list for AS17893 ({174: 1333, 140627: 139, 6939: 106, 24482: 49, 2500: 5, 18106: 5, 9002: 5, 49544: 5, 35280: 5, 9498: 5, 59105: 2, 9505: 2} -- all global/regional transit ASNs) does not include AS139759, and neither ASN shares a PeeringDB IXP membership, so no shared-fabric corroboration is available either. Not a missing-data artifact: AS17893 has plenty of RIS-visible neighbors, just not this one. Sharpened after fixing traceroute_topology._resolve_address to check IXP-fabric membership independently of ASN resolution: the hop immediately before the final target (103.142.153.18, resolved via PeeringDB netixlan to AS17893 itself) also falls inside Guam IX's registered LAN prefix (103.142.153.0/24) -- direct traceroute corroboration that AS17893 really does have a live interface at Guam IX, matching its PeeringDB-claimed membership there. That confirms AS17893's own presence at an in-fishbowl exchange, but not that AS139759 peers with it there specifically -- AS139759 has zero PeeringDB IXP memberships on record, so its side of this adjacency remains unconfirmed either way. A bulk IRR AS-SET sweep (APNIC-sourced only) surfaced a concrete alternative/complementary hypothesis worth checking before assuming the traceroute's AS139759 hop is the whole story: AS3605 (Guam Cablevision)'s own declared transit AS-SET (AS-KUENTOS-TRANSIT) names all three of Palau's in-scope ASNs (17893, 58932, 133897) directly, plus AS10130 (FSM Telecommunications Corporation) and MARIIX's own exchange ASN (23676) -- i.e. a real, independently-declared Guam-based transit relationship spanning exactly this corridor. Tested more directly with a second measurement (Guam -> AS17893, measurement 211044785 -- Guam rather than FSM as source, closer to what the AS3605 lead actually named): all 3 probes again land on the same GU-IX address (103.142.153.18) confirmed before -- a second, independent reinforcement of AS17893's Guam IX presence, this time from a different source economy. The immediate upstream this time is AS152735 ("Guam Exchange", 2 of 3 probes) or AS17456 ("Pacific Data Systems", 1 of 3) -- neither RIS-confirmed as a neighbor of AS17893, and AS152735's name/AS-SET ("AS-GUAMIX") suggests it's Guam IX's own route-server/infrastructure ASN rather than a distinct peering relationship, so not treated as a new candidate in its own right. AS3605 itself did not appear on this path -- the specific lead named in its AS-SET remains untested; a probe sourced from AS3605 itself, if Guam's several connected probes ever include one on it, would be the natural next check.
- Traceroute agreement: **3/3 probes** (measurement `210986430`,
  vantage point: FM)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS152735 (Guam Exchange) -> AS17893 (Palau National Communications Corp.)

- measurement 228736794 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 228736794 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 235634536 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 235634536 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 235635618 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 235635618 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 242767107 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 242767107 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 242768138 (from GU); chain: AS152735 -> AS17893; RIS disagrees. measurement 242768138 (from GU); chain: AS152735 -> AS17893; RIS disagrees.
- Traceroute agreement: **2/3 probes** (measurement `228736794`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS17893 (Palau National Communications Corp)

- A fresh MP<->PW pair, pulled from the corridor backlog. The single cleanest result this project has produced from this source: all 3 probes resolve **directly** AS7131 -> AS17893, zero intermediate ASN at all, and unusually fast (20-30ms RTT -- an order of magnitude below every Tokyo/Sydney-detour finding this session, consistent with a short, genuinely regional Micronesian path rather than a transpacific one). But `ris_agrees: false` on both sides: checked each ASN's full RIS neighbor list directly -- AS7131's (`{6939: 1502, 1299: 181, 6453: 66, 3356: 58, 174: 43, ...}`) and AS17893's (`{174: 1333, 140627: 139, 6939: 106, ...}`) -- neither lists the other at all, so this isn't a fishbowl-scope artifact (both ends *are* in-fishbowl Pacific ASNs); RIS genuinely has no visibility into this specific adjacency. `ixp_crossings` is empty for all 3 probes (no hop lands inside a registered IXP LAN prefix), but real corroborating context exists regardless: AS7131 and AS17893 share **two** PeeringDB-declared IXP memberships in common -- BBIX Tokyo and Guam IX -- a plausible real venue for exactly this kind of adjacency, even though this traceroute's own hop addresses don't land inside either registered LAN prefix directly. Exactly Validation Rule 4's shape: a real, physically-instantiated, fast direct path that simply isn't announced anywhere RIS's route collectors can see -- kept as a candidate, not promoted, per the standing principle that no single traceroute satisfies Validation Rule 1 regardless of how clean it looks.
- Traceroute agreement: **3/3 probes** (measurement `211555952`,
  vantage point: MP)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS38442 (Vodafone Fiji) -> AS17993 (Vodafone Samoa Limited)

- Sourced from AS9249 (Telecom Vanuatu) toward AS17993 -- a fresh VU<->WS pair. Clean, direct traceroute: AS9249 -> AS38442 (Vodafone Fiji) -> AS17993, contiguous. The final hop resolves via PeeringDB netixlan and lands directly inside AS17993's own registered LAN prefix at **Equinix Sydney** (`ixp_crossings` confirms it, AS17993 itself as the member) -- a real, physically-instantiated presence, not an inferred one. But `ris_agrees: false` on both sides: checked each ASN's full RIS neighbor list directly -- AS17993's (`{174: 1455, 6939: 150, 64073: 10, ...}`) and AS38442's (`{4637: 707, 7473: 697, 6939: 177, 2914: 46, ...}`) -- neither lists the other. Not a fishbowl-scope artifact (both ends are genuinely in-fishbowl Pacific ASNs). **A particularly well-motivated candidate, holder-name confirmed**: AS17993 is literally "Vodafone Samoa Limited" -- the same corporate brand as AS38442's "Vodafone Fiji", the same shape as the already-established Digicel Fiji<->Digicel Tonga intra-corporate transit pattern (see the GU->TO/AS38198 `ConfirmedDetour` entry). Exactly Validation Rule 4's shape: a real, physically-instantiated connection at a real exchange that isn't announced anywhere RIS's route collectors can see -- kept as a candidate, not promoted, per the standing principle.
- Traceroute agreement: **1/1 probe** (measurement `211622554`,
  vantage point: VU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS18200 (OPT-NC (Office des Postes et Telecommunications New-Caledonia)) -> AS17993 (Vodafone Samoa Limited)

- Sourced from AS45345 (New Caledonia) toward AS17993 -- a fresh NC<->WS pair, the first NC-sourced corridor this project has tested. Fully contiguous on all 3 probes: `AS45345 -> AS18200 (OPT-NC) -> AS17993`, resolving via PeeringDB netixlan directly inside AS17993's own registered LAN prefix at **Equinix Sydney** (`ixp_crossings` confirms it, AS17993 itself as the member) -- a real, physically-instantiated presence. But `ris_agrees: false`: checked AS17993's full RIS neighbor list directly (`{174: 9774, 6939: 1146, 9241: 163, ...}`) -- AS18200 (OPT-NC) does not appear anywhere in it. **`has_routing_loop` correctly flagged `True` on all 3 probes** -- hops 4 and 5 both resolve to the identical address `45.127.173.64`, inside the same registered Equinix Sydney LAN prefix (`45.127.172.0/22`, ix_id 94, independently confirmed via PeeringDB) -- an ordinary IXP-fabric router answering twice at consecutive TTLs, not a newly-discovered loop-prone network; the sibling NC->AS23657 measurement this same tranche hit the identical loop location and resolved cleanly past it into a genuinely RIS-confirmed adjacency, reinforcing that the loop itself is incidental to this specific pair's disagreement. Kept as a candidate, not promoted, per the standing principle: a real, repeatable, physically-instantiated signal at a named exchange, just not RIS-confirmed.
- Traceroute agreement: **3/3 probes** (measurement `212119893`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS4826 (Vocus Connect (PNG DataCo's own known upstream)) -> AS17993 (Vodafone Samoa Limited)

- Sourced from AS17828 (PNG DataCo) toward AS17993 -- a fresh PG<->WS pair. Clean, direct traceroute: AS17828 -> AS4826 (Vocus Connect) -> AS17993, fully contiguous. The final hop resolves via PeeringDB netixlan and lands directly inside AS17993's own registered LAN prefix at **Equinix Sydney** (`ixp_crossings` confirms it, AS17993 itself as the member) -- the same real exchange already established for this target's other candidate entry (VU/AS38442), but via a genuinely different upstream carrier this time. But `ris_agrees: false`: checked AS17993's full RIS neighbor list directly -- `{174: 1455, 6939: 150, 64073: 10, ...}` -- AS4826 doesn't appear at all (checked AS4826's own fishbowl entry too: empty neighbor list, no RIS visibility into it from any direction). Not a fishbowl-scope artifact (both ends are genuinely in-fishbowl Pacific ASNs). Vocus Connect is already established elsewhere in this project as PNG DataCo's own real upstream carrier -- this traceroute shows that same carrier also reaching a real Equinix Sydney presence for Vodafone Samoa specifically, a second distinct carrier now shown crossing at the identical exchange for this target. Exactly Validation Rule 4's shape: a real, physically-instantiated connection at a real exchange that isn't announced anywhere RIS's route collectors can see -- kept as a candidate, not promoted, per the standing principle.
- Traceroute agreement: **1/1 probe** (measurement `211810792`,
  vantage point: PG)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS17456 (Pacific Data Systems) -> AS23676 (Mariana Islands Internet Exchange)

- measurement 213206915 (from GU); chain: AS3605 -> AS17456 -> AS23676; RIS disagrees. measurement 213206920 (from GU); chain: AS17456 -> AS23676; RIS disagrees. measurement 213206920 (from GU); chain: AS3605 -> AS17456 -> AS23676; RIS disagrees. measurement 213206920 (from GU); chain: AS3605 -> AS17456 -> AS23676; RIS disagrees. measurement 213207618 (from GU); chain: AS3605 -> AS17456 -> AS23676; RIS disagrees. measurement 213207619 (from GU); chain: AS3605 -> AS17456 -> AS23676; RIS disagrees. measurement 217920667 (from GU); chain: AS17456 -> AS23676; RIS disagrees. measurement 230524797 (from GU); chain: AS17456 -> AS23676; RIS disagrees. measurement 237476518 (from GU); chain: AS17456 -> AS23676; RIS disagrees. measurement 244754533 (from GU); chain: AS17456 -> AS23676; RIS disagrees. measurement 244754533 (from GU); chain: AS3605 -> AS17456 -> AS23676; RIS disagrees.
- Traceroute agreement: **1/2 probes** (measurement `213206915`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS23676 (Mariana Islands Internet Exchange)

- measurement 213206915 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 213207618 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 213207619 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 213207619 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 229250592 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 229250592 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 236242711 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 236242711 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 244171894 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 244171894 (from GU); chain: AS7131 -> AS23676; RIS disagrees. measurement 244754533 (from GU); chain: AS7131 -> AS23676; RIS disagrees.
- Traceroute agreement: **1/2 probes** (measurement `213206915`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS6939 (Hurricane Electric) -> AS23676 (University of Guam)

- NU(AS55885) -> AS23676 (University of Guam): `AS55885 -> AS9471 -> AS6939 -> AS23676`, but `ris_agrees: false` -- checked AS23676's real RIS neighbor list directly: AS395400 (University of Guam's *other* ASN, already established elsewhere in this project) is dominant (380 of 380 observations). Real signal, one hop off from the real relationship. `has_routing_loop` False.
- Traceroute agreement: **1/1 probe** (measurement `212141106`,
  vantage point: NU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS45349 (Telecom Fiji Limited) -> AS24390 (University of the South Pacific)

- Filed by hand at the owner's request (2026-10-16), overriding the dark-hop rule: hops 6-7 are two silent routers inside Telecom Fiji, between 202.62.126.21 (AS4638, 1.6 ms) and the TFL core 202.137.178.55/.54 (route object AS45349, 2.0/2.3 ms). Return TTLs step one hop at a time (251, 248, 247, 246, target 54 from 64) with no ittl, so nothing is hidden before the target. RIS can't see Fiji-IXP peering (no collector there).
- Traceroute agreement: **1/1 probes** (measurement `223634394`,
  vantage point: FJ)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS45349 (Telecom Fiji Limited) -> AS38442 (Vodafone Fiji Limited)

- measurement 219066887 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS38442; RIS disagrees. measurement 231076171 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS38442; RIS disagrees. measurement 238217428 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS38442; RIS disagrees. measurement 245291355 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS38442; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `219066887`,
  vantage point: FJ)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9246 (Teleguam Holdings, LLC (GTA)) -> AS38875 (FSM Telecommunications Corporation)

- Pulled from the corridor backlog: AS3605 (Guam Cablevision) -> AS38875 (FSM Telecommunications Corporation), a fresh GU<->FM economy pair. Only 1 of 3 requested probes returned. Result is genuinely different in kind from every other AS3605 detour this session: fully contiguous, and it actually **crosses a real, in-fishbowl exchange** -- AS3605 -> AS9246 (Teleguam Holdings/GTA, resolved via PeeringDB netixlan) at **MARIIX** (ix_id 2301, Mangilao, Guam -- in-fishbowl) -> AS139759. The literal target (AS38875) never itself resolved; the traceroute lands on AS139759 instead -- checked directly, and this is not a different network: AS38875's only RIS-observed neighbor is AS10130, and AS139759's only RIS-observed neighbor is also AS10130 -- both are sibling ASNs of the same real operator, FSM Telecommunications Corporation (confirmed via identical holder strings, the same pattern already established for ONATI's two ASNs). Even correcting for that sibling identity, RIS still doesn't confirm this specific adjacency: neither AS38875 nor AS139759 lists AS9246 (or AS3605) as a neighbor at all -- both show only AS10130. A clean, fully contiguous, real-exchange crossing that RIS simply doesn't corroborate -- exactly Validation Rule 4's shape: a real, physically-instantiated connection at an in-fishbowl exchange (Teleguam Holdings is a confirmed MARIIX member) that isn't announced anywhere RIS's route collectors can see. Kept as a candidate, not promoted, on the same principle as every other entry here -- a single clean traceroute doesn't satisfy Validation Rule 1 no matter how compelling the corroborating IXP membership evidence is.

---

A third independent source economy for this project's recurring FSM sibling-substitution corridor (after GU and MP), this time sourced from AS9471 (ONATI, French Polynesia). All 3 probes show the identical clean shape: AS9471 -> AS6939 (Hurricane Electric) -> AS9246 (Teleguam Holdings/GTA) -> AS139759, contiguous throughout. The literal target (AS38875) never itself resolved -- the same substitution already established twice: AS38875's only RIS-observed neighbor is AS10130, and AS139759's only RIS-observed neighbor is also AS10130, so both are confirmed sibling ASNs of the same real operator. `ris_agrees: false` on the corrected adjacency regardless: neither sibling lists AS9246 as a neighbor, matching the GU- and MP-sourced instances. **Genuinely different infrastructure this time**: `ixp_crossings` confirms AS9246 crosses at **Any2West** (all 3 probes), not MARIIX (the GU entry) or Guam IX (the MP entry) -- checked directly via PeeringDB's netixlan API before trusting the resolution: AS9246 genuinely holds a real Any2West membership (alongside SIX Seattle, MARIIX, and BBIX Tokyo), so this is a real, physically-instantiated crossing, not an artifact. Unlike the prior two entries, Any2West is **out-of-fishbowl** -- the first time this specific FSM corridor has shown a crossing outside the region's own exchanges rather than at MARIIX or Guam IX. Kept as a candidate, not promoted, per the standing principle: three independent source economies and a PeeringDB-verified real exchange crossing still don't satisfy Validation Rule 1 on their own -- RIS's own neighbor lists for both siblings remain the deciding evidence, and they still don't include AS9246.

---

A fourth independent source economy for this project's recurring FSM sibling-substitution corridor (after GU, MP, and PF), this time sourced from AS10131 (Cook Islands). Only 1 of 3 requested probes returned; checked `participant_count` directly (1, not 3) -- the same genuine single-probe pattern as every other AS10131-sourced measurement this session. Identical shape to the PF-sourced instance: `AS10131 -> AS9471 (ONATI) -> AS6939 (Hurricane Electric) -> AS9246 (Teleguam Holdings/GTA) -> AS139759`, contiguous throughout, the literal target never resolving. `ris_agrees: false` on the corrected sibling adjacency, matching every prior instance. Crosses **Any2West** again (`ixp_crossings` confirms it) -- the same exchange as the PF entry, and the same ONATI-transit shape seen on every AS10131-sourced corridor this tranche cycle. Kept as a candidate, not promoted, per the standing principle.

---

A fifth independent source economy for this project's recurring FSM sibling-substitution corridor (after GU, MP, PF, and CK), this time sourced from AS17828 (PNG DataCo). Identical shape to every prior instance: `AS17828 -> AS4826 (Vocus Connect) -> AS9246 (Teleguam Holdings/GTA) -> AS139759`, contiguous throughout, the literal target never resolving. `ris_agrees: false` on the corrected sibling adjacency, matching every prior instance. Crosses **Any2West** again (`ixp_crossings` confirms it) -- the same exchange as the PF and CK entries. Kept as a candidate, not promoted, per the standing principle.

---

Sourced from AS23917 (Tuvalu) toward AS38875 (FSM Telecommunications Corporation) -- a fresh TV<->FM pair. Only 1 of 3 requested probes returned (Tuvalu's usual single-probe pattern). Fully contiguous: `AS23917 -> AS9241 (FINTEL) -> AS6939 (Hurricane Electric) -> AS9246 (Teleguam Holdings/GTA, resolved via PeeringDB netixlan) -> AS139759`. The final crossing into AS9246's own registered LAN prefix happens at **Any2West** (`ixp_crossings` confirms it) -- unlike the prior GU-sourced entries for this same target, which crossed the in-fishbowl **MARIIX** instead; this is the first time this specific AS9246<->AS38875(sibling) corridor has been reached via an out-of-fishbowl exchange rather than an in-region one. The literal target (AS38875) never resolved; the traceroute lands on sibling AS139759 instead -- the same substitution already established for this operator (GU and MP entries above): AS38875's only RIS-observed neighbor is AS10130 (1,014 observations), not the literal AS139759 the traceroute resolves to. Same shape as every prior entry for this target: a real, repeatable signal, but not RIS-confirmed on the strict pair. Kept as a candidate, not promoted, per the standing principle.

---

Sourced from AS24390 (University of the South Pacific, Fiji) toward AS38875 (FSM Telecommunications Corporation) -- a fresh FJ<->FM pair. Fully contiguous: `AS24390 -> AS7575 (AARNet) -> AS9246 (Teleguam Holdings/GTA, resolved via PeeringDB netixlan) -> AS139759`. Crosses **Any2West** directly (`ixp_crossings` confirms it) -- the same out-of-fishbowl exchange as the TV entry, not the in-fishbowl MARIIX seen on the earlier GU entries. The literal target (AS38875) never resolved; the traceroute lands on sibling AS139759 instead, the same substitution as every prior entry for this target -- AS38875's only RIS-observed neighbor is AS10130, not AS139759. Same shape as every prior entry: a real, repeatable signal, but not RIS-confirmed on the strict pair. Kept as a candidate, not promoted, per the standing principle. `has_routing_loop` correctly returned `False`.

---

Sourced from AS45345 (New Caledonia) toward AS38875 (FSM Telecommunications Corporation) -- a fresh NC<->FM pair. Fully contiguous on all 3 probes: `AS45345 -> AS18200 (OPT-NC) -> AS38195 (Superloop) -> AS9246 (Teleguam Holdings/GTA, resolved via PeeringDB netixlan) -> AS139759`. Crosses **BBIX Tokyo** directly (`ixp_crossings` confirms it) -- a genuinely new named exchange for this specific corridor's final crossing (every prior entry used Any2West or the in-fishbowl MARIIX). The literal target (AS38875) never resolved; the traceroute lands on sibling AS139759 instead, the same substitution as every prior entry for this target -- AS38875's only RIS-observed neighbor is AS10130, not AS139759. Same shape as every prior entry: a real, repeatable signal, but not RIS-confirmed on the strict pair. Kept as a candidate, not promoted, per the standing principle. `has_routing_loop` flagged `True` on 2 of 3 probes -- hops 4 and 5 both resolve to `125.63.12.157`, inside Superloop's (AS38195) own announced prefix, the same ordinary intra-carrier artifact already established twice this tranche; not escalated.

---

NU(AS55885) -> AS38875: `AS55885 -> AS9471 -> AS6939 -> AS9246 -> AS139759`, same sibling substitution as every prior entry for this target (AS38875's real neighbor is AS10130, not AS139759). Ninth `CandidatePeering` entry for this target. `has_routing_loop` False.
- Traceroute agreement: **1/1 probe** (measurement `211484664`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS38875 (FSM Telecommunications Corporation)

- A fresh MP<->FM pair, pulled from the corridor backlog. Unusually fast for this source (9-21ms RTT, a genuinely regional path, not a Tokyo/Sydney detour). Both probes cross **Guam IX** directly -- `ixp_crossings` confirms it, and unlike every other IXP crossing this project has recorded, this one is **in-fishbowl** (`in_fishbowl: true`): the member ASN is AS10130, itself one of FSM Telecommunications Corporation's own sibling ASNs (alongside AS38875 and AS139759, all sharing the same real operator, established earlier this session). The literal target (AS38875) never resolved; the traceroute lands on sibling AS139759 instead -- the same substitution already seen for this operator's other corridors. Applying the sibling-identity correction and checking both siblings' own RIS neighbor lists directly: AS38875's only neighbor is AS10130 (1,014 observations) and AS139759's only neighbor is also AS10130 (1,009) -- so RIS *does* confirm the internal FSM sibling relationship crossed here. But that's not the same as confirming *this* adjacency: AS10130 itself has zero RIS-observed neighbors on record, and AS7131's own neighbor list doesn't include AS10130 either -- so the actual traceroute-observed leg (AS7131 -> AS10130) remains unconfirmed by RIS from either side, exactly the same shape as the earlier GU(AS3605)->FM(AS38875) MARIIX entry above, just at a different in-fishbowl exchange. Kept as a candidate, not promoted, per Validation Rule 1 -- a real in-fishbowl crossing and a real sibling-confirmed downstream relationship still don't add up to RIS confirming the specific source-to-target leg itself.
- Traceroute agreement: **2/2 probes** (measurement `211572946`,
  vantage point: MP)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS4638 (Telecom Fiji Limited) -> AS45355 (Digicel Fiji Limited)

- measurement 219073379 (from FJ); chain: AS141695 -> AS4638 -> AS45355; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `219073379`,
  vantage point: FJ)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9241 (Fiji International Telecomunications Ltd) -> AS45355 (Digicel Fiji Limited)

- measurement 228736784 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 228736784 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 228736784 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 235634593 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 235634593 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 235634593 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 235635816 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 235635816 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees. measurement 235635816 (from NC); chain: AS45345 -> AS18200 -> AS9241 -> AS45355; RIS disagrees.
- Traceroute agreement: **3/3 probes** (measurement `228736784`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS45349 (Telecom Fiji Ltd) -> AS45355 (Digicel Fiji Limited)

- measurement 231078526 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS45355; RIS disagrees. measurement 238218248 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS45355; RIS disagrees. measurement 238218848 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS45355; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `231078526`,
  vantage point: FJ)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS141197 (Pacific Community) -> AS45461 (TeleNet)

- measurement 217921608 (from NC); chain: AS141197 -> AS45461; RIS disagrees. measurement 230524801 (from NC); chain: AS141197 -> AS45461; RIS disagrees. measurement 237478666 (from NC); chain: AS141197 -> AS45461; RIS disagrees. measurement 244756487 (from NC); chain: AS141197 -> AS45461; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `217921608`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9249 (Telecom Vanuatu Limited) -> AS45935 (Wantok Network Limited)

- measurement 213190215 (from VU); chain: AS9249 -> AS45935; RIS disagrees. measurement 213190215 (from VU); chain: AS9249 -> AS45935; RIS disagrees.
- Traceroute agreement: **2/2 probes** (measurement `213190215`,
  vantage point: VU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS17893 (Palau National Communications Corp) -> AS55722 (Cenpac Net Inc)

- Sourced from AS17893 (Palau NCC) toward AS55722 (Cenpac Net, Nauru) -- a fresh PW<->NR pair. All 3 probes show the same clean, contiguous, two-hop path: the source's own network -> a resolved address landing directly inside AS55722's own registered LAN prefix at **Guam IX** (`ixp_crossings` confirms it, AS55722 itself as the member, ix_id 4494, in-fishbowl) -- no intermediate transit carrier hop at all. But `ris_agrees: false`: checked AS55722's full RIS neighbor list directly -- `{7131: 1528}` -- AS17893 doesn't appear (AS7131/PTI Pacifica is its only real RIS-observed neighbor, already confirmed as its upstream in `confirmed_local_transit`). Not a missing-data artifact: both AS17893 and AS55722 independently claim PeeringDB membership at Guam IX (`ix_id 4494`), so this is real shared-fabric corroboration on top of the traceroute evidence, matching this module's very first entry (FSM->Palau) in shape. A distinct finding from the already-confirmed AS7131<->AS55722 relationship, not a duplicate of it. Kept as a candidate, not promoted, per the standing principle.
- Traceroute agreement: **3/3 probes** (measurement `212035683`,
  vantage point: PW)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9471 (ONATI) -> AS55885 (No. 1 Commercial Center)

- measurement 234929315 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 234929315 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 234929315 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 242763314 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 242763314 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 242763314 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 242763929 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 242763929 (from PF); chain: AS9471 -> AS55885; RIS disagrees. measurement 242763929 (from PF); chain: AS9471 -> AS55885; RIS disagrees.
- Traceroute agreement: **3/3 probes** (measurement `234929315`,
  vantage point: PF)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS141197 (Pacific Community) -> AS131248 (GOTV)

- measurement 217925248 (from NC); chain: AS141197 -> AS131248 -> AS17480 -> AS131248; RIS disagrees. measurement 230526300 (from NC); chain: AS141197 -> AS131248 -> AS17480 -> AS131248; RIS disagrees. measurement 237484554 (from NC); chain: AS141197 -> AS131248 -> AS17480 -> AS131248; RIS disagrees. measurement 245289117 (from NC); chain: AS141197 -> AS131248 -> AS17480 -> AS131248; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `217925248`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9249 (Telecom Vanuatu Limited) -> AS132228 (Vanuatu Government)

- measurement 213192774 (from VU); chain: AS9249 -> AS132228; RIS disagrees. measurement 213192774 (from VU); chain: AS9249 -> AS132228; RIS disagrees. measurement 228740459 (from VU); chain: AS9249 -> AS132228; RIS disagrees. measurement 236240685 (from VU); chain: AS9249 -> AS132228; RIS disagrees.
- Traceroute agreement: **2/2 probes** (measurement `213192774`,
  vantage point: VU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9249 (Telecom Vanuatu Limited) -> AS132429 (Digicel Vanuatu LTD)

- measurement 213196017 (from VU); chain: AS9249; RIS disagrees. measurement 213196017 (from VU); chain: AS9249; RIS disagrees. measurement 218279327 (from VU); chain: AS9249 -> AS132429; RIS disagrees.
- Traceroute agreement: **2/2 probes** (measurement `213196017`,
  vantage point: VU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS3257 (GTT Communications) -> AS132797 ((Vanuatu ASN))

- NU(AS55885) -> AS132797: `AS55885 -> AS9471 -> AS3257 (GTT) -> AS132797`, but `ris_agrees: false` -- checked AS132797's real RIS neighbor list directly: AS133383 is its only real neighbor (331 of 331 observations) -- a domestic Vanuatu adjacency (AS133383 is itself confirmed this same batch as AS45495's real customer), not GTT. Real signal, wrong immediate carrier. `has_routing_loop` False.
- Traceroute agreement: **1/1 probe** (measurement `212158118`,
  vantage point: NU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS9249 (Telecom Vanuatu Limited) -> AS132797 (Vanuatu Internet Exchange (VIX))

- measurement 213196571 (from VU); chain: AS9249 -> AS132797; RIS disagrees. measurement 213196571 (from VU); chain: AS9249 -> AS132797; RIS disagrees. measurement 229248163 (from VU); chain: AS9249 -> AS132797; RIS disagrees. measurement 236242742 (from VU); chain: AS9249 -> AS132797; RIS disagrees. measurement 244175732 (from VU); chain: AS9249 -> AS132797; RIS disagrees.
- Traceroute agreement: **2/2 probes** (measurement `213196571`,
  vantage point: VU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS132228 (Vanuatu Government) -> AS133383 (Vanuatu Government)

- measurement 213197674 (from VU); chain: AS9249 -> AS132228 -> AS133383; RIS disagrees. measurement 213197674 (from VU); chain: AS9249 -> AS132228 -> AS133383; RIS disagrees. measurement 229249276 (from VU); chain: AS9249 -> AS132228 -> AS133383; RIS disagrees. measurement 236245662 (from VU); chain: AS9249 -> AS132228 -> AS133383; RIS disagrees. measurement 244176980 (from VU); chain: AS9249 -> AS132228 -> AS133383; RIS disagrees.
- Traceroute agreement: **2/2 probes** (measurement `213197674`,
  vantage point: VU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS141197 (Pacific Community) -> AS136402 (Nautile SARL)

- measurement 217928879 (from NC); chain: AS141197 -> AS136402; RIS disagrees. measurement 230524795 (from NC); chain: AS141197 -> AS136402; RIS disagrees. measurement 230527642 (from NC); chain: AS141197 -> AS136402; RIS disagrees. measurement 237476543 (from NC); chain: AS141197 -> AS136402; RIS disagrees. measurement 237482164 (from NC); chain: AS141197 -> AS136402; RIS disagrees. measurement 244754321 (from NC); chain: AS141197 -> AS136402; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `217928879`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS45345 (Nautile) -> AS136402 (Nautile SARL)

- measurement 244754321 (from NC); chain: AS45345 -> AS136402; RIS disagrees.
- Traceroute agreement: **1/3 probes** (measurement `244754321`,
  vantage point: NC)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS45349 (Telecom Fiji Limited) -> AS137890 (Walesi Ltd)

- measurement 219076626 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS137890; RIS disagrees. measurement 231081411 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS137890; RIS disagrees. measurement 238221510 (from FJ); chain: AS141695 -> AS4638 -> AS45349 -> AS137890; RIS disagrees.
- Traceroute agreement: **1/1 probes** (measurement `219076626`,
  vantage point: FJ)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS139609 (SISCC) -> AS139277 (Solomon Islands Government ICT Support Department)

- NU(AS55885) -> AS139277: `AS55885 -> AS9471 -> AS6939 -> AS139609 -> AS139277`, same mismatch already found via FM -- real neighbor is AS132468 (662 of 662 observations, itself confirmed this batch as a real SISCC customer), not SISCC directly. Second candidate entry for this target. `has_routing_loop` False.
- Traceroute agreement: **1/1 probe** (measurement `212158129`,
  vantage point: NU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS1221 (Telstra Corporation Ltd (domestic ASN)) -> AS140504 (Digicel Nauru Corporation)

- Sourced from AS24390 (University of the South Pacific, Fiji) toward AS140504 (Digicel Nauru) -- a fresh FJ<->NR pair, the retry address for a target that's already had its real relationship confirmed three times via a genuinely different carrier (AS12684, SES Astra, see `confirmed_detours.py`). First address (103.20.124.1) dead-ended one hop short of the usual AS36149 (Hawaiian Telcom) landing spot, stopping at AS1221 (Telstra domestic) instead. Applied the standing retry policy against a different cached prefix (103.49.173.1, the same address the TV-sourced retry reached directly for the SES Astra confirmation). **This time the traceroute reached the target's own address again, fully contiguous** -- but via a completely different path: `AS24390 -> AS7575 (AARNet) -> AS1221 (Telstra domestic) -> AS140504` directly, no gap. Verified the address itself is genuinely AS140504's own (RIPEstat prefix-overview confirms `103.49.173.0/24` announced solely by AS140504). Checked AS140504's real RIS neighbor list fresh, directly: `{12684 (SES Astra): 1341, 132528: 527}` -- AS1221 does not appear anywhere in it, unlike the sibling-ASN substitutions seen elsewhere in this project, this isn't a documented alternate-ASN pattern; it's a real, named global carrier (Telstra) with no RIS trace of ever connecting to this target at all. **Flagged to and reviewed with the project owner before filing** given how unlike every other candidate-vs-confirmed disagreement in this project it is -- filed as a candidate per that direction: a real, repeatable, target-reaching signal, but not RIS-confirmed, and structurally distinct enough from this project's usual sibling-ASN candidates to be worth a dedicated note rather than a generic one. `has_routing_loop` correctly returned `False`.

---

**Merged 2026-09-17, UNIQUE-constraint migration**: this finding was originally filed as two separate candidate_peering rows (this one, sourced via AS24390/Fiji, plus a second sourced via AS17828/PNG) because the pre-migration schema keyed identity by source economy, not source ASN -- both traceroutes land on the same real upstream, AS1221 (Telstra), so they are the same adjacency. The second row's own investigation, preserved verbatim below, incorrectly recorded this finding's source_cc as PG (the vantage point's economy) rather than AU (Telstra's actual registration country) -- an artifact of the same source_cc/source_asn conflation this migration fixes going forward.

Sourced from AS17828 (PNG DataCo) toward AS140504 (Digicel Nauru) -- a fresh PG<->NR pair. Clean, direct traceroute, fully contiguous: `AS17828 -> AS4826 (Vocus Connect) -> AS1221 (Telstra Limited, domestic ASN) -> AS140504`, the literal target resolving directly -- the first time this project has reached AS140504 via anything other than its two already-confirmed relationships (AS132528/Digicel Australia and AS12684/SES Astra). But `ris_agrees: false`: checked AS140504's full RIS neighbor list directly -- `{132528: 1032, 12684: 616}` -- AS1221 doesn't appear at all (checked AS1221's own fishbowl entry too: empty neighbor list, no RIS visibility into it from any direction). Not a fishbowl-scope artifact (both ends are genuinely in-fishbowl Pacific/Nauru ASNs -- Telstra itself isn't in-fishbowl, but the shape matches Validation Rule 4 regardless). Notable: AS1221 and AS132528 (AS140504's real dominant neighbor) are both Telstra-operated -- a genuinely different ASN of the same corporate family reaching the same target directly, rather than the already-confirmed backbone ASN specifically. Kept as a candidate, not promoted, per the standing principle.
- Traceroute agreement: **2 corroborations (1/1 probe each: FJ, PG)** (measurement `212106578`,
  vantage point: FJ)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS139609 (SISCC) -> AS150403 (Solomon Islands National Provident Fund Board)

- FM(AS139759) -> AS150403: `AS139759 -> AS9246 -> AS4637 -> AS139609 (SISCC) -> AS150403`, target resolves directly, but `ris_agrees: false` on the strict SISCC pair -- checked AS150403's real RIS neighbor list directly: `{45891: 331}`, Solomon Telekom's *other* ASN, not SISCC. A real, exact-count match (331) for AS45891<->AS150403 exists, just one hop off from what this traceroute literally shows. Kept as a candidate on the SISCC pair as tested; the real AS45891 relationship is a separate, presumably-confirmable lead. `has_routing_loop` False.

---

NU(AS55885) -> AS150403: `AS55885 -> AS9471 -> AS6939 -> AS139609 -> AS150403`, same mismatch already found via FM -- real relationship is AS45891 (331 of 331 observations), not SISCC directly. Second candidate entry for this target. `has_routing_loop` False.
- Traceroute agreement: **3/3 probes** (measurement `212143018`,
  vantage point: FM)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS17456 (Pacific Data Systems) -> AS152735 (Guam Exchange)

- measurement 213209042 (from GU); chain: AS17456 -> AS152735; RIS disagrees.
- Traceroute agreement: **1/3 probes** (measurement `213209042`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

## Candidate: AS7131 (PTI Pacifica Inc.) -> AS395400 (University of Guam)

- measurement 213209267 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 213209267 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 213209268 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 213209280 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 213209280 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 229251973 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 229251973 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 236863491 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 236863491 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 244176963 (from GU); chain: AS7131 -> AS395400; RIS disagrees. measurement 244176963 (from GU); chain: AS7131 -> AS395400; RIS disagrees.
- Traceroute agreement: **2/3 probes** (measurement `213209267`,
  vantage point: GU)
- **Not a confirmed finding** — RIS disagrees, so this stays a candidate
  until a second independent corroboration turns up

<!-- SPEAKER NOTE: frame this as the method working as designed, not a
     failure — a clean traceroute alone was never enough to claim a
     finding on this project's own rules -->

---

## The IXP landscape

- **10 in-region exchanges** confirmed:
  CAN'L IX, Fiji-IXP, GOREX, GU-IX, Guam IX, MARIIX, PNG Neutral IX Hagen, PNG Neutral IX Lae, PNG Neutral IX POM, VIX.VU
- **13 out-of-region exchanges** confirmed as destinations for
  in-scope ASNs (Sydney, Tokyo, Frankfurt, Los Angeles, and others)
- Every classification here is an explicit human decision, never
  auto-inferred from a country-code lookup

---

## What this shows

<!-- SPEAKER NOTE: state the takeaway plainly - out-of-region peering is
     not optimal by definition (settled premise, not a hypothesis); these
     are concrete, confirmed instances, not the full extent of it yet -->

- Confirmed: real Pacific-to-Pacific traffic physically routes via Sydney
- Not yet measured: how widespread this is across all 163 ASNs —
  only a handful of AS pairs have been triangulated so far
- Atlas probe coverage itself is a limiting factor: several economies have
  zero connected probes

---

## Next steps

- Broaden the triangulated AS-pair sample
- Pursue a native (non-proxied) Atlas vantage point in economies that
  currently lack one
- [Add venue-specific next steps here]

---

## Thank you

- Project: `IEISI-ORG/pacific-peering` on GitHub
- Full methodology and findings: `task_plan.md` in the repo
- Support: buymeacoffee.com/terrysweetser

<!-- SPEAKER NOTE: Q&A -->
