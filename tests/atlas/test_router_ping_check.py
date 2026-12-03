"""Hub routers checked by ping from data-centre probes in the city their hostname names.

Owner, 2026-12-02: the hub label rests on the router's hostname plus a fibre
floor (a lower bound). Owner's measurement 247423264 pinged Wave's
`be3.cr4-pdx.bb.as11404.net` (174.127.151.44) from Portland: Hetzner and
Elevate answered in ~1 ms, while home-broadband probes a few km away took
21-50 ms. So probes are picked from anchors, data-centre tags and hosting
networks, and a location is confirmed only by fast replies from two networks.
"""

from __future__ import annotations

from pacific_peering.atlas import router_ping_check as rpc

PDX = (45.5152, -122.6784)

_PTR = {
    "174.127.151.44": {"checked": "2026-11-06", "name": "be3.cr4-pdx.bb.as11404.net"},
    "154.54.164.22": {"checked": "2026-11-06", "name": "be2378.ccr51.pdx02.atlas.cogentco.com"},
    "10.0.0.1": {"checked": "2026-11-06", "name": None},
}


def test_hub_routers_come_from_finding_text_and_the_ptr_cache():
    rows = [
        (35, "Equinix San Jose, then be3.cr4-pdx.bb.as11404.net (router in Portland)"),
        (41, "be3.cr4-pdx.bb.as11404.net (router in Portland, no IXP crossing)"),
        (7, "be2378.ccr51.pdx02.atlas.cogentco.com (router in Portland, no IXP crossing)"),
        (9, "Equinix Sydney"),  # IX only: no router to ping
        (11, "unknown.example.net (router in Nowhere)"),  # not in the PTR cache
    ]

    routers, unresolved = rpc.hub_routers_from_findings(rows, _PTR)

    by_addr = {r.address: r for r in routers}
    assert set(by_addr) == {"174.127.151.44", "154.54.164.22"}
    assert by_addr["174.127.151.44"].city == "Portland"
    assert by_addr["174.127.151.44"].finding_ids == (35, 41)
    assert by_addr["154.54.164.22"].finding_ids == (7,)
    assert unresolved == ["unknown.example.net"]


def _probe(pid, asn, lat=45.52, lon=-122.68, anchor=False, tags=()):
    return {"id": pid, "asn_v4": asn, "is_anchor": anchor,
            "tags": [{"slug": t} for t in tags], "geometry": {"coordinates": [lon, lat]}}


def test_a_router_filed_by_address_needs_no_name():
    rows = [(306, "202.167.227.222 (router in Sydney, no IXP crossing)")]
    routers, unresolved = rpc.hub_routers_from_findings(rows, {})
    assert unresolved == []
    assert routers == [rpc.HubRouter("202.167.227.222", "202.167.227.222", "Sydney", (306,))]


def test_select_probes_keeps_only_datacentre_probes_anchors_first_one_per_network():
    candidates = [
        _probe(32616, 209),                            # CenturyLink home probe: excluded
        _probe(1018772, 212317, lat=45.54, lon=-122.95),  # Hetzner, untagged: hosting network
        _probe(1005829, 212317, tags=("datacentre",)),  # Hetzner again, tagged
        _probe(1015302, 26038),                        # Elevate, untagged: hosting network
        _probe(7000, 3491, anchor=True),               # an anchor
        _probe(131, 209, tags=("datacenter",)),        # tagged by its host: counts
    ]

    chosen = [p["id"] for p in rpc.select_probes(candidates, PDX, max_probes=4)]

    assert chosen[0] == 7000
    assert 32616 not in chosen
    assert len(chosen) == 4
    # one probe per network before a second from the same network
    assert sorted(chosen[1:]) == sorted([1005829, 1015302, 131])


def test_select_probes_drops_probes_outside_the_radius():
    far = _probe(8000, 3491, lat=47.61, lon=-122.33, anchor=True)  # Seattle, ~230 km
    assert rpc.select_probes([far], PDX, max_probes=4, radius_km=50) == []


def _result(pid, rtts):
    return {"prb_id": pid, "min": min(rtts) if rtts else -1, "result": [{"rtt": r} for r in rtts] or [{"x": "*"}]}


# Measurement 247423264 (owner, 2026-12-02), probe id -> (asn, lat, lon)
_PDX_PROBES = {
    1018772: rpc.ProbeInfo(212317, (45.54, -122.95)),
    1015302: rpc.ProbeInfo(26038, (45.5152, -122.6784)),
    32616: rpc.ProbeInfo(209, (45.60, -122.75)),
}


def test_judge_confirms_portland_from_247423264():
    results = [_result(1018772, [1.39, 1.14, 1.09]), _result(1015302, [1.36, 1.37, 1.55]),
               _result(32616, [21.5, 20.9, 21.2])]

    v = rpc.judge_router(results, _PDX_PROBES, PDX)

    assert v.verdict == rpc.CONFIRMED
    assert v.best_probe == 1018772
    assert v.within_km < 200
    assert v.networks_answering == 3


def test_judge_one_fast_network_is_only_likely():
    results = [_result(1018772, [1.1]), _result(32616, [21.0])]
    assert rpc.judge_router(results, _PDX_PROBES, PDX).verdict == rpc.LIKELY


def test_judge_slow_from_every_network_is_doubtful():
    results = [_result(1018772, [30.0]), _result(1015302, [28.0])]
    v = rpc.judge_router(results, _PDX_PROBES, PDX)
    assert v.verdict == rpc.DOUBTFUL
    assert v.within_km > 1000


def test_judge_no_replies_is_silent():
    results = [_result(1018772, []), _result(1015302, [])]
    assert rpc.judge_router(results, _PDX_PROBES, PDX).verdict == rpc.SILENT
