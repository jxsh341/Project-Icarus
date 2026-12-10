"""Consolidation: C dynamics, attenuation semantics, M invariants I1-I4."""
import pytest

from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.consolidation import (attenuation_for, consolidation_step,
                                      record_applied, reconcile)

P = (0, 1)


def _primed_state(a_pre=8.0, e=1.0):
    s = ArcState()
    s.A[P[0]] = a_pre
    s.E[P] = e
    return s


def test_c_grows_with_induction_and_eligibility():
    cfg = ArcConfig()
    s = _primed_state()
    consolidation_step(s, {}, cfg)
    assert s.C[P] > 0.0
    c1 = s.C[P]
    consolidation_step(s, {}, cfg)
    assert s.C[P] > c1  # still growing (saturating)


def test_no_consolidation_without_induction():
    cfg = ArcConfig()
    s = _primed_state(a_pre=0.0)  # eligibility present, induction absent
    consolidation_step(s, {}, cfg)
    assert s.C[P] == 0.0


def test_contradiction_deconsolidates():
    cfg = ArcConfig()
    s = _primed_state()
    s.M[P] = 5.0
    s.C[P] = 0.8
    consolidation_step(s, {P: -1.0}, cfg)  # opposite sign to M
    assert s.C[P] < 0.8


def test_attenuation_interference_vs_reinforcement():
    cfg = ArcConfig()
    s = ArcState()
    s.M[P] = 5.0
    s.C[P] = 0.8
    # interference (opposite sign to M): attenuated
    assert attenuation_for(s, P, -1.0, cfg) == pytest.approx(1.0 - 0.9 * 0.8)
    # reinforcement (same sign): untouched
    assert attenuation_for(s, P, +1.0, cfg) == 1.0
    # unconsolidated edge: baseline
    assert attenuation_for(s, (9, 9), -1.0, cfg) == 1.0
    # below threshold: baseline even with M
    s.C[P] = 0.1
    assert attenuation_for(s, P, -1.0, cfg) == 1.0


def test_reconcile_invariants():
    cfg = ArcConfig()
    # I1: |M| <= |total_mod| (projection)
    assert reconcile(10.0, 4.0, cfg) == 4.0
    # I4: sign flip voids the record
    assert reconcile(5.0, -3.0, cfg) == 0.0
    # weight back at pristine: nothing to record
    assert reconcile(5.0, 0.0, cfg) == 0.0
    # normal case untouched
    assert reconcile(3.0, 5.0, cfg) == 3.0


def test_record_applied_only_above_threshold():
    cfg = ArcConfig()
    s = ArcState()
    s.C[P] = 0.1  # below threshold: nothing recorded
    record_applied(s, P, 2.0, 5.0, cfg)
    assert s.M.get(P, 0.0) == 0.0
    s.C[P] = 0.8
    record_applied(s, P, 2.0, 5.0, cfg)
    assert s.M[P] == 2.0
    # another write exceeding the total mod gets projected (I1)
    record_applied(s, P, 10.0, 6.0, cfg)
    assert s.M[P] == 6.0


def test_m_never_enters_effective_weight_api():
    # structural guarantee: effective_weight only multiplies by g
    from icarus_arc.integration_interface import ArcRegulator
    r = ArcRegulator()
    r.state.M[P] = 100.0
    assert r.effective_weight(1, 3.0) == 3.0  # g=1, M ignored
