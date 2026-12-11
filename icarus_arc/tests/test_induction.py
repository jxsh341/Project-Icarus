"""Induction: trace math, threshold gating, cap, decay (spec §2.1)."""
import pytest

from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.induction import induction_step


def test_trace_math_exact():
    cfg = ArcConfig()
    s = ArcState()
    induction_step(s, {1: 100.0}, cfg)
    assert s.x[1] == pytest.approx(0.2 * 100.0)
    # x=20 > theta_A=5 -> A = 0 + 0.1*(20-5) = 1.5
    assert s.A[1] == pytest.approx(1.5)
    induction_step(s, {1: 100.0}, cfg)
    assert s.x[1] == pytest.approx(0.8 * 20.0 + 20.0)
    assert s.A[1] == pytest.approx(0.95 * 1.5 + 0.1 * (36.0 - 5.0))


def test_below_threshold_no_induction():
    cfg = ArcConfig(theta_A=50.0)
    s = ArcState()
    for _ in range(20):
        induction_step(s, {1: 1.0}, cfg)  # x -> 1.0 << theta_A
    assert s.A[1] == 0.0


def test_cap_and_decay():
    cfg = ArcConfig()
    s = ArcState()
    for _ in range(500):
        induction_step(s, {1: 200.0}, cfg)
    assert s.A[1] <= cfg.A_cap
    for _ in range(500):
        induction_step(s, {}, cfg)
    assert s.A[1] < 1e-6
    assert s.x[1] < 1e-6


def test_negative_rate_rejected():
    with pytest.raises(ValueError):
        induction_step(ArcState(), {1: -1.0}, ArcConfig())


def test_config_validation():
    with pytest.raises(ValueError):
        ArcConfig(rho_C=1.0)
    with pytest.raises(ValueError):
        ArcConfig(kappa_max=1.0)
    with pytest.raises(ValueError):
        ArcConfig(g_min=0.0)
    cfg = ArcConfig()
    assert ArcConfig.from_dict(cfg.to_dict()) == cfg
