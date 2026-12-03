"""Which routers to ping next, what a ping says, and which detours cross each router."""

from __future__ import annotations

import pytest

from pacific_peering.analysis import router_sightings as rsi
from pacific_peering.analysis.router_store import DetourCrossing, Reply, RouterLocation


def _replies(*items) -> list[Reply]:
    return [Reply(rtt, city, asn, 1000 + i) for i, (rtt, city, asn) in enumerate(items)]


@pytest.mark.parametrize(("replies", "expected"), [
    # 62.115.162.135, measurement 247805286: two networks in Los Angeles
    (_replies((0.83, "Los Angeles", 20473), (0.86, "Los Angeles", 16552), (1.53, "Los Angeles", 21699)),
     ("confirmed", "Los Angeles")),
    (_replies((1.49, "Sydney", 20473), (12.18, "Melbourne", 1221)), ("likely", "Sydney")),
    (_replies((1.0, "Sydney", 20473), (1.1, "Sydney", 20473)), ("likely", "Sydney")),  # one network, two probes
    (_replies((3.11, "Sydney", 20473), (12.09, "Melbourne", 1221)), ("likely", "Sydney")),
    # 210.57.122.96, measurement 247976716: 5 ms from Tokyo can't be outside Japan (owner, 2026-12-03)
    (_replies((0.87, "Tokyo", 3491), (2.1, "Tokyo", 2497), (2.74, "Tokyo", 20473)), ("confirmed", "Tokyo")),
    (_replies((5.0, "Tokyo", 1), (5.0, "Tokyo", 2)), ("confirmed", "Tokyo")),
    (_replies((5.0, "Tokyo", 1), (5.01, "Tokyo", 2)), ("likely", "Tokyo")),
    (_replies((5.01, "Tokyo", 1), (5.01, "Tokyo", 2)), ("bound", "Tokyo")),
    (_replies((0.8, "Osaka", 1), (4.5, "Tokyo", 2), (4.6, "Tokyo", 3)), ("confirmed", "Tokyo")),
    # fast in two cities: anycast, or a probe that isn't where it says
    (_replies((1.0, "Sydney", 1), (1.0, "Sydney", 2), (1.0, "Tokyo", 3), (1.0, "Tokyo", 4)), ("unplaced", None)),
    (_replies((12.0, "Osaka", 1)), ("bound", "Osaka")),
    (_replies((12.01, "Osaka", 1)), ("unplaced", None)),
    ([], ("silent", None)),
])
def test_judge(replies, expected):
    assert rsi.judge(replies) == expected


def test_judge_does_not_need_sorted_replies():
    assert rsi.judge(_replies((90.0, "Tokyo", 1), (0.9, "Sydney", 2), (1.2, "Sydney", 3))) == ("confirmed", "Sydney")


ASN = {"8.0.0.1": 174, "8.0.0.2": 5511, "9.0.0.1": 7131, "7.0.0.1": 140627, "103.1.1.1": 9751, "6.0.0.1": 136996}
IN_SCOPE = frozenset({7131, 9751})


def _trace(*hops, target="103.1.1.1", probe=1, msm=10) -> dict:
    return {"measurement_id": msm, "probe_id": probe, "target": target,
            "hops": [{"hop": i, "addresses": [h] if isinstance(h, str) else list(h), "min_rtt_ms": 1.0}
                     for i, h in enumerate(hops, 1)]}


def _seen(*traces) -> dict[str, rsi.Sighting]:
    return rsi.corridor_sightings(traces, probe_asns={1: 3605, 2: 140627}, asn_of=ASN.get, in_scope=IN_SCOPE)


def test_only_routers_outside_the_region_are_counted_once_per_trace():
    seen = _seen(_trace("192.168.1.1", "9.0.0.1", "8.0.0.1", "8.0.0.1", "4.4.4.4", "103.1.1.1"),
                 _trace("8.0.0.1", msm=11))
    assert seen == {"8.0.0.1": rsi.Sighting(2, 2), "4.4.4.4": rsi.Sighting(1, 1)}  # 4.4.4.4 has no known network


def test_the_probes_own_network_excluded_asns_and_shared_hops_are_not_counted():
    assert _seen(_trace("7.0.0.1", "6.0.0.1", ("8.0.0.1", "8.0.0.2"), probe=2)) == {}


def test_a_trace_to_somewhere_outside_the_region_is_not_a_corridor():
    assert _seen(_trace("8.0.0.1", target="8.0.0.2")) == {}


def _choose(seen, names=None, failed=(), pinged=(), exchanges=(), detours=None, limit=15):
    return rsi.choose(seen, names=names or {}, failed=set(failed), history=list(pinged),
                      is_exchange=lambda a: a in exchanges, detour_counts=detours or {}, today="2026-12-06", limit=limit)


BUSY = rsi.Sighting(10, 3)


def test_a_router_needs_ten_traces_from_three_runs():
    seen = {"a": BUSY, "b": rsi.Sighting(9, 9), "c": rsi.Sighting(20, 1)}
    assert _choose(seen) == ["a"]


def test_a_name_that_gives_a_city_is_enough_and_one_that_does_not_is_not():
    names = {"a": "be4131.ccr71.syd01.atlas.cogentco.com", "b": "unknown.telstraglobal.net", "c": None}
    assert _choose({"a": BUSY, "b": BUSY, "c": BUSY}, names) == ["b", "c"]


def test_a_failed_name_lookup_waits_and_an_exchange_address_is_never_pinged():
    assert _choose({"a": BUSY, "b": BUSY}, failed=["a"], exchanges=["b"]) == []


def _ping(address: str, verdict: str, city: str | None, when: str) -> RouterLocation:
    return RouterLocation(address, 1, None, verdict, city, (), 24, 24, (1,), f"{when}T00:00:00+00:00")


def test_a_router_is_pinged_once_unless_it_was_confirmed_180_days_ago():
    history = [_ping("a", "confirmed", "Sydney", "2026-06-09"), _ping("b", "confirmed", "Sydney", "2026-06-10"),
               _ping("c", "unplaced", None, "2026-01-01"), _ping("d", "silent", None, "2026-01-01")]
    assert _choose({a: BUSY for a in "abcd"}, pinged=history) == ["a"]


def test_a_confirmed_router_already_pinged_again_waits_another_180_days():
    history = [_ping("a", "confirmed", "Sydney", "2026-01-01"), _ping("a", "silent", None, "2026-11-01")]
    assert _choose({"a": BUSY}, pinged=history) == []


def test_routers_on_most_detours_come_first_and_repeats_last():
    seen = {"a": rsi.Sighting(50, 9), "b": BUSY, "c": rsi.Sighting(12, 4), "old": rsi.Sighting(99, 9)}
    history = [_ping("old", "confirmed", "Sydney", "2026-01-01")]
    assert _choose(seen, pinged=history, detours={"b": 4}) == ["b", "a", "c", "old"]
    assert _choose(seen, pinged=history, detours={"b": 4}, limit=2) == ["b", "a"]


def test_detour_crossings_count_runs_and_mark_the_latest():
    runs = {10: [_trace("192.168.1.1", "8.0.0.1", "103.1.1.1")],
            20: [_trace(("8.0.0.1", "8.0.0.2"), msm=20), _trace("8.0.0.1", msm=20, probe=2)],
            30: None}  # never parsed, so 20 is the latest run we can read
    assert rsi.detour_crossings({7: [10, 20, 30], 8: [10]}, runs.get) == [
        DetourCrossing("8.0.0.1", 7, 2, 20, True),
        DetourCrossing("8.0.0.2", 7, 1, 20, True),
        DetourCrossing("8.0.0.1", 8, 1, 10, True),
    ]


def test_a_router_only_on_an_older_run_is_not_on_the_latest():
    runs = {10: [_trace("8.0.0.1")], 20: [_trace("8.0.0.2")]}
    assert rsi.detour_crossings({7: [20, 10]}, runs.get) == [
        DetourCrossing("8.0.0.1", 7, 1, 10, False), DetourCrossing("8.0.0.2", 7, 1, 20, True)]
