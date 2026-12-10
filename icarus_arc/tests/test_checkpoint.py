"""Checkpoint: deterministic bytes, exact restore, continued-evolution match."""
import json

import pytest

from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.checkpoint import load_checkpoint, save_checkpoint
from icarus_arc.induction import induction_step


def _state():
    s = ArcState()
    s.x[1] = 0.30000000000000004
    s.A[1] = 1.5
    s.E[(0, 1)] = 0.99
    s.C[(0, 1)] = 0.5
    s.M[(0, 1)] = -2.25
    s.g[2] = 1.75
    return s


def test_roundtrip_exact(tmp_path):
    s = _state()
    p = save_checkpoint(s, tmp_path / "arc.json")
    s2 = load_checkpoint(p)
    assert s2.to_dict() == s.to_dict()
    # float64 round-trip exact (incl. 0.30000000000000004)
    assert s2.x[1] == s.x[1]
    # deterministic bytes across saves
    b1 = p.read_bytes()
    save_checkpoint(s2, tmp_path / "arc2.json")
    assert (tmp_path / "arc2.json").read_bytes() == b1


def test_evolution_after_restore_identical(tmp_path):
    cfg = ArcConfig()
    s = _state()
    p = save_checkpoint(s, tmp_path / "arc.json")
    s2 = load_checkpoint(p)
    for _ in range(10):
        induction_step(s, {1: 50.0}, cfg)
        induction_step(s2, {1: 50.0}, cfg)
    assert s.to_dict() == s2.to_dict()


def test_wrong_format_rejected(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"format": "other", "state": {}}))
    with pytest.raises(ValueError):
        load_checkpoint(p)
