"""An excluded ASN is never a corridor source or target, even if an Atlas probe connects on it.

Sources come from the probe registry, which lists probes by country and
doesn't go through the ASN registry where `EXCLUDED_ASNS` is applied.
"""

import json
from pathlib import Path

import pytest

from pacific_peering.analysis import corridor_backlog as cb

EXCLUDED = 136996  # delegated to VU, not a Vanuatu-based network (owner, 2026-12-03)
ORDINARY = 64500


def _pairs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> set[tuple[int, int]]:
    monkeypatch.setattr(cb, "_tested_pairs_from_findings", set)
    monkeypatch.setattr(cb, "_tested_economy_pairs_from_findings", set)
    files = {
        "probes.json": {str(EXCLUDED): [1], str(ORDINARY): [2]},
        "listing.json": {"VU": [{"id": 1, "status": "Connected"}, {"id": 2, "status": "Connected"}]},
        "fishbowl.json": {
            "64501": {"economy": {"cc": "FJ", "name": "Fiji"}, "num_distinct_prefixes": 1, "neighbors": {}},
            str(EXCLUDED): {"economy": {"cc": "FJ", "name": "Fiji"}, "num_distinct_prefixes": 1, "neighbors": {}},
        },
    }
    for name, payload in files.items():
        (tmp_path / name).write_text(json.dumps(payload))
    candidates = cb.enumerate_candidate_corridors(
        probe_registry_path=tmp_path / "probes.json",
        fishbowl_path=tmp_path / "fishbowl.json",
        tested_pairs_path=tmp_path / "tested.json",
        snapshot_path=tmp_path / "snapshot.json",
        probe_listing_path=tmp_path / "listing.json",
    )
    return {(c.source_asn, c.target_asn) for c in candidates}


def test_only_the_ordinary_pair_is_proposed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert _pairs(tmp_path, monkeypatch) == {(ORDINARY, 64501)}
