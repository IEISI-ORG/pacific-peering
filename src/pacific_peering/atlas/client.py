"""Minimal RIPE Atlas REST client: create one-off traceroutes, fetch results.

Kept deliberately thin (plain `requests` calls against the Atlas v2 API)
rather than pulling in the `ripe.atlas.cousteau` SDK, matching this
project's existing RIPEstat/PeeringDB clients.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import requests

from pacific_peering.atlas.secrets import load_atlas_api_key

logger = logging.getLogger(__name__)

ATLAS_BASE_URL = "https://atlas.ripe.net/api/v2"
_DEFAULT_TIMEOUT = 30.0
_GET_RETRIES = 2  # transient-failure retries on status/results GETs
_GET_RETRY_DELAY = 10.0  # seconds, multiplied by the attempt number
_TERMINAL_STATUSES = (
    "Stopped", "Forced to stop", "No suitable probes", "Failed", "Archived",
)
# A measurement genuinely stuck here will never produce results no matter
# how long we retry -- distinct from the other terminal statuses, where an
# empty first fetch can still just be Atlas's results endpoint lagging its
# own status endpoint (see wait_for_results). Retrying a "No suitable
# probes" measurement for results only wastes empty_result_retries *
# empty_result_retry_delay seconds for a result that was already knowable
# from the status alone.
_NO_RETRY_STATUSES = ("No suitable probes",)


class MeasurementPending(Exception):
    """Atlas accepted the measurement, but no results could be read yet.

    Raised by `wait_for_results(defer_if_unfinished=True)` so the caller can
    park the measurement and collect it on a later run instead of throwing
    away a measurement already paid for (analysis/pending_measurements.py).
    """

    def __init__(self, measurement_id: int, reason: str) -> None:
        super().__init__(f"measurement {measurement_id}: {reason}")
        self.measurement_id = measurement_id
        self.reason = reason


@dataclass(frozen=True)
class TracerouteHop:
    """One hop of a traceroute, as reported by one probe."""

    hop: int
    addresses: tuple[str, ...]
    min_rtt_ms: float | None = None
    # Addresses whose reply carried an ICMP error (`err`, e.g. "H" host
    # unreachable): the router reporting the target unreachable, which the
    # loop check must not count as the packet cycling back (2026-11-02).
    error_addresses: tuple[str, ...] = ()


@dataclass(frozen=True)
class TracerouteResult:
    """One probe's full traceroute toward a target."""

    measurement_id: int
    probe_id: int
    target: str
    hops: tuple[TracerouteHop, ...]
    # The probe's own interface address (Atlas `src_addr`), not `from` (its
    # control-plane address, which can sit on another uplink: FM 62046).
    source_address: str | None = None


# Probes whose site filters ICMP traceroute but passes another protocol.
# Empty since 2026-10-05: 1018023 (SPC Tonga, AS38198) was UDP-only from
# 2026-10-02 (ICMP dark past hop 1, 218132808) until SPC opened ICMP; its
# ICMP trace now matches UDP hop for hop (218747743 vs 218747746).
PROBE_PROTOCOL_OVERRIDES: dict[int, str] = {}


# Targets whose path has more silent routers in a row than Atlas's default limit
# of 5, after which a trace gives up on the middle of the path. Listed one by
# one (owner, 2026-12-03): on 31 corridors traced with both limits, 10 gave a
# better answer only here, and the median trace took 140 s instead of 79 s.
TARGET_GAP_LIMITS: dict[str, int] = {
    # AS132797 Vanuatu IX, for #306 (NU -> VU): hops 8-13 after GTT San Jose are
    # silent, and Equinix Sydney comes after them (248006905 vs 248006912).
    "103.25.229.1": 10,
}


def _protocol_for(source_type: str, source_value: int | str) -> str:
    """Atlas sets protocol per measurement, so only an explicit probe list whose
    every probe shares one override switches; anything else stays ICMP."""
    if source_type != "probes":
        return "ICMP"
    protocols = {PROBE_PROTOCOL_OVERRIDES.get(int(p), "ICMP") for p in str(source_value).split(",")}
    if len(protocols) > 1:
        logger.warning("Probes %s mix traceroute protocols %s; using ICMP", source_value, sorted(protocols))
        return "ICMP"
    return protocols.pop()


def create_traceroute_measurement(
    source_type: str,
    source_value: int | str,
    target: str,
    description: str,
    probe_count: int = 3,
    api_key: str | None = None,
    timeout: float = _DEFAULT_TIMEOUT,
    af: int = 4,
) -> int:
    """Create a one-off traceroute measurement to `target`.

    Args:
        source_type: Atlas probe-selector type, e.g. "asn" or "country". ASN
            selection fails outright for economies with no probe hosted on
            that exact ASN (common here — see `atlas.probes`); "country"
            is the practical fallback, since it finds any connected probe
            in that economy regardless of which local ISP hosts it.
        source_value: The selector value (an ASN int for "asn", an ISO
            country code for "country").
        target: Destination address (IPv4 or IPv6, matching `af`) or hostname.
        description: Human-readable measurement description. Must not
            contain "<" or ">" — Atlas rejects these outright with a 400
            ("Text contains disallowed characters"), which previously
            surfaced as a confusing one-off failure until traced to the
            "->" arrows this project's descriptions used to include.
        probe_count: Number of probes to request.
        api_key: RIPE Atlas API key; loaded from `secrets.yaml` if not given.
        timeout: Request timeout in seconds.
        af: Address family, 4 or 6. Defaults to 4, which every measurement
            before 2026-09-24 used (then hardcoded). IPv6 support started
            with the Starlink DNS-anchor traces (`atlas.starlink_anchors`);
            corridor testing itself is still IPv4-only.

    Returns:
        The created measurement's ID.

    Raises:
        ValueError: If `description` contains a disallowed character or is
            255+ characters long, or `af` isn't 4 or 6.
    """
    _validate_definition(description, af)
    api_key = api_key or load_atlas_api_key()
    definition: dict[str, Any] = {
        "target": target,
        "description": description,
        "type": "traceroute",
        "af": af,
        "protocol": _protocol_for(source_type, source_value),
        "is_oneoff": True,
    }
    if target in TARGET_GAP_LIMITS:
        definition["gap_limit"] = TARGET_GAP_LIMITS[target]
    payload: dict[str, Any] = {
        "definitions": [definition],
        "probes": [{"type": source_type, "value": source_value, "requested": probe_count}],
    }
    response = requests.post(
        f"{ATLAS_BASE_URL}/measurements/",
        json=payload,
        headers={"Authorization": f"Key {api_key}"},
        timeout=timeout,
    )
    response.raise_for_status()
    measurement_id = response.json()["measurements"][0]
    logger.info(
        "Created Atlas traceroute measurement %d (%s=%s -> %s, %d probes requested)",
        measurement_id,
        source_type,
        source_value,
        target,
        probe_count,
    )
    return measurement_id


def _validate_definition(description: str, af: int) -> None:
    """Checks Atlas would otherwise fail mid-run with a 400; raise before posting instead."""
    if len(description) >= 255:
        raise ValueError(
            f"Atlas rejects measurement descriptions of 255+ characters (got {len(description)})"
        )
    if af not in (4, 6):
        raise ValueError(f"af must be 4 or 6, got {af!r}")
    if "<" in description or ">" in description:
        raise ValueError(
            f"Atlas rejects '<'/'>' in measurement descriptions (got: {description!r}); "
            'use "to" instead of "->", for example.'
        )


def create_ping_measurement(
    probe_specs: list[dict],
    target: str,
    description: str,
    packets: int = 3,
    api_key: str | None = None,
    timeout: float = _DEFAULT_TIMEOUT,
    af: int = 4,
) -> int:
    """Create a one-off ping measurement to `target` from one or more probe selections.

    Added 2026-09-24 for `atlas.offshore_check`, which only needs minimum RTT
    (ping costs a fraction of a traceroute's credits). Unlike the traceroute
    creator, takes a list of Atlas probe specs, e.g.
    `[{"type": "country", "value": "AU", "requested": 3}, ...]`, so one
    measurement can draw probes from several countries.

    Raises:
        ValueError: Same pre-post checks as `create_traceroute_measurement`.
    """
    _validate_definition(description, af)
    api_key = api_key or load_atlas_api_key()
    payload = {
        "definitions": [
            {
                "target": target,
                "description": description,
                "type": "ping",
                "af": af,
                "packets": packets,
                "is_oneoff": True,
            }
        ],
        "probes": probe_specs,
    }
    response = requests.post(
        f"{ATLAS_BASE_URL}/measurements/",
        json=payload,
        headers={"Authorization": f"Key {api_key}"},
        timeout=timeout,
    )
    response.raise_for_status()
    measurement_id = response.json()["measurements"][0]
    logger.info("Created Atlas ping measurement %d (to %s, %d probe spec(s))", measurement_id, target, len(probe_specs))
    return measurement_id


def _is_transient(exc: requests.RequestException) -> bool:
    """True for failures worth retrying: timeouts, dropped connections, 5xx and 429."""
    if isinstance(exc, requests.HTTPError):
        status = exc.response.status_code if exc.response is not None else None
        return status is None or status >= 500 or status == 429
    return True


def _get_json(url: str, timeout: float, max_retries: int = _GET_RETRIES) -> Any:
    """GET `url` and return its JSON, retrying transient failures, then raising.

    Atlas status and results reads are idempotent. Added 2026-11-12: the ROV
    re-run died on one 30 s ReadTimeout polling 236756255, which it had just
    created (Atlas was answering in ~22 s).
    """
    for attempt in range(max_retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            if attempt == max_retries or not _is_transient(exc):
                raise
            logger.warning("Atlas GET %s failed (%s); retry %d/%d", url, exc, attempt + 1, max_retries)
            time.sleep(_GET_RETRY_DELAY * (attempt + 1))
    raise AssertionError("unreachable")


def find_measurement_by_description(
    description: str, started_since: int, timeout: float = _DEFAULT_TIMEOUT
) -> int | None:
    """The newest measurement with exactly `description` started at or after `started_since`, or None.

    For a create POST that failed ambiguously (timeout, dropped connection):
    on 2026-11-26 a ping POST timed out after 30 s, yet Atlas had made
    244221908 and ran it. `description` matches exactly (a prefix finds
    nothing). Atlas ignores `creation_time__gte` ("Unknown filter"), so this
    filters on `start_time__gte`, which equals the creation time for a
    one-off. Unauthenticated, so it sees public measurements only (all of
    this project's are public).
    """
    query = urlencode({"description": description, "start_time__gte": started_since, "fields": "id"})
    results = _get_json(f"{ATLAS_BASE_URL}/measurements/?{query}", timeout).get("results", [])
    return max((m["id"] for m in results), default=None)


def fetch_probes(probe_ids: list[int], fields: str, timeout: float = _DEFAULT_TIMEOUT) -> list[dict]:
    """`fields` of each probe in `probe_ids` (one page: keep it under 500 ids), retrying transient failures."""
    query = urlencode({"id__in": ",".join(map(str, probe_ids)), "fields": fields, "page_size": 500})
    return _get_json(f"{ATLAS_BASE_URL}/probes/?{query}", timeout)["results"]


def fetch_probes_near(
    latlon: tuple[float, float], radius_km: float, fields: str, timeout: float = _DEFAULT_TIMEOUT
) -> list[dict]:
    """Connected probes within `radius_km` of `latlon`, every page, retrying transient failures.

    Added 2026-12-02 for `atlas.router_ping_check`, which picks probes near a
    hub city rather than by country.
    """
    lat, lon = latlon
    query = urlencode({"radius": f"{lat},{lon}:{radius_km:g}", "status": 1, "fields": fields, "page_size": 500})
    url: str | None = f"{ATLAS_BASE_URL}/probes/?{query}"
    probes: list[dict] = []
    while url:
        page = _get_json(url, timeout)
        probes.extend(page.get("results", []))
        url = page.get("next")
    return probes


def fetch_measurement_status(measurement_id: int, timeout: float = _DEFAULT_TIMEOUT) -> str:
    """Return a measurement's current status name (e.g. 'Ongoing', 'Stopped')."""
    return _get_json(f"{ATLAS_BASE_URL}/measurements/{measurement_id}/", timeout)["status"]["name"]


def fetch_raw_results(measurement_id: int, timeout: float = _DEFAULT_TIMEOUT) -> list[dict]:
    """Fetch raw JSON results for a measurement."""
    return _get_json(f"{ATLAS_BASE_URL}/measurements/{measurement_id}/results/", timeout)


def wait_for_results(
    measurement_id: int,
    poll_interval: float = 5.0,
    max_wait: float = 180.0,
    empty_result_retries: int = 3,
    empty_result_retry_delay: float = 5.0,
    defer_if_unfinished: bool = False,
) -> list[dict]:
    """Poll until a one-off measurement finishes, then return its raw results.

    Args:
        measurement_id: Atlas measurement ID.
        poll_interval: Seconds between status checks.
        max_wait: Give up (and return whatever results exist) after this long.
        empty_result_retries: Extra attempts to re-fetch if the first fetch
            right after reaching a terminal status comes back empty. Not
            applied when the status is one of `_NO_RETRY_STATUSES` (e.g.
            "No suitable probes"), where retrying can't ever help. Total
            wall clock can exceed `max_wait` by up to
            `empty_result_retries * empty_result_retry_delay` seconds.
        empty_result_retry_delay: Seconds to wait between those retries.
        defer_if_unfinished: Raise `MeasurementPending` instead of failing
            or returning `[]` when a status check errors, or when the
            deadline passes with the measurement unfinished and no results
            yet. An unfinished measurement *with* results still returns
            them: one-off measurements read "Ongoing" long after their
            probes have reported (19 of 21 in the 2026-10-05 batch).
    """
    deadline = time.monotonic() + max_wait
    try:
        status = fetch_measurement_status(measurement_id)
        while status not in _TERMINAL_STATUSES and time.monotonic() < deadline:
            logger.info("Measurement %d status=%s, waiting...", measurement_id, status)
            time.sleep(poll_interval)
            status = fetch_measurement_status(measurement_id)
    except requests.RequestException as exc:
        # Caught 2026-10-05 (219075862, 219075970): one 30s read timeout on a
        # status poll crashed two corridor tests whose measurements had run.
        if not defer_if_unfinished:
            raise
        raise MeasurementPending(measurement_id, f"status check failed ({exc})") from exc
    if status not in _TERMINAL_STATUSES and defer_if_unfinished:
        try:
            results = fetch_raw_results(measurement_id)
        except requests.RequestException as exc:
            raise MeasurementPending(measurement_id, f"results fetch failed ({exc})") from exc
        if not results:
            raise MeasurementPending(measurement_id, f"still {status} after {max_wait:.0f}s with no results")
        return results
    if status not in _TERMINAL_STATUSES:
        logger.warning(
            "Measurement %d still %s after %.0fs; returning partial results",
            measurement_id,
            status,
            max_wait,
        )

    if status in _NO_RETRY_STATUSES:
        # A durable fact about the measurement, not a fetch race -- no
        # number of retries will ever produce results here.
        logger.warning(
            "Measurement %d: status=%s, not retrying for results", measurement_id, status
        )
        return fetch_raw_results(measurement_id)

    results = fetch_raw_results(measurement_id)
    # Atlas's own status and results endpoints aren't atomically consistent:
    # a measurement can read as terminal (e.g. "Stopped") moments before its
    # results are actually indexed, so the very first fetch after reaching
    # terminal status can come back empty even though real data lands
    # seconds later. Caught 2026-09-20 (measurement 213457173): an empty
    # result here was cached as "zero probes", which downstream in
    # auto_classify.py misfired as "all probes proxy-corrupted" -- a
    # misleading escalation for what was really just an early fetch, not a
    # genuine empty result. Retry a few times before accepting empty as real.
    attempt = 0
    while not results and attempt < empty_result_retries:
        time.sleep(empty_result_retry_delay)
        try:
            results = fetch_raw_results(measurement_id)
        except requests.RequestException as exc:
            # A single transient fetch error (timeout, 5xx) shouldn't throw
            # away the retries whose whole purpose is tolerating Atlas
            # flakiness -- treat it the same as an empty result and try again.
            logger.warning(
                "Measurement %d: results fetch failed (%s), retrying (%d/%d)",
                measurement_id, exc, attempt + 1, empty_result_retries,
            )
        attempt += 1
    if not results:
        logger.warning(
            "Measurement %d returned zero results after %d retries; likely genuinely empty",
            measurement_id,
            empty_result_retries,
        )
    return results


def parse_traceroute_results(raw_results: list[dict]) -> list[TracerouteResult]:
    """Parse raw Atlas traceroute JSON into `TracerouteResult` records.

    `min_rtt_ms` per hop is the minimum RTT across that hop's replies —
    the standard traceroute convention, since the minimum is the closest
    single sample to pure propagation delay (higher samples reflect
    queueing/jitter, not a longer physical path).

    Replies marked `late` or `edst` are dropped, as RIPE NCC's own
    ixp-country-jedi does. A `late` reply answers a packet sent at an
    earlier hop (211495010: hop 4's router logged again at hop 8), and an
    `edst` reply is an ICMP error for some other packet the probe sent
    (218710339: errors for traffic to 193.0.0.164, RTTs included). A hop
    left with nothing else is dark.
    """
    parsed: list[TracerouteResult] = []
    for result in raw_results:
        hops: list[TracerouteHop] = []
        for hop_result in result.get("result", []):
            replies = [
                r for r in hop_result.get("result", []) if "late" not in r and "edst" not in r
            ]
            addresses = tuple(sorted({r["from"] for r in replies if "from" in r}))
            rtts = [r["rtt"] for r in replies if "rtt" in r]
            min_rtt_ms = min(rtts) if rtts else None
            error_addresses = tuple(sorted({r["from"] for r in replies if "from" in r and "err" in r}))
            hops.append(
                TracerouteHop(
                    hop=hop_result.get("hop", -1), addresses=addresses, min_rtt_ms=min_rtt_ms,
                    error_addresses=error_addresses,
                )
            )
        parsed.append(
            TracerouteResult(
                measurement_id=result["msm_id"],
                probe_id=result["prb_id"],
                target=result.get("dst_addr") or result.get("dst_name", ""),
                hops=tuple(hops),
                source_address=result.get("src_addr"),
            )
        )
    return parsed
