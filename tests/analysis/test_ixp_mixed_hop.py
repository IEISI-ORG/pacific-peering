"""An exchange address on a hop that also answered from elsewhere isn't always a crossing.

Owner, 2026-12-26 (#69): AARNet's Any2West port answered at hop 11 beside USP's router in
Suva, so Guam traces read as leaving the region through Los Angeles. An off-region crossing
on such a hop now counts only if every other address there is named in the exchange's city.
The hops and names below are from the cached measurements named in each test.
"""

from __future__ import annotations

import json

import pytest

from pacific_peering.analysis import auto_classify, traceroute_topology
from pacific_peering.analysis.corridor_backlog import CorridorCandidate
from pacific_peering.analysis.ip_resolution_cache import IpResolutionCache
from pacific_peering.analysis.ixp_lan_registry import IxpLanEntry
from pacific_peering.analysis.ptr_lookup import PtrLookupFailed
from pacific_peering.analysis.router_location import find_router_hub


def _ix(ix_id: int, name: str, city: str, prefix: str, in_fishbowl: bool = False) -> IxpLanEntry:
    return IxpLanEntry(ix_id=ix_id, name=name, city=city, country="XX", in_fishbowl=in_fishbowl, prefixes=(prefix,))


REGISTRY = {
    142: _ix(142, "Any2West", "Los Angeles and Silicon Valley", "206.72.210.0/23"),
    94: _ix(94, "Equinix Sydney", "Sydney", "45.127.172.0/22"),
    126: _ix(126, "BBIX Tokyo", "Tokyo", "101.203.88.0/22"),
    1: _ix(1, "In-region IX", "Suva", "103.99.0.0/24", in_fishbowl=True),
    2: _ix(2, "Unclassified IX", "Somewhere", "103.100.0.0/24", in_fishbowl="TBA"),
}
PTR = {
    "202.158.204.194": "fastethernet0-0.aarnie.usp.ac.fj",
    "184.104.194.234": "100ge0-0-0-4.core3.syd1.he.net",
    "103.251.4.48": "et4-1-403.nxtpe01.syd01.nexthop.net.au",
    "184.104.194.220": "be5.core1.lax2.he.net",
}


@pytest.fixture
def analyze(monkeypatch, tmp_path):
    """`analyze_measurement`'s probe record for a one-hop trace answered by `addresses`."""
    cache = IpResolutionCache(path=tmp_path / "cache.json", entries={})
    monkeypatch.setattr(traceroute_topology.IpResolutionCache, "load", lambda path: cache)
    monkeypatch.setattr(traceroute_topology, "load_ixp_lan_registry", lambda path: REGISTRY)
    monkeypatch.setattr(traceroute_topology, "resolve_ip_to_asns", lambda ip: [])
    monkeypatch.setattr(traceroute_topology, "resolve_ip_via_netixlan", lambda ip: None)
    monkeypatch.setattr(traceroute_topology, "reverse_dns_checked", PTR.get)
    (tmp_path / "registry.json").write_text("{}")  # only has to exist; the loader is stubbed
    (tmp_path / "fishbowl.json").write_text("{}")

    def run(*addresses: str) -> dict:
        (tmp_path / "1.json").write_text(json.dumps(
            [{"probe_id": 1, "hops": [{"hop": 11, "addresses": list(addresses), "min_rtt_ms": 170.0}]}]))
        result = traceroute_topology.analyze_measurement(
            1, 24390, atlas_parsed_dir=tmp_path, fishbowl_path=tmp_path / "fishbowl.json",
            output_dir=tmp_path / "out", ixp_registry_path=tmp_path / "registry.json")
        return result["probes"][0]

    return run


@pytest.fixture
def crossings(analyze):
    """The exchange names counted for a one-hop trace answered by `addresses`."""
    return lambda *addresses: [c["name"] for c in analyze(*addresses)["ixp_crossings"]]


def test_exchange_port_beside_a_router_not_placed_in_its_city_is_no_crossing(crossings):
    assert crossings("202.158.204.194", "206.72.210.64") == []  # 258048483


def test_exchange_port_beside_a_router_named_in_another_city_is_no_crossing(crossings):
    assert crossings("101.203.90.141", "103.251.4.48") == []  # 212248230, a Sydney router at BBIX Tokyo


def test_exchange_port_beside_a_router_named_in_its_city_still_counts(crossings):
    assert crossings("184.104.194.234", "45.127.172.6") == ["Equinix Sydney"]  # 249642930


def test_hop_answered_only_by_the_exchange_port_still_counts(crossings):
    assert crossings("206.72.210.64") == ["Any2West"]


def test_two_ports_on_the_same_exchange_still_count(crossings):
    assert crossings("206.72.210.64", "206.72.210.70") == ["Any2West"]


def test_in_region_exchange_on_a_mixed_hop_is_left_alone(crossings):
    # The rule is for choosing a detour hub; in-region crossings feed the latency check.
    assert crossings("202.158.204.194", "103.99.0.5") == ["In-region IX"]


def test_city_is_the_hub_city_not_the_registry_text(crossings):
    # Any2West is registered as "Los Angeles and Silicon Valley" (238216227, hop 11).
    assert crossings("184.104.194.220", "206.72.210.70") == ["Any2West"]


def test_a_router_placed_without_a_name_counts(crossings):
    assert crossings("81.52.166.62", "206.72.210.64") == ["Any2West"]  # LOCATED_ROUTERS: Los Angeles


def test_every_other_address_has_to_be_in_the_city(crossings):
    assert crossings("184.104.194.234", "45.127.172.6", "103.142.98.129") == []


def test_unclassified_exchange_on_a_mixed_hop_is_left_alone(crossings):
    # A TBA crossing escalates for a human call; it mustn't vanish first.
    assert crossings("202.158.204.194", "103.100.0.5") == ["Unclassified IX"]


# --- the fibre-floor check has to ignore the same crossings (code review, 2026-12-26) -------------

LA_PORT, USP = "206.72.210.64", "202.158.204.194"
TARGET = "144.120.146.2"


def _feasibility(monkeypatch, tmp_path, traces: dict[int, list[tuple[int, float, tuple[str, ...]]]]):
    """`_detour_feasibility` for GU -> FJ via Los Angeles over `traces` ({probe: [(hop, rtt, addresses)]})."""
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_PARSED_DIR", tmp_path)
    monkeypatch.setattr(auto_classify, "load_ixp_lan_registry", lambda path: REGISTRY)
    monkeypatch.setattr(
        auto_classify, "resolve_traceroute_hops",
        lambda hops, persist=False: traceroute_topology.resolve_traceroute_hops(
            hops, ixp_registry_path=tmp_path / "registry.json", persist=False))
    (tmp_path / "2.json").write_text(json.dumps([
        {"probe_id": pid, "target": TARGET,
         "hops": [{"hop": h, "addresses": list(a), "min_rtt_ms": rtt} for h, rtt, a in hops]}
        for pid, hops in traces.items()]))
    candidate = CorridorCandidate(source_asn=7131, source_cc="GU", source_name="IT&E", target_asn=24390,
                                  target_cc="FJ", target_name="USP", rationale="test")
    return auto_classify._detour_feasibility(candidate, 2, set(traces), "Los Angeles", {142: "Los Angeles"})


def test_a_dropped_crossing_does_not_count_the_probe_as_via_the_hub(crossings, monkeypatch, tmp_path):
    assert _feasibility(monkeypatch, tmp_path, {
        1: [(5, 150.0, (LA_PORT,)), (9, 290.0, (TARGET,))],
        2: [(11, 170.0, (USP, LA_PORT)), (13, 110.0, (TARGET,))],  # never left for LA
    }) is None


def test_a_dropped_crossing_does_not_hide_a_later_impossible_one(crossings, monkeypatch, tmp_path):
    verdict = _feasibility(monkeypatch, tmp_path, {1: [(8, 30.0, (USP, LA_PORT)), (9, 45.0, ("206.72.210.70",))]})
    assert verdict is not None and verdict[0] == "impossible"


# --- owner, 2026-12-26: what DNS can't place is flagged, not dropped quietly -----------------------

SISCC = "103.142.98.129"  # as45891.siscc.com.sb, no city (237478718, #134)


@pytest.mark.parametrize("name, cause", [
    ("as45891.siscc.com.sb", "no city in name"), (None, "no name"),
], ids=["no_city", "no_ptr"])
def test_a_router_dns_cannot_place_is_reported(analyze, monkeypatch, name, cause):
    monkeypatch.setitem(PTR, SISCC, name)
    probe = analyze("45.127.172.6", SISCC)
    assert probe["ixp_crossings"] == []
    assert probe["unplaced_crossings"] == [{
        "hop": 11, "ix_id": 94, "name": "Equinix Sydney", "city": "Sydney",
        "routers": [{"address": SISCC, "name": name, "cause": cause}]}]


def test_a_failed_lookup_is_reported_as_one(analyze, monkeypatch):
    def failing(address):
        raise PtrLookupFailed(address)

    monkeypatch.setattr(traceroute_topology, "reverse_dns_checked", failing)
    (unplaced,) = analyze("184.104.194.234", "45.127.172.6")["unplaced_crossings"]  # 249642930
    assert unplaced["routers"] == [{"address": "184.104.194.234", "name": None, "cause": "lookup failed"}]


@pytest.mark.parametrize("addresses", [
    ("101.203.90.141", "103.251.4.48"),  # another city
    ("184.104.194.234", "45.127.172.6"),  # the exchange's city
    ("101.203.90.141", "103.251.4.48", SISCC),  # one in another city settles it
    ("202.158.204.194", "206.72.210.64"),  # #69: USP's router is in LOCATED_ROUTERS as Suva
    ("206.72.210.64",),
], ids=["elsewhere", "in_city", "elsewhere_and_unplaced", "usp_suva", "single_address"])
def test_nothing_is_reported_when_dns_settles_it(analyze, addresses):
    assert analyze(*addresses)["unplaced_crossings"] == []


def test_an_unplaced_crossing_is_ignored_by_the_fibre_floor_check(analyze, monkeypatch, tmp_path):
    assert _feasibility(monkeypatch, tmp_path, {
        1: [(5, 150.0, (LA_PORT,)), (9, 290.0, (TARGET,))],
        2: [(11, 170.0, (SISCC, LA_PORT)), (13, 110.0, (TARGET,))],
    }) is None


def test_usp_router_is_in_region_and_never_a_hub():
    trace = {"probe_id": 1, "hops": [{"hop": 11, "addresses": ["202.158.204.194"], "min_rtt_ms": 114.6}]}
    assert find_router_hub(trace, "GU", resolver=lambda address: None) is None
