"""ICARUS-ARC Gate 3 integration acceptance tests (authorization vs b7b3ad3).

Covers the mandatory gates: disabled bit-identical, acquisition unchanged
under identical seeds, homeostasis rejected, detach = complete state flush,
sidecar round-trip / missing / stale / rollback-restoration.
Real substrate, 3-trial acquisitions with fixed seeds (deterministic).
"""
import json

import pytest

from fly.api import FlySubstrate, InputEvent, StimulusPort, SchemaError
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

CUE = (15957, 16327)
SEEDS = (4_300_001, 4_300_002, 4_300_003)


def _arc(enabled=True):
    return ArcRegulator(ArcConfig(enable_consolidation=True,
                                  enable_homeostasis=False, persistent_C=True),
                        enabled=enabled)


def _trial(sub, seed):
    return sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed, ports=(
        StimulusPort("cue", CUE, 200.0, slot=1, role="cue"),)))


@pytest.fixture(scope="module")
def substrates():
    a = FlySubstrate.from_snapshot(); a.initialize(); a.resume(); a.learning.arm()
    b = FlySubstrate.from_snapshot(); b.initialize(); b.resume(); b.learning.arm()
    b.attach_consolidation(_arc(enabled=True))
    c = FlySubstrate.from_snapshot(); c.initialize(); c.resume(); c.learning.arm()
    c.attach_consolidation(_arc(enabled=False))
    return a, b, c


def test_acquisition_unchanged_and_disabled_bit_identical(substrates):
    a, b, c = substrates
    for seed in SEEDS[:2]:
        _trial(a, seed); _trial(b, seed); _trial(c, seed)
    ha, hb, hc = (weight_matrix_hash(s.matrix) for s in (a, b, c))
    assert ha == hb == hc  # enabled (positive deltas -> attenuation 1) AND disabled
    assert b._arc.state.M and b._arc.state.C  # consolidation bookkeeping active
    assert not c._arc.state.M and not c._arc.state.C  # disabled arc stays inert


def test_homeostasis_rejected(substrates):
    a, _, _ = substrates
    bad = ArcRegulator(ArcConfig(enable_consolidation=True, enable_homeostasis=True))
    with pytest.raises(ValueError):
        a.attach_consolidation(bad)


def test_detach_flush_no_hidden_state(substrates):
    a, b, _ = substrates
    b.detach_consolidation()
    assert b._arc is None and not b._arc_prev_w and not b._arc_pristine_w
    with pytest.raises(RuntimeError):
        b.save_arc_checkpoint("unused.json")
    with pytest.raises(RuntimeError):
        b.load_arc_checkpoint("unused.json")
    _trial(a, SEEDS[2]); _trial(b, SEEDS[2])  # post-detach trial == never-attached
    assert weight_matrix_hash(a.matrix) == weight_matrix_hash(b.matrix)


def test_sidecar_roundtrip_missing_stale_rollback(substrates, tmp_path):
    _, b, _ = substrates
    b.attach_consolidation(_arc(enabled=True))  # fresh arc; state currently empty
    _trial(b, SEEDS[0])  # NOTE: matrix already learned; bookkeeping test only
    saved = b._arc.state.to_dict()
    p = tmp_path / "arc.json"
    b.save_arc_checkpoint(p)
    # round-trip into a fresh attached substrate (no sim needed)
    e = FlySubstrate.from_snapshot(); e.initialize(); e.resume()
    e.attach_consolidation(_arc(enabled=True))
    e.load_arc_checkpoint(p)
    assert e._arc.state.to_dict() == saved
    # missing sidecar -> pristine consolidation state, no hidden state
    e.load_arc_checkpoint(tmp_path / "absent.json")
    assert not e._arc.state.C and not e._arc.state.M
    # stale/incompatible sidecar -> SchemaError, never silent reuse
    bad = tmp_path / "stale.json"
    bad.write_text(json.dumps({"format": "icarus-arc-state/0.0", "state": {}}))
    with pytest.raises(SchemaError):
        e.load_arc_checkpoint(bad)
    # rollback/restoration: mutate state then restore the saved snapshot
    _trial(b, SEEDS[1])
    assert b._arc.state.to_dict() != saved
    b.load_arc_checkpoint(p)
    assert b._arc.state.to_dict() == saved
