"""A scheduled retest records the measurement it classified, whatever the outcome.

Caught 2026-12-02 (owner: "fix the missing measurement IDs first"): the batch
worker stamped `reverification_attempts` without a measurement ID, so every
fresh retest (inconclusive, escalated, even a new detour) lost the link to its
trace. Only parked measurements collected later kept theirs. The free hub sweep
had to map 1,215 retest measurements back to findings from logs/cron.log.
"""

from __future__ import annotations

from pacific_peering.analysis import auto_classify
from pacific_peering.analysis.corridor_backlog import CorridorCandidate


def _candidate(finding_id: int | None = 75) -> CorridorCandidate:
    return CorridorCandidate(
        139759, "FM", "Micronesia", 24439, "MH", "Marshall Islands", "test fixture",
        reverify_finding_id=finding_id,
    )


def test_classify_corridor_reports_the_measurement_it_fired(monkeypatch):
    def _body(candidate, lock, regenerate, measurement_id, progress):
        progress.fired = 240683847  # as _classify_corridor does when it fires
        return auto_classify.ClassifyResult(candidate, "inconclusive")

    monkeypatch.setattr(auto_classify, "_classify_corridor", _body)

    result = auto_classify.classify_corridor(_candidate(), regenerate=False)

    assert result.measurement_id == 240683847


def test_classify_corridor_reports_a_collected_measurement(monkeypatch):
    def _body(candidate, lock, regenerate, measurement_id, progress):
        return auto_classify.ClassifyResult(candidate, "confirmed_detour", 75)

    monkeypatch.setattr(auto_classify, "_classify_corridor", _body)

    result = auto_classify.classify_corridor(_candidate(), regenerate=False, measurement_id=246951796)

    assert result.measurement_id == 246951796


def test_run_batch_stamps_the_attempt_with_its_measurement(monkeypatch):
    candidate = _candidate()
    stamped: list[tuple] = []
    served = []

    def _pop(in_flight):
        if served:
            return None
        served.append(candidate)
        return candidate

    monkeypatch.setattr(auto_classify, "_classify_collected", lambda lock: [])
    monkeypatch.setattr(auto_classify, "_pop_reverify_candidate", _pop)
    monkeypatch.setattr(auto_classify, "_pick_next_for_batch", lambda in_flight, exclude: None)
    monkeypatch.setattr(
        auto_classify, "classify_corridor",
        lambda cand, lock=None, regenerate=True: auto_classify.ClassifyResult(
            cand, "inconclusive", measurement_id=240683847),
    )
    monkeypatch.setattr(
        auto_classify, "_note_reverification_attempt",
        lambda cand, outcome, lock, measurement_id=None: stamped.append((cand.reverify_finding_id, outcome, measurement_id)),
    )
    monkeypatch.setattr(auto_classify, "_regenerate_artifacts", lambda: None)

    auto_classify.run_batch(time_budget_seconds=30, max_concurrent=1)

    assert stamped == [(75, "inconclusive", 240683847)]
