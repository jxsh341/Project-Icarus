"""Determinism + the disabled-Arc baseline-equivalence requirement."""
import numpy as np
from scipy import sparse

from fly.plasticity import HebbianRule, PlasticityConfig, Semantics
from icarus_arc.arc_config import ArcConfig
from icarus_arc.integration_interface import ArcRegulator


def _sequence(r):
    rates = {0: 200.0, 1: 50.0}
    pairs = [(0, 1, 200.0, 50.0)]
    for _ in range(8):
        r.observe_activity(rates)
        r.update_eligibility(pairs)
        r.update_consolidation({(0, 1): 1.0})
        r.record_applied((0, 1), 1.0, 5.0)
        r.update_homeostasis({0: "exc", 1: "exc"})
    return r


def test_identical_inputs_identical_state():
    a = _sequence(ArcRegulator())
    b = _sequence(ArcRegulator())
    assert a.state_dict() == b.state_dict()


def test_disabled_arc_is_inert():
    r = ArcRegulator(enabled=False)
    _sequence(r)
    assert r.state.to_dict() == ArcRegulator().state.to_dict()
    assert r.attenuation_for((0, 1), -1.0) == 1.0
    assert r.effective_weight(1, 3.0) == 3.0


def test_disabled_arc_bit_identical_hebbian_baseline():
    cfg = PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP, w_max=766.0)
    row = np.array([0, 0, 1], dtype=int)
    col = np.array([1, 2, 2], dtype=int)
    data = np.array([3.0, -2.0, 1.0])

    def run(with_arc):
        w = sparse.coo_matrix((data.copy(), (row, col)), shape=(3, 3)).tocsr()
        arc = ArcRegulator(enabled=False) if with_arc else None
        for _ in range(5):
            rule = HebbianRule(cfg)
            x = 200.0
            if arc is not None:
                x *= arc.attenuation_for((0, 1), 1.0)
            rule.observe_rate_pair(0, 1, w, x, 50.0)
            w = rule.apply(w)
        return w.toarray()

    assert np.array_equal(run(False), run(True))
