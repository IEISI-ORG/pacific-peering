"""classify_corridor files a detour via a hostname-located router when no IXP is crossed.

Real shape: 221439393 (MP -> TO, reverification of #92, 2026-10-11). Saipan
probe 65653 went AS7131 -> Tata LA (121ms) -> Telstra Global -> Digicel Fiji
-> Digicel Tonga with no IXP crossing; the IXP-only rule filed #295 (local
transit, Digicel Fiji -> Digicel Tonga) and left #92 uncorroborated.
"""

from __future__ import annotations

import json
import sqlite3

import pytest

from pacific_peering.analysis import auto_classify, store, traceroute_topology
from pacific_peering.analysis.corridor_backlog import CorridorCandidate
from pacific_peering.analysis.ip_resolution_cache import IpResolutionCache
from pacific_peering.analysis.ixp_lan_registry import IxpLanEntry
from pacific_peering.analysis.ptr_lookup import PtrLookupFailed
from pacific_peering.analysis.traceroute_topology import HopResolution
from pacific_peering.discovery.economy_coordinates import EXTERNAL_HUB_LATLON

MSM = 900000002
TATA_LA = "ix-xe-2-1-4-0.tcore2.lvw-losangeles.as6453.net"
HOPS = [
    {"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.416},
    {"hop": 4, "addresses": ["103.57.234.108"], "min_rtt_ms": 8.166},
    {"hop": 8, "addresses": ["64.86.252.73"], "min_rtt_ms": 121.458},
    {"hop": 12, "addresses": ["202.84.143.25"], "min_rtt_ms": 167.759},
    {"hop": 16, "addresses": ["202.129.231.109"], "min_rtt_ms": 206.569},
    {"hop": 18, "addresses": ["202.43.12.5"], "min_rtt_ms": 212.954},
]


def _triangulation(ixp_crossings=()):
    return {"measurement_id": MSM, "target_asn": 38198, "probes": [{
        "probe_id": 65653,
        "as_sequence": [{"asn": a, "resolution_source": "ris", "contiguous_with_previous": True}
                        for a in (7131, 6453, 4637, 45355, 38198)],
        "ixp_crossings": list(ixp_crossings), "traceroute_upstream_asn": 45355, "ris_agrees": True,
        "contiguous": True, "ris_observation_count": 1321}]}


def _candidate(reverify_finding_id=None):
    return CorridorCandidate(source_asn=7131, source_cc="MP", source_name="PTI Pacifica Inc.", target_asn=38198,
                             target_cc="TO", target_name="Digicel Tonga Ltd", rationale="test",
                             reverify_finding_id=reverify_finding_id)


@pytest.fixture
def env(monkeypatch, tmp_path):
    """Everything classify_corridor touches, pointed at tmp_path and stubbed off the network."""
    # resolved: BGP owner per hop number, as resolve_traceroute_hops gives it. The located
    # routers default to their real carriers (hop 8 Tata AS6453; hops 3 and 5 Cogent AS174).
    state = {"ptr": {}, "ptr_calls": [], "registry": {}, "triangulation": _triangulation(), "parsed_dir": tmp_path,
             "resolved": {8: (6453,), 5: (174,), 3: (174,)}}
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc", lambda path=None: {7131: "MP", 45355: "FJ", 38198: "TO"})
    monkeypatch.setattr(auto_classify, "load_ixp_lan_registry", lambda path: state["registry"])
    monkeypatch.setattr(auto_classify, "list_target_ips", lambda asn: ["202.43.12.1"])
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda c, ip: MSM)
    monkeypatch.setattr(auto_classify, "analyze_measurement", lambda mid, target_asn: state["triangulation"])
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_PARSED_DIR", tmp_path)
    monkeypatch.setattr(auto_classify, "DEFAULT_ATLAS_RAW_DIR", tmp_path / "raw")
    (tmp_path / f"{MSM}.json").write_text(json.dumps(
        [{"measurement_id": MSM, "probe_id": 65653, "target": "202.43.12.1", "hops": HOPS}]))
    monkeypatch.setattr(auto_classify, "fetch_measurement_status", lambda mid: "Stopped")
    monkeypatch.setattr(auto_classify, "mark_corridor_tested", lambda s, t: None)
    monkeypatch.setattr(auto_classify, "_write_escalations", lambda e: None)
    monkeypatch.setattr(auto_classify, "_asn_holder_name", lambda asn, cache: f"AS{asn}")
    monkeypatch.setattr(auto_classify, "_load_listing_or_empty", lambda: {})
    # Per-hop ASNs for the hops in state["resolved"] ({hop: (asn, ...)}); an empty tuple for the rest.
    monkeypatch.setattr(auto_classify, "resolve_traceroute_hops", lambda hops, persist=False: [
        HopResolution(hop=h["hop"], addresses=tuple(h.get("addresses", [])), asns=state["resolved"].get(h["hop"], ()),
                      resolution_source="bgp" if h["hop"] in state["resolved"] else None,
                      ixp_context=state.get("ixp", {}).get(h["hop"]))
        for h in hops])

    def _ptr(address):
        state["ptr_calls"].append(address)
        if address in state["ptr_fails"]:
            raise PtrLookupFailed(address)
        return state["ptr"].get(address)

    state["ptr_fails"] = set()
    monkeypatch.setattr(auto_classify, "reverse_dns_checked", _ptr)
    db = tmp_path / "findings.db"
    monkeypatch.setattr(auto_classify._store, "connect", lambda db_path=None: _open(db))
    state["db"] = lambda: _open(db)
    return state


def _open(db):
    # tests/conftest.py replaces store.connect with a blocker before this module's fixtures
    # run, so open the tmp DB the way store.connect does instead of capturing it.
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(store._SCHEMA)
    return conn


def _rows(env, sql):
    conn = env["db"]()
    try:
        return [tuple(r) for r in conn.execute(sql).fetchall()]
    finally:
        conn.close()


def test_router_hub_files_a_detour_via_los_angeles(env):
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert _rows(env, "SELECT kind, source_cc, target_asn, detour_hub, detour_ix_name FROM findings") == [
        ("confirmed_detour", "MP", 38198, "Los Angeles", f"{TATA_LA} (router in Los Angeles, no IXP crossing)")]
    (note,) = _rows(env, "SELECT note_extra FROM corroborations")[0]
    assert "hop 8 64.86.252.73" in note and "121.458ms" in note and "floor 94.63ms" in note


def _existing_detour(env, hub):
    conn = env["db"]()
    fid = store.create_finding(conn, kind=store.KIND_CONFIRMED_DETOUR, source_cc="MP", source_asn=7131,
                               target_cc="TO", target_asn=38198, detour_hub=hub,
                               detour_ix_name="AS6939 + AS132528 -- international transit")
    conn.close()
    return fid


def test_reverification_through_the_filed_hub_corroborates_the_existing_detour(env):
    fid = _existing_detour(env, "Los Angeles")
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(reverify_finding_id=fid), regenerate=False)
    assert (result.outcome, result.finding_id) == ("confirmed_detour", fid)
    assert _rows(env, "SELECT finding_id FROM corroborations") == [(fid,)]


def test_detour_whose_last_hub_is_the_filed_one_corroborates(env):
    """Owner's rule (#33/#58): the hub is the last city outside the region. Tata LA at hop 8
    is where the path leaves; hop 12 is named Sydney, so a Sydney-filed detour is corroborated
    (46 of 118 first-city mismatches on 2026-11-16 were this case)."""
    fid = _existing_detour(env, "Sydney")
    env["ptr"] = {"64.86.252.73": TATA_LA, "202.84.143.25": "xe-0-0-2.pe1.bkvl.nsw.aarnet.net.au"}
    env["resolved"][12] = (4637,)
    result = auto_classify.classify_corridor(_candidate(reverify_finding_id=fid), regenerate=False)
    assert (result.outcome, result.finding_id) == ("confirmed_detour", fid)
    assert _rows(env, "SELECT finding_id FROM corroborations") == [(fid,)]


@pytest.mark.parametrize("reverify", [True, False], ids=["reverification", "new_corridor_run"])
def test_detour_through_another_hub_escalates_instead_of_corroborating(env, reverify):
    """Owner, 2026-11-16 (#51): a run leaving via a different city than the filed hub is
    escalated for a human relabel (as #77/#84 were on 2026-11-06), never added as evidence.
    #51 is filed as Sydney; 231073937 (Portland) and 238217235 (Los Angeles) corroborated it."""
    fid = _existing_detour(env, "Sydney")
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(
        _candidate(reverify_finding_id=fid if reverify else None), regenerate=False)
    assert result.outcome == "escalated"
    assert _rows(env, "SELECT id, detour_hub FROM findings") == [(fid, "Sydney")]
    assert _rows(env, "SELECT finding_id FROM corroborations") == []
    (escalation,) = [e for e in result.escalations if e.reason == "detour hub differs from the filed finding"]
    assert f"#{fid}" in escalation.detail and "Sydney" in escalation.detail and "Los Angeles" in escalation.detail
    assert TATA_LA in escalation.detail


# 238217235 (MP probe 65653 -> PG AS17828 103.20.76.1, 2026-11-15), the real trace: it leaves
# via HE Los Angeles at 237.9ms and goes dark inside AS6939; nothing in PNG answers.
DEAD_END_MSM = 238217235
DEAD_END_HOPS = [
    {"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.123},
    {"hop": 2, "addresses": ["10.170.7.1"], "min_rtt_ms": 77.473},
    {"hop": 3, "addresses": ["103.57.234.255"], "min_rtt_ms": 5.192},
    {"hop": 4, "addresses": ["103.57.233.1"], "min_rtt_ms": 8.139},
    {"hop": 5, "addresses": [], "min_rtt_ms": None},
    {"hop": 6, "addresses": ["10.25.37.22"], "min_rtt_ms": 8.054},
    {"hop": 7, "addresses": ["8.3.127.1"], "min_rtt_ms": 8.421},
    {"hop": 8, "addresses": [], "min_rtt_ms": None},
    {"hop": 9, "addresses": ["64.71.131.185"], "min_rtt_ms": 9.558},
    {"hop": 10, "addresses": [], "min_rtt_ms": None},
    {"hop": 11, "addresses": [], "min_rtt_ms": None},
    {"hop": 12, "addresses": [], "min_rtt_ms": None},
    {"hop": 13, "addresses": ["184.104.189.163"], "min_rtt_ms": 237.879},
    {"hop": 14, "addresses": [], "min_rtt_ms": None},
    {"hop": 15, "addresses": [], "min_rtt_ms": None},
    {"hop": 16, "addresses": ["184.104.194.234"], "min_rtt_ms": 246.216},
    {"hop": 17, "addresses": [], "min_rtt_ms": None},
    {"hop": 255, "addresses": [], "min_rtt_ms": None},
]


def test_router_hub_on_a_trace_that_never_reaches_the_target_is_inconclusive(env, monkeypatch):
    """Owner, 2026-11-16: a trace that leaves via an off-region router but goes dark before
    the target AS is inconclusive (no hop data), not detour evidence."""
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda c, ip: DEAD_END_MSM)
    (env["parsed_dir"] / f"{DEAD_END_MSM}.json").write_text(json.dumps(
        [{"measurement_id": DEAD_END_MSM, "probe_id": 65653, "target": "103.20.76.1", "hops": DEAD_END_HOPS}]))
    env["triangulation"] = {"measurement_id": DEAD_END_MSM, "target_asn": 17828, "probes": [{
        "probe_id": 65653,
        "as_sequence": [{"asn": 7131, "resolution_source": "ris", "contiguous_with_previous": True},
                        {"asn": 6939, "resolution_source": "ris", "contiguous_with_previous": True}],
        "ixp_crossings": [], "traceroute_upstream_asn": 6939, "ris_agrees": True,
        "contiguous": False, "ris_observation_count": 1293}]}
    env["resolved"] = {13: (6939,), 16: (6939,)}
    env["ptr"] = {"184.104.189.163": "be48.core3.lax1.he.net"}
    candidate = CorridorCandidate(source_asn=7131, source_cc="MP", source_name="PTI Pacifica Inc.",
                                  target_asn=17828, target_cc="PG", target_name="DataCo", rationale="test")
    result = auto_classify.classify_corridor(candidate, regenerate=False)
    assert result.outcome == "inconclusive"
    assert _rows(env, "SELECT id FROM findings") == []
    assert _rows(env, "SELECT id FROM corroborations") == []


def test_too_fast_hostname_escalates_and_keeps_local_transit(env):
    env["ptr"] = {"103.57.234.108": "be1.ccr41.lax01.atlas.cogentco.com", "64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    assert [e.reason for e in result.escalations] == ["router hostname location physically impossible"]
    assert "hop 4 103.57.234.108" in result.escalations[0].detail


def test_unmapped_city_escalates(env, monkeypatch):
    # Hong Kong has coordinates since 2026-11-17; drop them to exercise the unmapped path.
    monkeypatch.delitem(EXTERNAL_HUB_LATLON, "Hong Kong")
    env["ptr"] = {"64.86.252.73": "hk-mgi-rt1.oneqode.net"}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    assert [e.reason for e in result.escalations] == ["router in a hub city with no coordinates"]
    assert "hk-mgi" in result.escalations[0].detail


def test_no_ptr_records_leaves_local_transit(env):
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_local_transit", [])


def _sydney_ixp(env, hop=6, rtt=60.0):
    env["registry"] = {94: IxpLanEntry(ix_id=94, name="Equinix Sydney", city="Sydney", country="AU",
                                       in_fishbowl=False, prefixes=("45.127.172.0/22",))}
    env["triangulation"] = _triangulation([{"ix_id": 94, "name": "Equinix Sydney", "in_fishbowl": False,
                                            "hop": hop, "min_rtt_ms": rtt}])


def test_ixp_detour_with_no_router_after_it_files_the_ixp_city(env):
    _sydney_ixp(env)
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert _rows(env, "SELECT detour_hub, detour_ix_name FROM findings") == [("Sydney", "Equinix Sydney")]


# --- 2026-11-24 owner decision (#101): the IXP rule uses the last city too --------------------------
# #101 (FM -> TO, 240687613): GTA Guam -> BBIX Tokyo (hop 10, 54ms) -> HE sea1 -> HE pdx3 (148ms)
# -> Tonga Cable over Hawaiki from Hillsboro. The IXP rule filed Tokyo, the first crossing; the
# hub is the last city outside the region (#33, #58), so a located router after the crossing wins.


def test_router_after_the_ixp_crossing_is_the_hub(env):
    _sydney_ixp(env)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    assert _rows(env, "SELECT detour_hub, detour_ix_name FROM findings") == [
        ("Los Angeles", f"Equinix Sydney, then {TATA_LA} (router in Los Angeles)")]
    (note,) = _rows(env, "SELECT note_extra FROM corroborations")[0]
    assert "hop 8 64.86.252.73" in note


def test_router_before_the_ixp_crossing_leaves_the_ixp_hub(env):
    _sydney_ixp(env, hop=10, rtt=130.0)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert _rows(env, "SELECT detour_hub FROM findings") == [("Sydney",)]


def _stop_short_of_the_target(env):
    env["triangulation"]["probes"][0]["as_sequence"] = [
        e for e in env["triangulation"]["probes"][0]["as_sequence"] if e["asn"] != 38198]


def test_probe_short_of_the_target_does_not_vote_for_an_ixp_city_it_went_beyond(env):
    # Owner, 2026-12-26 (#52): the trace shows Tata LA after the Sydney exchange, so Sydney isn't
    # its last city; it stops short of the target (#51, 2026-11-16), so LA isn't evidence either.
    _sydney_ixp(env)
    _stop_short_of_the_target(env)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert _detours(env) == []
    # The last AS reached (45355, in region, RIS agrees) still supplies local transit, as it does
    # for any dead end without an exchange.
    assert (result.outcome, result.escalations) == ("confirmed_local_transit", [])


def test_abstaining_probe_leaves_the_router_rule_to_the_others(env):
    # Code review, 2026-12-26: the abstainer's crossing must not switch off the router-name rule
    # for a probe that crossed no exchange and did reach the target.
    _two_probe_measurement(env, HOPS, HOPS)
    short = env["triangulation"]["probes"][0]
    short["as_sequence"] = [e for e in short["as_sequence"] if e["asn"] != 38198]
    env["registry"] = {94: IxpLanEntry(ix_id=94, name="Equinix Sydney", city="Sydney", country="AU",
                                       in_fishbowl=False, prefixes=("45.127.172.0/22",))}
    short["ixp_crossings"] = [{"ix_id": 94, "name": "Equinix Sydney", "in_fishbowl": False,
                               "hop": 6, "min_rtt_ms": 60.0}]
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    assert _detours(env) == [("Los Angeles", f"{TATA_LA} (router in Los Angeles, no IXP crossing)")]


def test_probe_short_of_the_target_with_a_router_in_the_ixp_city_still_votes(env):
    _any2west_crossing(env)
    _stop_short_of_the_target(env)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert _detours(env) == [("Los Angeles", "Any2West")]


def test_probe_short_of_the_target_ignores_a_later_router_the_network_guard_rejects(env):
    # A name that can't be checked against its network is no reason to drop the exchange vote.
    _sydney_ixp(env)
    _stop_short_of_the_target(env)
    env["resolved"] = {8: ()}
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert _detours(env) == [("Sydney", "Equinix Sydney")]
    assert result.escalations == []


def _detours(env):
    return _rows(env, "SELECT detour_hub, detour_ix_name FROM findings WHERE kind = 'confirmed_detour'")


# Fable review, 2026-11-24: a router after the crossing that can't be placed means the last city
# is unknown, so it escalates with Rule 2's own reason instead of silently filing the IXP city.
@pytest.mark.parametrize("asns, reason", [
    ((45355,), "router hostname off-region but address in a fishbowl network"),
    ((), "router address has no single BGP owner"),
    ((6453, 3356), "router address has no single BGP owner"),
], ids=["fishbowl_owner", "no_owner", "two_origins"])
def test_router_after_the_ixp_that_fails_the_network_guard_escalates_instead_of_filing(env, asns, reason):
    _sydney_ixp(env)
    env["resolved"] = {8: asns}
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert reason in [e.reason for e in result.escalations]
    assert _detours(env) == []


def test_too_fast_router_after_the_ixp_escalates_instead_of_filing(env):
    _sydney_ixp(env, hop=2, rtt=5.0)
    env["ptr"] = {"103.57.234.108": COGENT_LAX, "64.86.252.73": TATA_LA}  # hop 4, 8ms: not LA
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert "router hostname location physically impossible" in [e.reason for e in result.escalations]
    assert _detours(env) == []


def test_unmapped_router_after_the_ixp_escalates_instead_of_filing(env, monkeypatch):
    monkeypatch.delitem(EXTERNAL_HUB_LATLON, "Hong Kong")
    _sydney_ixp(env)
    env["ptr"] = {"64.86.252.73": "hk-mgi-rt1.oneqode.net"}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert "router in a hub city with no coordinates" in [e.reason for e in result.escalations]
    assert _detours(env) == []


def test_too_fast_router_before_the_ixp_does_not_hide_a_later_router(env):
    # find_router_hub returns a too-fast hop at once; only the hops after the crossing count here.
    _sydney_ixp(env)
    env["ptr"] = {"103.57.234.108": COGENT_LAX, "64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    assert _detours(env) == [("Los Angeles", f"Equinix Sydney, then {TATA_LA} (router in Los Angeles)")]


def test_override_bridged_probe_keeps_the_ixp_hub(env):
    _sydney_ixp(env)
    env["triangulation"]["probes"][0]["override_step_unconfirmed"] = True
    env["ptr"] = {"64.86.252.73": TATA_LA}
    auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert [hub for hub, _ in _detours(env)] == ["Sydney"]


def test_last_of_several_ixp_crossings_on_one_probe_sets_the_hub(env):
    # Sydney IX (hop 6), Tata LA (hop 8), then a Tokyo IX (hop 10): Tokyo is the last city.
    env["registry"] = {
        94: IxpLanEntry(ix_id=94, name="Equinix Sydney", city="Sydney", country="AU", in_fishbowl=False,
                        prefixes=("45.127.172.0/22",)),
        126: IxpLanEntry(ix_id=126, name="BBIX Tokyo", city="Tokyo", country="JP", in_fishbowl=False,
                         prefixes=("101.203.88.0/22",)),
    }
    env["triangulation"] = _triangulation([
        {"ix_id": 94, "name": "Equinix Sydney", "in_fishbowl": False, "hop": 6, "min_rtt_ms": 60.0},
        {"ix_id": 126, "name": "BBIX Tokyo", "in_fishbowl": False, "hop": 10, "min_rtt_ms": 150.0},
    ])
    env["ptr"] = {"64.86.252.73": TATA_LA}
    auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert _detours(env) == [("Tokyo", "BBIX Tokyo")]


def test_router_in_the_ixp_city_leaves_the_ixp_name(env):
    env["registry"] = {5: IxpLanEntry(ix_id=5, name="Any2West", city="Los Angeles", country="US",
                                      in_fishbowl=False, prefixes=("206.72.210.0/23",))}
    env["triangulation"] = _triangulation([{"ix_id": 5, "name": "Any2West", "in_fishbowl": False,
                                            "hop": 6, "min_rtt_ms": 110.0}])
    env["ptr"] = {"64.86.252.73": TATA_LA}
    auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert _detours(env) == [("Los Angeles", "Any2West")]


def _two_probes_via_sydney_ixp(env, hops_b):
    _two_probe_measurement(env, HOPS, hops_b)
    env["registry"] = {94: IxpLanEntry(ix_id=94, name="Equinix Sydney", city="Sydney", country="AU",
                                       in_fishbowl=False, prefixes=("45.127.172.0/22",))}
    for p in env["triangulation"]["probes"]:
        p["ixp_crossings"] = [{"ix_id": 94, "name": "Equinix Sydney", "in_fishbowl": False,
                               "hop": 6, "min_rtt_ms": 60.0}]


@pytest.mark.parametrize("swap", [False, True], ids=["router_probe_first", "router_probe_second"])
def test_probes_leaving_through_different_last_cities_escalate(env, swap):
    # Probe A: Sydney IX then Tata LA; probe B: Sydney IX, no located router after it.
    hops_b = [h for h in HOPS if h["hop"] != 8]
    _two_probes_via_sydney_ixp(env, hops_b)
    if swap:
        env["triangulation"]["probes"].reverse()
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    (esc,) = [e for e in result.escalations if e.reason == "detour hubs in several cities"]
    assert "Los Angeles" in esc.detail and "Sydney" in esc.detail
    assert _detours(env) == []


def test_every_probe_via_the_router_city_is_recorded(env):
    _two_probes_via_sydney_ixp(env, HOPS)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    notes = [n for (n,) in _rows(env, "SELECT note_extra FROM corroborations")]
    assert len(notes) == 2 and all(n and "hop 8 64.86.252.73" in n for n in notes)


# Frozen real trace: 240687613, probe 7448 (FSMTC, FM) -> 103.239.160.1 (TCC, TO), 2026-11-19.
FM_TO_HOPS = [
    {"hop": 1, "addresses": ["119.252.112.65"], "min_rtt_ms": 0.18},
    {"hop": 3, "addresses": ["119.252.112.181"], "min_rtt_ms": 19.725},
    {"hop": 5, "addresses": ["114.142.196.164"], "min_rtt_ms": 48.712},
    {"hop": 7, "addresses": ["114.142.196.155"], "min_rtt_ms": 48.451},
    {"hop": 8, "addresses": ["101.203.88.74"], "min_rtt_ms": 51.449},
    {"hop": 9, "addresses": ["184.105.213.117"], "min_rtt_ms": 146.227},
    {"hop": 10, "addresses": ["184.104.196.36"], "min_rtt_ms": 145.137},
    {"hop": 11, "addresses": ["184.104.188.77"], "min_rtt_ms": 145.354},
    {"hop": 12, "addresses": ["216.218.213.73"], "min_rtt_ms": 240.971},
    {"hop": 13, "addresses": ["103.245.162.22"], "min_rtt_ms": 241.351},
    {"hop": 16, "addresses": ["202.134.30.206"], "min_rtt_ms": 284.49},
    {"hop": 17, "addresses": ["103.239.160.241"], "min_rtt_ms": 284.612},
]


def test_finding_101_real_trace_files_portland_after_bbix_tokyo(env, monkeypatch):
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc",
                        lambda path=None: {139759: "FM", 9246: "GU", 132579: "TO", 38201: "TO"})
    (env["parsed_dir"] / f"{MSM}.json").write_text(json.dumps(
        [{"measurement_id": MSM, "probe_id": 7448, "target": "103.239.160.1", "hops": FM_TO_HOPS}]))
    env["registry"] = {126: IxpLanEntry(ix_id=126, name="BBIX Tokyo", city="Tokyo", country="JP",
                                        in_fishbowl=False, prefixes=("101.203.88.0/22",))}
    env["triangulation"] = {"measurement_id": MSM, "target_asn": 38201, "probes": [{
        "probe_id": 7448,
        "as_sequence": [{"asn": a, "resolution_source": "bgp", "contiguous_with_previous": True}
                        for a in (139759, 9246, 6939, 132579, 38201)],
        "ixp_crossings": [{"hop": 8, "member_asns": [6939], "min_rtt_ms": 51.449, "ix_id": 126,
                           "name": "BBIX Tokyo", "in_fishbowl": False}],
        "traceroute_upstream_asn": 132579, "ris_agrees": True, "contiguous": False,
        "ris_observation_count": 1504}]}
    env["resolved"] = {9: (6939,), 10: (6939,), 11: (6939,), 12: (6939,)}
    env["ptr"] = {"184.105.213.117": "be1.core1.sea1.he.net", "184.104.196.36": "be9.core3.pdx1.he.net",
                  "184.104.188.77": "be1.core1.pdx3.he.net"}
    candidate = CorridorCandidate(source_asn=139759, source_cc="FM", source_name="FSMTC", target_asn=38201,
                                  target_cc="TO", target_name="Tonga Communications Corporation",
                                  rationale="test")
    result = auto_classify.classify_corridor(candidate, regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    assert _detours(env) == [("Portland", "BBIX Tokyo, then be1.core1.pdx3.he.net (router in Portland)")]


@pytest.mark.parametrize("filed, outcome", [("Los Angeles", "confirmed_detour"), ("Sydney", "escalated")])
def test_reverification_via_an_ixp_then_a_router_is_judged_on_the_router_city(env, filed, outcome):
    fid = _existing_detour(env, filed)
    _sydney_ixp(env)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(reverify_finding_id=fid), regenerate=False)
    assert result.outcome == outcome
    if outcome == "escalated":
        (esc,) = [e for e in result.escalations if e.reason == "detour hub differs from the filed finding"]
        assert "via Los Angeles (Equinix Sydney, then" in esc.detail


# --- 2026-10-21 follow-ups (TODO.md P1): multi-probe measurements ---------------------------------

TARGET = "202.43.12.5"
COGENT_SYD = "be4026.ccr21.syd01.atlas.cogentco.com"
COGENT_LAX = "be1.ccr41.lax01.atlas.cogentco.com"


def _probe(probe_id):
    return {**_triangulation()["probes"][0], "probe_id": probe_id}


def _two_probe_measurement(env, hops_a, hops_b):
    """Probe 65653 (hops_a) and probe 50000 (hops_b), both reaching the target via AS45355."""
    env["triangulation"] = {"measurement_id": MSM, "target_asn": 38198, "probes": [_probe(65653), _probe(50000)]}
    (env["parsed_dir"] / f"{MSM}.json").write_text(json.dumps([
        {"measurement_id": MSM, "probe_id": 65653, "target": TARGET, "hops": hops_a},
        {"measurement_id": MSM, "probe_id": 50000, "target": TARGET, "hops": hops_b},
    ]))


# Floors from MP: Los Angeles hub 94.63ms, LA-routed target 118.97ms; Sydney hub 54.9ms.
LA_FAST_TARGET = [  # Tata LA is plausible, but the target answers too fast to be behind it (offshore)
    {"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.4},
    {"hop": 8, "addresses": ["64.86.252.73"], "min_rtt_ms": 121.5},
    {"hop": 12, "addresses": [TARGET], "min_rtt_ms": 80.0},
]
SYD_SLOW = [  # a Sydney router, slow enough to also clear the LA floors
    {"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.4},
    {"hop": 5, "addresses": ["154.54.89.1"], "min_rtt_ms": 110.0},
    {"hop": 14, "addresses": [TARGET], "min_rtt_ms": 250.0},
]


def test_router_in_another_city_is_not_the_detour_hub(env):
    # Probe 50000's Sydney router used to stand in as the LA hub hop, so its slow trace
    # "passed" the LA floors and turned an impossible claim into a filed, mixed one.
    # Since the several-cities rule (below) this escalates before feasibility runs;
    # the city filter in the feasibility call stays as a second guard.
    _two_probe_measurement(env, LA_FAST_TARGET, SYD_SLOW)
    env["ptr"] = {"64.86.252.73": TATA_LA, "154.54.89.1": COGENT_SYD}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    assert [e.reason for e in result.escalations] == ["router hubs in several cities"]
    assert _rows(env, "SELECT kind FROM findings") == [("confirmed_local_transit",)]


def test_impossible_feasibility_demotes_a_router_pick(env):
    _two_probe_measurement(env, LA_FAST_TARGET, LA_FAST_TARGET)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    (esc,) = [e for e in result.escalations if "Validation Rule 2" in e.reason]
    assert esc.reason == "detour via Los Angeles physically impossible (Validation Rule 2)"
    assert "probe 65653 target_via_hub hop 12 80.0ms" in esc.detail


def test_too_fast_probe_note_lands_on_the_detour_corroboration(env):
    too_fast = [{"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.4},
                {"hop": 3, "addresses": ["154.54.1.9"], "min_rtt_ms": 20.0}]
    _two_probe_measurement(env, HOPS, too_fast)
    env["ptr"] = {"64.86.252.73": TATA_LA, "154.54.1.9": COGENT_LAX}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert [e.reason for e in result.escalations] == ["router hostname location physically impossible"]
    notes = [n for (n,) in _rows(env, "SELECT note_extra FROM corroborations")]
    assert len(notes) == 2
    assert any("hop 3 154.54.1.9" in n and "too_fast" in n for n in notes)
    assert any("hop 8 64.86.252.73" in n and "(floor 94.63ms, ok)" in n for n in notes)


def test_router_in_a_fishbowl_network_escalates_instead_of_filing(env):
    # Hostname says Tata LA, but BGP says the address is Digicel Fiji's (in the fishbowl):
    # a misnamed or spoofed PTR, never evidence of a detour on its own.
    env["ptr"] = {"64.86.252.73": TATA_LA}
    env["resolved"] = {8: (45355,)}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    assert [e.reason for e in result.escalations] == ["router hostname off-region but address in a fishbowl network"]
    assert "AS45355" in result.escalations[0].detail and "hop 8 64.86.252.73" in result.escalations[0].detail


def test_router_detour_also_corroborates_the_existing_local_transit_edge(env):
    # 221439393 (MP -> TO): the detour (#92) and the Digicel Fiji -> Digicel Tonga edge (#295)
    # are both on the same trace; only the detour used to be corroborated.
    conn = env["db"]()
    lt = store.create_finding(conn, kind=store.KIND_CONFIRMED_LOCAL_TRANSIT, source_cc="FJ", source_asn=45355,
                              target_cc="TO", target_asn=38198)
    conn.close()
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert sorted(_rows(env, "SELECT finding_id FROM corroborations")) == sorted([(result.finding_id,), (lt,)])


def test_hub_mismatch_still_corroborates_the_existing_local_transit_edge(env):
    # The edge is its own evidence on the trace; only the detour's hub is in question.
    detour = _existing_detour(env, "Sydney")
    conn = env["db"]()
    lt = store.create_finding(conn, kind=store.KIND_CONFIRMED_LOCAL_TRANSIT, source_cc="FJ", source_asn=45355,
                              target_cc="TO", target_asn=38198)
    conn.close()
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(reverify_finding_id=detour), regenerate=False)
    assert result.outcome == "escalated"
    assert _rows(env, "SELECT finding_id FROM corroborations") == [(lt,)]


def test_router_detour_never_creates_a_local_transit_finding(env):
    env["ptr"] = {"64.86.252.73": TATA_LA}
    auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert _rows(env, "SELECT kind FROM findings") == [("confirmed_detour",)]


def test_ixp_detour_leaves_the_local_transit_edge_alone(env):
    conn = env["db"]()
    store.create_finding(conn, kind=store.KIND_CONFIRMED_LOCAL_TRANSIT, source_cc="FJ", source_asn=45355,
                         target_cc="TO", target_asn=38198)
    conn.close()
    env["registry"] = {94: IxpLanEntry(ix_id=94, name="Equinix Sydney", city="Sydney", country="AU",
                                       in_fishbowl=False, prefixes=("45.127.172.0/22",))}
    env["triangulation"] = _triangulation([{"ix_id": 94, "name": "Equinix Sydney", "in_fishbowl": False,
                                            "hop": 6, "min_rtt_ms": 60.0}])
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert _rows(env, "SELECT finding_id FROM corroborations") == [(result.finding_id,)]


# --- 2026-10-21 owner decision: routers in several cities escalate ------------------------------

LA_ONLY = [{"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.4},
           {"hop": 8, "addresses": ["64.86.252.73"], "min_rtt_ms": 121.5}]
SYD_ONLY = [{"hop": 1, "addresses": ["192.168.1.1"], "min_rtt_ms": 1.4},
            {"hop": 5, "addresses": ["154.54.89.1"], "min_rtt_ms": 110.0}]


@pytest.mark.parametrize("order", ["la_first", "syd_first"])
def test_router_hubs_in_several_cities_escalate_instead_of_filing(env, order):
    # Which city got filed used to depend on probe order (code review of 0e6370a).
    hops_a, hops_b = (LA_ONLY, SYD_ONLY) if order == "la_first" else (SYD_ONLY, LA_ONLY)
    _two_probe_measurement(env, hops_a, hops_b)
    env["ptr"] = {"64.86.252.73": TATA_LA, "154.54.89.1": COGENT_SYD}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    assert [e.reason for e in result.escalations] == ["router hubs in several cities"]
    detail = result.escalations[0].detail
    assert "Los Angeles" in detail and "Sydney" in detail
    assert "hop 8 64.86.252.73" in detail and "hop 5 154.54.89.1" in detail
    assert _rows(env, "SELECT kind FROM findings") == [("confirmed_local_transit",)]


def test_routers_in_one_city_still_file_the_detour(env):
    _two_probe_measurement(env, LA_ONLY, LA_ONLY)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])


# --- 2026-10-21 owner decision (Q2): a located router needs a single BGP owner -----------------


@pytest.mark.parametrize("asns", [(), (6453, 3356)], ids=["no_owner", "two_origins"])
def test_router_with_no_single_bgp_owner_escalates_instead_of_filing(env, asns):
    # No data is inconclusive: the network guard can't clear an address BGP doesn't
    # pin to one network (RIPEstat failure, unannounced space, multiple origins).
    env["ptr"] = {"64.86.252.73": TATA_LA}
    env["resolved"] = {8: asns}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_local_transit"
    assert [e.reason for e in result.escalations] == ["router address has no single BGP owner"]
    assert "hop 8 64.86.252.73" in result.escalations[0].detail
    assert _rows(env, "SELECT kind FROM findings") == [("confirmed_local_transit",)]


# --- 2026-11-19 owner ruling (F1): Superloop's unannounced Los Angeles router --------------------

# 240073513 (NC AS45345 -> FM AS45193, 2026-11-18), probe 7018, hops 4-8 as cached in
# data/atlas/parsed. Hop 7 is Superloop's border router at 624 S Grand Ave, Los Angeles, in
# 103.200.13.0/24, which no RIS peer sees; hop 8 is the Any2West LAN in the same building.
SUPERLOOP_MSM = 240073513
SUPERLOOP_LAX = "HundredGigE0-0-1-2.921.bdr01-ipt-624sgran-lax.us.as38195.net"
SUPERLOOP_HOPS = [
    {"hop": 4, "addresses": ["125.63.12.157"], "min_rtt_ms": 24.916},
    {"hop": 5, "addresses": ["125.63.12.157"], "min_rtt_ms": 24.96},
    {"hop": 6, "addresses": ["103.200.13.67"], "min_rtt_ms": 192.596},
    {"hop": 7, "addresses": ["103.200.13.168"], "min_rtt_ms": 190.441},
    {"hop": 8, "addresses": ["206.72.210.133"], "min_rtt_ms": 236.402},
]
SUPERLOOP_PTR = {
    "125.63.12.157": "Bundle-Ether42.2001.bdr03-ipt-4edenpar-syd.au.as38195.net",
    "103.200.13.67": "Bundle-Ether42.221.bdr03-ipt-47bourke-syd.au.as38195.net",
    "103.200.13.168": SUPERLOOP_LAX,
    "206.72.210.133": "teleguam-holdings.as9246.any2ix.coresite.com",
}
SUPERLOOP_BGP = {"125.63.12.157": [38195]}  # 103.200.13.0/24 is unannounced; 206.72.210.133 is IXP LAN
ANY2WEST = IxpLanEntry(ix_id=142, name="Any2West", city="Los Angeles and Silicon Valley", country="US",
                       in_fishbowl=False, prefixes=("206.72.210.0/23",))


def test_superloop_la_router_files_the_detour_via_los_angeles(env, monkeypatch, tmp_path):
    """Owner, 2026-11-19 (F1): with 103.200.13.0/24 -> AS38195 as a prefix override, the LA
    router has a single owner, so 240073513 reads Los Angeles (#110's hub) instead of
    escalating "router address has no single BGP owner" on every NC run through Superloop."""
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc", lambda path=None: {
        45345: "NC", 18200: "NC", 9246: "GU", 139759: "FM", 45193: "FM"})
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda c, ip: SUPERLOOP_MSM)
    (env["parsed_dir"] / f"{SUPERLOOP_MSM}.json").write_text(json.dumps([{
        "measurement_id": SUPERLOOP_MSM, "probe_id": 7018, "target": "103.39.252.1", "hops": SUPERLOOP_HOPS}]))
    env["registry"] = {142: ANY2WEST}
    env["triangulation"] = {"measurement_id": SUPERLOOP_MSM, "target_asn": 45193, "probes": [{
        "probe_id": 7018,
        "as_sequence": [{"asn": a, "resolution_source": "bgp", "contiguous_with_previous": True}
                        for a in (45345, 18200, 38195, 9246, 139759, 45193)],
        "ixp_crossings": [{"hop": 8, "member_asns": [9246], "min_rtt_ms": 236.402, "ix_id": 142,
                           "name": "Any2West", "in_fishbowl": False}],
        "traceroute_upstream_asn": 139759, "ris_agrees": True, "contiguous": True,
        "ris_observation_count": 1659}]}
    env["ptr"] = SUPERLOOP_PTR
    # The real resolver (so the prefix override is what gives hop 7 its owner), BGP frozen.
    cache = IpResolutionCache(path=tmp_path / "cache.json", entries={})
    monkeypatch.setattr(traceroute_topology.IpResolutionCache, "load", lambda path: cache)
    monkeypatch.setattr(traceroute_topology, "resolve_ip_to_asns", lambda ip: SUPERLOOP_BGP.get(ip, []))
    monkeypatch.setattr(traceroute_topology, "resolve_ip_via_netixlan",
                        lambda ip: 9246 if ip == "206.72.210.133" else None)
    monkeypatch.setattr(auto_classify, "resolve_traceroute_hops", lambda hops, persist=False: (
        traceroute_topology.resolve_traceroute_hops(hops, ixp_registry_path=tmp_path / "none.json", persist=False)))
    candidate = CorridorCandidate(source_asn=45345, source_cc="NC", source_name="New Caledonia", target_asn=45193,
                                  target_cc="FM", target_name="FSM Telecom", rationale="test")

    result = auto_classify.classify_corridor(candidate, regenerate=False)

    assert "router address has no single BGP owner" not in [e.reason for e in result.escalations]
    assert result.outcome == "confirmed_detour"
    assert _rows(env, "SELECT kind, detour_hub, detour_ix_name FROM findings WHERE kind = 'confirmed_detour'") == [
        ("confirmed_detour", "Los Angeles", "Any2West")]  # the crossing names it since 2026-12-14


# --- F1 option 2 (owner, 2026-11-19): the override never files an adjacency RIS hasn't seen --------
# 211259107 (NC AS45345 -> GU AS3605, September), probe 7018, as cached in data/atlas/parsed:
# Superloop Sydney -> the unannounced LA routers -> Any2West LAN (AS3605's port) -> Guam. RIS has
# never seen AS38195 next to AS3605, and the September decision (task_plan.md, "deliberately NOT
# forced into a dataclass") kept this run out of the findings. With the override alone, the LA
# router gets an owner and the run would file NC -> AS3605 via Los Angeles; without PTRs it would
# file a candidate peering AS38195 -> AS3605. The guard keeps it inconclusive.
NC_GU_MSM = 211259107
NC_GU_HOPS = [
    {"hop": 1, "addresses": ["103.2.186.221"], "min_rtt_ms": 0.567},
    {"hop": 2, "addresses": ["202.87.128.198"], "min_rtt_ms": 0.493},
    {"hop": 3, "addresses": ["202.87.128.197"], "min_rtt_ms": 1.255},
    {"hop": 4, "addresses": ["125.63.12.157"], "min_rtt_ms": 23.841},
    {"hop": 5, "addresses": ["125.63.12.157"], "min_rtt_ms": 25.43},
    {"hop": 6, "addresses": ["103.200.13.67"], "min_rtt_ms": 172.165},
    {"hop": 7, "addresses": ["103.200.13.168"], "min_rtt_ms": 169.448},
    {"hop": 8, "addresses": ["206.72.210.236"], "min_rtt_ms": 190.584},
    {"hop": 9, "addresses": ["198.81.233.24"], "min_rtt_ms": 278.919},
    {"hop": 10, "addresses": ["202.128.5.115"], "min_rtt_ms": 300.172},
    {"hop": 11, "addresses": ["198.81.233.92"], "min_rtt_ms": 278.783},
    {"hop": 12, "addresses": ["202.128.28.33"], "min_rtt_ms": 303.115},
    {"hop": 13, "addresses": ["182.173.224.1"], "min_rtt_ms": 278.637},
]
NC_GU_BGP = {"103.2.186.221": [45345], "202.87.128.198": [18200], "202.87.128.197": [18200],
             "125.63.12.157": [38195], "198.81.233.24": [3605], "202.128.5.115": [3605],
             "198.81.233.92": [3605], "202.128.28.33": [3605], "182.173.224.1": [3605]}


def _run_nc_gu(env, monkeypatch, tmp_path, ptr, neighbours_of_3605):
    """classify_corridor over 211259107 probe 7018 with the real resolver and triangulation."""
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc", lambda path=None: {
        45345: "NC", 18200: "NC", 3605: "GU", 9246: "GU"})
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda c, ip: NC_GU_MSM)
    (env["parsed_dir"] / f"{NC_GU_MSM}.json").write_text(json.dumps([{
        "measurement_id": NC_GU_MSM, "probe_id": 7018, "target": "182.173.224.1", "hops": NC_GU_HOPS}]))
    env["ptr"] = ptr
    cache = IpResolutionCache(path=tmp_path / "cache.json", entries={})
    monkeypatch.setattr(traceroute_topology.IpResolutionCache, "load", lambda path: cache)
    monkeypatch.setattr(traceroute_topology, "resolve_ip_to_asns", lambda ip: NC_GU_BGP.get(ip, []))
    monkeypatch.setattr(traceroute_topology, "resolve_ip_via_netixlan",
                        lambda ip: 3605 if ip == "206.72.210.236" else None)
    real_resolve = traceroute_topology.resolve_traceroute_hops

    def _resolve(hops, persist=False, **kwargs):
        return real_resolve(hops, ixp_registry_path=tmp_path / "none.json", persist=False)

    monkeypatch.setattr(traceroute_topology, "resolve_traceroute_hops", _resolve)
    monkeypatch.setattr(auto_classify, "resolve_traceroute_hops", _resolve)
    fishbowl = tmp_path / "fishbowl.json"
    fishbowl.write_text(json.dumps({"3605": {"neighbors": {str(a): 10 for a in neighbours_of_3605}}}))
    monkeypatch.setattr(auto_classify, "analyze_measurement", lambda mid, asn: traceroute_topology.analyze_measurement(
        mid, asn, atlas_parsed_dir=env["parsed_dir"], fishbowl_path=fishbowl, output_dir=tmp_path / "tri"))
    candidate = CorridorCandidate(source_asn=45345, source_cc="NC", source_name="Nautile", target_asn=3605,
                                  target_cc="GU", target_name="GTA", rationale="test")
    return auto_classify.classify_corridor(candidate, regenerate=False)


_NC_GU_PTR = {"125.63.12.157": SUPERLOOP_PTR["125.63.12.157"], "103.200.13.67": SUPERLOOP_PTR["103.200.13.67"],
              "103.200.13.168": SUPERLOOP_LAX}


def test_override_bridged_step_ris_has_not_seen_files_no_detour(env, monkeypatch, tmp_path):
    result = _run_nc_gu(env, monkeypatch, tmp_path, _NC_GU_PTR, neighbours_of_3605=[9246])
    assert result.outcome == "inconclusive"
    assert _rows(env, "SELECT kind FROM findings") == []


def test_override_bridged_step_ris_has_not_seen_files_no_candidate_peering(env, monkeypatch, tmp_path):
    result = _run_nc_gu(env, monkeypatch, tmp_path, {}, neighbours_of_3605=[9246])
    assert result.outcome == "inconclusive"
    assert _rows(env, "SELECT kind FROM findings") == []


def test_override_bridged_step_ris_agrees_with_still_files(env, monkeypatch, tmp_path):
    # Control: the guard is about RIS agreement, not about overrides as such.
    result = _run_nc_gu(env, monkeypatch, tmp_path, _NC_GU_PTR, neighbours_of_3605=[38195])
    assert result.outcome == "confirmed_detour"
    assert _rows(env, "SELECT kind, detour_hub FROM findings") == [("confirmed_detour", "Los Angeles")]


# --- 2026-12-14 owner decision (#303): Any2West reads as Los Angeles --------------------------------
# The registry gives Any2West two metros, which matched no hub city, so its crossing never voted.
# #303 (TO -> NR, 251620063) goes AARNet Sydney -> unnamed routers -> Any2West -> Guam and read Sydney.


def _any2west_crossing(env):
    env["registry"] = {142: ANY2WEST}
    env["triangulation"] = _triangulation([{"ix_id": 142, "name": "Any2West", "in_fishbowl": False,
                                            "hop": 6, "min_rtt_ms": 110.0}])


def test_two_metro_any2west_crossing_files_los_angeles(env):
    _any2west_crossing(env)
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    assert _detours(env) == [("Los Angeles", "Any2West")]


def test_feasibility_check_sees_any2west_as_los_angeles(env, monkeypatch):
    """The fibre-floor check finds the hub hop by exchange city, so it needs the same reading."""
    _any2west_crossing(env)
    seen = {}
    monkeypatch.setattr(auto_classify, "_detour_feasibility",
                        lambda candidate, mid, probes, hub_city, ix_city, hops=None: seen.update(ix_city))
    auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert seen == {142: "Los Angeles"}


# --- 2026-12-26 owner decision (#52) ------------------------------------------------------------
# Frozen real trace: 257828903 (PF AS9471 -> PG AS17828 103.20.76.1, 2026-12-25). All three probes
# go Any2West LA -> HE Palo Alto / San Jose -> HE Sydney -> PNG DataCo's port on HE. Only 53098
# answers from AS17828; 30712 and 52614 used to vote Los Angeles and escalate "several cities".
PF_PG_MSM = 257828903
_PF_HEAD = [(102.281, "206.72.210.122"), (249.981, "184.104.195.167")]
PF_PG_PATHS = {
    30712: [(4, *_PF_HEAD[0]), (5, *_PF_HEAD[1]), (6, 250.177, "72.52.92.132"),
            (7, 250.232, "184.104.194.234"), (8, 286.117, "64.71.131.29")],
    52614: [(6, *_PF_HEAD[0]), (7, *_PF_HEAD[1]), (8, 250.353, "72.52.92.132"),
            (9, 250.158, "184.104.194.234"), (10, 285.683, "64.71.131.29")],
    53098: [(4, *_PF_HEAD[0]), (5, *_PF_HEAD[1]), (6, 250.651, "184.104.195.113"),
            (7, 250.947, "184.104.194.234"), (8, 285.389, "64.71.151.201"), (9, 289.279, "202.165.205.105")],
}
PF_PG_PTR = {
    "184.104.195.167": "be1.core1.pao1.he.net",
    "72.52.92.132": "be7.core1.sjc1.he.net",
    "184.104.195.113": "be45.core1.sjc1.he.net",
    "184.104.194.234": "100ge0-0-0-4.core3.syd1.he.net",
    "64.71.131.29": "png-dataco-limited.e0-7.switch1.syd1.he.net",
    "64.71.151.201": "png-dataco-limited.e0-11.switch1.syd1.he.net",
}


def test_finding_52_real_trace_corroborates_sydney(env, monkeypatch):
    monkeypatch.setattr(auto_classify, "_load_asn_to_cc", lambda path=None: {9471: "PF", 17828: "PG"})
    monkeypatch.setattr(auto_classify, "_fire_measurement", lambda c, ip: PF_PG_MSM)
    (env["parsed_dir"] / f"{PF_PG_MSM}.json").write_text(json.dumps([
        {"measurement_id": PF_PG_MSM, "probe_id": pid, "target": "103.20.76.1",
         "hops": [{"hop": h, "addresses": [a], "min_rtt_ms": rtt} for h, rtt, a in path]}
        for pid, path in PF_PG_PATHS.items()]))
    env["registry"] = {142: ANY2WEST}
    env["triangulation"] = {"measurement_id": PF_PG_MSM, "target_asn": 17828, "probes": [{
        "probe_id": pid,
        "as_sequence": [{"asn": a, "resolution_source": "bgp", "contiguous_with_previous": True}
                        for a in ((6939, 17828) if pid == 53098 else (6939,))],
        "ixp_crossings": [{"hop": path[0][0], "member_asns": [6939], "min_rtt_ms": path[0][1], "ix_id": 142,
                           "name": "Any2West", "in_fishbowl": False}],
        "traceroute_upstream_asn": 6939, "ris_agrees": True, "contiguous": True,
        "ris_observation_count": 1223} for pid, path in PF_PG_PATHS.items()]}
    env["resolved"] = {hop: (6939,) for hop in range(5, 11)}
    env["ptr"] = PF_PG_PTR
    conn = env["db"]()
    fid = store.create_finding(conn, kind=store.KIND_CONFIRMED_DETOUR, source_cc="PF", source_asn=9471,
                               target_cc="PG", target_asn=17828, detour_hub="Sydney",
                               detour_ix_name="AS6939 (Hurricane Electric) -- international transit")
    conn.close()
    candidate = CorridorCandidate(source_asn=9471, source_cc="PF", source_name="ONATi", target_asn=17828,
                                  target_cc="PG", target_name="DataCo", rationale="test", reverify_finding_id=fid)

    result = auto_classify.classify_corridor(candidate, regenerate=False)

    assert (result.outcome, result.finding_id, result.escalations) == ("confirmed_detour", fid, [])


# --- 2026-12-26 owner decision: a probe with a crossing DNS can't place is held and flagged -------

SISCC_REASON = "exchange crossing beside an unplaced router (Equinix Sydney, 103.142.98.129)"


def _unplaced(hop=6, city="Sydney"):
    return [{"hop": hop, "ix_id": 94, "name": "Equinix Sydney", "city": city,
             "routers": [{"address": "103.142.98.129", "name": "as45891.siscc.com.sb", "cause": "no city in name"}]}]


def test_probe_with_an_unplaced_crossing_files_nothing_and_is_flagged(env):
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=12)  # past the Tata LA router
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "escalated"
    (esc,) = result.escalations
    assert (esc.reason, esc.once_while_open) == (SISCC_REASON, True)
    assert "probe 65653 hop 12" in esc.detail and "no city in name" in esc.detail
    assert _rows(env, "SELECT id FROM findings") == []


def test_a_clean_probe_still_counts_beside_a_held_one(env):
    _two_probe_measurement(env, HOPS, HOPS)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=12)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert [e.reason for e in result.escalations] == [SISCC_REASON]
    assert len(_rows(env, "SELECT id FROM corroborations")) == 1


@pytest.mark.parametrize("unplaced", [_unplaced(hop=6), _unplaced(city="Somewhere")],
                         ids=["a_later_crossing_counts", "not_a_hub_city"])
def test_probe_is_not_held_when_nothing_rests_on_the_unplaced_crossing(env, unplaced):
    _sydney_ixp(env, hop=10, rtt=130.0)  # a counted crossing after hop 6 sets the last city anyway
    env["triangulation"]["probes"][0]["unplaced_crossings"] = unplaced
    if unplaced[0]["city"] == "Somewhere":
        unplaced[0]["hop"] = 12
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])


def test_unplaced_crossing_is_not_a_dead_end_worth_retrying():
    probe = {"probe_id": 1, "as_sequence": [], "ixp_crossings": [], "unplaced_crossings": _unplaced()}
    assert auto_classify._is_decisive(probe, 38198) is True


def test_the_same_flag_is_not_appended_while_its_entry_is_open(tmp_path):
    path = tmp_path / "escalations.md"
    flag = auto_classify._Escalation(
        candidate=_candidate(), measurement_id=MSM, reason=SISCC_REASON, detail="x", once_while_open=True)
    auto_classify._write_escalations([flag], path)
    auto_classify._write_escalations([flag], path)
    assert path.read_text().count(SISCC_REASON) == 1
    path.write_text(path.read_text().replace("- flagged:", "- resolved: done\n- flagged:"))
    auto_classify._write_escalations([flag], path)
    assert path.read_text().count(SISCC_REASON) == 2


def test_a_later_crossing_without_a_hub_city_does_not_release_the_hold(env):
    # It sets no city, so the unplaced crossing before it is still what the run would rest on.
    env["registry"] = {7: IxpLanEntry(ix_id=7, name="Elsewhere IX", city="Nowhere", country="XX",
                                      in_fishbowl=False, prefixes=("198.51.100.0/24",))}
    env["triangulation"] = _triangulation([{"ix_id": 7, "name": "Elsewhere IX", "in_fishbowl": False,
                                            "hop": 10, "min_rtt_ms": 130.0}])
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=6)
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert [e.reason for e in result.escalations] == [SISCC_REASON]
    assert _rows(env, "SELECT id FROM findings") == []


# A probe is held only when counting the unplaced crossing would change its last city. 218707446 (#51)
# crossed Equinix Sydney cleanly at hop 14, then answered beside an unnamed router at hop 15.

def test_an_earlier_counted_crossing_in_the_same_city_leaves_nothing_to_hold(env):
    _sydney_ixp(env, hop=6)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=7)
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])


def test_an_earlier_counted_crossing_in_another_city_is_held(env):
    _sydney_ixp(env, hop=6)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = [{**_unplaced(hop=7)[0], "city": "Tokyo"}]
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert [e.reason for e in result.escalations] == [SISCC_REASON]
    assert _rows(env, "SELECT id FROM findings") == []


@pytest.mark.parametrize("city, held", [("Los Angeles", False), ("Sydney", True)])
def test_a_named_router_on_a_trace_that_reaches_the_target_can_settle_it(env, city, held):
    env["triangulation"]["probes"][0]["unplaced_crossings"] = [{**_unplaced(hop=12)[0], "city": city}]
    env["ptr"] = {"64.86.252.73": TATA_LA}  # hop 8, Los Angeles
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome == "escalated") is held
    assert [e.reason for e in result.escalations] == ([SISCC_REASON] if held else [])


# --- code review, 2026-12-26: a held probe still says the path left the region -------------------

def _held_left_and(env, hops_b, *, b_asns=None):
    """Probe 65653 is held: Tata LA at hop 8, then an unplaced Tokyo crossing. Probe 50000 runs `hops_b`."""
    _two_probe_measurement(env, HOPS, hops_b)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = [{**_unplaced(hop=12)[0], "city": "Tokyo"}]
    env["ptr"] = {"64.86.252.73": TATA_LA, "154.54.89.1": COGENT_SYD}


def test_clean_probe_via_a_third_city_is_a_disagreement_not_a_detour(env):
    _held_left_and(env, SYD_SLOW)
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "escalated"
    assert "detour hubs in several cities" in [e.reason for e in result.escalations]
    assert _rows(env, "SELECT id FROM findings") == []


def test_clean_probe_without_off_region_evidence_files_no_local_transit(env):
    _held_left_and(env, [h for h in HOPS if h["hop"] != 8])
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "escalated"
    assert _rows(env, "SELECT id FROM findings") == []


def test_clean_probe_agreeing_with_a_possible_city_still_files(env):
    _held_left_and(env, HOPS)
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == "confirmed_detour"
    assert [hub for hub, _ in _detours(env)] == ["Los Angeles"]


@pytest.mark.parametrize("router_city_differs, outcome", [(True, "confirmed_local_transit"), (False, "escalated")])
def test_short_probe_is_held_only_if_the_crossing_could_have_voted(env, router_city_differs, outcome):
    # Short of the target, a later router elsewhere makes it abstain either way (#52).
    _stop_short_of_the_target(env)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=6)
    env["ptr"] = {"64.86.252.73": TATA_LA if router_city_differs else COGENT_SYD}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert result.outcome == outcome


def test_an_unplaced_crossing_in_a_city_without_coordinates_is_a_dead_end():
    probe = {"probe_id": 1, "as_sequence": [], "ixp_crossings": [], "unplaced_crossings": _unplaced(city="Nowhere")}
    assert auto_classify._is_decisive(probe, 38198) is False


def test_each_unplaced_router_has_its_own_flag(env):
    crossing = _unplaced(hop=12)[0]
    crossing["routers"] = crossing["routers"] + [{"address": "198.51.100.9", "name": None, "cause": "lookup failed"}]
    env["triangulation"]["probes"][0]["unplaced_crossings"] = [crossing]
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    first, second = result.escalations
    assert first.reason == SISCC_REASON and "LOCATED_ROUTERS" in first.detail
    assert "198.51.100.9" in second.reason and "once DNS answers" in second.detail


def test_a_later_counted_crossing_in_another_city_decides(env):
    _sydney_ixp(env, hop=10, rtt=130.0)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = [{**_unplaced(hop=6)[0], "city": "Tokyo"}]
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])


def test_an_earlier_named_router_does_not_override_a_later_counted_crossing(env):
    _sydney_ixp(env, hop=10, rtt=130.0)
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=12)  # Sydney, like hop 10
    env["ptr"] = {"64.86.252.73": TATA_LA}  # hop 8
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])


def test_a_named_router_does_not_settle_an_override_bridged_probe(env):
    env["triangulation"]["probes"][0]["override_step_unconfirmed"] = True
    env["triangulation"]["probes"][0]["unplaced_crossings"] = _unplaced(hop=6)
    env["ptr"] = {"64.86.252.73": TATA_LA}
    result = auto_classify.classify_corridor(_candidate(), regenerate=False)
    assert [e.reason for e in result.escalations] == [SISCC_REASON]


# --- owner, 2026-12-26: a failed lookup in the router-name rule is flagged; results don't change -----
# 134.159.92.30 (Telstra, ping-confirmed Sydney) never answers reverse DNS; it sits after the named hub
# in many runs, so the run may have gone further than the city read.

LATE = "134.159.92.30"
LATE_HOPS = [*HOPS[:-1], {"hop": 17, "addresses": [LATE], "min_rtt_ms": 210.0}, HOPS[-1]]
UNREAD = f"reverse DNS lookup failed on a router that could be the hub ({LATE})"


def _written(env, monkeypatch, hops, fails):
    """classify_corridor over `hops`; the result and every escalation written."""
    monkeypatch.delitem(auto_classify.LOCATED_ROUTERS, LATE, raising=False)  # placed since; these need it unplaced
    (env["parsed_dir"] / f"{MSM}.json").write_text(json.dumps(
        [{"measurement_id": MSM, "probe_id": 65653, "target": "202.43.12.1", "hops": hops}]))
    env["ptr"] = {"64.86.252.73": TATA_LA}
    env["ptr_fails"] = set(fails)
    written = []
    monkeypatch.setattr(auto_classify, "_write_escalations", written.extend)
    return auto_classify.classify_corridor(_candidate(), regenerate=False), written


def test_failed_lookup_after_the_hub_is_flagged_and_the_result_stands(env, monkeypatch):
    env["resolved"][17] = (4637,)
    result, written = _written(env, monkeypatch, LATE_HOPS, {LATE})
    assert (result.outcome, result.escalations) == ("confirmed_detour", [])
    (flag,) = written
    assert (flag.reason, flag.once_while_open, flag.any_corridor) == (UNREAD, True, True)
    assert "probe 65653 hop 17" in flag.detail


@pytest.mark.parametrize("fails, owner", [
    ({"103.57.234.108"}, ()),  # hop 4, before the Tata LA hub at hop 8
    ({LATE}, (45355,)),  # an in-region network's router couldn't be an outside hub
], ids=["before_the_hub", "in_region_owner"])
def test_failed_lookup_that_could_not_change_the_hub_is_not_flagged(env, monkeypatch, fails, owner):
    env["resolved"][17] = owner
    result, written = _written(env, monkeypatch, LATE_HOPS, fails)
    assert (result.outcome, written) == ("confirmed_detour", [])


def test_failed_lookup_leaves_the_outcome_of_a_run_with_no_hub(env, monkeypatch):
    env["resolved"][17] = (4637,)
    result, written = _written(env, monkeypatch, [h for h in LATE_HOPS if h["hop"] != 8], {LATE})
    assert result.outcome == "confirmed_local_transit"  # as without the failure
    assert [f.reason for f in written] == [UNREAD]


@pytest.mark.parametrize("address, ixp", [
    ("202.158.204.194", None),  # already in LOCATED_ROUTERS (Suva): the name is never read for it
    ("103.25.228.12", {"ix_id": 1, "name": "VIX.VU", "in_fishbowl": True}),  # in-region exchange LAN, no ASN
], ids=["already_placed", "in_region_exchange_lan"])
def test_failed_lookup_on_an_address_already_known_is_not_flagged(env, monkeypatch, address, ixp):
    env["ixp"] = {17: ixp}
    hops = [*HOPS[:-1], {"hop": 17, "addresses": [address], "min_rtt_ms": 210.0}, HOPS[-1]]
    result, written = _written(env, monkeypatch, hops, {address})
    assert (result.outcome, written) == ("confirmed_detour", [])


def test_widespread_lookup_failures_raise_one_flag(env, monkeypatch):
    hops = [HOPS[0], *({"hop": n, "addresses": [f"8.8.8.{n}"], "min_rtt_ms": 200.0} for n in range(2, 10))]
    env["resolved"] = {n: (64500,) for n in range(2, 10)}
    _, written = _written(env, monkeypatch, hops, {f"8.8.8.{n}" for n in range(2, 10)})
    (flag,) = written
    assert flag.reason == "reverse DNS lookups failing widely" and "8 addresses" in flag.detail


def test_an_address_flag_is_one_entry_across_corridors(tmp_path):
    path = tmp_path / "escalations.md"
    other = CorridorCandidate(source_asn=9471, source_cc="PF", source_name="ONATi", target_asn=17828,
                              target_cc="PG", target_name="DataCo", rationale="test")
    for candidate in (_candidate(), other):
        auto_classify._write_escalations([auto_classify._Escalation(
            candidate=candidate, measurement_id=MSM, reason=UNREAD, detail="x",
            once_while_open=True, any_corridor=True)], path)
    assert path.read_text().count(UNREAD) == 1
