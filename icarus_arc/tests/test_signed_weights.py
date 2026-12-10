"""Signed weights: Arc deltas go through the EXISTING V_CLIP path.

Uses fly.plasticity.HebbianRule directly (read-only import; nothing in fly/
is modified). Attenuation is applied to the rate before observe_rate_pair,
so delta = eta*(s*x)*y = s*(eta*x*y): the write itself is the stock rule.
"""
import numpy as np
import pytest
from scipy import sparse

from fly.plasticity import HebbianRule, PlasticityConfig, Semantics
from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.consolidation import attenuation_for


def _matrix(data):
    row = np.array([0, 0, 1], dtype=int)
    col = np.array([1, 2, 2], dtype=int)
    return sparse.coo_matrix((np.array(data, dtype=float), (row, col)),
                             shape=(3, 3)).tocsr()


def _run(weight, cfg, x_hz, y_hz, pair=(0, 1)):
    rule = HebbianRule(cfg)
    rule.observe_rate_pair(pair[0], pair[1], weight, x_hz, y_hz)
    return rule.apply(weight)


def test_vclip_zero_crossing_freeze_with_attenuation():
    cfg = PlasticityConfig(eta=1.0, semantics=Semantics.V_CLIP, w_max=766.0)
    w = _matrix([1.0, -2.0, 1.0])
    # negative edge at (0,2) potentiated through zero must freeze at 0
    out = _run(w, cfg, 5.0, 5.0, pair=(0, 2))
    assert out[0, 2] == 0.0  # -2 + 25 would cross: frozen at zero crossing


def test_vclip_dead_zero_stays_dead():
    cfg = PlasticityConfig(eta=1.0, semantics=Semantics.V_CLIP, w_max=766.0)
    w = _matrix([0.0, -2.0, 1.0])
    out = _run(w, cfg, 5.0, 5.0, pair=(0, 1))
    assert out[0, 1] == 0.0  # zeroed edge is dead; stays dead


def test_attenuation_scales_delta_through_stock_rule():
    cfg = PlasticityConfig(eta=1.0, semantics=Semantics.V_CLIP, w_max=766.0)
    w = _matrix([1.0, -2.0, 1.0])
    base = _run(w, cfg, 5.0, 5.0, pair=(0, 1))[0, 1]
    s = ArcState()
    s.M[(0, 1)] = 1.0
    s.C[(0, 1)] = 0.5
    acfg = ArcConfig()
    # interference: delta opposite sign to M -> scale x by (1-kappa*C)
    factor = attenuation_for(s, (0, 1), -1.0, acfg)
    att = _run(w, cfg, factor * 5.0, 5.0, pair=(0, 1))[0, 1]
    assert att - 1.0 == pytest.approx(factor * (base - 1.0))
    # reinforcement: factor 1.0 => bit-identical to baseline
    factor_r = attenuation_for(s, (0, 1), +1.0, acfg)
    assert factor_r == 1.0
    assert _run(w, cfg, factor_r * 5.0, 5.0, pair=(0, 1))[0, 1] == base


def test_wmax_cap_respected():
    cfg = PlasticityConfig(eta=1.0, semantics=Semantics.V_CLIP, w_max=2.0)
    w = _matrix([1.5, -2.0, 1.0])
    out = _run(w, cfg, 5.0, 5.0, pair=(0, 1))
    assert out[0, 1] == 2.0  # clipped at w_max
