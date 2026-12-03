"""Pinging new routers and filing what comes back (atlas/router_locations.py), with the Atlas calls replaced."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import replace
from datetime import datetime, timezone

import pytest
import requests

from pacific_peering.analysis import detour_stops, router_sightings, store
from pacific_peering.analysis import router_store as rs
from pacific_peering.analysis.feasibility import great_circle_km
from pacific_peering.atlas import router_locations as rl

PROBES = {"Los Angeles": [(6598, 20473), (6989, 16552)], "Sydney": [(7323, 4826), (7766, 63956)]}
for _i, _label in enumerate(sorted({g.label for g in rl.CITY_GROUPS.values()} - set(PROBES))):
    PROBES[_label] = [(100 + 2 * _i, 1), (101 + 2 * _i, 2)]
ALL_PROBES = [probe for probes in PROBES.values() for probe, _ in probes]
TARGETS = [rl.Target("62.115.162.135", 1299, "telstra-ic-357282.ip.twelve99-cust.net"), rl.Target("8.0.0.2", None, None)]


@pytest.fixture
def conn() -> sqlite3.Connection:
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.executescript(store._SCHEMA)
    return c


def _result(probe: int, *rtts: float, timestamp: int = 1796275200) -> dict:
    return {"prb_id": probe, "timestamp": timestamp, "result": [{"rtt": r} for r in rtts] or [{"x": "*"}]}


def _all(rtts: dict[int, tuple[float, ...]]) -> list[dict]:
    """Every probe reported; the ones in `rtts` got replies."""
    return [_result(p, *rtts.get(p, ())) for p in ALL_PROBES]


def _without(results: list[dict], *probes: int) -> list[dict]:
    return [r for r in results if r["prb_id"] not in probes]


_LA = {6598: (0.83,), 6989: (0.86,), 7323: (150.0,)}
_ERROR = [{"prb_id": p, "timestamp": 1, "result": [{"error": "sendto failed: Network is unreachable"}]} for p in ALL_PROBES]
_NO_TIME = [{k: v for k, v in r.items() if k != "timestamp"} for r in _all(_LA)]


@pytest.fixture
def atlas(monkeypatch: pytest.MonkeyPatch) -> dict:
    """`results` is address -> raw results, an exception, or None when Atlas makes no measurement."""
    fake: dict = {"created": [], "results": {}}
    ids = {t.address: 100 + i for i, t in enumerate(TARGETS)}

    def create(address: str, description: str, probe_ids: list[int]) -> int | None:
        fake["created"].append((address, tuple(probe_ids)))
        return ids[address] if fake["results"].get(address) is not None else None

    def fetch(mid: int) -> list[dict]:
        result = fake["results"][next(a for a, i in ids.items() if i == mid)]
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(rl, "create_ping", create)
    monkeypatch.setattr(rl, "fetch_raw_results", fetch)
    monkeypatch.setattr(rl, "wait_until_done", lambda ids: None)
    monkeypatch.setattr(rl, "wait_for_headroom", lambda n: None)
    return fake


def test_a_confirmed_router_is_filed_with_its_replies(conn, atlas):
    atlas["results"]["62.115.162.135"] = _all({6598: (0.9, 0.83), 6989: (0.86,), 7323: (150.0,)})

    assert rl.fire(conn, TARGETS[:1], PROBES) == 1

    assert atlas["created"] == [("62.115.162.135", tuple(ALL_PROBES))]
    [row] = rs.all_locations(conn)
    assert (row.verdict, row.city, row.measurement_ids) == ("confirmed", "Los Angeles", (100,))
    assert (row.asn, row.hostname) == (1299, "telstra-ic-357282.ip.twelve99-cust.net")
    assert row.replies[0] == rs.Reply(0.83, "Los Angeles", 20473, 6598)
    assert (row.probes_asked, row.probes_reported, len(row.replies)) == (len(ALL_PROBES), len(ALL_PROBES), 3)
    assert row.measured_at == "2026-12-03T05:20:00+00:00"


def test_a_router_that_never_answers_is_silent(conn, atlas):
    atlas["results"]["62.115.162.135"] = _all({})
    rl.fire(conn, TARGETS[:1], PROBES)
    [row] = rs.all_locations(conn)
    assert (row.verdict, row.city, row.replies) == ("silent", None, ())


@pytest.mark.parametrize("results", [
    [], [_result(6598)], requests.ConnectionError(), None, _ERROR, _NO_TIME,
    _without(_all({100: (9.0,)}), 6598, 6989),  # nobody in Los Angeles reported, so "near San Francisco" isn't known
    _without(_all(_LA), 6989),  # one of its two networks didn't, so "likely" would be for good
])
def test_nothing_is_filed_when_atlas_did_not_really_measure(conn, atlas, results):
    """An Atlas outage, so the router is tried again next week instead of being written off as silent."""
    atlas["results"]["62.115.162.135"] = results
    atlas["results"]["8.0.0.2"] = _all({7323: (1.0,), 7766: (1.1,)})
    assert rl.fire(conn, TARGETS, PROBES) == 1  # the next router is still filed
    assert [r.address for r in rs.all_locations(conn)] == ["8.0.0.2"]


def test_a_confirmed_router_is_filed_even_when_another_city_did_not_report(conn, atlas):
    atlas["results"]["62.115.162.135"] = _without(_all(_LA), 7323, 7766)
    assert rl.fire(conn, TARGETS[:1], PROBES) == 1


def test_nothing_is_pinged_when_a_city_has_no_second_network(conn, atlas):
    short = {**PROBES, "Auckland": PROBES["Auckland"][:1]}
    missing = {k: v for k, v in PROBES.items() if k != "Tokyo"}
    assert rl.fire(conn, TARGETS, short) == rl.fire(conn, TARGETS, missing) == 0
    assert atlas["created"] == []


def test_a_placed_reply_cannot_reach_from_one_counted_stop_to_another():
    """5 ms from Tokyo is all Japan (owner, 2026-12-03). The same has to hold for every city pinged."""
    reach_km = router_sightings.PLACED_MS * 100
    for a in rl.CITY_GROUPS.values():
        for b in rl.CITY_GROUPS.values():
            if detour_stops.stop_for(a.label) != detour_stops.stop_for(b.label):
                assert great_circle_km(*a.latlon, *b.latlon) > 2 * reach_km, (a.label, b.label)


def test_probe_groups_take_three_networks_a_city_and_skip_an_empty_one(monkeypatch):
    def near(latlon, radius_km, fields):
        if latlon == rl.CITY_GROUPS["Portland"].latlon:
            return []
        lat, lon = latlon
        return [{"id": i, "asn_v4": i, "is_anchor": True, "tags": [], "geometry": {"coordinates": [lon, lat]}}
                for i in range(1, 6)]

    monkeypatch.setattr(rl, "fetch_probes_near", near)
    groups = rl.probe_groups()
    assert list(groups) == ["Sydney", "Tokyo", "Los Angeles", "San Francisco Bay Area", "Hong Kong", "Singapore",
                            "Auckland", "Guam"]
    assert groups["Tokyo"] == [(1, 1), (2, 2), (3, 3)]


def test_scenic_routing_can_count_the_cities_it_is_meant_to():
    sydney = (-33.8688, 151.2093)
    counted = {g.label for g in rl.CITY_GROUPS.values() if detour_stops._city_latlon(g.label, sydney)}
    assert counted == {"Sydney", "Portland", "Tokyo", "Los Angeles", "San Francisco Bay Area", "Hong Kong"}


def test_a_router_on_guam_is_confirmed_there(conn, atlas):
    """180.87.60.185 (Tata) answers Tokyo in 32 ms, so only a Guam group can place it (owner, 2026-12-03)."""
    assert "Guam" in PROBES
    near, far = [p for p, _ in PROBES["Guam"]], PROBES["Tokyo"][0][0]
    atlas["results"]["62.115.162.135"] = _all({near[0]: (0.4,), near[1]: (1.2,), far: (32.28,)})
    rl.fire(conn, TARGETS[:1], PROBES)
    assert rs.confirmed_cities(conn) == {"62.115.162.135": "Guam"}


def test_the_report_shows_each_routers_latest_ping_and_its_detours():
    def row(verdict, city, when, address="62.115.162.135"):
        return rs.RouterLocation(address, 1299, None, verdict, city, (rs.Reply(0.83, "Los Angeles", 20473, 6598),),
                                 24, 24, (100,), when)
    detours = {"62.115.162.135": [rs.DetourCrossing("62.115.162.135", 57, 4, 9, True),
                                  rs.DetourCrossing("62.115.162.135", 90, 1, 5, False)]}
    text = rl.render([row("likely", "Los Angeles", "2026-06-01T00:00:00+00:00"),
                      row("confirmed", "Los Angeles", "2026-12-03T00:00:00+00:00"),
                      row("unplaced", None, "2026-12-03T00:00:00+00:00", "8.0.0.2")],
                     detours, {1299: "Arelion"})
    assert "to 2026-12-03" in text  # the last ping, not the day the report was rebuilt
    assert "2 routers, 3 ping runs" in text
    assert "confirmed (1)" in text and "unplaced (1)" in text and "likely" not in text.split("confirmed (1)")[1]
    line = next(x for x in text.splitlines() if "62.115.162.135" in x)
    assert "Los Angeles" in line and "AS1299 Arelion" in line
    assert "now on 1 detour: #57; earlier runs only: #90" in text
    assert "on no current detour" in text


def test_the_report_shows_a_note_only_where_there_is_one():
    plain = rs.RouterLocation("8.0.0.1", 1299, None, "likely", "Tokyo", (), 1, 1, (1,), "2026-12-03T00:00:00+00:00")
    noted = replace(plain, address="8.0.0.2", note="customer end of a link")
    text = rl.render([plain, noted], {}, {})
    assert text.count("note: ") == 1
    assert "note: customer end of a link" in text.split("8.0.0.2")[1]


# --- the whole command, on a small copy of the project's files -------------------

_TODAY = datetime.now(timezone.utc).date().isoformat()
_BUSY = [f"8.0.0.{i}" for i in range(1, 21)]  # 20 routers, over the limit of 15


@pytest.fixture
def project(tmp_path, monkeypatch, atlas):
    """20 busy routers, one exchange address, one with a failed name lookup, and one public detour across 8.0.0.20."""
    db = tmp_path / "findings.db"

    def connect() -> sqlite3.Connection:
        c = sqlite3.connect(db)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys = ON")
        c.executescript(store._SCHEMA)
        return c

    def trace(mid: int, probe: int, addresses: list[str]) -> dict:
        return {"measurement_id": mid, "probe_id": probe, "target": "103.1.1.1",
                "hops": [{"hop": i, "addresses": [a], "min_rtt_ms": 1.0} for i, a in enumerate(addresses, 1)]}

    recent = [(trace(mid, p, [*_BUSY, "9.9.9.1", "9.9.9.2"]), _TODAY) for mid in (1, 2, 3) for p in range(4)]
    old = [(trace(mid, p, ["8.8.8.1"]), "2020-01-01") for mid in (4, 5, 6) for p in range(4)]
    conn = connect()
    fid = store.create_finding(conn, kind=store.KIND_CONFIRMED_DETOUR, source_cc="FM", source_asn=None, target_cc="WS",
                               target_asn=150321)
    store.add_corroboration(conn, finding_id=fid, measurement_id=1, vantage_point_cc="FM")
    conn.close()
    (tmp_path / "registry.json").write_text(json.dumps({"WS": {"asns": [150321]}}))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(store, "connect", connect)
    monkeypatch.setattr(store, "is_quarantined", lambda f: False)
    monkeypatch.setattr(rl, "load_traces", lambda parsed, raw: recent + old)
    monkeypatch.setattr(detour_stops, "read_traces", lambda mid: [trace(1, 0, ["8.0.0.20"])] if mid == 1 else None)
    monkeypatch.setattr(detour_stops, "ASN_REGISTRY_PATH", tmp_path / "registry.json")
    monkeypatch.setattr(detour_stops, "router_names", lambda addresses, today: ({a: None for a in addresses}, {"9.9.9.2"}, set()))
    monkeypatch.setattr(rl.bgp_tools, "ensure_table", lambda: None)
    monkeypatch.setattr(rl.bgp_tools, "fetch_asn_names", lambda: {})
    monkeypatch.setattr(rl, "build_asn_lookup", lambda *a: lambda x: 150321 if x == "103.1.1.1" else 174)
    monkeypatch.setattr(rl, "load_probe_listing", lambda: {})
    monkeypatch.setattr(rl, "load_ixp_lan_registry", lambda: {})
    monkeypatch.setattr(rl, "classify_ixp_fabric", lambda a, ixps: "exchange" if a == "9.9.9.1" else None)
    monkeypatch.setattr(rl, "probe_groups", lambda: PROBES)
    made: dict[int, str] = {}

    def create(address: str, description: str, probe_ids: list[int]) -> int:
        atlas["created"].append(address)
        made[1000 + len(atlas["created"])] = address
        return 1000 + len(atlas["created"])

    monkeypatch.setattr(rl, "create_ping", create)
    monkeypatch.setattr(rl, "fetch_raw_results", lambda mid: _all(_LA))
    return connect


def _run(monkeypatch, *argv: str) -> None:
    monkeypatch.setattr("sys.argv", ["router-locations", *argv])
    rl.main()


def test_without_fire_nothing_is_pinged_or_written(project, atlas, tmp_path, monkeypatch):
    _run(monkeypatch)
    assert atlas["created"] == [] and rs.all_locations(project()) == []
    assert not rs.DEFAULT_EXPORT_PATH.exists() and not rl.REPORT_PATH.exists()


def test_fire_pings_fifteen_new_routers_then_only_the_rest(project, atlas, monkeypatch):
    _run(monkeypatch, "--fire")
    first = list(atlas["created"])
    assert len(first) == 15 and set(first) <= set(_BUSY) and first[0] == "8.0.0.20"  # the one on a detour leads
    assert len(rs.DEFAULT_EXPORT_PATH.read_text().splitlines()) == 15
    assert "now on 1 detour: #1" in rl.REPORT_PATH.read_text()
    assert set(rs.detours_by_router(project())) == {"8.0.0.20"}

    _run(monkeypatch, "--fire")
    assert sorted(atlas["created"]) == sorted(_BUSY)  # each once
    _run(monkeypatch, "--fire")
    assert len(atlas["created"]) == 20


def test_an_older_database_is_filled_from_the_export_first(project, atlas, monkeypatch):
    _run(monkeypatch, "--fire")
    conn = project()
    conn.execute("DELETE FROM router_locations")
    conn.commit()
    _run(monkeypatch, "--fire")
    assert len(rs.DEFAULT_EXPORT_PATH.read_text().splitlines()) == 20
    assert len(atlas["created"]) == 20


def test_the_export_and_report_survive_a_failed_network_name_download(project, monkeypatch):
    def down():
        raise requests.ConnectionError

    monkeypatch.setattr(rl.bgp_tools, "fetch_asn_names", down)
    _run(monkeypatch, "--fire")
    assert len(rs.DEFAULT_EXPORT_PATH.read_text().splitlines()) == 15 and "AS174" in rl.REPORT_PATH.read_text()


def test_a_finding_removed_while_the_pings_run_does_no_harm(project, monkeypatch):
    def remove(ids) -> None:
        c = project()
        c.execute("DELETE FROM findings")
        c.commit()

    monkeypatch.setattr(rl, "wait_until_done", remove)
    _run(monkeypatch, "--fire")
    assert "on no current detour" in rl.REPORT_PATH.read_text()
