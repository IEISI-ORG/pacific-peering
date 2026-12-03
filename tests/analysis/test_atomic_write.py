"""Whole-file replacement: a failed write leaves the old file and no leftovers."""

from __future__ import annotations

import os

import pytest

from pacific_peering.analysis.atomic_write import write_atomically


def test_a_failed_write_leaves_the_old_file(tmp_path, monkeypatch):
    path = tmp_path / "new folder" / "file.json"
    write_atomically(path, "old")
    with pytest.raises(UnicodeEncodeError):
        write_atomically(path, "half \ud800")
    monkeypatch.setattr(os, "replace", lambda a, b: (_ for _ in ()).throw(OSError("stopped")))
    with pytest.raises(OSError):
        write_atomically(path, "new")
    assert path.read_text() == "old" and [p.name for p in path.parent.iterdir()] == ["file.json"]
