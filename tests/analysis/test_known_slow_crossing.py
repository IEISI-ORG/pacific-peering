"""A known slow exchange crossing is not re-appended while its escalation is still open.

NC (AS45345) -> Telecom Fiji (AS4638) crosses Fiji-IXP about 23ms late on every
run: the forward path is local and the reply is believed to return via Sydney.
The owner keeps one open entry for it (2026-11-24, "collapse the duplicates"),
but each retest appended three more, closed by hand on 11-24 and 12-11. The
check still flags it; only the repeat in escalations.md is dropped, and only
while the delay is no larger than already seen and the open entry exists.
"""

from __future__ import annotations

from pathlib import Path

from pacific_peering.analysis import auto_classify, known_anomalies
from pacific_peering.analysis.corridor_backlog import CorridorCandidate

from .test_local_ixp_latency_classify import _HOPS_7018, _latency_details

_REASON = "local IXP crossing with implausibly high latency"
_HEADER = "## AS45345 (NC) -> AS4638 (FJ)"


def _esc(known: bool, target_asn: int = 4638) -> auto_classify._Escalation:
    candidate = CorridorCandidate(
        source_asn=45345, source_cc="NC", source_name="OPT-NC",
        target_asn=target_asn, target_cc="FJ", target_name="x", rationale="test fixture",
    )
    return auto_classify._Escalation(
        candidate=candidate, measurement_id=900000078, reason=_REASON, detail="slow", once_while_open=known,
    )


def _file(tmp_path: Path, resolved: bool) -> Path:
    path = tmp_path / "escalations.md"
    entry = f"# Escalations\n\n{_HEADER}\n- measurement: 228735988\n- reason: {_REASON}\n- detail: first\n"
    path.write_text(entry + ("- resolved: 2026-12-01 -- done\n" if resolved else "") + "\n")
    return path


def test_observed_delays_are_known_and_larger_ones_are_not():
    def match(excess, source=45345, ixp="Fiji-IXP"):
        return known_anomalies.known_slow_crossing(source, 4638, ixp, excess)

    assert match(23.0) is not None and match(24.3) is not None
    assert match(40.0) is None
    assert match(None) is None
    assert match(23.0, source=4648) is None
    assert match(23.0, ixp="MARIIX") is None


def test_a_known_repeat_is_not_appended_while_the_entry_is_open(tmp_path):
    path = _file(tmp_path, resolved=False)
    before = path.read_text()

    auto_classify._write_escalations([_esc(known=True)] * 3, path)

    assert path.read_text() == before


def test_it_is_raised_again_once_the_open_entry_is_closed(tmp_path):
    path = _file(tmp_path, resolved=True)

    auto_classify._write_escalations([_esc(known=True)] * 3, path)

    assert path.read_text().count(_HEADER) == 2  # the closed one and one new open one


def test_an_unknown_delay_or_another_corridor_is_still_appended(tmp_path):
    path = _file(tmp_path, resolved=False)

    auto_classify._write_escalations([_esc(known=False), _esc(known=True, target_asn=9241)], path)

    assert path.read_text().count(_HEADER) == 2
    assert "-> AS9241 (FJ)" in path.read_text()


def test_classify_marks_the_real_tfl_crossing_as_known(monkeypatch, tmp_path):
    seen = []
    real = auto_classify._Escalation

    def _record(**kwargs):
        seen.append(real(**kwargs))
        return seen[-1]

    monkeypatch.setattr(auto_classify, "_Escalation", _record)

    assert len(_latency_details(monkeypatch, tmp_path, _HOPS_7018)) == 1
    assert [e.once_while_open for e in seen if e.reason == _REASON] == [True]
