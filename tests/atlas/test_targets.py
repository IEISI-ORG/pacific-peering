"""Tests for target-address selection (atlas/targets.py)."""

from __future__ import annotations

import json

import pytest

from pacific_peering.atlas import targets


def _cache(tmp_path, asn, prefixes):
    (tmp_path / f"{asn}.json").write_text(json.dumps([{"target_prefix": p} for p in prefixes]))
    return tmp_path


def test_excluded_prefix_and_more_specifics_are_skipped(tmp_path):
    # AS10131's real shape: 202.65.33.0/24 is Sydney-hosted; a /25 inside it must go too.
    cache = _cache(tmp_path, 10131, ["202.65.32.0/24", "202.65.33.0/24", "202.65.33.128/25", "202.65.46.0/24"])
    assert targets.list_target_ips(10131, cache) == ["202.65.32.1", "202.65.46.1"]


def test_include_excluded_keeps_them_for_the_offshore_check(tmp_path):
    cache = _cache(tmp_path, 10131, ["202.65.32.0/24", "202.65.33.0/24"])
    assert targets.list_target_ips(10131, cache, include_excluded=True) == ["202.65.32.1", "202.65.33.1"]


def test_a_covering_prefix_is_not_excluded_by_a_smaller_excluded_one(tmp_path):
    # 103.188.182.0/23 is excluded; a /22 containing it is a different, larger announcement.
    cache = _cache(tmp_path, 132468, ["103.188.180.0/22", "103.188.182.0/23"])
    assert targets.list_target_ips(132468, cache) == ["103.188.180.1"]


def test_every_prefix_excluded_raises(tmp_path):
    cache = _cache(tmp_path, 132468, ["103.188.182.0/23"])
    with pytest.raises(ValueError, match="EXCLUDED_TARGET_PREFIXES"):
        targets.list_target_ips(132468, cache)


def test_duplicate_addresses_are_returned_once(tmp_path):
    # A covering /22 and a /24 at its start both give 202.65.32.1.
    cache = _cache(tmp_path, 10131, ["202.65.32.0/22", "202.65.32.0/24", "202.65.48.0/24"])
    assert targets.list_target_ips(10131, cache) == ["202.65.32.1", "202.65.48.1"]


def _hops(*addrs):
    return [{"addresses": [] if a is None else [a]} for a in addrs]


def test_repeat_followed_by_new_routers_is_not_a_loop():
    # 217486797: Equinix Sydney fabric answers two hops, trace carries on to
    # Superloop/AS9280, then the (ICMP-silent) target never replies.
    hops = _hops("202.87.128.197", "45.127.172.89", "45.127.172.89",
                 "103.200.13.64", "103.200.13.125", "202.60.93.189", None, None)
    assert targets.has_routing_loop(hops, target="103.29.155.1") is False
    assert targets.looping_address(hops, target="103.29.155.1") is None


def test_alternating_pair_at_the_tail_is_a_loop():
    # 213188745: two routers bouncing the packet until TTL runs out.
    hops = _hops("10.0.0.1", "202.95.200.36", "202.95.200.35",
                 "202.95.200.36", "202.95.200.35", "202.95.200.36")
    assert targets.has_routing_loop(hops, target="203.0.113.1") is True
    assert targets.looping_address(hops, target="203.0.113.1") == "202.95.200.36"


def test_tail_repeat_across_silent_hop_is_a_loop():
    # 216155931 shape: one address recurs with an unanswered hop between.
    hops = _hops("210.176.152.242", "103.142.98.65", "103.142.98.131", None, None,
                 "103.142.98.131")
    assert targets.has_routing_loop(hops, target="203.0.113.1") is True


def test_loop_note_names_the_tail_address_not_an_earlier_repeat():
    hops = _hops("192.0.2.1", "192.0.2.1", "198.51.100.1", "198.51.100.2",
                 "198.51.100.1", "198.51.100.2")
    assert targets.looping_address(hops) == "198.51.100.1"


def test_reaching_the_target_is_never_a_loop():
    hops = _hops("192.0.2.1", "192.0.2.2", "192.0.2.1", "203.0.113.1")
    assert targets.has_routing_loop(hops, target="203.0.113.1") is False


# --- 2026-11-02: repeats that aren't cycles (owner-queued 2026-10-05) --------
# A cycle through a router needs at least two hops to come back to it, and a
# reply carrying an ICMP error (`err`) is the router reporting the target
# unreachable, not forwarding it round again.


def _numbered(*hops):
    """(hop, address-or-None, error?) tuples -> parsed-hop dicts."""
    out = []
    for n, addr, err in hops:
        hop = {"hop": n, "addresses": [] if addr is None else [addr]}
        if err:
            hop["error_addresses"] = [addr]
        out.append(hop)
    return out


def test_repeat_at_the_very_next_hop_is_not_a_loop():
    # 229251973 (GU AS7131 -> AS395400, probe 60689): 168.123.136.7 at hops 8-9, then dark.
    hops = _numbered((7, "103.115.193.5", False), (8, "168.123.136.7", False),
                     (9, "168.123.136.7", False), (10, None, False), (11, None, False))
    assert targets.looping_address(hops, target="168.123.0.1") is None


def test_repeat_carrying_an_icmp_error_is_not_a_loop():
    # 228277577 (NU -> KI, probe 64391): 180.87.60.189 at hop 10, again at 14 with err=H.
    hops = _numbered((9, "180.87.60.178", False), (10, "180.87.60.189", False),
                     (11, None, False), (12, None, False), (13, None, False),
                     (14, "180.87.60.189", True))
    assert targets.looping_address(hops, target="202.1.22.1") is None


def test_alternating_pair_inside_one_network_is_still_a_loop():
    # 228278355 (NU, probe 64391): 49.156.51.245/.246 alternate for 30 hops.
    hops = _numbered((3, "49.156.51.245", False), (4, "49.156.51.246", False),
                     (5, "49.156.51.245", False), (6, "49.156.51.246", False),
                     (7, "49.156.51.245", False))
    assert targets.looping_address(hops, target="49.156.48.1") == "49.156.51.245"


def test_recurrence_after_silent_hops_without_error_is_still_a_loop():
    # Shape of 216155931 (SISCC) without its ICMP error: an address recurring
    # three hops later still counts. (The real 216155931 hop 14 carries err=H,
    # so that trace is the router reporting unreachable, not a cycle.)
    hops = _numbered((10, "103.142.98.65", False), (11, "103.142.98.131", False),
                     (12, None, False), (13, None, False), (14, "103.142.98.131", False))
    assert targets.looping_address(hops, target="203.0.113.1") == "103.142.98.131"


def test_one_address_answering_every_hop_is_still_a_loop():
    # 217755235 (PG AS151647 via Parsun, probe 50365): 188.209.155.250 answers
    # hops 10-32 at a flat 37.9ms -- the trace is stuck (owner, 2026-10-01:
    # "a genuine loop"). Only an address answering exactly two hops is excused.
    hops = _numbered((9, "188.209.155.254", False),
                     *((n, "188.209.155.250", False) for n in range(10, 33)))
    assert targets.looping_address(hops, target="103.98.52.1") == "188.209.155.250"


def test_toko_sydney_hosted_prefix_is_not_a_target(tmp_path):
    # AS132831 TokoWireless (TO): WanTok's 103.36.146.0/24 is served from Vultr
    # Sydney (TCP/443 trace 230614528: 0.7ms from Sydney, 3 networks under the
    # Tonga floor); 103.134.118.0/24 tests local (owner, 2026-11-02).
    cache = _cache(tmp_path, 132831, ["103.124.187.0/24", "103.134.118.0/24", "103.36.146.0/24", "103.54.78.0/24"])
    assert targets.list_target_ips(132831, cache) == ["103.124.187.1", "103.134.118.1", "103.54.78.1"]


# --- per-ASN pinned target addresses -----------------------------------------
# AS23657 (Blue Sky): the 10-18 picker took 202.4.47.1 (202.4.47.0/24 sorted
# first), which enters at Sydney via Vodafone Samoa; Blue Sky's own space
# enters at Portland. Pinned to 38.134.236.1 (owner, 2026-11-19).


def test_pinned_asn_returns_its_pin(tmp_path):
    cache = _cache(tmp_path, 23657, ["38.134.236.0/22", "67.218.48.0/20", "67.218.49.0/24"])
    assert targets.pick_target_ip(23657, cache) == "38.134.236.1"


AS23657_RETRY_LIST = ["38.134.236.1", "67.218.49.1", "202.70.115.1"]


def test_pin_wins_over_an_earlier_sorted_prefix(tmp_path):
    # The 10-18 cache shape: 202.4.47.0/24 sorts before 38.134.236.0/22.
    cache = _cache(tmp_path, 23657, ["202.4.47.0/24", "38.134.236.0/22", "67.218.48.0/20"])
    assert targets.pick_target_ip(23657, cache) == "38.134.236.1"
    # A pinned ASN retries only its pinned fallbacks, never the cached ".1"s:
    # 202.4.47.1 enters at Sydney and 67.218.48.1 is a border router that
    # replies via Sydney (owner, 2026-11-19).
    assert targets.list_target_ips(23657, cache) == AS23657_RETRY_LIST


def test_pin_wins_when_the_cache_lacks_its_prefix(tmp_path):
    cache = _cache(tmp_path, 23657, ["202.4.47.0/24", "67.218.48.0/20"])
    assert targets.pick_target_ip(23657, cache) == "38.134.236.1"
    assert targets.list_target_ips(23657, cache) == AS23657_RETRY_LIST


def test_pinned_retry_list_never_includes_the_sydney_paths(tmp_path):
    cache = _cache(tmp_path, 23657, ["202.4.47.0/24", "38.134.236.0/22", "67.218.48.0/20"])
    retry = targets.list_target_ips(23657, cache)
    assert "202.4.47.1" not in retry
    assert "67.218.48.1" not in retry


def test_unpinned_asn_keeps_first_sorted_prefix(tmp_path):
    assert 10131 not in targets.PINNED_TARGET_IPS
    cache = _cache(tmp_path, 10131, ["202.65.46.0/24", "202.65.32.0/24"])
    assert targets.pick_target_ip(10131, cache) == "202.65.32.1"
    assert targets.list_target_ips(10131, cache) == ["202.65.32.1", "202.65.46.1"]


def test_pinned_ip_lies_inside_the_owner_asn_prefix():
    # Guards a typo in the mapping: every pinned address is in Blue Sky's own space.
    import ipaddress

    blue_sky = [ipaddress.ip_network(p) for p in ("38.134.236.0/22", "67.218.48.0/20", "202.70.112.0/20")]
    for ip in targets.PINNED_TARGET_IPS[23657]:
        assert any(ipaddress.ip_address(ip) in net for net in blue_sky), ip


# AS9751 (ASTCA): the cached first pick 38.101.165.1 never answers, and dark
# traces to it stop at the Equinix San Jose crossing, so #35/#40/#41 retests
# read as San Jose though every source enters via Wave Portland (owner,
# 2026-12-02: pin rehearsed on #35/#41, then "apply all three").
AS9751_CACHE = ["38.101.165.0/24", "38.111.133.0/24", "38.134.240.0/24", "8.41.132.0/24", "8.41.134.0/24"]


def test_as9751_retests_trace_the_answering_addresses_only(tmp_path):
    cache = _cache(tmp_path, 9751, AS9751_CACHE)
    assert targets.list_target_ips(9751, cache) == ["103.117.168.1", "38.111.133.1"]
    assert "38.101.165.1" not in targets.list_target_ips(9751, cache)


def test_as9751_pins_lie_in_announced_astca_space():
    import ipaddress

    astca = [ipaddress.ip_network(p) for p in ("103.117.168.0/22", "38.111.133.0/24")]
    for ip in targets.PINNED_TARGET_IPS[9751]:
        assert any(ipaddress.ip_address(ip) in net for net in astca), ip


# AS24439 (NTA, MH): the cached first pick 103.202.148.1 never answers, so every
# #74/75/78/81 retest went dark after Tata tv2-tokyo. 64.86.23.1 (named
# nta-ip-64.86.23.1.nta.mh) and 103.202.148.254/.230 (dynamic hosts) answer, all
# via Tata Tokyo -> Piti (owner, 2026-12-02: "apply all five and both pins").
AS24439_CACHE = ["103.202.148.0/22", "117.103.88.0/21", "203.78.152.0/22", "64.86.23.0/24", "64.86.76.0/24"]


def test_as24439_retests_trace_the_answering_addresses_only(tmp_path):
    cache = _cache(tmp_path, 24439, AS24439_CACHE)
    assert targets.list_target_ips(24439, cache) == ["64.86.23.1", "103.202.148.254", "103.202.148.230"]


# AS152706 (NR): the nightly 103.36.150.1 already answers; pinned so a RIS refresh
# can't move #172's retests, with 103.36.151.1 (same /23) as the alternate.
def test_as152706_pins_stay_put_whatever_the_cache_says(tmp_path):
    cache = _cache(tmp_path, 152706, ["103.36.150.0/23"])
    assert targets.list_target_ips(152706, cache) == ["103.36.150.1", "103.36.151.1"]


def test_mh_and_nr_pins_lie_in_announced_space():
    import ipaddress

    space = {24439: ("103.202.148.0/22", "64.86.23.0/24"), 152706: ("103.36.150.0/23",)}
    for asn, prefixes in space.items():
        nets = [ipaddress.ip_network(p) for p in prefixes]
        for ip in targets.PINNED_TARGET_IPS[asn]:
            assert any(ipaddress.ip_address(ip) in net for net in nets), ip


# AS154100 (KI): the cached first pick 202.1.22.1 never answered in 48 cached traces, so #176's
# retests ended wherever the last named router was (owner, 2026-12-03: "pin AS154100").
def test_as154100_retests_trace_the_answering_addresses_only(tmp_path):
    cache = _cache(tmp_path, 154100, ["202.1.22.0/23", "202.1.22.0/24", "202.1.23.0/24"])
    assert targets.list_target_ips(154100, cache) == ["202.1.22.25", "202.1.22.29"]


# AS45879 (Orange, WF): the cached first pick 103.235.110.1 never answers, and 21 of 23 nightly Wallis
# retests from 11-17 to 12-03 were inconclusive (owner, 2026-12-04: "yes, switch the nightly target to 27.125.192.1").
# No alternate: 117.20.32.9 answers too, but sits in a /24 listed as a known loop.
AS45879_CACHE = ["103.235.110.0/24", "27.125.192.0/24", "27.125.193.0/24", "27.125.194.0/24", "27.125.195.0/24"]


def test_as45879_retests_trace_the_answering_address_only(tmp_path):
    cache = _cache(tmp_path, 45879, AS45879_CACHE)
    assert targets.list_target_ips(45879, cache) == ["27.125.192.1"]
    assert targets.pick_target_ip(45879, cache) == "27.125.192.1"


# AS45495 (VU): the cached first pick 202.4.251.1 loops from probe 1069 (AS45935), #347's own
# vantage: two AS45935 routers alternate for 31 hops (253612941). So do .173, .169 and .165
# (254566596, 254567360, 254568069). 202.4.251.157 is reached from all three probes behind
# the AS45495 findings (1069, 64391, 7588; 254568021, 254568770). Owner, 2026-12-17: "pin
# AS45495 to an address in its own space".
def test_as45495_retests_trace_the_reachable_address_only(tmp_path):
    cache = _cache(tmp_path, 45495, ["202.4.251.0/24"])
    assert targets.pick_target_ip(45495, cache) == "202.4.251.157"
    assert targets.list_target_ips(45495, cache) == ["202.4.251.157"]


def test_as45495_pin_lies_in_its_own_announced_space():
    import ipaddress

    own = ipaddress.ip_network("202.4.251.0/24")  # the only prefix AS45495 announces
    for ip in targets.PINNED_TARGET_IPS[45495]:
        assert ipaddress.ip_address(ip) in own, ip
