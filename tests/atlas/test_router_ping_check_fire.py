"""`plan()` and `fire()` of the hub-router ping check, with only the Atlas client calls replaced."""

from __future__ import annotations

import pytest
import requests

from pacific_peering.atlas import router_ping_check as rpc

WAVE = rpc.HubRouter("174.127.151.44", "be3.cr4-pdx.bb.as11404.net", "Portland", (35, 41))
COGENT = rpc.HubRouter("154.54.164.22", "be2378.ccr51.pdx02.atlas.cogentco.com", "Portland", (7,))
NOWHERE = rpc.HubRouter("192.0.2.1", "unknown.example.net", "Nowhere", (11,))


def _probe(pid: int, asn: int, coordinates: list[float] | None) -> dict:
    return {"id": pid, "asn_v4": asn, "is_anchor": False, "tags": [],
            "geometry": {"coordinates": coordinates} if coordinates else None}


# Measurement 247423264 (owner, 2026-12-02): two hosting networks and a home-broadband probe
HETZNER = _probe(1018772, 212317, [-122.95, 45.54])
ELEVATE = _probe(1015302, 26038, [-122.6784, 45.5152])
HOME = _probe(32616, 209, [-122.75, 45.60])
NO_LOCATION = _probe(555, 20473, None)


def _reply(probe_id: int, rtt: float) -> dict:
    return {"prb_id": probe_id, "result": [{"rtt": rtt}]}


class FakeAtlas:
    """Creates pings 1001, 1002, ... unless `create_errors` has an exception for the address."""

    def __init__(self) -> None:
        self.created: list[tuple[str, str]] = []  # (address, probe ids asked for)
        self.create_errors: dict[str, Exception] = {}
        self.found: int | None = None  # what a lookup by description returns
        self.results: dict[int, list[dict] | Exception] = {}

    def create(self, spec: list[dict], address: str, description: str) -> int:
        self.created.append((address, spec[0]["value"]))
        if address in self.create_errors:
            raise self.create_errors[address]
        return 1000 + len(self.created)

    def fetch(self, measurement_id: int) -> list[dict]:
        result = self.results[measurement_id]
        if isinstance(result, Exception):
            raise result
        return result


@pytest.fixture
def atlas(monkeypatch: pytest.MonkeyPatch) -> FakeAtlas:
    fake = FakeAtlas()
    monkeypatch.setattr(rpc, "create_ping_measurement", fake.create)
    monkeypatch.setattr(rpc, "find_measurement_by_description", lambda description, started_since: fake.found)
    monkeypatch.setattr(rpc, "fetch_measurement_status", lambda measurement_id: "Stopped")
    monkeypatch.setattr(rpc, "fetch_raw_results", fake.fetch)
    monkeypatch.setattr(rpc, "wait_for_headroom", lambda n: None)
    monkeypatch.setattr(rpc.time, "sleep", lambda seconds: None)
    return fake


def _http_error(status: int) -> requests.HTTPError:
    response = requests.Response()
    response.status_code = status
    return requests.HTTPError(response=response)


def test_plan_lists_probes_once_per_city_and_picks_datacentre_ones(monkeypatch):
    listed = []

    def near(latlon, radius_km, fields):
        listed.append(latlon)
        return [HOME, HETZNER, ELEVATE]

    monkeypatch.setattr(rpc, "fetch_probes_near", near)

    planned = rpc.plan([WAVE, COGENT])

    assert [router for router, _ in planned] == [WAVE, COGENT]
    assert [{p["id"] for p in probes} for _, probes in planned] == [{1018772, 1015302}] * 2
    assert listed == [rpc.EXTERNAL_HUB_LATLON["Portland"]]


def test_plan_keeps_a_router_in_an_unmapped_city_without_probes(monkeypatch):
    monkeypatch.setattr(rpc, "fetch_probes_near", lambda *args: [HETZNER])

    assert rpc.plan([NOWHERE, WAVE]) == [(NOWHERE, []), (WAVE, [HETZNER])]


def test_fire_pings_from_the_planned_probes_and_records_the_verdict(atlas):
    atlas.results[1001] = [_reply(1018772, 1.09), _reply(1015302, 1.36)]

    [record] = rpc.fire([(WAVE, [HETZNER, ELEVATE])])

    assert atlas.created == [("174.127.151.44", "1018772,1015302")]
    assert record["address"] == "174.127.151.44"
    assert record["finding_ids"] == (35, 41)
    assert record["measurement_id"] == 1001
    assert record["probes"] == [1018772, 1015302]
    assert record["verdict"] == rpc.CONFIRMED
    assert record["networks_fast"] == 2


def test_fire_ignores_replies_from_a_probe_with_no_location(atlas):
    atlas.results[1001] = [_reply(1018772, 1.09), _reply(555, 0.5)]

    [record] = rpc.fire([(WAVE, [HETZNER, NO_LOCATION])])

    assert record["verdict"] == rpc.LIKELY
    assert record["best_probe"] == 1018772
    assert record["networks_answering"] == 1


def test_fire_creates_no_ping_for_a_router_without_probes(atlas):
    [record] = rpc.fire([(NOWHERE, [])])

    assert atlas.created == []
    assert record["verdict"] == rpc.NOT_MEASURED
    assert record["measurement_id"] is None


def test_fire_carries_on_when_atlas_refuses_one_ping(atlas):
    atlas.create_errors[WAVE.address] = _http_error(400)
    atlas.found = 9999  # must not be looked up: a 4xx means Atlas made nothing
    atlas.results[1002] = [_reply(1018772, 1.09), _reply(1015302, 1.36)]

    refused, measured = rpc.fire([(WAVE, [HETZNER, ELEVATE]), (COGENT, [HETZNER, ELEVATE])])

    assert (refused["verdict"], refused["measurement_id"]) == (rpc.NOT_MEASURED, None)
    assert (measured["verdict"], measured["measurement_id"]) == (rpc.CONFIRMED, 1002)


@pytest.mark.parametrize("error", [requests.Timeout(), _http_error(502)])
def test_fire_uses_the_ping_atlas_made_despite_an_ambiguous_failure(atlas, error):
    """Creating it again would spend the credits twice."""
    atlas.create_errors[WAVE.address] = error
    atlas.found = 4242
    atlas.results[4242] = [_reply(1018772, 1.09), _reply(1015302, 1.36)]

    [record] = rpc.fire([(WAVE, [HETZNER, ELEVATE])])

    assert len(atlas.created) == 1
    assert (record["verdict"], record["measurement_id"]) == (rpc.CONFIRMED, 4242)


def test_fire_keeps_the_measurement_id_when_results_cannot_be_read(atlas):
    """The ping was paid for, so its ID must survive for a later read."""
    atlas.results[1001] = requests.ConnectionError()
    atlas.results[1002] = [_reply(1018772, 1.09), _reply(1015302, 1.36)]

    unread, measured = rpc.fire([(WAVE, [HETZNER]), (COGENT, [HETZNER, ELEVATE])])

    assert (unread["verdict"], unread["measurement_id"]) == (rpc.NOT_MEASURED, 1001)
    assert measured["verdict"] == rpc.CONFIRMED
