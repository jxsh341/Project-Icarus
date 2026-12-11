"""Eligibility: exact sparse alignment with the L1 eligible-pair restriction.

On main, the eligible set is the cue's own 1-hop targets with positive pre
and post rates (the L1 driver semantics); there is no `eligible_pairs`
export on this branch, so the test constructs that set directly from the
matrix and checks Arc's sparse state matches it exactly.
"""
import numpy as np
import pytest
from scipy import sparse

from icarus_arc.arc_config import ArcConfig
from icarus_arc.arc_state import ArcState
from icarus_arc.eligibility import eligibility_step


def _tiny_matrix():
    # 0(cue) -> 1, 0 -> 2, 1 -> 2 (signed values irrelevant to eligibility)
    row = np.array([0, 0, 1])
    col = np.array([1, 2, 2])
    data = np.array([3.0, -2.0, 1.0])
    return sparse.coo_matrix((data, (row, col)), shape=(3, 3)).tocsr()


def test_sparse_matches_l1_eligible_set_exactly():
    m = _tiny_matrix()
    rates_hz = {0: 200.0, 1: 50.0, 2: 0.0}  # node 2 silent -> excluded
    # L1 eligible pairs: cue(0)'s 1-hop targets, both rates > 0
    row = m.getrow(0)
    pairs = [(0, int(j), rates_hz[0], rates_hz[int(j)])
             for j in row.indices if rates_hz[int(j)] > 0.0]
    assert pairs == [(0, 1, 200.0, 50.0)]  # (0,2) excluded: silent target
    s = ArcState()
    eligibility_step(s, pairs, ArcConfig())
    assert set(s.E) == {(0, 1)}
    # leg-2 pair (1,2) is NOT eligible under L1 and must not appear
    assert (1, 2) not in s.E
    # f = x*y/(x*y+sigma) with x=200, y=50: 10000/10100
    assert s.E[(0, 1)] == pytest.approx(10000.0 / 10100.0)


def test_decay_and_cap():
    cfg = ArcConfig()
    s = ArcState()
    pairs = [(0, 1, 200.0, 50.0)]
    for _ in range(100):
        eligibility_step(s, pairs, cfg)
    assert s.E[(0, 1)] <= cfg.E_cap
    for _ in range(300):
        eligibility_step(s, [], cfg)
    assert s.E[(0, 1)] < 1e-9


def test_zero_rate_pairs_excluded():
    s = ArcState()
    eligibility_step(s, [(0, 1, 0.0, 50.0), (0, 2, 200.0, 0.0)], ArcConfig())
    assert not s.E  # nothing eligible: no state stored (sparse stays empty)
