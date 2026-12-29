"""Resolve a traceroute hop's real-world location from its router hostname.

Per the project owner: **router naming is far more reliable than picking
a facility off a carrier's PeeringDB list.** A carrier's PeeringDB
`netfac` entries describe everywhere that ASN has *some* presence — not
where any specific traceroute hop actually sits. Assigning a detour's
map location by picking one of the carrier's known cities (rather than
checking the hop itself) is how the PF->"Tokyo" mislabeling happened:
Cogent's and Tata's own router hostnames on those exact measurements
resolved to Los Angeles/San Francisco/Portland and Los Angeles/Guam
respectively — nowhere near Japan — but Tokyo got reused anyway because
it was a real, already-verified location *for that carrier*, just not
for that hop.

This module fixes that by geolocating hops from their own PTR records
instead. Most Tier-1/regional backbones embed a location token in
every router hostname (an IATA airport code, or a named city/facility
string) — reading that token is a much stronger signal than any
carrier-level fact. But there's no universal standard: every carrier
invents its own convention, so this can't be a generic decoder. It's a
hand-curated, evidence-gated pattern table, extended only when a hop
is actually resolved and checked during this project's own analysis —
never auto-generated from a generic IATA code list (a 3-letter
substring match without curation is a false-positive machine). Same
governance principle as `ixp_lan_registry.py` and
`regional_carrier_facilities.py`: real evidence only, scoped narrowly,
nothing assumed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from pacific_peering.analysis.ptr_lookup import reverse_dns


@dataclass(frozen=True)
class HopLocation:
    """A real-world location a hop's hostname pattern is confirmed to indicate."""

    city: str
    economy_cc: str | None  # set only if one of the 20 in-scope economies (e.g. "GU")
    matched_pattern: str
    evidence_note: str


# Each pattern requires the token to sit at a hostname-segment boundary
# (bounded by '.', '-', or string start/end) to cut false-positive risk
# from an unbounded substring match.
_KNOWN_PATTERNS: tuple[tuple[re.Pattern[str], HopLocation], ...] = (
    (
        re.compile(r"(?:^|[.\-])lax\d*(?:[.\-]|$)", re.I),
        HopLocation(
            city="Los Angeles",
            economy_cc=None,
            matched_pattern="lax",
            evidence_note=(
                "Confirmed via Cogent (lax01.atlas.cogentco.com, measurement "
                "211668556, PF->AS9751)."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])losangeles(?:[.\-]|$)", re.I),
        HopLocation(
            city="Los Angeles",
            economy_cc=None,
            matched_pattern="losangeles",
            evidence_note=(
                "Confirmed via Tata (lvw-losangeles, measurement 211683854, "
                "PF->AS24439) -- Tata spells the city out rather than using "
                "Cogent's 'lax' IATA-code convention, hence a separate pattern."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])sjc\d*(?:[.\-]|$)", re.I),
        HopLocation(
            city="San Jose",
            economy_cc=None,
            matched_pattern="sjc",
            evidence_note=(
                "Confirmed via Cogent (sjc13.atlas.cogentco.com, measurement "
                "211976890, PG->AS45879) -- Cogent's IATA-code convention for "
                "San Jose, distinct from the 'lax'/'sfo'/'pdx' codes already "
                "on record."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])sfo\d*(?:[.\-]|$)", re.I),
        HopLocation(
            city="San Francisco",
            economy_cc=None,
            matched_pattern="sfo",
            evidence_note=(
                "Confirmed via Cogent (sfo01.atlas.cogentco.com, measurement "
                "211668556, PF->AS9751)."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])pdx\d*(?:[.\-]|$)", re.I),
        HopLocation(
            city="Portland",
            economy_cc=None,
            matched_pattern="pdx",
            evidence_note=(
                "Confirmed via Cogent (pdx02.atlas.cogentco.com, measurement "
                "211668556, PF->AS9751)."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])piti(?:[.\-]|$)", re.I),
        HopLocation(
            city="Piti, Guam",
            economy_cc="GU",
            matched_pattern="piti",
            evidence_note=(
                "Confirmed via Tata (pv4-piti, measurement 211683854, "
                "PF->AS24439) -- the same real cable-landing-station location "
                "already confirmed for OneQode's Guam facility."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])syd\d*(?:[.\-]|$)", re.I),
        HopLocation(
            city="Sydney",
            economy_cc=None,
            matched_pattern="syd",
            evidence_note=(
                "Confirmed via Cogent (ccr71.syd01.atlas.cogentco.com and "
                "agr51.syd01.atlas.cogentco.com, measurement 212005827, "
                "PW->AS17993) -- Cogent's IATA-code convention for Sydney, "
                "matching the same city already used (by carrier-facility "
                "guess, not hop evidence) for the earlier GU->AS17993 Cogent "
                "entry; this measurement is the first hop-level confirmation "
                "that guess was actually correct."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])nsw(?:[.\-]|$)", re.I),
        HopLocation(
            city="Sydney",
            economy_cc=None,
            matched_pattern="nsw",
            evidence_note=(
                "Confirmed via AARNet (et-3-0-2.pe1.alxd.nsw.aarnet.net.au, "
                "measurement 212013476, PW->AS24390; AARNet renamed the same "
                "address, 113.197.15.136, et-1-0-2.pe1.mcqp.nsw on "
                "2026-11-05) -- AARNet spells out the "
                "Australian state (New South Wales, i.e. Sydney metro) rather "
                "than using an IATA code, hence a separate pattern from "
                "Cogent's/Telia's 'syd'/'lax' convention. The same hop also "
                "shows the next leg direct to Fiji (`pe1.a.suv.aarnet.net.au` "
                "-- Suva), real hostname confirmation that AARNet's Sydney "
                "presence is the actual detour hub for every AS7575<->AS24390 "
                "entry, not just a carrier-facility guess."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])[a-z]{2}\d-tokyo(?:[.\-]|$)", re.I),
        HopLocation(
            city="Tokyo",
            economy_cc=None,
            matched_pattern="tokyo",
            evidence_note=(
                "Confirmed via Tata (if-bundle-16-2.qcore1.tv2-tokyo.as6453.net "
                "and if-ae-51-2.tcore1.tv2-tokyo.as6453.net, measurement "
                "212015972, PW->AS24439) -- Tata's own naming convention "
                "spells the city out directly (preceded by a two-letter+digit "
                "site code, e.g. 'tv2-'), distinct from the 'lax'/'losangeles' "
                "patterns already confirmed for this same carrier on other "
                "source economies. Genuinely different external touchpoint "
                "than the Los Angeles hub used for the PF/CK/PG-sourced "
                "entries on this same AS6453<->AS24439 adjacency -- Palau's "
                "shorter path to Asia routes through Tokyo before Piti, Guam, "
                "rather than through Los Angeles."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])gu-gnc(?:[.\-]|$)", re.I),
        HopLocation(
            city="Guam",
            economy_cc="GU",
            matched_pattern="gu-gnc",
            evidence_note=(
                "OneQode's Guam router, matching its PeeringDB-listed 'RTI Guam "
                "GNC' facility -- see analysis.regional_carrier_facilities. "
                "Confirmed on 218411496 (GU->AS140627, #272): Guam probes 7662 "
                "and 23039 reach 'jp-cc1-rt2-----Vlan750.gu-gnc-rt1' at 58ms "
                "after BBIX Tokyo at 29ms, i.e. back in Guam on the Tokyo-facing "
                "interface. (211527961's 'gu-gnc-rt1-----Vlan756.hk-mgi-rt1', "
                "cited here until 2026-11-16, is on the Hong Kong router.)"
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])au-gssyd(?:[.\-]|$)", re.I),
        HopLocation(
            city="Sydney",
            economy_cc=None,
            matched_pattern="au-gssyd",
            evidence_note=(
                "OneQode's Global Switch Sydney router (owner, 2026-11-16). "
                "103.151.64.7 'gu-gnc-rt1-----Vlan780.au-gssyd-rt1' answers Guam "
                "probes at ~70ms, one hop after OneQode Guam at 0.2-0.5ms, and "
                "the next hop is EdgeIX Sydney or IX Australia NSW within 1ms "
                "(223636622, 213458029). 'gssyd' doesn't match the 'syd' "
                "pattern's segment boundary, hence its own entry."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])hk-mgi(?:[.\-]|$)", re.I),
        HopLocation(
            city="Hong Kong",
            economy_cc=None,
            matched_pattern="hk-mgi",
            evidence_note=(
                "Confirmed via OneQode (hk-mgi-rt1, measurement 211527961, "
                "MP->AS4638)."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])syd[op]\d*(?:[.\-].*)?\.telstraglobal\.net$", re.I),
        HopLocation(
            city="Sydney",
            economy_cc=None,
            matched_pattern="telstraglobal sydo/sydp",
            evidence_note=(
                "Telstra Global's Sydney site codes (owner, 2026-11-17). PG probe "
                "50365 reaches sydo-core04/sydo10/sydp10 at ~39ms, 0.1-0.4ms after "
                "Telstra's own oxf-gw30.sydney.telstra.net (211789443, 224429318). "
                "Four-letter site codes don't match the 'syd' pattern's segment "
                "boundary; scoped to telstraglobal.net."
            ),
        ),
    ),
    (
        re.compile(r"(?:^|[.\-])hk(?:th|ck|mi)\d*(?:[.\-].*)?\.telstraglobal\.net$", re.I),
        HopLocation(
            city="Hong Kong",
            economy_cc=None,
            matched_pattern="telstraglobal hkth/hkck/hkmi",
            evidence_note=(
                "Telstra Global's Hong Kong site codes (owner, 2026-11-17). GU probe "
                "65337 reaches hkck-core01 at 58.6ms, 0.1ms after "
                "telstra4-lacp-100g.hkix.net (212458784); on 213187876 hkth12, "
                "hkmi01 and hkck-core01 (165.6-166.8ms) come just before "
                "iij3-10g.hkix.net. Scoped to telstraglobal.net."
            ),
        ),
    ),
    (
        re.compile(r"\.sydney\.telstra\.net$", re.I),
        HopLocation(
            city="Sydney",
            economy_cc=None,
            matched_pattern="telstra.net sydney",
            evidence_note=(
                "Telstra's domestic network names the city (owner, 2026-11-17). "
                "Every cached *.sydney.telstra.net hop sits within ~1ms of a router "
                "already placed in Sydney: VU 64783 sydp-core04 51.6ms -> pad-gw30 "
                "50.9ms (211648499); PG 50365 hay-core30 38.3ms -> sydo-core04 39.7ms "
                "(221438711); TO 11691 AARNet mcqd 109.9ms -> chw-edge903 109.3ms "
                "(212106578). Other telstra.net cities are seen only from non-Pacific "
                "probes and have no hub coordinates, so they are not mapped."
            ),
        ),
    ),
    (
        re.compile(r"\.hkix\.net$", re.I),
        HopLocation(
            city="Hong Kong",
            economy_cc=None,
            matched_pattern="hkix.net",
            evidence_note=(
                "HKIX member-port names (owner, 2026-11-17). GU 65337 reaches "
                "telstra4-lacp-100g at 58.7ms, then Telstra Global hkck-core01 at "
                "58.6ms (212458784); VU 1008536 has hkmi01 166.3ms, iij3-10g 171.6ms, "
                "then IIJ hkg002bb01 170.6ms (213187876)."
            ),
        ),
    ),
    (
        re.compile(r"\.laxc\.us\.aarnet\.net\.au$", re.I),
        HopLocation(
            city="Los Angeles",
            economy_cc=None,
            matched_pattern="aarnet laxc",
            evidence_note=(
                "AARNet's Los Angeles border router (owner, 2026-11-19). TO probe "
                "11691 reaches et-0-0-0.bdr1.laxc.us at 179.8ms, 133ms after AARNet "
                "Sydney (46.7ms), and the next hop is the Any2West LAN address "
                "206.72.210.133 at 179.7ms (240076669; same on 224429298, 233085885). "
                "The 'lax' pattern needs a boundary after the digits, so 'laxc' "
                "never matched; scoped to aarnet.net.au."
            ),
        ),
    ),
    (
        re.compile(r"\.tyo\d+\.he\.net$", re.I),
        HopLocation(
            city="Tokyo",
            economy_cc=None,
            matched_pattern="he.net tyo",
            evidence_note=(
                "Hurricane Electric's Tokyo routers (owner, 2026-11-19). NR probe "
                "1018134 reaches ve101.core2.tyo1 at 75ms, one hop after Guam at "
                "36ms (231076198); be15.core1.tyo1 sits directly before the BBIX "
                "Tokyo (213456317) and JPNAP Tokyo (231751013) LAN addresses. "
                "Scoped to he.net; other carriers' tyo names are not yet checked."
            ),
        ),
    ),
    (
        re.compile(r"\.hnl\d+\.he\.net$", re.I),
        HopLocation(
            city="Honolulu",
            economy_cc=None,
            matched_pattern="he.net hnl",
            evidence_note=(
                "Hurricane Electric's Honolulu routers (owner, 2026-11-24, on #309). GU "
                "probe 60703 reaches 10ge0-5.core1.gum1 at 2ms, 100ge0-0-0-2.core1.hnl1 "
                "at 68ms (Guam-Honolulu floor ~61ms), then be5.core1.lax2 at 129ms "
                "(212241945); NU probe 64391 goes port-channel4.core2.hnl1 127ms -> "
                "100ge0-36.core1.gum1 194ms (233688533). 411 appearances on 11 probes in "
                "the cache. Scoped to he.net; Level3's hnl1-ar3 is not yet checked."
            ),
        ),
    ),
    (
        re.compile(r"\.sydnau\d+\.au\.(?:bb|ce)\.gin\.ntt\.net$", re.I),
        HopLocation(
            city="Sydney",
            economy_cc=None,
            matched_pattern="ntt.net sydnau",
            evidence_note=(
                "NTT's Sydney routers (owner, 2026-12-04, on #329). 202.68.65.33 (sydnau05), on PF -> CK "
                "248068523, is within 1ms of Sydney probes on several networks (248205754); so are "
                "129.250.2.225 (sydnau05, 248215750) and 129.250.4.28 (sydnau06, 248215753). Singapore "
                "and Taipei codes are not mapped: neither city has hub coordinates."
            ),
        ),
    ),
    (
        re.compile(r"\.tokyjp\d+\.jp\.(?:bb|ce)\.gin\.ntt\.net$", re.I),
        HopLocation(
            city="Tokyo",
            economy_cc=None,
            matched_pattern="ntt.net tokyjp",
            evidence_note=(
                "NTT's Tokyo routers (owner, 2026-12-04). Within 1ms of Tokyo probes: 129.250.5.48 "
                "(tokyjp05, 248215759) and 129.250.5.91 (tokyjp09, 248215761)."
            ),
        ),
    ),
    (
        re.compile(r"\.lsanca\d+\.us\.(?:bb|ce)\.gin\.ntt\.net$", re.I),
        HopLocation(
            city="Los Angeles",
            economy_cc=None,
            matched_pattern="ntt.net lsanca",
            evidence_note=(
                "NTT's Los Angeles routers (owner, 2026-12-04). Within 1ms of Los Angeles probes: "
                "129.250.3.245 (lsanca07, 248215781) and 129.250.3.129 (lsanca20, 248215789)."
            ),
        ),
    ),
    (
        re.compile(r"\.(?:chwa|tkok)hk\d+\.hk\.(?:bb|ce)\.gin\.ntt\.net$", re.I),
        HopLocation(
            city="Hong Kong",
            economy_cc=None,
            matched_pattern="ntt.net chwahk/tkokhk",
            evidence_note=(
                "NTT's Hong Kong routers at Chai Wan and Tseung Kwan O (owner, 2026-12-04). Within 2ms "
                "of Hong Kong probes: 129.250.2.149 (chwahk03, 248215792) and 129.250.2.51 (tkokhk01, "
                "248215794)."
            ),
        ),
    ),
)


# OneQode names an interface `<router at the far end>-----<VLAN>.<router it is on>`:
# the two ends of one Guam-Sydney link are `au-gssyd-rt1-----Vlan780.gu-gnc-rt1` and
# `gu-gnc-rt1-----Vlan780.au-gssyd-rt1` (103.151.64.6/.7). Only the router after the
# dot says where the address is (owner, 2026-11-16).
_ONEQODE_INTERFACE = re.compile(r"^[^.]*-----[^.]*\.(?P<router>[^.]+\.oneqode\.net)$", re.I)


def _router_name(hostname: str) -> str:
    """The part of `hostname` that names the router the address is on."""
    match = _ONEQODE_INTERFACE.match(hostname)
    return match.group("router") if match else hostname


def resolve_hostname(hostname: str) -> HopLocation | None:
    """Match a router hostname against the curated pattern table.

    Returns `None` rather than guessing when no known pattern matches --
    an unrecognized hostname is real information (this project hasn't
    seen this carrier's naming convention yet), not something to paper
    over with a carrier-level facility guess. A name that also carries
    the far end of its link (OneQode's interface names) is matched on
    its own router only.
    """
    name = _router_name(hostname)
    for pattern, location in _KNOWN_PATTERNS:
        if pattern.search(name):
            return location
    return None


# Routers whose name, if any, gives no city. Placed by ping or, where the entry says
# so, by an RTT gap, and added one at a time by the owner.
# Not filled from `router_locations`: an entry changes which city the nightly
# check gives a run, and hub labels are the owner's call.
LOCATED_ROUTERS: dict[str, HopLocation] = {
    "134.159.92.30": HopLocation(
        city="Sydney",
        economy_cc=None,
        matched_pattern="134.159.92.30",
        evidence_note=(
            "Telstra (AS4637) router with no reverse DNS, confirmed in Sydney by ping from three networks "
            "(1.02-1.56 ms, 247802424). Seen after the named hub on runs to Vanuatu. "
            "Owner, 2026-12-29."
        ),
    ),
    "134.159.124.222": HopLocation(
        city="Sydney",
        economy_cc=None,
        matched_pattern="134.159.124.222",
        evidence_note=(
            "Telstra (AS4637) router with no reverse DNS, confirmed in Sydney by ping from three networks "
            "(0.88-1.58 ms, 247808029). Seen on runs to American Samoa space and Samoa. "
            "Owner, 2026-12-29."
        ),
    ),
    "202.158.204.194": HopLocation(
        city="Suva",
        economy_cc="FJ",
        matched_pattern="202.158.204.194",
        evidence_note=(
            "USP's border router (fastethernet0-0.aarnie.usp.ac.fj), the far end of AARNet's Suva PE: AARNet "
            "(NOC-150312, 2026-11-05) routes 144.120.0.0/16 from fij-suva-pe1 straight to it. Not confirmed by ping: "
            "no ping city is near, fastest 36.4 ms from Sydney (248924947), which fits Suva. Owner, 2026-12-26, "
            "for #69: AARNet's Any2West port answers beside it."
        ),
    ),
    "202.167.227.222": HopLocation(
        city="Sydney",
        economy_cc=None,
        matched_pattern="202.167.227.222",
        evidence_note=(
            "Equinix router in front of the Vanuatu networks, confirmed in Sydney by ping (router_locations_export.jsonl) "
            "and two hops past Equinix Sydney's 15830-sy1-ix port in 247994795. Owner, 2026-12-03, for #306 (NU -> VU)."
        ),
    ),
    "81.52.166.62": HopLocation(
        city="Los Angeles",
        economy_cc=None,
        matched_pattern="81.52.166.62",
        evidence_note=(
            "Orange (AS5511) router, the last one before Wallis and Futuna on the way to 103.235.110.1. Confirmed in Los "
            "Angeles by ping (router_locations_export.jsonl; 1.1 ms from AS3491 and 1.2 ms from AS22611 in 248286784). "
            "Owner, 2026-12-04, for the detours to AS45879. It changes no nightly result: the nightly target is 27.125.192.1 "
            "(PINNED_TARGET_IPS), and Orange uses other routers on the way there."
        ),
    ),
    "81.52.200.98": HopLocation(
        city="Los Angeles",
        economy_cc=None,
        matched_pattern="81.52.200.98",
        evidence_note=(
            "Orange (AS5511) router on the paths to 27.125.192.1, the one before 81.52.186.132 and Wallis. Not confirmed by "
            "ping (it never answers) and not announced in BGP. Placed by its gap: 139-141 ms before 81.52.186.132 in five "
            "runs (248215709, 248215718, 253610174, 254232007, 254232765), the same as from the confirmed Los Angeles "
            "router 193.251.249.81 in 248205321. Los Angeles rather than the Bay Area is not settled by measurement: the "
            "4 ms step after Telstra's Bay Area router 202.84.141.25 in 253610174 does not separate them (a Bay Area "
            "probe pings the confirmed Los Angeles router 81.52.166.62 at 9.4 ms), and the Singapore router 81.52.170.107 "
            "before it is no counter-evidence (81.52.166.62 sits +84 and +121 ms after it in 224429782 and 233087056). "
            "Owner, 2026-12-17, for #119 and #129; weak points found by the daily review the same day."
        ),
    ),
    "174.127.138.44": HopLocation(
        city="Portland",
        economy_cc=None,
        matched_pattern="174.127.138.44",
        evidence_note=(
            "Wave (AS11404) cr2-fdcp router on the way to ASTCA, confirmed in Portland by ping (248206248: 0.77 ms from "
            "Portland-area probes, 4.6 ms from Seattle). Owner, 2026-12-17, for #31."
        ),
    ),
    "174.127.150.87": HopLocation(
        city="Portland",
        economy_cc=None,
        matched_pattern="174.127.150.87",
        evidence_note=(
            "Wave (AS11404) cr1-fdcp router, the last before Wave's American Samoa end (216.243.25.207), confirmed in "
            "Portland by ping (248206260: 0.85 ms from Portland-area probes). Owner, 2026-12-17, for #31."
        ),
    ),
}


def geolocate_hop(ip: str) -> HopLocation | None:
    """Reverse-resolve `ip` to a hostname, then match it against known patterns.

    Returns `None` on a PTR lookup failure (no reverse record) or when
    the hostname doesn't match any curated pattern -- both are genuine
    "we don't know" results, not errors to paper over.
    """
    hostname = reverse_dns(ip)  # unbound, rate-capped; see ptr_lookup (2026-11-06)
    return resolve_hostname(hostname) if hostname else None
