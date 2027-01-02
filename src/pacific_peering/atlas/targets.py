"""Pick a representative destination IP for a target ASN's traceroutes.

Reuses the Phase 1a RIS cache (`data/ris/raw/<asn>.json`) rather than
re-querying RIPEstat, since real originated prefixes are already on disk
for every in-scope ASN.

**For future reference, per the project owner: verify (geolocate) the
specific target IP with care before trusting its economy label, not just
the target ASN's registry classification.** The source-side equivalent
of this (trusting a probe's own live location over the ASN registry) is
already handled in `corridor_backlog._probe_live_cc_by_asn` -- but a
target has no probe to self-report a location, so this needs a
different check: a single ASN can announce many geographically-separate
prefixes (a real, now-confirmed live case: AS24390/University of the
South Pacific's `144.120.0.0/16` covers campuses in multiple countries,
not just its Fiji headquarters). `pick_target_ip` always returns the
same deterministic address per ASN (first sorted prefix, first host) --
which is exactly why this only needs checking once per ASN, not once
per measurement, and why AS24390's five existing target-side findings
all landed on the identical `144.120.0.1` and could be verified as one
case (confirmed genuinely Fiji: that address's own route object `descr`
reads "Laucala Bay Campus", USP's real Fiji HQ -- correct as filed, not
a bug, but a near miss worth checking again for the next multi-prefix
target ASN rather than assumed safe by default).
"""

from __future__ import annotations

import ipaddress
import json
from pathlib import Path

from pacific_peering.discovery.peeringdb import fetch_ixp_members
from pacific_peering.ris.bulk import DEFAULT_CACHE_DIR


def pick_target_ip(asn: int, cache_dir: Path = DEFAULT_CACHE_DIR) -> str:
    """Return an IPv4 address inside a prefix originated by `asn`.

    Uses the ASN's entry in `PINNED_TARGET_IPS` if it has one, otherwise the
    first cached prefix's first usable host address (network + 1).
    Not guaranteed to respond to ICMP — traceroute still reveals upstream
    hops even when the final hop doesn't reply.

    Raises:
        FileNotFoundError: If `asn` has no cached RIS data (run
            `pacific-peering-fishbowl` first).
        ValueError: If the ASN has cached data but no observed prefixes.
    """
    return list_target_ips(asn, cache_dir)[0]


# Prefixes never used as traceroute targets, though their ASN stays in scope:
# the ASN is genuinely local, but this block answers from outside its economy,
# so a corridor "into" it would measure a path to the foreign host. Owner's
# direction, 2026-09-24, from the first full offshore-hosting check
# (atlas/offshore_check.py; probes on 2+ networks beat the fibre minimum). A
# more-specific announcement inside a listed prefix is excluded too. The
# offshore check itself still pings these (include_excluded=True) so a block
# that moves back in-economy shows up in its monthly report.
EXCLUDED_TARGET_PREFIXES: dict[str, str] = {
    "202.65.33.0/24": (
        "AS10131 Telecom Cook Islands: hosted in Sydney -- 4.3ms from a Sydney probe vs a ~50ms "
        "Sydney-Rarotonga minimum, on 2 networks (measurement 215224841); AS10131's 202.65.32.0/24 is local"
    ),
    "103.188.182.0/23": (
        "AS132468 SATSOL (satellite ISP): hosted in Sydney -- 11.1ms from Sydney vs a ~28.5ms "
        "Sydney-Honiara minimum, on 2 networks (measurement 215228678); AS132468's 103.115.80.0/24 is local"
    ),
    "103.36.146.0/24": (
        "AS132831 TokoWireless (TO): WanTok's AU-registered cloud block, hosted at Vultr Sydney (sole "
        "upstream AS20473, cert au.wantok.cloud) -- ICMP-filtered; TCP/443 0.7ms from Sydney vs a ~35.8ms "
        "Sydney-Tonga minimum, on 3 networks (measurement 230614528); AS132831's 103.134.118.0/24 is local "
        "(owner, 2026-11-02)"
    ),
    "210.79.16.0/20": (
        "AS45411 APCS: APNIC registers this block as AU wholesale space (APCSNET, Bonville NSW), so a "
        "corridor into it would not measure PNG; AS45411's 103.153.158.0/23 is the PG-registered block "
        "(owner, 2026-11-09)"
    ),
    "103.30.251.0/24": (
        "AS58932 Palau Mobile Communications (PW): 103.30.251.1 answers near Hong Kong -- under 4ms from HK "
        "probes on 2 networks vs a ~27.4ms Palau minimum (measurement 259121900), although APNIC and the "
        "operator's geofeed say Palau; AS58932's 103.30.248.0/22 target address is unaffected (owner, 2026-12-29)"
    ),
}


# Per-ASN target addresses that override the first-sorted-prefix pick, so a
# finding's retests keep tracing the same address when the weekly RIS refresh
# reorders or drops prefixes. One line per ASN: the first address is the target,
# the rest are its retry alternates, and together they replace the cached
# prefixes in `list_target_ips` (a cached ".1" can be a router or a prefix that
# takes a different path, which would read as a false hub change).
PINNED_TARGET_IPS: dict[int, tuple[str, ...]] = {
    # AS23657 Blue Sky (AS): owner's ruling 2026-11-19, "relabel #66 and #65 to
    # Portland, pin 38.134.236.1"; study temp/as23657_routing_2026-11-19/report.md.
    # Routing is fixed per prefix: Blue Sky's own space (38.134.236.0/22,
    # 67.218.48.0/20, 202.70.112.0/20) enters at Portland, but the Samoa-registered
    # 202.4.47.0/24 enters at Sydney via Vodafone Samoa (AS17993) and has no
    # responding host. The picker moved from 202.4.47.1 to 38.134.236.1 between
    # 10-18 and 11-05 when the RIS cache changed. Retry alternates (owner,
    # 2026-11-19, "fix the retry list to 67.218.49.1 and 202.70.115.1"): hosts
    # on the same Portland path; not 67.218.48.1, a border router that replies
    # via Sydney.
    23657: ("38.134.236.1", "67.218.49.1", "202.70.115.1"),
    # AS9751 ASTCA (AS): owner, 2026-12-02, "apply all three" after a rehearsal on
    # #35/#40/#41. The cached first pick 38.101.165.1 never answers; traces to it
    # go dark after Wave's cr1-fdcp and stop at the Equinix San Jose crossing, so
    # they read as San Jose. 103.117.168.1 answers from TV, NC and VU via Wave
    # Portland. 38.111.133.1 answers too, but from VU it is routed NTT -> Cogent
    # Portland rather than Telstra -> Wave (same city, different carrier).
    9751: ("103.117.168.1", "38.111.133.1"),
    # AS24439 NTA (MH): owner, 2026-12-02, "apply all five and both pins" after a
    # retest of #74/75/78/81. The cached first pick 103.202.148.1 never answers,
    # so retests went dark after Tata tv2-tokyo. All three answer, via Tata Tokyo
    # -> Tata Piti (Guam). 64.86.23.1 (nta-ip-64.86.23.1.nta.mh, Tata-assigned
    # space NTA announces) first; 103.202.148.254/.230 are dynamic hosts.
    24439: ("64.86.23.1", "103.202.148.254", "103.202.148.230"),
    # AS152706 (NR): same ruling, for #172. The nightly 103.36.150.1 already
    # answers; pinned so a RIS refresh can't move it. 103.36.151.1 is the alternate.
    152706: ("103.36.150.1", "103.36.151.1"),
    # AS154100 (KI): owner, 2026-12-03, "rehearse and apply #36 and #176, pin
    # AS154100". The cached first pick 202.1.22.1 never answers (0 of 48 cached
    # traces). Both answered the offshore sweep and #176's retest from NU, via
    # Tata Los Angeles -> Tata Piti (Guam).
    154100: ("202.1.22.25", "202.1.22.29"),
    # AS45879 Orange (WF): owner, 2026-12-04, "yes, switch the nightly target to
    # 27.125.192.1", after a rehearsal on the 13 detours to it. The cached first
    # pick 103.235.110.1 never answers: 21 of the 23 nightly retests from
    # 2026-11-17 to 12-03 were inconclusive. This one answered 12 of 14 traces.
    # Expect #123, #126 and #128 to escalate at each retest: the check can't
    # place the routers after the last named city on those paths (Sydney, or
    # San Jose for #128). #119 and #129 escalate too, since 2026-12-17 as
    # no_owner: 81.52.200.98 is in LOCATED_ROUTERS as Los Angeles, but it isn't
    # announced in BGP, so the network guard can't clear it. No alternate:
    # 117.20.32.9 answers too, but 117.20.32.0/24 is a known loop (known_anomalies.py).
    45879: ("27.125.192.1",),
    # AS45495 Interchange (VU): owner, 2026-12-17, "pin AS45495 to an address in its
    # own space", for #347, #116 and #117. The cached first pick 202.4.251.1 loops from
    # probe 1069 (AS45935, #347's vantage): two AS45935 routers alternate for 31 hops
    # (253612941), and the target never replies. So do 202.4.251.173, .169 and .165
    # (254566596, 254567360, 254568069), also inside AS45935; probes 64391 (NU) and 7588 (TV)
    # reach all of them. 202.4.251.157, the AS45495 router next to AS45935, is reached
    # from all three probes (254568021, 254568770). Not 103.72.90.1 (253616122): that
    # prefix is AS132254's, so it would retarget #116 and #117 and AS45495's offshore
    # check. No alternate: every other AS45495 address tried loops from 1069.
    45495: ("202.4.251.157",),
}


def _same_family_subnet(
    net: ipaddress.IPv4Network | ipaddress.IPv6Network, ex: ipaddress.IPv4Network | ipaddress.IPv6Network
) -> bool:
    if isinstance(net, ipaddress.IPv4Network) and isinstance(ex, ipaddress.IPv4Network):
        return net.subnet_of(ex)
    if isinstance(net, ipaddress.IPv6Network) and isinstance(ex, ipaddress.IPv6Network):
        return net.subnet_of(ex)
    return False


def _is_excluded(prefix: str) -> bool:
    net = ipaddress.ip_network(prefix, strict=False)
    return any(_same_family_subnet(net, ipaddress.ip_network(p)) for p in EXCLUDED_TARGET_PREFIXES)


def announces_nothing(asn: int, cache_dir: Path | None = None) -> bool:
    """True if the last RIS fetch saw no prefixes originated by `asn`.

    False when there is no cache file or it can't be read: that is unknown, not
    unannounced. Never raises, because the reverification queue is popped outside
    the worker's error handling.
    """
    cache_path = (cache_dir or DEFAULT_CACHE_DIR) / f"{asn}.json"
    try:
        return not json.loads(cache_path.read_text())
    except (OSError, ValueError):  # a missing file and bad JSON included
        return False


def list_target_ips(asn: int, cache_dir: Path = DEFAULT_CACHE_DIR, include_excluded: bool = False) -> list[str]:
    """Return one candidate IPv4 address per prefix `asn` originates, in a stable order.

    `pick_target_ip` only ever returns the first of these -- fine for a
    single test, but a real limitation once a specific target address
    turns out to be a bad probe: **a routing loop or dead path can be a
    property of one specific destination address, not the whole ASN**.
    Confirmed concretely (per the project owner's own direct testing,
    corroborated here): the first AS7131->AS9241 attempt went totally
    dark; retrying against a *different* AS9241 prefix's address instead
    surfaced a real, resolvable routing loop inside AS6939's own backbone
    that the original address never revealed at all. Any caller that
    hits a fully-dark or looping result should retry against the next
    entry here rather than concluding the corridor itself is a dead end.

    Prefixes in `EXCLUDED_TARGET_PREFIXES` (and more-specifics inside them)
    are left out unless `include_excluded` is set. An ASN in
    `PINNED_TARGET_IPS` gets its pinned addresses only (target first, then
    its retry alternates), whether or not the cache lists their prefixes.

    Raises:
        FileNotFoundError: If `asn` has no cached RIS data (run
            `pacific-peering-fishbowl` first).
        ValueError: If the ASN has cached data but no observed prefixes, or
            every one of them is excluded.
    """
    cache_path = cache_dir / f"{asn}.json"
    if not cache_path.exists():
        raise FileNotFoundError(
            f"No cached RIS data for AS{asn} at {cache_path}; run "
            "pacific-peering-fishbowl (or the ris smoketest) first"
        )
    records = json.loads(cache_path.read_text())
    prefixes = sorted({record["target_prefix"] for record in records})
    if not prefixes:
        raise ValueError(f"AS{asn} has no cached originated prefixes")
    if not include_excluded:
        prefixes = [p for p in prefixes if not _is_excluded(p)]
        if not prefixes:
            raise ValueError(f"AS{asn}'s every cached prefix is in EXCLUDED_TARGET_PREFIXES")
    # dict.fromkeys de-duplicates in order: a covering prefix and a more-specific
    # starting at the same address both yield the same ".1" (e.g. AS10131's
    # 202.65.32.1 twice), which would make a "retry an alternate prefix" hit
    # the identical address again.
    if asn in PINNED_TARGET_IPS:
        return list(dict.fromkeys(PINNED_TARGET_IPS[asn]))
    return list(dict.fromkeys([
        str(ipaddress.ip_network(prefix, strict=False).network_address + 1)
        for prefix in prefixes
    ]))


def has_routing_loop(hops: list[dict], target: str | None = None) -> bool:
    """True if the traceroute shows a real, blocking routing loop, not just hop-repeat noise.

    First version of this function flagged *any* consecutive repeated
    address as a loop -- too sensitive, caught live against a second
    real measurement moments after being built: a normal, successful
    traceroute (one that reaches its real target IP at the final hop)
    can still show one hop replying twice in a row, almost certainly
    ECMP/load-balancing noise, not a real loop. The defining property of
    the actual problem case (found via the project owner's own direct
    testing, then reproduced here): the packets get stuck cycling and
    **never reach the destination at all**, with RTT climbing hop over
    hop before the trace goes dark. So: only a real loop if a repeated
    address occurs *and* `target` (when given) never appears anywhere in
    the resolved hops -- a repeat alongside a successful arrival at the
    real target is normal noise, not a blocking loop.

    Second gap, also found live (a real, current routing loop inside
    AS9241/FINTEL's own network, both bouncing addresses resolving to
    the target ASN itself -- discovered from AS9471/ONATI as source):
    a genuine 2-node routing loop shows as an *alternating* pattern
    (A, B, A, B, ...), not consecutive repeats -- each of the two
    routers' TTL-exceeded replies interleave with the other's, and
    intervening hops often go unanswered (`None`) as the packet
    round-trips an extra time, so a naive "equals the immediately
    previous hop" check never fires even though the same two
    addresses keep recurring. Fixed by checking each resolved address
    against a short rolling window of the last few resolved addresses
    (covers 2- and 3-node cycles), not just the one directly before it.

    Third gap, found on the 2026-09-30 nightly batch (measurements
    217486796-217488987, NC -> NC/KI): "target never reached" doesn't
    mean "stuck" when the target simply doesn't answer ICMP, which is
    the norm on Pacific corridors. Every NC trace showed one Equinix
    Sydney fabric address answering two consecutive hops, then carried
    on through several *new* routers (Superloop Sydney -> Brisbane ->
    AS9280) before going dark -- flagged as loops, yet the packets were
    plainly still making forward progress. Same shape in 213187876
    (202.84.222.81 twice, then 8 more hops into Japan). A real loop
    never reaches a new address once it starts cycling, so a repeat
    now only counts if it occurs *after* the last never-before-seen
    address -- i.e. the trace's tail is stuck, not just one noisy hop
    earlier on. Re-checked against every loop-flagged and loop-escalated
    measurement on record: the genuine cycles (202.95.200.35/.36
    alternating, 202.170.33.11/.17, 103.142.98.131 recurring at the
    tail) all still return True.

    Args:
        hops: the `hops` list from one parsed Atlas traceroute record.
        target: the traceroute's actual destination IP, if known -- when
            given, a repeat is only treated as a real loop if this
            address is never seen in `hops` at all.
    """
    return looping_address(hops, target) is not None


def looping_address(hops: list[dict], target: str | None = None) -> str | None:
    """The address a stuck trace is cycling on, or None if it isn't stuck.

    Shared by `has_routing_loop` and `auto_classify`'s loop labelling so
    the address named in a finding's loop note is the one actually
    looping at the tail, not an earlier harmless repeat.
    """
    seen: set[str] = set()
    recent: list[str] = []
    window = 3
    tail_repeat: str | None = None
    last_hop: dict[str, int] = {}
    runs: dict[str, int] = {}  # consecutive-hop answers so far, per address
    for index, hop in enumerate(hops, start=1):
        addresses = hop.get("addresses") or []
        if target is not None and target in addresses:
            return None
        current = addresses[0] if len(addresses) == 1 else None
        if current is None:
            continue
        number = hop.get("hop", index)
        # Not a cycle (owner-queued 2026-10-05, built 2026-11-02): a reply
        # carrying an ICMP error is the router reporting the target
        # unreachable (213209039, 228277577, 230524076); and one router
        # answering exactly two consecutive TTLs (216154286, 229251973).
        # A third consecutive answer is a stuck trace and still counts
        # (217755235: 188.209.155.250 at every hop, flat RTT).
        run = runs.get(current, 0) + 1 if number - last_hop.get(current, -9) == 1 else 1
        runs[current] = run
        last_hop[current] = number
        cycles_back = current not in (hop.get("error_addresses") or []) and run != 2
        if current not in seen:
            seen.add(current)
            tail_repeat = None  # forward progress: any earlier repeat was noise
        elif current in recent and tail_repeat is None and cycles_back:
            tail_repeat = current
        recent.append(current)
        if len(recent) > window:
            recent.pop(0)
    return tail_repeat


def pick_ixp_member_target(
    ix_id: int, exclude_asns: int | set[int] | None = None
) -> tuple[int, str]:
    """Pick one real member's peering-LAN address at a known IXP, to traceroute directly.

    The active counterpart to `pick_target_ip`'s incidental approach:
    rather than waiting for a member's IXP-fabric address to turn up as
    a hop in some unrelated traceroute, fetch the exchange's real
    membership from PeeringDB and target one deliberately. This is the
    method for actively probing for hidden/unlisted peering at a known
    in-fishbowl exchange, rather than only noticing it after the fact.

    Args:
        ix_id: PeeringDB exchange ID to pick a member from.
        exclude_asns: Skip these ASN(s) — a single ASN or a set. Pass the
            measurement's own source ASN (to avoid a trivially-local
            "target" that never leaves the source's own network), and/or
            every member already probed, to walk through an exchange's
            full membership one measurement at a time.

    Returns:
        (member_asn, ipaddr4) for the lowest-numbered eligible member ASN
        — arbitrary but deterministic, so repeat runs pick the same
        target unless the membership list itself changes.

    Raises:
        ValueError: If the exchange has no eligible members on record
            (empty membership, or every member is excluded).
    """
    excluded = (
        {exclude_asns} if isinstance(exclude_asns, int) else set(exclude_asns or ())
    )
    members = fetch_ixp_members(ix_id)
    eligible = {asn: ips for asn, ips in members.items() if asn not in excluded and ips}
    if not eligible:
        raise ValueError(f"ix_id={ix_id} has no eligible member addresses on record")
    asn = min(eligible)
    return asn, eligible[asn][0]
