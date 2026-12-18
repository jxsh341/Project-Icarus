"""B1 tag-and-capture prototype tests — the five binding acceptance conditions
plus regression tests for the five implementation-review corrections.

Isolated prototype: synthetic 6x6 structural matrix, no substrate, no
operational-pathway coupling. Each test names the condition it verifies.
"""
import json
import math

import pytest
from scipy import sparse

from fly.tag_capture import (TagConfig, EligibilityTags, CaptureMode,
                             capture, erase_pathway, structure_hash)


def make_matrix():
    """6x6 CSR with a fixed structural edge set (stored, incl. one zero)."""
    rows, cols, vals = [], [], []
    edges = [(0, 3, 4.0), (1, 3, 5.0), (2, 4, 6.0), (3, 4, 0.0),
             (4, 5, 7.0), (5, 3, 2.0), (0, 4, 1.5), (2, 5, 3.0)]
    for r, c, v in edges:
        rows.append(r)
        cols.append(c)
        vals.append(v)
    return sparse.csr_matrix((vals, (rows, cols)), shape=(6, 6))


CFG = TagConfig(tau_tag=10.0, theta_tag=0.5, eta_c=2.0, c_max=3.0, w_max=766.0)
A_EDGES = [(0, 3), (1, 3)]    # association A's eligible pathway
B_EDGES = [(2, 4), (2, 5)]    # association B's pathway
OFF_EDGES = [(4, 5), (5, 3)]  # structural edges outside both pathways


# ---------------------------------------------------------------------------
# The five binding acceptance conditions
# ---------------------------------------------------------------------------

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
                       mode=CaptureMode.REPEATED)  # explicit mode keeps tags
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


# ---------------------------------------------------------------------------
# Implementation-review corrections (five) — regression tests
# ---------------------------------------------------------------------------

def signed_matrix():
    """Variant of make_matrix with NEGATIVE structural weights."""
    rows = [0, 1, 2, 3, 4, 5]
    cols = [3, 3, 4, 4, 5, 3]
    vals = [-4.0, 5.0, 6.0, 0.0, 7.0, -2.5]
    return sparse.csr_matrix((vals, (rows, cols)), shape=(6, 6))


def test_correction_a_signed_weight_erasure_floor():
    """Correction (a): the erasure floor is applied on MAGNITUDE — a
    negative weight decays proportionally like a positive one and is
    floored only near zero, never zeroed merely for being negative."""
    w = signed_matrix()
    # small dose: both signs decay proportionally, NEITHER is floored
    w2, _ = erase_pathway(w, None, [(0, 3), (1, 3)], decay_fraction=0.1)
    f = math.exp(-0.1)
    assert math.isclose(float(w2[0, 3]), -4.0 * f, rel_tol=1e-12)
    assert math.isclose(float(w2[1, 3]), 5.0 * f, rel_tol=1e-12)
    # huge dose: both signs floor to exactly 0.0
    w3, _ = erase_pathway(w, None, [(0, 3), (1, 3)], decay_fraction=25.0)
    assert float(w3[0, 3]) == 0.0 and float(w3[1, 3]) == 0.0


def test_correction_b_input_validation():
    """Correction (b): decay_fraction and decay steps must be finite and
    >= 0; TagConfig fields must be finite (NaN/inf rejected)."""
    w = make_matrix()
    for bad in (-1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            erase_pathway(w, None, A_EDGES, decay_fraction=bad)
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    for bad in (-0.5, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            tags.decay(steps=bad)
    for bad in (float("nan"), float("inf"), 0.0, -1.0):
        with pytest.raises(ValueError):
            TagConfig(tau_tag=bad, theta_tag=0.5, eta_c=2.0, c_max=3.0, w_max=766.0)
        with pytest.raises(ValueError):
            TagConfig(tau_tag=10.0, theta_tag=0.5, eta_c=bad, c_max=3.0, w_max=766.0)


def test_correction_c_honest_capture_accounting():
    """Correction (c): capture reports and consumes exactly the updates it
    actually applied — and with structure binding, a tagged edge absent
    from the supplied matrix is IMPOSSIBLE to slip past silently: the
    structure mismatch is a hard error, not a silent skip."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    w2, rep = capture(tags, w, signal=1.0, pathway=A_EDGES)
    assert rep["captured_n"] == 2 and rep["skipped_absent"] == []
    assert tags.tags() == {}  # exactly the applied updates were consumed
    # single-capture contract: a second identical C captures nothing
    w3, rep3 = capture(tags, w2, signal=1.0, pathway=A_EDGES)
    assert rep3["captured_n"] == 0 and (w3 != w2).nnz == 0
    # a matrix MISSING the tagged edge is structurally different: hard error
    coo = w.tocoo(copy=True)
    keep = [k for k, (r, c) in enumerate(zip(coo.row, coo.col))
            if (int(r), int(c)) != A_EDGES[0]]
    w_missing = sparse.coo_matrix((coo.data[keep],
                                   (coo.row[keep], coo.col[keep])),
                                  shape=coo.shape).tocsr()
    tags2 = EligibilityTags(CFG)
    tags2.tag(A_EDGES, w)
    with pytest.raises(RuntimeError, match="structure mismatch"):
        capture(tags2, w_missing, signal=1.0, pathway=A_EDGES)
    assert tags2.age_of_capture(A_EDGES[0]) == 1.0  # not consumed


def test_correction_d_explicit_repeated_capture_mode():
    """Correction (d): SINGLE is the default contract; repeated capture of
    the same tag requires the explicitly named CaptureMode.REPEATED."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    # default = SINGLE: first capture applies and consumes
    w1, rep1 = capture(tags, w, signal=1.0, pathway=A_EDGES)
    assert rep1["mode"] == "single" and rep1["captured_n"] == 2
    assert tags.tags() == {}
    # REPEATED must be requested explicitly and keeps tags across captures
    tags_r = EligibilityTags(CFG)
    tags_r.tag(A_EDGES, w)
    wr1, rr1 = capture(tags_r, w, signal=1.0, pathway=A_EDGES,
                       mode=CaptureMode.REPEATED)
    assert rr1["mode"] == "repeated" and tags_r.tags() == {e: 1.0 for e in A_EDGES}
    wr2, rr2 = capture(tags_r, wr1, signal=1.0, pathway=A_EDGES,
                       mode=CaptureMode.REPEATED)
    assert rr2["captured_n"] == 2  # captured again under the explicit mode
    for i, j in A_EDGES:
        assert math.isclose(float(wr2[i, j]) - float(wr1[i, j]),
                            CFG.eta_c * 1.0, rel_tol=1e-12)
    # a bare string is not a mode
    with pytest.raises(TypeError):
        capture(tags_r, w, signal=1.0, pathway=A_EDGES, mode="repeated")


def test_correction_e_structure_identity_binding():
    """Correction (e): the tag store binds a structural identity and
    rejects mismatched matrices; rebinding is explicit and clears tags;
    a value-changed matrix with the SAME structure is accepted
    (value-blind, matching HebbianRule's structural-edge semantics)."""
    w = make_matrix()
    tags = EligibilityTags(CFG)
    tags.tag(A_EDGES, w)
    s_w = tags.checkpoint()
    assert json.loads(s_w)["structure"] == structure_hash(w)
    # same structure, different values: accepted, capture works
    coo = w.tocoo(copy=True)
    data = coo.data.copy()
    data[0] = 99.0
    w_vals = sparse.coo_matrix((data, (coo.row, coo.col)), shape=coo.shape).tocsr()
    assert structure_hash(w_vals) == structure_hash(w)
    w2, rep = capture(tags, w_vals, signal=1.0, pathway=A_EDGES)
    assert rep["captured_n"] == 2
    # different structure (drops (2,5), adds (1,4)): rejected everywhere
    rows = [0, 1, 2, 3, 4, 5, 0, 1]
    cols = [3, 3, 4, 4, 5, 3, 4, 4]
    vals = [4.0, 5.0, 6.0, 0.0, 7.0, 2.0, 1.5, 3.0]
    w_other = sparse.csr_matrix((vals, (rows, cols)), shape=(6, 6))
    assert structure_hash(w_other) != structure_hash(w)
    tags3 = EligibilityTags(CFG)
    tags3.tag(A_EDGES, w)
    with pytest.raises(RuntimeError, match="structure mismatch"):
        tags3.tag([(1, 4)], w_other)          # (1,4) exists ONLY in w_other
    with pytest.raises(RuntimeError, match="structure mismatch"):
        capture(tags3, w_other, signal=1.0, pathway=A_EDGES)
    with pytest.raises(RuntimeError, match="structure mismatch"):
        erase_pathway(w_other, tags3, A_EDGES, decay_fraction=1.0)
    # explicit rebind clears tags and adopts the new structure
    s = tags3.bind_structure(w_other, force=True)
    assert s == structure_hash(w_other) and tags3.tags() == {}
    # checkpoint roundtrip preserves the binding
    t4 = EligibilityTags.from_checkpoint(tags.checkpoint(), CFG)
    with pytest.raises(RuntimeError):
        t4.tag([(0, 1)], w_other)
