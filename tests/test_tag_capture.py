"""B1 tag-and-capture prototype tests — the five binding acceptance conditions.

Isolated prototype: synthetic 6x6 structural matrix, no substrate, no
operational-pathway coupling. Each test names the condition it verifies.
"""
import math

import numpy as np
import pytest
from scipy import sparse

from fly.tag_capture import TagConfig, EligibilityTags, capture, erase_pathway


def make_matrix():
    """6x6 CSR with a fixed structural edge set (stored, incl. one zero)."""
    rows, cols, vals = [], [], []
    edges = [(0, 3, 4.0), (1, 3, 5.0), (2, 4, 6.0), (3, 4, 0.0),
             (4, 5, 7.0), (5, 3, 2.0), (0, 4, 1.5), (2, 5, 3.0)]
    for r, c, v in edges:
        rows.append(r); cols.append(c); vals.append(v)
    return sparse.csr_matrix((vals, (rows, cols)), shape=(6, 6))


CFG = TagConfig(tau_tag=10.0, theta_tag=0.5, eta_c=2.0, c_max=3.0, w_max=766.0)
A_EDGES = [(0, 3), (1, 3)]   # association A's eligible pathway
B_EDGES = [(2, 4), (2, 5)]   # association B's pathway
OFF_EDGES = [(4, 5), (5, 3)]  # structural edges outside both pathways


def test_tag_specificity_only_eligible_changes_receive_tags():
    """Condition 1: tags are set only where an eligible (structural) edge
    exists; non-structural pairs and off-pathway edges stay untagged."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    n = tags.tag(A_EDGES + [(0, 1), (3, 3)], w)  # (0,1),(3,3) are not structural
    assert n == 2
    assert set(tags.tags()) == set(A_EDGES)
    # co-active but untagged edges: C alone must move nothing (negative arm)
    w2, rep = capture(tags, w, signal=CFG.c_max, pathway=OFF_EDGES)
    assert rep["captured_n"] == 0
    assert (w2 != w).nnz == 0


def test_capture_specificity_pathway_scoped():
    """Condition 2: C scoped to A captures only A's tagged edges; B's tags
    survive untouched (still eligible, not consumed by A's capture)."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES + B_EDGES, w)
    w2, rep = capture(tags, w, signal=2.0, pathway=A_EDGES)
    assert sorted(rep["captured"]) == sorted(A_EDGES)
    # B's weights bit-identical
    for i, j in B_EDGES:
        assert w2[i, j] == w[i, j]
    # B's tags still present with full value (not consumed by A's capture)
    assert tags.age_of_capture(B_EDGES[0]) == 1.0
    assert tags.age_of_capture(B_EDGES[1]) == 1.0
    # A's tags consumed by the single capture
    assert tags.age_of_capture(A_EDGES[0]) is None


def test_capture_requires_tag_above_threshold():
    """Condition 2 negative arm: a sub-threshold tag captures nothing."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    tags.decay(steps=CFG.tau_tag * math.log(1 / 0.4))  # tag -> 0.4 < theta
    w2, rep = capture(tags, w, signal=CFG.c_max, pathway=A_EDGES)
    assert rep["captured_n"] == 0
    assert (w2 != w).nnz == 0


def test_temporal_validity_decay_and_expiry():
    """Condition 3: tags decay exp(-dt/tau); capture strength scales with
    the surviving tag; tags below theta are never captured."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    # exact exponential: tau_tag * ln(2) steps halves the tag
    tags.decay(steps=CFG.tau_tag * math.log(2.0))
    v = tags.age_of_capture(A_EDGES[0])
    assert v is not None and math.isclose(v, 0.5, rel_tol=1e-12)
    # BOUNDARY: capture eligibility is STRICTLY above theta — a tag exactly
    # at theta_tag is NOT capturable (documented semantics, verified)
    assert not tags.capturable(A_EDGES[0])
    w0, rep0 = capture(tags, w, signal=2.0, pathway=A_EDGES)
    assert rep0["captured_n"] == 0 and (w0 != w).nnz == 0
    # just above theta: capture strength scales with the surviving tag
    tags_fresh = EligibilityTags(CFG)
    tags_fresh.tag(A_EDGES, w)
    tags_fresh.decay(steps=CFG.tau_tag * math.log(1 / 0.6))  # tag -> 0.6
    w2, rep = capture(tags_fresh, w, signal=2.0, pathway=A_EDGES)
    expected = CFG.eta_c * 2.0 * 0.6
    for i, j in A_EDGES:
        assert math.isclose(w2[i, j] - w[i, j], expected, rel_tol=1e-12)
    # long decay -> expiry (tag dropped entirely)
    tags2 = EligibilityTags(CFG)
    tags2.tag(A_EDGES, w)
    tags2.decay(steps=CFG.tau_tag * 40.0)
    assert tags2.age_of_capture(A_EDGES[0]) is None
    assert tags2.tags() == {}


def test_association_isolation():
    """Condition 4: capturing A leaves unrelated association B's weights
    bit-identical, even though B's tags exist and B is structurally valid."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES + B_EDGES, w)
    # pre-modify B's weights to non-baseline values (B is a real association)
    coo = w.tocoo(copy=True)
    pos_of = {(int(r), int(c)): k for k, (r, c) in enumerate(zip(coo.row, coo.col))}
    data = coo.data.copy()
    for i, j in B_EDGES:
        data[pos_of[(i, j)]] = w[i, j] + 0.25
    w = sparse.coo_matrix((data, (coo.row, coo.col)), shape=coo.shape).tocsr()
    b_before = {e: float(w[e]) for e in B_EDGES}

    w2, _ = capture(tags, w, signal=CFG.c_max, pathway=A_EDGES)
    for e, v in b_before.items():
        assert float(w2[e]) == v  # bit-identical
    off_before = {e: float(w[e]) for e in OFF_EDGES}
    for e, v in off_before.items():
        assert float(w2[e]) == v


def test_erasure_compatibility_and_tag_clearing():
    """Condition 5: erasing association X (a) clears X's tags FIRST,
    (b) floors X's captured weights, and (c) leaves Y's captured weights
    bit-intact. Tags never protect a weight from decay."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES + B_EDGES, w)
    # capture both associations' tags (their weights are now 'captured' state)
    w_cap, _ = capture(tags, w, signal=2.0, pathway=A_EDGES + B_EDGES,
                       clear_captured=False)  # keep tags to prove clearing works
    assert set(tags.tags()) == set(A_EDGES + B_EDGES)

    # erase A: tags cleared first, then weights decayed
    w2, rep = erase_pathway(w_cap, tags, A_EDGES, decay_fraction=25.0)
    assert rep["cleared_tags"] == 2
    assert tags.age_of_capture(A_EDGES[0]) is None
    assert tags.age_of_capture(A_EDGES[1]) is None
    # A's edges floored to zero (decay 25 tau >> any weight)
    for i, j in A_EDGES:
        assert float(w2[i, j]) == 0.0
    # B's captured weights bit-intact
    for i, j in B_EDGES:
        assert float(w2[i, j]) == float(w_cap[i, j])
    # B's tags survive A's erasure
    assert tags.age_of_capture(B_EDGES[0]) == 1.0

    # erasing B afterwards still works (captured state is erasable)
    w3, _ = erase_pathway(w2, tags, B_EDGES, decay_fraction=25.0)
    for i, j in B_EDGES:
        assert float(w3[i, j]) == 0.0
    assert tags.tags() == {}


def test_capture_composes_v_clip_and_w_max():
    """Composition safety: zeroed edges stay dead; w_max bound respected."""
    w = make_matrix()
    cfg = TagConfig(tau_tag=10.0, theta_tag=0.5, eta_c=2.0, c_max=3.0, w_max=2.0)
    tags2 = EligibilityTags(cfg)
    tags2.tag([(0, 4)], w)  # 1.5 + eta_c*c_max = 1.5+6 = 7.5 -> clipped to 2.0
    w2, rep = capture(tags2, w, signal=cfg.c_max, pathway=[(0, 4)])
    assert float(w2[0, 4]) == pytest.approx(2.0)
    # zeroed edge stays dead even if tagged
    tags3 = EligibilityTags(cfg)
    n = tags3.tag([(3, 4)], w)
    assert n == 1  # structural edge exists, tag set
    w3, rep3 = capture(tags3, w, signal=cfg.c_max, pathway=[(3, 4)])
    assert float(w3[3, 4]) == 0.0


def test_signal_validation_and_immutable_input():
    """C bounds enforced; input matrix never mutated by capture."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    before = w.copy()
    with pytest.raises(ValueError):
        capture(tags, w, signal=CFG.c_max + 0.1, pathway=A_EDGES)
    with pytest.raises(ValueError):
        capture(tags, w, signal=-0.1, pathway=A_EDGES)
    w2, _ = capture(tags, w, signal=1.0, pathway=A_EDGES)
    assert (w != before).nnz == 0  # input untouched
    assert (w2 != before).nnz == 2


def test_checkpoint_roundtrip():
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    tags.decay(steps=3.0)
    state = tags.checkpoint()
    tags2 = EligibilityTags.from_checkpoint(state, CFG)
    assert tags2.tags() == tags.tags()
    with pytest.raises(RuntimeError):
        EligibilityTags.from_checkpoint(state, TagConfig(
            tau_tag=11.0, theta_tag=0.5, eta_c=2.0, c_max=3.0, w_max=766.0))


def test_config_validation():
    with pytest.raises(ValueError):
        TagConfig(tau_tag=0, theta_tag=0.5, eta_c=2.0, c_max=3.0, w_max=766.0)
    with pytest.raises(ValueError):
        TagConfig(tau_tag=10.0, theta_tag=1.5, eta_c=2.0, c_max=3.0, w_max=766.0)
