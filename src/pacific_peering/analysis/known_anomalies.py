"""Registry of already-investigated routing-loop locations.

Every entry here was, at some point this project, individually investigated
by checking raw hops, cross-referencing `ixp_lan_registry.json` /
PeeringDB / RIPEstat, and judged to be an ordinary artifact (an IXP fabric
router answering twice at consecutive TTLs, a known satellite-network
loop, a carrier's own internal ECMP noise) rather than a genuine new
anomaly -- see `task_plan.md` for the individual investigations. Once a
location is investigated and understood, reproducing it again is routine,
not worth a fresh escalation every time -- that's the whole point of this
registry: `auto_classify.py` checks a looping address against it before
deciding whether to escalate.

A location is a network prefix, not a single address -- addresses within a
carrier's own loop-prone infrastructure vary (this project caught multiple
distinct addresses inside AS14593/Starlink's own network alone:
206.224.66.23, .25, .27, .29, .31, .51, .53 at various points), so this
checks CIDR containment, not exact-string match.

Update this file (add a `KnownLoopLocation`) whenever `auto_classify.py`
escalates a genuinely new loop and a human/LLM investigation concludes it's
ordinary -- that's the intended growth path, not a one-time seed.
"""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass


@dataclass(frozen=True)
class KnownLoopLocation:
    prefix: str  # CIDR, e.g. "45.127.172.0/22"
    description: str  # what this is and why it's ordinary
    asn: int | None = None  # the network operating this space, if known


KNOWN_LOOP_LOCATIONS: tuple[KnownLoopLocation, ...] = (
    KnownLoopLocation(
        "45.127.172.0/22",
        "Equinix Sydney IXP fabric (ix_id 94 in ixp_lan_registry.json, "
        "independently confirmed via peeringdb.com/ix/94). A router "
        "answering twice at consecutive TTLs -- ordinary IXP-fabric "
        "behavior, first identified and corrected from an initial "
        "mischaracterization as a new anomaly, then reproduced routinely "
        "many times afterward.",
    ),
    KnownLoopLocation(
        "125.63.0.0/19",
        "Superloop's (AS38195) own announced prefix -- an ordinary "
        "intra-carrier router artifact within a single already-identified "
        "carrier's network, confirmed via RIPEstat before being treated as "
        "routine.",
        asn=38195,
    ),
    KnownLoopLocation(
        "103.142.98.0/24",
        "SISCC's (AS139609) own address space -- the loop-history address "
        "103.142.98.131 and adjacent addresses (.129) reappear repeatedly "
        "across dozens of corroborations of the SISCC<->AS45891 and "
        "sibling adjacencies, sometimes as a single clean touch, sometimes "
        "as a genuine interleaved loop after a run of silent hops.",
        asn=139609,
    ),
    KnownLoopLocation(
        "206.224.66.0/24",
        "Starlink's (AS14593) own network -- multiple distinct addresses "
        "in this range (.21, .23, .25, .27, .29, .31, .51, .53) have shown "
        "genuine alternating/interleaved loops on different probes over "
        "the course of this project, all inside the same carrier's own "
        "infrastructure. First discovery here was flagged to the project "
        "owner as a genuinely new anomaly before being added to this "
        "registry; reproductions since are routine.",
        asn=14593,
    ),
    KnownLoopLocation(
        "202.170.33.0/24",
        "A genuine 2-node alternating loop at FINTEL's (AS9241) own edge "
        "-- two addresses (.11, .17) in 202.170.32.0/20, originated by "
        "AS9241, interleave and the target is never reached. Reproduced "
        "from many vantage points via different upstreams, so it isn't any "
        "one transit provider's loop (Cogent, once credited here, has no "
        "Pacific presence).",
        asn=9241,
    ),
    KnownLoopLocation(
        "202.1.22.0/24",
        "BNL Tarawa's (AS154100) own address space, seen recurring in the "
        "Starlink-fronted downstream chain to Kiribati -- addresses here "
        "(.25, .29) sometimes appear as the post-loop recovery point "
        "rather than the loop itself, confirming the chain rather than "
        "contradicting it.",
        asn=154100,
    ),
    KnownLoopLocation(
        "184.104.0.0/15",
        "Hurricane Electric's (AS6939) global backbone loopback range -- "
        "confirmed via RIPEstat network-info (the whole /15 is what's "
        "actually announced for both addresses seen). Two distinct "
        "addresses within it (.192.252, .192.136) each answered twice at "
        "consecutive TTLs on GU-sourced corridors transiting HE en route "
        "further into the Pacific; both traces continued past the loop to "
        "real subsequent hops rather than dead-ending, consistent with an "
        "ordinary backbone double-answer rather than a genuine block.",
        asn=6939,
    ),
    KnownLoopLocation(
        "209.120.128.0/17",
        "GTT Communications' (AS3257, formerly Tinet) own backbone -- "
        "confirmed via RIPEstat network-info. Seen as a same-address "
        "double-answer at consecutive TTLs immediately after a Cogent "
        "(AS174) hop on an MP(AS7131)-sourced corridor to French "
        "Polynesia, then a dead end -- an ordinary backbone-router "
        "artifact at the edge of RIS visibility, not a genuine new "
        "anomaly.",
        asn=3257,
    ),
    KnownLoopLocation(
        "103.57.234.0/24",
        "AS7131's (MTC, Northern Mariana Islands -- WHOIS netname "
        "MTC-MP) own aggregation/upstream address space -- confirmed via "
        "RIPEstat network-info and WHOIS. This is the *source* carrier's "
        "own router (not a third party): the same address (.234.1) "
        "appears as an ordinary single-touch hop on GU(AS3605)-sourced "
        "corridors that transit it, and only doubled up at consecutive "
        "TTLs on one MP(AS7131)-sourced corridor -- an intra-carrier "
        "artifact at the network's own edge, not a genuine new anomaly.",
        asn=7131,
    ),
    KnownLoopLocation(
        "202.84.128.0/17",
        "AS4637's (Telstra Global) own backbone -- confirmed via "
        "RIPEstat network-info (WHOIS descr names 'Reach Multi Media "
        "Satellite Services', Telstra/PCCW's satellite/undersea joint "
        "venture, but the actual announcing ASN is Telstra Global "
        "itself). Address 202.84.222.81 looped on both probes of the "
        "VU(AS9249)->Owl Limited corridor, sitting exactly inside the "
        "already-confirmed detour chain AS9249 -> AS38442 (Vodafone "
        "Fiji) -> AS4637 (Telstra Global) -> AS2497 (IIJ, Japan) -- an "
        "ordinary intra-carrier artifact inside a large international "
        "transit network, same pattern as the existing Hurricane "
        "Electric/GTT/Superloop entries above.",
        asn=4637,
    ),
    KnownLoopLocation(
        "202.95.200.0/24",
        "Datec-PNG's (AS55792) own address space -- confirmed via "
        "RIPEstat network-info. Address 202.95.200.36 looped while "
        "reaching Datec-PNG as the traceroute's own target (the "
        "PG(AS17828)->Datec-PNG corridor, confirmed_local_transit), the "
        "same 'loop inside the destination's own network, not a third "
        "party' pattern already established for BNL Tarawa "
        "(202.1.22.0/24) above.",
        asn=55792,
    ),
    KnownLoopLocation(
        "154.18.72.0/21",
        "A different block within AS7131's own network than the "
        "103.57.234.0/24 entry above -- confirmed via RIPEstat "
        "network-info (WHOIS ASN registration separately names Cogent "
        "Communications for this /21, but it's announced by AS7131 "
        "itself). Address 154.18.76.1 looped on the "
        "GU(AS7131)->Guam Community College corridor -- the same source "
        "carrier's own infrastructure, consistent with the existing "
        "AS7131 precedent rather than a new third-party anomaly.",
        asn=7131,
    ),
    KnownLoopLocation(
        "117.20.32.0/24",
        "Orange Wallis & Futuna's (AS45879) own address space -- "
        "confirmed via RIPEstat network-info. On the PF(AS9471)->WF "
        "corridor (measurement 221440472), all three ONATI probes "
        "(30712, 52614, 53098) reach it via Opentransit (AS5511, "
        "Orange's own backbone), then 117.20.32.11 answers every other "
        "hop to TTL 32 with a silent hop between and a constant reply "
        "TTL; the target 117.20.34.1 is never reached. A genuine "
        "2-node loop at the destination's own edge, the same pattern "
        "as FINTEL (202.170.33.0/24) above.",
        asn=45879,
    ),
    KnownLoopLocation(
        "202.43.12.0/23",
        "Digicel Tonga's (AS38198) own address space -- confirmed via "
        "RIPEstat network-info. On the MP(AS7131)->TO corridor "
        "(measurement 221439393, probe 65653) the path runs Telstra "
        "Global (AS4637) -> Digicel Fiji (AS45355, 202.129.231.109/.110) "
        "-> 202.43.12.5, which answers at two consecutive TTLs and then "
        "the trace goes dark before the target 202.43.12.1. A "
        "double-answer inside the destination's own network, the same "
        "pattern as Datec-PNG (202.95.200.0/24) above.",
        asn=38198,
    ),
    KnownLoopLocation(
        "202.62.124.40/30",
        "TFL's (AS4638) last link before FNPF (AS154229). First flagged "
        "on probe 60575's AS141695->AS154229 trace (measurement "
        "227408126): 202.62.124.41, .42, a silent hop, .42 again, then "
        "dark short of 203.55.68.1. A fleet trace to a different FNPF "
        "address, 203.55.68.254 (measurement 228090126, 2026-10-27), "
        "showed the same tail from 17 of the 23 probes that reached "
        ".42, from CK, FM, KI, MH, NC, NU, PF, PG, PW, TO, TV and VU. "
        "No new router ever followed .42. It is the edge router "
        "answering once more as the trace dies at FNPF's filtered "
        "edge, not a two-router cycle. Resolved at the owner's "
        "direction (2026-10-27).",
        asn=4638,
    ),
    KnownLoopLocation(
        "113.197.15.213/32",
        "AARNet's Suva PE, AARNet side of a loop with USP's border for "
        "144.120.0.1 (no host answers there; likely unused): USP sends the "
        "packet back into AARNet by another path, re-entering at Sydney. Seen "
        "only from Guam probe 60689 since 2026-11-03 (231753360 to 251932732); "
        "other probes stop at .194. AARNet closed the ticket on 2026-11-23: "
        "its routing is correct and USP needs a discard route. Added at the "
        "owner's direction (2026-12-14).",
        asn=7575,
    ),
    KnownLoopLocation(
        "202.158.204.194/32",
        "USP's side of the same AARNet-USP loop as 113.197.15.213. The loop "
        "check names this address when the trace splits over two paths at the "
        "AARNet hop (245838728).",
        asn=7575,
    ),
)


@dataclass(frozen=True)
class KnownSlowCrossing:
    """A local exchange crossing that is slow for an understood reason on one corridor."""

    source_asn: int
    target_asn: int
    ixp_name: str
    max_excess_ms: float  # a larger delay than this is news again
    description: str


KNOWN_SLOW_CROSSINGS: tuple[KnownSlowCrossing, ...] = (
    KnownSlowCrossing(
        45345, 4638, "Fiji-IXP", 26.0,
        "OPT-NC to Telecom Fiji. The forward path is local (FINTEL cable hop, then "
        "Fiji-IXP); TFL's reply is believed to return via Sydney (2026-11-19 review, "
        "not measured: no connected AS4638 probe). 22.5-23.3ms more than the hop before "
        "it, by the check's own measure (lowest RTT over the exchange hop and later "
        "hops), in 228735988, 235633070, 242767108 and 249156442.",
    ),
)


def known_slow_crossing(
    source_asn: int, target_asn: int, ixp_name: str, excess_ms: float | None,
) -> KnownSlowCrossing | None:
    """The matching `KnownSlowCrossing`, if this delay is no larger than already seen."""
    if excess_ms is None:
        return None
    for known in KNOWN_SLOW_CROSSINGS:
        if (known.source_asn, known.target_asn, known.ixp_name) == (source_asn, target_asn, ixp_name):
            return known if excess_ms <= known.max_excess_ms else None
    return None


def classify_loop_address(address: str) -> KnownLoopLocation | None:
    """Return the matching `KnownLoopLocation` for this address, if any.

    `None` means this address doesn't match anything this project has
    already investigated -- `auto_classify.py` treats that as a genuine
    escalation trigger, not something to file and move past silently.
    """
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return None
    for loc in KNOWN_LOOP_LOCATIONS:
        if ip in ipaddress.ip_network(loc.prefix):
            return loc
    return None
