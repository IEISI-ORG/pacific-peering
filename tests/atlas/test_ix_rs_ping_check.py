"""In-country peering checked by latency to the local IX's route servers and the far network.

Owner, 2026-12-02: "check latency to common upstream routers and IXP route
servers" for in-country peering, then "build the route server ping test for
the Guam four" (#225, #229, #256, #260). A probe on the source network pings
the shared IX's route servers, the target's own IX port and a target address.
"""

from __future__ import annotations

from pacific_peering.atlas import ix_rs_ping_check as rs

# PeeringDB netixlan for MARIIX (ix 2301), 2026-12-02, trimmed
_MARIIX = [
    {"asn": 23676, "ipaddr4": "103.115.193.1"},
    {"asn": 23676, "ipaddr4": "103.115.193.252"},
    {"asn": 23676, "ipaddr4": "103.115.193.253"},
    {"asn": 9246, "ipaddr4": "103.115.193.9"},
    {"asn": 17456, "ipaddr4": "103.115.193.13"},
    {"asn": 7131, "ipaddr4": None},
]


def test_route_servers_are_the_ports_of_route_server_networks():
    assert rs.route_server_addresses(_MARIIX, {23676}) == ["103.115.193.1", "103.115.193.252", "103.115.193.253"]


def test_member_ports_of_one_network():
    assert rs.member_ports(_MARIIX, 9246) == ["103.115.193.9"]
    assert rs.member_ports(_MARIIX, 7131) == []


def test_local_rs_and_fast_target_support_local_peering():
    v = rs.judge_pair(rs_ms=[0.9, 1.1], port_ms=[1.2], target_ms=[2.0])
    assert v.verdict == rs.LOCAL_PEERING
    assert v.rs_ms == 0.9 and v.port_ms == 1.2 and v.target_ms == 2.0


def test_fast_target_without_an_rs_reply_stays_local():
    v = rs.judge_pair(rs_ms=[None], port_ms=[None], target_ms=[3.0])
    assert v.verdict == rs.STAYS_LOCAL


def test_slow_target_leaves_the_economy_even_with_a_local_rs():
    v = rs.judge_pair(rs_ms=[1.0], port_ms=[None], target_ms=[80.0])
    assert v.verdict == rs.LEAVES


def test_local_rs_but_silent_target_is_unclear():
    v = rs.judge_pair(rs_ms=[1.0], port_ms=[None], target_ms=[None])
    assert v.verdict == rs.UNCLEAR


def test_nothing_answers_is_silent():
    assert rs.judge_pair(rs_ms=[None], port_ms=[], target_ms=[None]).verdict == rs.SILENT


def test_remote_rs_port_is_reported():
    # the source's port reaches the route servers only slowly: remote peering, not a local port
    v = rs.judge_pair(rs_ms=[45.0], port_ms=[46.0], target_ms=[47.0])
    assert v.verdict == rs.LEAVES
    assert v.rs_local is False


def test_only_exchanges_in_the_findings_economy_count():
    # AS3605 and AS9246 also meet at BBIX Tokyo and Any2West: those say nothing about peering in Guam
    src = [{"ix_id": 2301, "name": "MARIIX", "country": "GU"}, {"ix_id": 95, "name": "BBIX Tokyo", "country": "JP"},
           {"ix_id": 142, "name": "Any2West", "country": "US"}]
    tgt = [{"ix_id": 2301, "name": "MARIIX", "country": "GU"}, {"ix_id": 95, "name": "BBIX Tokyo", "country": "JP"},
           {"ix_id": 142, "name": "Any2West", "country": "US"}]
    assert rs.shared_local_ixes(src, tgt, "GU") == {2301: "MARIIX"}


def test_a_probe_that_never_ran_is_not_measured_not_silent():
    # 2026-12-02: probe 23039 dropped off Atlas after the listing was cached; every ping came back
    # "No suitable probes" with zero results, and the first report called #229/#256/#260 silent.
    plan = rs.Plan(256, 17456, 9246, "MARIIX", (23039,), ("103.115.193.1",), ("103.115.193.9",), ("103.7.100.1",))
    rtts = {((23039,), ip): (247469577, None, 0) for ip in ("103.115.193.1", "103.115.193.9", "103.7.100.1")}
    assert rs.judge_plans([plan], rtts)[0]["verdict"] == rs.NOT_MEASURED


def test_a_probe_that_ran_and_got_no_reply_is_silent():
    plan = rs.Plan(256, 17456, 9246, "MARIIX", (23039,), ("103.115.193.1",), (), ("103.7.100.1",))
    rtts = {((23039,), ip): (247469577, None, 1) for ip in ("103.115.193.1", "103.7.100.1")}
    assert rs.judge_plans([plan], rtts)[0]["verdict"] == rs.SILENT
