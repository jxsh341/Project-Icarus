"""Homeostasis: bounds, sign preservation, class filtering, w_eff formula."""
import pytest

from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.homeostasis import effective_weight, homeostasis_step
from icarus_arc.metrics import ei_mass


def test_bounds_and_sign():
    cfg = ArcConfig()
    s = ArcState()
    s.A[0] = 10.0  # far above target: g shrinks, clamped at g_min
    for _ in range(1000):
        homeostasis_step(s, {0: "exc"}, cfg)
    assert s.g[0] == cfg.g_min
    assert effective_weight(s, 0, -3.0) < 0.0  # sign preserved
    assert effective_weight(s, 0, 3.0) > 0.0
    s.A[0] = 0.0  # below target: g grows, clamped at g_max
    for _ in range(1000):
        homeostasis_step(s, {0: "exc"}, cfg)
    assert s.g[0] == cfg.g_max


def test_equilibrium_at_shared_target():
    cfg = ArcConfig()
    s = ArcState()
    s.A[0] = cfg.A_star
    s.g[0] = 1.3
    homeostasis_step(s, {0: "exc"}, cfg)
    assert s.g[0] == pytest.approx(1.3)  # A == A* => no change (fixed point)


def test_unknown_class_not_scaled():
    cfg = ArcConfig()
    s = ArcState()
    s.A[7] = 10.0
    homeostasis_step(s, {7: "unknown"}, cfg)
    assert 7 not in s.g  # untouched


def test_exc_inh_rates_differ():
    cfg = ArcConfig()
    se, si = ArcState(), ArcState()
    se.A[0] = si.A[0] = 10.0
    homeostasis_step(se, {0: "exc"}, cfg)
    homeostasis_step(si, {0: "inh"}, cfg)
    assert se.g[0] < si.g[0]  # excitatory scales faster (0.02 vs 0.005)


def test_ei_mass_and_ratio():
    s = ArcState()
    s.g[1] = 2.0
    edges = [(0, 1, 3.0), (0, 1, -1.0), (0, 2, 2.0)]
    m = ei_mass(s, edges)
    assert m["exc_mass"] == pytest.approx(2.0 * 3.0 + 1.0 * 2.0)
    assert m["inh_mass"] == pytest.approx(2.0 * 1.0)
    assert m["ei_ratio"] == pytest.approx(4.0)
