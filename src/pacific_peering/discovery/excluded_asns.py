"""In-scope-by-delegation ASNs excluded as non-physical-presence entities.

The symmetric counterpart to `supplementary_asns.py`: that module adds
real ASNs the APNIC-delegation-based registry misses; this one removes
ASNs the registry *does* include, but that this project has confirmed
aren't real Pacific networks despite their APNIC country-code
delegation. A country code on an ASN registration records where the
entity chose to register, not where its network actually runs -- the
same caution already applied to PeeringDB's country field and to the
Marshall Islands shell-company ASNs `supplementary_asns.py` explicitly
declined to add.

**Standing rule, not just an accumulating list of one-offs: global DNS
anycast infrastructure (root-server instances, public anycast
resolvers) is excluded whenever it turns up registered under an
in-scope economy's country code.** Two confirmed instances of this
exact pattern so far (AS24013/DNS.SB, AS137064/ISC F-root) -- an
anycast DNS operator's registered country reflects administrative/
engineering convenience (which RIR delegated the block, which IXP an
instance announces at), never a genuine local network operator with
real Pacific presence. Any future ASN confirmed to be root-server or
public-resolver anycast infrastructure gets excluded under this same
rule, not re-litigated as a fresh one-off case.

**Only genuinely verified entries belong here** -- same restraint as
`supplementary_asns.py` and `supplementary_ixps.py`. Confirmed, not
inferred from a hunch: each entry here was checked against its actual
WHOIS/holder/target-IP data before exclusion, the same way every other
finding in this project is verified before being recorded.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExcludedAsn:
    """One APNIC-delegated ASN this project excludes as a non-physical-presence entity."""

    asn: int
    country_cc: str
    name: str
    category: str  # e.g. "dns_anycast" -- which standing rule this falls under
    note: str
    # False keeps the ASN out of scope without listing it in the report's
    # appendix (`analysis.data_quality_issues`), on the owner's direction.
    in_report: bool = True


EXCLUDED_ASNS: tuple[ExcludedAsn, ...] = (
    ExcludedAsn(
        asn=24013,
        country_cc="SB",
        name="SB Professional Services",
        category="dns_anycast",
        note=(
            "Flagged as a likely anomaly as early as Phase 1a (Germany-only "
            "PeeringDB IXP records for a nominally Solomon Islands ASN -- "
            "logged then as \"likely anycast/hosting presence, not real network "
            "location\") but left in the registry until the corridor backlog "
            "picked it as a target and the anomaly could be checked directly "
            "rather than acted on from memory. Confirmed: `pick_target_ip(24013)` "
            "resolves to 185.222.222.1, which is RIPE NCC (not APNIC) address "
            "space -- WHOIS shows `inetnum 185.222.222.0/24`, `netname "
            "DNS-SB-IPV4-01`, `descr DNS.SB`, `country EU`. AS24013 is DNS.SB, a "
            "global anycast public DNS resolver service, not a Solomon Islands "
            "ISP -- its holder name (\"SB - SB Professional Services\") appears "
            "to be an opportunistic APNIC registration under the SB country code "
            "with no real Solomon Islands presence, the same pattern already "
            "confirmed and excluded for 8 \"Marshall Islands\"-registered shell "
            "ASNs in `supplementary_asns.py`. Excluded per the project owner's "
            "explicit direction (consulted directly rather than resolved "
            "unilaterally, per the standing order on anomalous data) rather than "
            "tested with a traceroute that would have measured anycast DNS "
            "reachability and mislabeled it as Solomon Islands connectivity."
        ),
    ),
    ExcludedAsn(
        asn=137064,
        country_cc="PG",
        name="ISC-AS-POM1",
        category="dns_anycast",
        note=(
            "Surfaced by a direct sanity check on ABQIX (Albuquerque, US, "
            "ix_id 3322, already correctly out-of-fishbowl): asked which "
            "in-scope Pacific ASN is a real member there, expecting the "
            "answer to matter. Cross-checked two independent sources before "
            "excluding, same as AS24013: bgp.tools names it \"ISC F-ROOT "
            "ABQ1\"; PeeringDB's own `net` record gives `aka: F-ROOT`, "
            "`info_type: Network Services`; RIPEstat WHOIS gives the "
            "authoritative `as-name: ISC-AS-POM1` with `descr: For use by "
            "ISC/F-Root exclusively for announcements at POM1/PNGIXP` (POM1 "
            "= Port Moresby, PNG's own IXP). All three agree: this is ISC's "
            "F-root DNS anycast infrastructure, not a Papua New Guinea "
            "network with a real footprint in Albuquerque -- its PG "
            "registration reflects where ISC arranged BGP announcement for "
            "this specific instance (PNGIXP), not a genuine local operator. "
            "Checked for siblings before excluding just this one ASN: swept "
            "all 163 then-in-scope ASNs' bgp.tools names and PeeringDB net "
            "names/akas for anycast-DNS-operator keywords (root, isc, "
            "verisign, netnod, icann, pch, quad9, opendns, cloudflare, "
            "google, etc.) -- one other hit (AS139609/SISCC) was a false "
            "positive (\"isc\" substring-matching inside \"SISCC\"'s own "
            "`aka\", a real, already-extensively-verified Solomon Islands "
            "submarine cable operator), no other genuine anycast instance "
            "found. No prior findings or tested-pairs history involved "
            "AS137064 -- a clean exclusion, nothing else to unwind."
        ),
    ),
    ExcludedAsn(
        asn=136996,
        country_cc="VU",
        name="PACIFICNETWORKS-AS-AP (Pacific Networks)",
        # Second category (owner, 2026-09-24): announced address space hosted
        # outside the economy, so any corridor "into" it measures a path to
        # that foreign host instead -- contaminating real data, per the owner.
        category="offshore_hosted",
        # Owner, 2026-12-03: not to be mentioned in the report. Keep the entry:
        # APNIC delegates the ASN to VU, so deleting it puts it back in scope.
        in_report=False,
        note=(
            "Confirmed not a Vanuatu-based network (owner, 2026-12-03; an "
            "issue to verify it is expected, see TODO.md). Registered in "
            "Vanuatu (APNIC org ORG-PN2-AP, LIR, country VU; its website, read "
            "2026-09-24, says \"a 100% Vanuatu owned private company based "
            "in Port Vila\", \"Vanuatu's First Starlink Authorized Reseller\"), "
            "but its announced space is hosted in Sydney. Measured 2026-09-24: "
            "AU probe 31347 (northern Sydney) reaches `103.101.192.1` in 0.825ms "
            "right behind its sole upstream AS136557 (Host Universal Pty Ltd, "
            "AU) at 0.849ms, RTT rising with distance from Sydney "
            "(measurement 215206130); from Vanuatu itself the path goes "
            "AS9249 -> AS38442 (Vodafone Fiji) -> AS136557 at 173-240ms "
            "(measurement 215206410). Its customers are presumably served over "
            "Starlink, so its own ASN says nothing about paths into Vanuatu. "
            "Excluded at the owner's direction as contaminating real data; its "
            "one finding (NU -> VU, findings.db row 155, measurement "
            "212158127) and that finding's corroboration were removed."
        ),
    ),
    ExcludedAsn(
        asn=23959,
        country_cc="VU",
        name="OWL-AS-AP (Owl Limited)",
        # Re-categorised 2026-09-24: the owner identifies Owl Limited as a
        # known VPN operator -- VPN/proxy egress space registered under a
        # small economy's country code (making exit IPs geolocate there),
        # not a local operator hosting abroad. Also in
        # auto_classify.KNOWN_PROXY_ASNS.
        category="vpn_proxy",
        note=(
            "Registered to a Port Vila address (APNIC org ORG-OL19-AP, "
            "country VU; its sponsoring LIR ORG-OL12-AP is also Owl Limited at "
            "the same address, per the owner-supplied aut-num and APNIC RDAP "
            "-- no foreign party in the registration) but its announced space "
            "is served from Japan via its sole upstream AS4785 (xTom JP). First "
            "flagged by the monthly offshore-hosting check "
            "(atlas/offshore_check.py, 2026-09-24): `194.127.166.1` "
            "(194.127.166.0/24, RIPE-region space originated by AS23959) "
            "answered two Tokyo probes in 11.2ms and 13.2ms (probes 1014094, "
            "1007464; measurement 215225380), everything else >=113ms, "
            "against a ~67ms physical minimum from Tokyo to Port Vila. Its "
            "other address, `194.114.136.1`, didn't answer. Per the project "
            "owner (domain knowledge), Owl is a known VPN operator; its own "
            "site (owl.net) describes \"Owl Limited, a private company from "
            "Vanuatu\" selling \"Private Domain Name Registration and "
            "Dedicated Servers\", with no server locations given. Either way, "
            "privacy/VPN egress and hosting space registered in Vanuatu, "
            "which fits the Tokyo hosting and the xTom upstream. (Older project records called "
            "AS23959 \"Wantok Network (Vanuatu)\"; that label was wrong or "
            "stale.) Excluded at the owner's direction; its two candidate_peering findings "
            "(findings.db rows 9 and 205, measurements 212141116 and "
            "213187876) and their corroborations were removed."
        ),
    ),
    ExcludedAsn(
        asn=131995,
        country_cc="NC",
        name="XLPROG-AS-AP (XL Programmation Micro SARL)",
        category="offshore_hosted",
        note=(
            "Registered in New Caledonia (APNIC registrant ORG-XPMS1-AP, XL "
            "PROGRAMMATION MICRO SARL) but its only announced prefix, "
            "103.29.155.0/24, is served from Australia. Sole RIS neighbour is "
            "AS9280 (Servers Australia, AU; 350 observations locally, 273 live "
            "on RIPEstat); every collector path ends `... 38195|58511 9280 "
            "131995`. Traced from all 4 connected NC probes on the 2026-09-30 "
            "nightly batch (measurements 217486796, 217486797): Noumea -> "
            "Equinix Sydney (~23ms) -> Superloop AS38195 Sydney, then Brisbane "
            "(bdr03-ipt-20wharfs-bne) -> 202.60.93.189 "
            "eth49-1.core01.br1.as9280.net.au (~38ms), then no replies; "
            "103.29.155.1 has rDNS unknown-host.xlnet.au. Domestic NC traffic "
            "to it leaves for Brisbane because that is where the space lives, "
            "not because of a local peering gap. Excluded at the owner's "
            "direction (2026-10-01); its one confirmed_detour finding "
            "(findings.db row 263) and corroborations 491-494 were removed."
        ),
    ),
    ExcludedAsn(
        asn=154410,
        country_cc="MH",
        name="MTL-AS-AP (Marshall Telecom Ltd)",
        category="offshore_hosted",
        note=(
            "Registered in the Marshall Islands (APNIC registrant "
            "ORG-MTL14-AP, Marshall Telecom LTD) but every originated prefix "
            "is served from Paris. Sole RIS upstream AS137409 (GSL Networks). "
            "2026-10-01 traceroutes (measurements 217755229, 217755231, "
            "217755234, 217755242, 217757573, 217757574) from AU probes and "
            "MH probe 64237 to 103.112.144.1, 151.247.194.1 and 82.24.175.1 "
            "end at core01.par2.dyjix.eu / 185.171.202.195.rev.dyjix.eu "
            "(AS212815 Dyjix SAS, Paris) at ~300ms. The earlier "
            "candidate_peering finding (row 253, measurement 213462780) "
            "already showed the path ending at AS212815. Per the project "
            "owner, 151.247.194.0 and 82.24.175.0 are IPXO-leased (IPXO "
            "geofeed, IPXO-MNT markers), and rDNS in 82.24.175.0 shows "
            "consumer NAS endpoints (Synology QuickConnect, WD remotewd): "
            "leased space used wherever the lessee is. Excluded at the "
            "owner's direction (2026-10-01); finding row 253 and corroboration "
            "464 were removed."
        ),
    ),
    ExcludedAsn(
        asn=152655,
        country_cc="PG",
        name="DIGICELPNG-AS-AP (Digicel (PNG) Ltd)",
        category="offshore_hosted",
        note=(
            "Registered in Papua New Guinea (APNIC inetnum DIGICELPNG-PG) but "
            "its only originated prefix, 14.192.75.0/24, terminates on the "
            "ground in Australia behind SES. Every RIS path ends `12684 "
            "152655` (318 of 318, 2026-10-27). The 2026-10-25 offshore check "
            "flagged 14.192.75.1 at 11.19ms from probe 1013222 (AS31898, "
            "western Sydney) and from AS7545 too, against a 27.3ms floor to "
            "Port Moresby (measurement 227413970). A 2026-10-27 ping sweep "
            "from Brisbane found 24 live hosts, all at 21-22ms; unassigned "
            "addresses stay silent. A UDP traceroute runs Megaport IX "
            "103.26.68.225 (13ms) -> SES 148.253.23.174 (21.8ms) -> "
            "14.192.75.1 (22-24ms), with no satellite delay. Cloudflare "
            "Radar geolocates 14.192.75.1 to AU. Likely a satellite-service "
            "ASN handed off at SES's Australian gateway; Digicel PNG's main "
            "AS58460 is unaffected. No findings targeted it. Excluded at the "
            "owner's direction (2026-10-27)."
        ),
    ),
    ExcludedAsn(
        asn=132462,
        country_cc="SB",
        name="Bemobile Solomon Islands Ltd",
        category="offshore_hosted",
        note=(
            "Registered in the Solomon Islands (APNIC aut-num and "
            "103.21.248.0/22 to Bemobile Solomon Islands Ltd, Point Cruz, "
            "Honiara; last modified 2020-07-15; IRT contact marked invalid; "
            "bmobile.com.sb expired 2025-12-03), but the bmobile brand is dead "
            "(owner, 2026-11-24) and the space no longer runs in Honiara. "
            "SISCC-transited (AS139609) /24s dropped out on 2026-10-07; "
            ".248/.249/.251 came back via AS139609 from 2026-10-30 ~01:00Z "
            "until withdrawn 2026-11-16 07:54Z (RIS bgp-updates), not seen "
            "since. From 2026-08-08 the /22 is upstreamed only in Bangladesh "
            "(AS140889 "
            "Impex Bd Net, then AS45904 Banglalion from 2026-09-18), and every "
            "RIS path ends `38008 45904 132462` (AS38008 Aperture Science, "
            "HK): 326 of 326 bgp-state paths on 2026-11-23. The ALTDB "
            "AS-OPTIONS set covering it changed the same day the /22 "
            "appeared. 103.21.248.1 answers in 2.51ms from probe 1017873 "
            "(Alibaba HK) against a 61.1ms floor to Honiara (measurement "
            "227412138), and Cloudflare Radar geolocates it to HK. Either "
            "hijacked or sold (owner); not a Solomon Islands network either "
            "way. Reported to APNIC 2026-10-27 (acknowledged 10-28, no outcome "
            "yet). Excluded at the owner's direction (2026-11-24); findings "
            "#15 (PG AS38008 -> AS132462, candidate_peering, AS38008 "
            "mislabelled as Telikom PNG) and #314 (NR -> AS132462, "
            "confirmed_detour) and their corroborations were removed."
        ),
    ),
    ExcludedAsn(
        asn=45924,
        country_cc="PG",
        name="Global Technologies Limited",
        category="offshore_hosted",
        note=(
            "Registered in Papua New Guinea (APNIC 202.171.240.0/21 GLOBALNET, "
            "country PG; 202.171.240.1 PTR locus.global.net.pg), but the /21 "
            "answers from Australia. The 2026-11-26 offshore check (measurement "
            "244393111) had 202.171.240.1 at 14.05ms from probe 1008961 "
            "(AS134090, Melbourne) and 15.12ms from probe 1006084 (AS151660, "
            "Melbourne) against a 31.6ms floor to Port Moresby, and 28.06ms "
            "from probe 1015849 (AS64073, Tauranga) against 42.8ms. Earlier "
            "runs: consistent 2026-09-24, unconfirmed 2026-10-25 (one network, "
            "probe 1009052 AS140933 at 11.93ms vs 27.0ms). RIS 2026-11-26: the "
            "/21 is mostly upstreamed via PNG DataCo AS17828 (297 of 368 paths "
            "`6939 17828 45924`), the rest via Virtutel AS24516 (AU); its "
            "more-specific 202.171.242.0/24 and 202.1.52.0/24 (registered to "
            "PNG University of Technology, Lae) go only via AS24516. Neither "
            "answered the ping sweep. The Unitech /24 leaves scope with the "
            "ASN: the owner chose this over listing only the /21 in "
            "atlas.targets.EXCLUDED_TARGET_PREFIXES. No findings targeted it. "
            "Excluded at the owner's direction (2026-11-26)."
        ),
    ),
)

EXCLUDED_ASN_SET: frozenset[int] = frozenset(e.asn for e in EXCLUDED_ASNS)
