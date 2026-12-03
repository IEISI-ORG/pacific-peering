"""Stops around the Pacific rim on each confirmed detour (analysis/detour_stops.py), on real saved traces."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from pacific_peering.analysis import detour_stops as ds
from pacific_peering.analysis import router_store
from pacific_peering.analysis.ixp_lan_registry import TBA, IxpLanEntry

FX = json.loads((Path(__file__).parent / "fixtures" / "detour_stops_traces.json").read_text())
IN_REGION = frozenset({3605, 7131, 9246, 9471, 10131, 17456, 17480, 17993, 18200, 139759, 150321, 152735})
IXPS = {
    94: IxpLanEntry(94, "Equinix Sydney", "Sydney", "AU", False, ("45.127.172.0/22",)),
    95: IxpLanEntry(95, "JPNAP Tokyo", "Tokyo", "JP", False, ("210.173.176.0/23",)),
    142: IxpLanEntry(142, "Any2West", "Los Angeles and Silicon Valley", "US", False, ("206.72.210.0/23",)),
    2301: IxpLanEntry(2301, "MARIIX", "Hagatna", "GU", True, ("103.115.193.0/24",)),
    4262: IxpLanEntry(4262, "EdgeIX - Auckland", "Auckland", "NZ", False, ("103.136.102.0/24",)),
    9999: IxpLanEntry(9999, "New exchange", "Tokyo", "JP", TBA, ("198.32.1.0/24",)),
}
# Routers on the fixture traces placed by ping on 2026-12-03
PINGED = {
    "134.159.124.222": "Sydney",
    "202.47.216.253": "Tokyo",
    "210.57.122.96": "Tokyo",
}
US, SYD, TYO = ds.US_WEST, "Sydney", "Tokyo"


def _places(names=None, owners=None, pinged=None) -> ds.Places:
    return ds.Places(
        names=FX["names"] if names is None else names,
        owners=FX["owners"] if owners is None else owners,
        in_region_asns=IN_REGION, ixps=IXPS,
        pinged=PINGED if pinged is None else pinged,
    )


def _paths(key, places=None):
    d = FX["traces"][key]
    return [ds.trace_path(t, d["source_cc"], places or _places()) for t in d["traces"]]


# --- real traces ---------------------------------------------------------------


def test_pohnpei_to_samoa_makes_four_stops_with_the_pinged_tokyo_routers():
    best = ds.vote(_paths("fm_ws_163"))
    assert best.stops == (TYO, SYD, US, SYD)
    assert best.reached


def test_without_the_pinged_table_the_same_run_shows_three():
    assert ds.vote(_paths("fm_ws_163", _places(pinged={}))).stops == (SYD, US, SYD)


def test_french_polynesia_to_cook_islands_makes_two_and_reaches_the_target():
    best = ds.vote(_paths("pf_ck"))
    assert best.stops == (US, SYD)
    assert best.reached


def test_a_trace_that_ended_early_is_not_reached():
    best = ds.vote(_paths("early_end"))
    assert best.stops == (US, SYD)
    assert not best.reached
    assert best.cities == ("Los Angeles/San Francisco/Portland", SYD)


def test_honolulu_is_shown_but_not_counted():
    best = ds.vote(_paths("honolulu"))
    assert best.stops == (US, SYD)
    assert best.cities == ("(Honolulu)", "Los Angeles/San Jose", SYD)


def test_two_probes_that_stayed_in_the_region_outvote_one_through_tokyo():
    # #272's run 231073205
    paths = _paths("gu_split_272")
    assert sorted(p.stops for p in paths) == [(), (), (TYO,)]
    assert ds.vote(paths).stops == ()


# --- rules, one at a time ------------------------------------------------------

_NAMES = {
    "8.0.0.1": "core1.lax1.he.net", "8.0.0.2": "core3.syd1.he.net", "8.0.0.3": "core2.hnl1.he.net",
    "8.0.0.4": "core1.sjc1.he.net", "8.0.0.5": "core3.syd1.he.net", "8.0.0.6": "core3.syd1.he.net",
}
_OWN = {"8.0.0.1": 6939, "8.0.0.2": 6939, "8.0.0.3": 6939, "8.0.0.4": 6939, "8.0.0.5": 9246}  # .6 unknown


def _run(*hops, target="9.9.9.9", cc="FJ", pinged=None, names=None, owners=None):
    trace = {"probe_id": 1, "target": target, "hops": [
        {"hop": i, "addresses": [a] if isinstance(a, str) else a, "min_rtt_ms": r} for i, (a, r) in enumerate(hops, 1)]}
    return ds.trace_path(trace, cc, _places(names or _NAMES, owners or _OWN, pinged or {}))


def test_a_hop_with_two_addresses_is_skipped():
    assert _run((["8.0.0.1", "8.0.0.2"], 300.0), ("8.0.0.2", 310.0)).stops == (SYD,)


def test_a_hop_without_a_reply_time_is_skipped():
    assert _run(("8.0.0.1", None), ("8.0.0.2", 310.0)).stops == (SYD,)


def test_the_target_itself_is_never_a_stop():
    p = _run(("8.0.0.1", 200.0), ("8.0.0.2", 310.0), target="8.0.0.2")
    assert p.stops == (US,) and p.reached


def test_a_name_on_an_in_region_network_is_not_a_stop():
    assert _run(("8.0.0.5", 300.0)).stops == ()


def test_a_name_on_an_address_with_no_known_owner_is_not_a_stop():
    assert _run(("8.0.0.6", 300.0)).stops == ()


def test_a_reply_faster_than_fibre_allows_is_not_a_stop():
    assert _run(("8.0.0.1", 12.0), ("8.0.0.2", 310.0)).stops == (SYD,)


def test_coming_back_to_a_stop_counts_again_and_neighbours_merge():
    p = _run(("8.0.0.2", 60.0), ("8.0.0.1", 200.0), ("8.0.0.4", 210.0), ("8.0.0.2", 350.0))
    assert p.stops == (SYD, US, SYD)
    assert p.cities == (SYD, "Los Angeles/San Jose", SYD)


def test_honolulu_between_two_us_routers_leaves_one_us_stop():
    assert _run(("8.0.0.1", 200.0), ("8.0.0.3", 250.0), ("8.0.0.4", 300.0)).stops == (US,)


def test_exchange_addresses():
    names = {"45.127.172.9": "core1.lax1.he.net", "103.115.193.9": "core3.syd1.he.net"}
    own = {"45.127.172.9": 6939, "103.115.193.9": 6939}
    assert _run(("45.127.172.9", 300.0), names=names, owners=own).stops == (SYD,)  # the exchange beats the name
    assert _run(("103.115.193.9", 300.0), names=names, owners=own).stops == ()  # in-region exchange
    assert _run(("206.72.210.5", 300.0)).stops == (US,)  # Any2West
    assert _run(("206.72.210.5", 300.0)).cities == ("Los Angeles and Silicon Valley",)
    assert _run(("198.32.1.5", 300.0)).stops == ()  # the owner hasn't classified it yet


def test_a_city_without_coordinates_is_skipped_and_logged_once(caplog):
    caplog.set_level("INFO")
    assert _run(("103.136.102.5", 300.0), ("103.136.102.5", 301.0), ("8.0.0.2", 310.0)).stops == (SYD,)
    assert caplog.text.count("Auckland") == 1


def test_a_pinged_router_beats_its_name_and_still_needs_an_outside_owner():
    pinged = {"8.0.0.2": "Tokyo", "8.0.0.5": "Tokyo"}
    assert _run(("8.0.0.2", 310.0), pinged=pinged).stops == (TYO,)
    assert _run(("8.0.0.5", 310.0), pinged=pinged).stops == ()


def test_the_bay_area_is_not_named_beside_one_of_its_cities():
    bay = {"8.0.0.3": "San Francisco Bay Area"}
    alone = _run(("8.0.0.3", 300.0), pinged=bay, owners={"8.0.0.3": 174})
    assert alone.cities == ("San Francisco Bay Area",)
    both = {"8.0.0.3": "San Francisco Bay Area", "8.0.0.4": "San Jose", "8.0.0.6": "Portland"}
    owners = dict.fromkeys(both, 174)
    p = _run(*((a, 300.0) for a in both), pinged=both, owners=owners)
    assert p.stops == (US,) and p.cities == ("San Jose/Portland",)


def test_an_older_trace_without_a_target_is_not_reached():
    p = _run(("8.0.0.1", 200.0), target=None)
    assert p.stops == (US,) and not p.reached


def test_private_and_ipv6_addresses_are_ignored():
    assert _run(("192.168.1.1", 300.0), ("2001:db8::1", 300.0), ("not an address", 1.0)).stops == ()


# --- the vote ------------------------------------------------------------------


def _p(*stops, reached=True):
    return ds.TracePath(tuple(stops), tuple(stops), tuple((0.0, 0.0) for _ in stops), reached)


def test_vote():
    assert ds.vote([_p(SYD), _p(US, SYD), _p(US, SYD)]).stops == (US, SYD)
    assert ds.vote([_p(SYD), _p(US, SYD)]).stops == (SYD,)  # a tie goes to fewer stops
    assert ds.vote([_p(), _p(SYD)]).stops == ()
    assert ds.vote([_p(reached=False), _p(SYD)]).stops == (SYD,)  # ended early with nothing: no vote
    assert ds.vote([_p(reached=False)]) is None
    assert ds.vote([]) is None


def test_reached_if_any_probe_with_the_winning_path_reached():
    assert ds.vote([_p(US, SYD, reached=False), _p(US, SYD)]).reached
    assert not ds.vote([_p(US, SYD, reached=False), _p(US, SYD, reached=False), _p(SYD)]).reached


# --- records -------------------------------------------------------------------

_T = {m: datetime(2026, 11, d, 15, tzinfo=timezone.utc) for m, d in ((10, 1), (20, 12), (30, 20))}


def _record(runs, corr=None, attempts=()):
    """`runs` is {measurement id: paths}; corroborations are dated like the runs unless given."""
    corr = corr or [(m, _T[m].isoformat()) for m in runs]
    return ds.build_record(
        ds.DetourKey(7, "FM", "WS", 150321, "Sydney"), corr, list(attempts),
        paths_of=lambda m: runs.get(m), run_time=lambda m: _T.get(m),
    )


def test_the_latest_run_with_a_stop_is_used():
    r = _record({10: [_p(US, SYD)], 20: [_p(SYD)], 30: [_p(reached=False)]})
    assert (r.measurement_id, r.stops, r.run_at) == (20, ("Sydney",), _T[20].isoformat())


def test_a_run_that_was_never_parsed_is_passed_over():
    assert _record({10: [_p(SYD)], 30: None}).measurement_id == 10


def test_no_placed_stop_leaves_no_stops_but_keeps_the_date():
    # #54 and #121: last supported in September, so the reason to give is their age
    r = _record({10: [_p(reached=False)], 20: None})
    assert r.measurement_id is None and r.stops == () and r.run_at == _T[20].isoformat()


def test_no_stops_winning_the_vote_leaves_no_stops():
    assert _record({10: [_p(), _p(), _p(TYO)]}).stops == ()


def test_every_long_run_is_dated():
    r = _record({10: [_p(SYD, US, SYD)], 20: [_p(US, SYD)], 30: [_p(TYO, SYD, US, SYD)]})
    assert r.long_runs == (_T[10].isoformat(), _T[30].isoformat())


def test_a_run_without_a_raw_file_uses_the_corroboration_date():
    r = ds.build_record(ds.DetourKey(7, "FM", "WS", 1, "Sydney"), [(99, "2026-11-05T10:00:00+00:00")], [],
                        paths_of=lambda m: [_p(SYD)], run_time=lambda m: None)
    assert r.run_at == "2026-11-05T10:00:00+00:00"


@pytest.mark.parametrize("outcome", ["confirmed_local_transit", "candidate_peering"])
def test_a_newer_local_retest_contradicts(outcome):
    r = _record({20: [_p(US, SYD)]}, attempts=[("2026-11-25T15:00:00+00:00", outcome)])
    assert r.contradicted_at == "2026-11-25T15:00:00+00:00"


def test_a_later_supporting_run_clears_it():
    r = _record({20: [_p(US, SYD)], 30: [_p(US, SYD)]}, attempts=[("2026-11-15T15:00:00+00:00", "confirmed_local_transit")])
    assert r.contradicted_at is None


@pytest.mark.parametrize("outcome", ["inconclusive", "escalated", "lost", "no_vantage", "confirmed_detour", "error"])
def test_other_outcomes_do_not_contradict(outcome):
    assert _record({20: [_p(US, SYD)]}, attempts=[("2026-11-25T15:00:00+00:00", outcome)]).contradicted_at is None


def test_distances_follow_the_stops_and_skip_detours_within_one_economy():
    sydney = ds.TracePath((SYD,), (SYD,), ((-33.8688, 151.2093),), True)
    r = _record({20: [sydney]})
    assert 4000 < r.direct_km < 4100
    assert 8900 < r.path_km < 9000  # about 4,590 km to Sydney and 4,340 on to Apia
    within = ds.build_record(ds.DetourKey(8, "FJ", "FJ", 1, "Sydney"), [(20, _T[20].isoformat())], [],
                             paths_of=lambda m: [sydney], run_time=_T.get)
    assert within.direct_km is None and within.path_km is None


def test_last_stop_differs_from_the_hub_label():
    assert ds.hub_differs("Sydney", (US, TYO))
    assert not ds.hub_differs("San Jose", (SYD, US))  # a US city label and a US west coast stop agree
    assert not ds.hub_differs("Sydney", ())


def test_the_fibre_floor_allows_for_a_spread_out_economy():
    # French Polynesia spans 1,000 km and more, so a probe can be nearer than its centre. A reply just under the floor
    # from the centre still counts there.
    from pacific_peering.analysis.feasibility import great_circle_km, min_feasible_rtt_ms
    from pacific_peering.discovery.economy_coordinates import ECONOMY_LATLON, ECONOMY_SPREAD_KM, EXTERNAL_HUB_LATLON

    cc = max(ECONOMY_SPREAD_KM, key=lambda c: ECONOMY_SPREAD_KM[c])
    km = great_circle_km(*ECONOMY_LATLON[cc], *EXTERNAL_HUB_LATLON["Sydney"])
    assert _run(("8.0.0.2", min_feasible_rtt_ms(km - ECONOMY_SPREAD_KM[cc] / 2)), cc=cc).stops == (SYD,)
    assert _run(("8.0.0.2", min_feasible_rtt_ms(km - ECONOMY_SPREAD_KM[cc] - 200)), cc=cc).stops == ()


def test_any2west_uses_the_nearer_of_its_two_cities():
    from pacific_peering.analysis.feasibility import great_circle_km, min_feasible_rtt_ms
    from pacific_peering.discovery.economy_coordinates import ECONOMY_LATLON, ECONOMY_SPREAD_KM, EXTERNAL_HUB_LATLON

    floors = sorted(min_feasible_rtt_ms(great_circle_km(*ECONOMY_LATLON["GU"], *EXTERNAL_HUB_LATLON[c])
                                        - ECONOMY_SPREAD_KM.get("GU", 0.0)) for c in ("Los Angeles", "San Jose"))
    assert floors[1] - floors[0] > 1
    assert _run(("206.72.210.5", sum(floors) / 2), cc="GU").stops == (US,)


def test_runs_are_ordered_by_measurement_not_by_when_they_were_recorded():
    runs = {10: [_p(US, SYD)], 20: [_p(SYD)]}
    r = _record(runs, corr=[(10, "2026-12-01T00:00:00+00:00"), (20, "2026-11-12T15:00:00+00:00")])
    assert r.measurement_id == 20


def test_a_retest_older_than_the_latest_support_does_not_contradict_an_older_chosen_run():
    # run 30 supports the detour but placed no router, so run 10 is the one shown; the retest in between is outdated
    r = _record({10: [_p(US, SYD)], 30: [_p(reached=False)]},
                attempts=[("2026-11-10T15:00:00+00:00", "confirmed_local_transit")])
    assert r.measurement_id == 10 and r.contradicted_at is None


def test_distance_goes_through_every_stop():
    points = ((35.68, 139.65), (-33.87, 151.21))
    two = _record({20: [ds.TracePath((TYO, SYD), (TYO, SYD), points, True)]}).path_km
    one = _record({20: [ds.TracePath((TYO,), (TYO,), points[:1], True)]}).path_km
    assert two > one + 3000


# --- the whole refresh, on a small copy of the project's files -------------------


@pytest.fixture
def project(tmp_path, monkeypatch):
    """Run 247753999 filed as a public detour and 241332959 as one held in quarantine, with real names and owners."""
    import sqlite3

    from pacific_peering.analysis import ptr_lookup, store

    db = tmp_path / "findings.db"

    def connect():
        conn = sqlite3.connect(db)
        conn.row_factory = sqlite3.Row
        return conn

    conn = connect()
    conn.executescript(store._SCHEMA)
    ids = {}
    for key, mid, cc, to, asn in (("fm_ws_163", 247753999, "FM", "WS", 150321), ("pf_ck", 241332959, "PF", "CK", 10131)):
        ids[key] = store.create_finding(
            conn, kind=store.KIND_CONFIRMED_DETOUR, source_cc=cc, source_asn=None, source_name=None, target_cc=to,
            target_asn=asn, target_name="x", detour_ix_name="y", detour_hub="Tokyo")
        conn.execute(
            "INSERT INTO corroborations (finding_id, measurement_id, vantage_point_cc, created_at) VALUES (?, ?, ?, ?)",
            (ids[key], mid, cc, "2026-12-03T01:30:00+00:00"))
        (tmp_path / "parsed").mkdir(exist_ok=True)
        (tmp_path / "parsed" / f"{mid}.json").write_text(json.dumps(FX["traces"][key]["traces"]))
    for i, (address, city) in enumerate(PINGED.items()):
        router_store.add(conn, router_store.RouterLocation(
            address, 4637, None, "confirmed", city, (), 24, 24, (i,), "2026-12-03T06:00:00+00:00"))
    conn.commit()
    conn.close()
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "247753999.json").write_text('[{"timestamp": 1796261018}, {"timestamp": 1796261100}]')
    (tmp_path / "ptr.json").write_text('{"192.0.2.1": {"name": "kept.example", "checked": "2020-01-01"}}')
    (tmp_path / "owners.json").write_text(json.dumps({a: {"asn": n} for a, n in FX["owners"].items()}))
    (tmp_path / "registry.json").write_text(json.dumps({"XX": {"asns": sorted(IN_REGION)}}))
    monkeypatch.setattr(store, "connect", connect)
    monkeypatch.setattr(store, "is_quarantined", lambda f: f.id == ids["pf_ck"])
    for name, value in {"PARSED_DIR": "parsed", "RAW_DIR": "raw", "PTR_CACHE_PATH": "ptr.json",
                        "OWNER_CACHE_PATH": "owners.json", "ASN_REGISTRY_PATH": "registry.json"}.items():
        monkeypatch.setattr(ds, name, tmp_path / value)
    monkeypatch.setattr(ds, "load_ixp_lan_registry", lambda: IXPS)
    monkeypatch.setattr(ds, "unbound_lookup", lambda: FX["names"].get)
    monkeypatch.setattr(ptr_lookup, "_SHARED_LIMITER", type("Free", (), {"acquire": lambda self: None})())
    return tmp_path


_NOW = datetime(2026, 12, 3, 6, tzinfo=timezone.utc)


def test_refresh_counts_the_public_detours_and_keeps_the_name_cache(project, caplog):
    caplog.set_level("INFO")
    payload = json.loads(ds.refresh(_NOW, project / "stops.json").read_text())
    assert payload["built_at"] == _NOW.isoformat()
    (r,) = payload["records"]  # the quarantined one is left out
    assert (r["target_asn"], r["stops"], r["reached"]) == (150321, [TYO, SYD, US, SYD], True)
    assert r["run_at"] == datetime.fromtimestamp(1796261018, timezone.utc).isoformat()
    cache = json.loads((project / "ptr.json").read_text())
    assert "192.0.2.1" in cache and len(cache) > 10
    assert "owner to review): #1" in caplog.text  # filed via Tokyo, last stop Sydney
    assert not list(project.glob(".*.tmp"))


def test_refresh_needs_an_owner_outside_the_region(project):
    everyone = sorted(set(FX["owners"].values()) - {None})
    (project / "registry.json").write_text(json.dumps({"XX": {"asns": everyone}}))
    (r,) = json.loads(ds.refresh(_NOW, project / "stops.json").read_text())["records"]
    assert US not in r["stops"]


def test_a_name_server_outage_keeps_the_last_good_count(project, monkeypatch):
    """Names that can't be looked up aren't "no name": counting without them would quietly lose stops."""
    from pacific_peering.analysis.ptr_lookup import PtrLookupFailed

    def down(address):
        raise PtrLookupFailed(address)

    (project / "stops.json").write_text("last good")
    monkeypatch.setattr(ds, "unbound_lookup", lambda: down)
    with pytest.raises(RuntimeError, match="router names"):
        ds.refresh(_NOW, project / "stops.json")
    assert (project / "stops.json").read_text() == "last good"


def test_an_outage_with_the_names_already_cached_is_harmless(project, monkeypatch):
    from pacific_peering.analysis.ptr_lookup import PtrLookupFailed

    def down(address):
        raise PtrLookupFailed(address)

    old = {a: {"name": n, "checked": "2020-01-01"} for a, n in FX["names"].items()}  # all due for a new lookup
    (project / "ptr.json").write_text(json.dumps(old))
    monkeypatch.setattr(ds, "unbound_lookup", lambda: down)
    (r,) = json.loads(ds.refresh(_NOW, project / "stops.json").read_text())["records"]
    assert r["stops"] == [TYO, SYD, US, SYD]
