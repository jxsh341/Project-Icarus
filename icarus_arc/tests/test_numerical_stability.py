"""Numerical stability + the complete-system no-freeze bound (spec §7).

Prolonged MAXIMUM activity: C must stay strictly below 1 and the equilibrium
attenuation must respect the proved bound 1 - kappa_max*C* >= 0.1089.
"""
import math

import pytest

from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.consolidation import attenuation_for, consolidation_step
from icarus_arc.eligibility import eligibility_step
from icarus_arc.induction import induction_step

P = (0, 1)


def _drive(state, cfg, trials, rate, dw=1.0):
    for _ in range(trials):
        induction_step(state, {0: rate, 1: rate}, cfg)
        eligibility_step(state, [(0, 1, rate, rate)], cfg)
        consolidation_step(state, {P: dw}, cfg)
        state.assert_invariants()


def test_prolonged_max_activity_respects_no_freeze_bound():
    cfg = ArcConfig()
    s = ArcState()
    s.M[P] = 1.0
    _drive(s, cfg, 2000, 200.0, dw=1.0)  # same-sign: reinforcement path
    # The transient MAY touch the clamp at 1.0 (large G overshoot, spec
    # erratum v1.1.1), but attenuation never drops below 1-kappa_max = 0.1.
    assert s.C[P] <= 1.0
    # converged equilibrium: C* = K/(1+K), K=100 -> 0.9901 (ratio 0.01)
    assert s.C[P] == pytest.approx(100.0 / 101.0, abs=1e-6)
    att = attenuation_for(s, P, -1.0, cfg)  # interference
    assert att == pytest.approx(1.0 - 0.9 * (100.0 / 101.0), abs=1e-6)
    assert att > 0.1  # hard floor holds at every state, including C=1
    assert all(math.isfinite(v) for v in
               [s.x[0], s.A[0], s.E[P], s.C[P], s.M[P]])


def test_cessation_decays_protection_to_zero():
    cfg = ArcConfig()
    s = ArcState()
    s.M[P] = 1.0
    _drive(s, cfg, 300, 200.0)
    _drive(s, cfg, 1000, 0.0, dw=0.0)
    assert s.C[P] < 1e-3
    assert attenuation_for(s, P, -1.0, cfg) > 0.999  # full learning rate back


def test_contradiction_reopens_learning_route():
    cfg = ArcConfig()
    s = ArcState()
    s.M[P] = 1.0
    _drive(s, cfg, 300, 200.0, dw=1.0)
    c_before = s.C[P]
    _drive(s, cfg, 50, 200.0, dw=-1.0)  # contradictory activity
    assert s.C[P] < c_before


def test_zero_activity_from_start_no_nans():
    cfg = ArcConfig()
    s = ArcState()
    _drive(s, cfg, 100, 0.0, dw=0.0)
    assert s.C.get(P, 0.0) == 0.0
    assert s.A[0] == 0.0


def test_alternating_activity_stable():
    cfg = ArcConfig()
    s = ArcState()
    for i in range(200):
        _drive(s, cfg, 1, 200.0 if i % 2 == 0 else 0.0, dw=1.0)
    s.assert_invariants()


def test_reset():
    cfg = ArcConfig()
    s = ArcState()
    _drive(s, cfg, 10, 200.0)
    s.reset()
    assert s.to_dict() == ArcState().to_dict()
