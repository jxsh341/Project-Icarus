"""Tests for the acquisition WINDOW on the substrate API.

The substrate's learning path was refactored so that the (pre, post)
eligibility rule lives in ONE place (``fly.plasticity.eligible_pairs``) and
is shared with the training driver. That is a refactor of a FROZEN path, so
these tests pin the two properties that make it safe:

1. The default window is the FROZEN L1 definition, and it produces the same
   weights the pre-refactor inline rule produced.
2. The registered mechanism arm is EXPRESSIBLE through the substrate API --
   the thing that was impossible before, because the arm lived only in
   ``TrainingRun``.

The eligibility rule itself is unit-tested here on a small net, where the
expected pairs can be written out by hand.
"""

import numpy as np
import pytest
from scipy import sparse

from fly.api import FlySubstrate, InputEvent, StimulusPort
from fly.plasticity import (HebbianRule, PlasticityConfig, Semantics,
                            StabilityThresholds, WINDOW_HOPS_LEG1,
                            WINDOW_HOPS_LEG2, eligible_pairs)


# ---- the eligibility rule --------------------------------------------------

def _net():
    """cue(0) -> a(1); a(1) -> b(2); cue(0) -> c(3).

    Leg-1 of the cue: a and c. Leg-2 (cue-gated): a->b and c->b, if b is
    reachable from a or c.
    """
    rows = [0, 0, 1, 3]
    cols = [1, 3, 2, 2]
    data = [10.0, 10.0, 10.0, 10.0]
    m = sparse.csr_matrix((data, (rows, cols)), shape=(4, 4))
    m.sort_indices()
    return m


def test_leg1_yields_only_the_cues_own_targets():
    m = _net()
    rates = {0: 100.0, 1: 50.0, 2: 40.0, 3: 30.0}
    pairs = list(eligible_pairs(m, [0, 1, 2, 3], {0: 0, 1: 1, 2: 2, 3: 3},
                                [0], rates, WINDOW_HOPS_LEG1))
    # exactly the cue's own 1-hop targets, with the CUE's rate as pre-rate
    assert pairs == [(0, 1, 100.0, 50.0), (0, 3, 100.0, 30.0)]


def test_leg2_adds_cue_gated_pairs_with_the_cues_rate():
    m = _net()
    rates = {0: 100.0, 1: 50.0, 2: 40.0, 3: 30.0}
    pairs = list(eligible_pairs(m, [0, 1, 2, 3], {0: 0, 1: 1, 2: 2, 3: 3},
                                [0], rates, WINDOW_HOPS_LEG2))
    leg2 = [p for p in pairs if p[0] != 0]
    # (a -> b) and (c -> b), and the PRE-RATE IS THE CUE'S RATE -- that is
    # what "cue-gated" means: the intermediate neuron's own rate is not the
    # eligibility source.
    assert leg2 == [(1, 2, 100.0, 40.0), (3, 2, 100.0, 40.0)]


def test_leg2_is_cue_gated_not_open_eligibility():
    """The leg-2 pre-rate is the CUE's rate, never the intermediate's.

    This is what "cue-gated" means, and it is the property that separates
    the arm from open-ended 2-hop eligibility: the potentiation is driven
    by the cue's own activity against the post-synaptic rate, so the
    intermediate neuron's own firing rate never enters the update.

    The gate is therefore (a) the CUE fired and (b) the POST-synaptic
    neuron fired. The intermediate's rate is not consulted -- the
    pre-refactor registered arm behaves the same way, and the refactor
    reproduces it exactly.
    """
    m = _net()
    # The intermediate (1) is SILENT, and the leg-2 pair is still eligible:
    # the gate is the cue, not the intermediate.
    rates = {0: 100.0, 1: 0.0, 2: 40.0, 3: 30.0}
    pairs = list(eligible_pairs(m, [0, 1, 2, 3], {0: 0, 1: 1, 2: 2, 3: 3},
                                [0], rates, WINDOW_HOPS_LEG2))
    leg2 = [p for p in pairs if p[0] != 0]
    assert leg2, "the silent intermediate wrongly removed the pair"
    # ... and the pre-rate is the CUE's rate in every one of them, never
    # the intermediate's own (which is 0.0 here).
    assert all(p[2] == 100.0 for p in leg2), leg2


def test_leg2_requires_the_post_synaptic_neuron_to_have_fired():
    """The post-synaptic rate IS a gate: a silent post neuron is skipped."""
    m = _net()
    rates = {0: 100.0, 1: 50.0, 2: 0.0, 3: 30.0}
    pairs = list(eligible_pairs(m, [0, 1, 2, 3], {0: 0, 1: 1, 2: 2, 3: 3},
                                [0], rates, WINDOW_HOPS_LEG2))
    assert not [p for p in pairs if p[1] == 2], "a silent post neuron was eligible"


def test_leg2_is_skipped_entirely_when_the_cue_is_silent():
    m = _net()
    rates = {0: 0.0, 1: 50.0, 2: 40.0, 3: 30.0}
    for window in (WINDOW_HOPS_LEG1, WINDOW_HOPS_LEG2):
        assert list(eligible_pairs(m, [0, 1, 2, 3], {0: 0, 1: 1, 2: 2, 3: 3},
                                   [0], rates, window)) == []


def test_an_unrecognised_window_is_refused_not_downgraded():
    m = _net()
    rates = {0: 100.0}
    with pytest.raises(ValueError):
        list(eligible_pairs(m, [0], {0: 0}, [0], rates, 3))


# ---- the substrate API -----------------------------------------------------

def _substrate():
    m = _net()
    return FlySubstrate(m, [0, 1, 2, 3], readout_body_id=2)


def _cue_event(seed=11):
    return InputEvent(duration_ms=200.0, seed=seed,
                      ports=(StimulusPort("cue", (0,), 200.0, slot=1, role="cue"),))


def test_the_default_window_is_the_frozen_l1_definition():
    s = _substrate()
    s.initialize()
    s.learning.arm()
    assert s.learning.window_hops == WINDOW_HOPS_LEG1
    s.resume()


def test_the_substrate_api_can_express_the_mechanism_arm():
    """THE POINT OF THE CHANGE: the arm is reachable through the substrate."""
    s = _substrate()
    s.initialize()
    s.learning.arm(window_hops=WINDOW_HOPS_LEG2)
    assert s.learning.window_hops == WINDOW_HOPS_LEG2
    s.resume()
    # it is carried in the exported state, so a restored substrate keeps it
    assert s.export_state()["learning"]["window_hops"] == WINDOW_HOPS_LEG2
    imported = FlySubstrate.import_state(s.export_state())
    assert imported.learning.window_hops == WINDOW_HOPS_LEG2


def test_arming_never_silently_changes_the_mechanism():
    """arm() with no window argument keeps the current window."""
    s = _substrate()
    s.initialize()
    s.learning.arm(window_hops=WINDOW_HOPS_LEG2)
    s.learning.arm()          # re-arm with the default config
    assert s.learning.window_hops == WINDOW_HOPS_LEG2
    s.learning.arm(config=None, window_hops=WINDOW_HOPS_LEG1)
    assert s.learning.window_hops == WINDOW_HOPS_LEG1


def test_arming_with_an_unrecognised_window_is_refused():
    s = _substrate()
    s.initialize()
    with pytest.raises(ValueError):
        s.learning.arm(window_hops=7)


def test_the_leg1_path_is_unchanged_by_the_refactor():
    """The FROZEN path: the same weights as the pre-refactor inline rule.

    The reference is the pre-refactor implementation, re-expressed here:
    the cue's own 1-hop targets, with the cue's rate as the pre-rate.
    """
    def reference(matrix, node_ids, idx_of, cue_bodies, rates):
        targets = {}
        for cue_id in cue_bodies:
            ci = idx_of[cue_id]
            lo, hi = matrix.indptr[ci], matrix.indptr[ci + 1]
            targets[ci] = [int(matrix.indices[k]) for k in range(lo, hi)]
        out = []
        for ci, tgts in targets.items():
            pre_id = node_ids[ci]
            if rates.get(pre_id, 0.0) <= 0:
                continue
            for tj in tgts:
                if rates.get(node_ids[tj], 0.0) > 0:
                    out.append((ci, tj, rates[node_ids[ci]], rates[node_ids[tj]]))
        return out

    m = _net()
    rates = {0: 100.0, 1: 50.0, 2: 40.0, 3: 30.0}
    idx_of = {0: 0, 1: 1, 2: 2, 3: 3}
    ref = reference(m, [0, 1, 2, 3], idx_of, [0], rates)
    new = list(eligible_pairs(m, [0, 1, 2, 3], idx_of, [0], rates, WINDOW_HOPS_LEG1))
    assert sorted(ref) == sorted(new)
