"""Regression tests for known_anomalies.py, frozen from real traces."""

from pacific_peering.analysis.known_anomalies import classify_loop_address
from pacific_peering.atlas.targets import looping_address

# Probe 60575 (AS141695) -> FNPF 203.55.68.1, measurement 227408126 (2026-10-25).
FNPF_EDGE_HOPS = [
    {"hop": 1, "addresses": ["192.168.3.37"], "min_rtt_ms": 0.51},
    {"hop": 2, "addresses": ["192.168.8.9"], "min_rtt_ms": 0.523},
    {"hop": 3, "addresses": ["202.0.156.1"], "min_rtt_ms": 0.468},
    {"hop": 4, "addresses": ["202.0.158.254"], "min_rtt_ms": 0.547},
    {"hop": 5, "addresses": ["202.62.126.21"], "min_rtt_ms": 1.431},
    {"hop": 6, "addresses": [], "min_rtt_ms": None},
    {"hop": 7, "addresses": [], "min_rtt_ms": None},
    {"hop": 8, "addresses": [], "min_rtt_ms": None},
    {"hop": 9, "addresses": ["202.62.124.41"], "min_rtt_ms": 2.227},
    {"hop": 10, "addresses": ["202.62.124.42"], "min_rtt_ms": 1.215},
    {"hop": 11, "addresses": [], "min_rtt_ms": None},
    # The real reply carries err=H (host unreachable); added 2026-11-02 when
    # the parser started keeping ICMP errors.
    {"hop": 12, "addresses": ["202.62.124.42"], "min_rtt_ms": 1.551, "error_addresses": ["202.62.124.42"]},
]


def test_fnpf_edge_tail_is_not_a_loop() -> None:
    # .42 answers again only to report the target unreachable: FNPF's filtered
    # edge, not a cycle (owner rule queued 2026-10-05, built 2026-11-02).
    assert looping_address(FNPF_EDGE_HOPS, target="203.55.68.1") is None


def test_fnpf_edge_tail_without_the_error_would_be_a_known_location() -> None:
    hops = [dict(h) for h in FNPF_EDGE_HOPS]
    hops[-1].pop("error_addresses")
    address = looping_address(hops, target="203.55.68.1")
    assert address == "202.62.124.42"
    loc = classify_loop_address(address)
    assert loc is not None
    assert loc.asn == 4638


def test_fnpf_edge_entry_stays_narrow() -> None:
    assert classify_loop_address("202.62.124.41") is not None
    assert classify_loop_address("202.62.124.44") is None
    assert classify_loop_address("202.62.126.21") is None


# Probe 60689 (Guam) -> 144.120.0.1, an unused address in USP's /16, measurement 251932732 (2026-12-11).
# AARNet hands the packet to USP (.194), which sends it back into AARNet by another path (.213).
USP_LOOP_HOPS = [
    {"hop": 1, "addresses": ["192.168.2.1"], "min_rtt_ms": 0.712},
    {"hop": 2, "addresses": ["10.20.246.33"], "min_rtt_ms": 11.921},
    {"hop": 3, "addresses": ["103.57.233.35"], "min_rtt_ms": 14.068},
    {"hop": 4, "addresses": ["103.57.234.103"], "min_rtt_ms": 6.979},
    {"hop": 5, "addresses": ["10.25.37.22"], "min_rtt_ms": 8.866},
    {"hop": 6, "addresses": ["8.3.127.1"], "min_rtt_ms": 9.638},
    {"hop": 7, "addresses": ["64.71.131.185"], "min_rtt_ms": 12.313},
    {"hop": 8, "addresses": ["103.151.64.7", "184.105.223.249"], "min_rtt_ms": 97.349},
    {"hop": 9, "addresses": ["202.77.88.26"], "min_rtt_ms": 84.578},
    {"hop": 10, "addresses": ["113.197.15.213"], "min_rtt_ms": 119.608},
    {"hop": 11, "addresses": ["202.158.204.194"], "min_rtt_ms": 114.694},
    {"hop": 12, "addresses": [], "min_rtt_ms": None},
    {"hop": 13, "addresses": ["10.65.3.62"], "min_rtt_ms": 171.023},
    {"hop": 14, "addresses": ["113.197.15.213"], "min_rtt_ms": 208.369},
    {"hop": 15, "addresses": ["202.158.204.194"], "min_rtt_ms": 226.133},
    {"hop": 16, "addresses": [], "min_rtt_ms": None},
    {"hop": 17, "addresses": [], "min_rtt_ms": None},
    {"hop": 18, "addresses": [], "min_rtt_ms": None},
    {"hop": 19, "addresses": [], "min_rtt_ms": None},
    {"hop": 20, "addresses": [], "min_rtt_ms": None},
    {"hop": 255, "addresses": [], "min_rtt_ms": None},
]


def test_usp_unused_address_loop_at_aarnet_suva_is_known() -> None:
    address = looping_address(USP_LOOP_HOPS, target="144.120.0.1")
    assert address == "113.197.15.213"
    loc = classify_loop_address(address)
    assert loc is not None
    assert loc.asn == 7575


def test_the_usp_loop_entry_covers_that_address_only() -> None:
    assert classify_loop_address("113.197.15.212") is None


# The same loop, measurement 245838728: hop 10 has two addresses (two paths), so the first address seen
# to repeat is USP's side, .194.
USP_LOOP_TWO_PATH_HOPS = [
    {"hop": 1, "addresses": ["192.168.2.1"], "min_rtt_ms": 0.713},
    {"hop": 2, "addresses": ["10.20.246.33"], "min_rtt_ms": 24.09},
    {"hop": 3, "addresses": ["103.57.233.35"], "min_rtt_ms": 5.996},
    {"hop": 4, "addresses": ["103.57.234.103"], "min_rtt_ms": 9.617},
    {"hop": 5, "addresses": ["10.25.37.22"], "min_rtt_ms": 8.969},
    {"hop": 6, "addresses": ["8.3.127.1"], "min_rtt_ms": 9.719},
    {"hop": 7, "addresses": ["103.112.0.226"], "min_rtt_ms": 9.604},
    {"hop": 8, "addresses": ["103.151.64.7"], "min_rtt_ms": 79.658},
    {"hop": 9, "addresses": ["202.77.88.26"], "min_rtt_ms": 79.718},
    {"hop": 10, "addresses": ["113.197.15.213", "184.104.194.220"], "min_rtt_ms": 114.812},
    {"hop": 11, "addresses": ["202.158.204.194"], "min_rtt_ms": 114.886},
    {"hop": 12, "addresses": [], "min_rtt_ms": None},
    {"hop": 13, "addresses": ["10.65.1.194"], "min_rtt_ms": 172.421},
    {"hop": 14, "addresses": ["113.197.15.213"], "min_rtt_ms": 204.609},
    {"hop": 15, "addresses": ["202.158.204.194"], "min_rtt_ms": 209.457},
    {"hop": 16, "addresses": [], "min_rtt_ms": None},
    {"hop": 17, "addresses": [], "min_rtt_ms": None},
    {"hop": 18, "addresses": [], "min_rtt_ms": None},
    {"hop": 19, "addresses": [], "min_rtt_ms": None},
    {"hop": 20, "addresses": [], "min_rtt_ms": None},
    {"hop": 255, "addresses": [], "min_rtt_ms": None},
]


def test_the_usp_loop_is_known_when_usps_side_is_named() -> None:
    address = looping_address(USP_LOOP_TWO_PATH_HOPS, target="144.120.0.1")
    assert address == "202.158.204.194"
    assert classify_loop_address(address) is not None
