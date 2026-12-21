"""Regression tests for the bridge-probe harness (amended protocol v5).

PURE tests: tiny in-memory matrices and stub run objects only - NO
simulate_lif, NO substrate, NO engine runs (the no-simulations authorization
boundary is respected). These exercise the ACTUAL code paths: arm
construction (T/C2 frozen rule vs C1 None), the per-trial C2 clamp and C1
separation as executed inside run_repetition's trial loop, and the measured
P3 shuffled-control verification.

NOTE on the run-path tests: the arm/trial logic was extracted into
module-level functions (arm_plasticity, construct_arm, run_arm_trials) so
they can be tested with stub TrainingRun objects; run_repetition delegates
to them unchanged.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import scipy.sparse as sparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import arc_wp01_bridge_exec as H  # noqa: E402
from arc_wp01_b1_exec import Suspend  # noqa: E402


def _tiny():
    """3x3 signed matrix: (0,1)=5.0 filler, (1,2)=7.0 'bridge', (2,0)=-3.0.
    Edge (0,1) stands in for a trainable non-bridge edge."""
    m = sparse.lil_matrix((3, 3))
    m[0, 1] = 5.0
    m[1, 2] = 7.0
    m[2, 0] = -3.0
    return m.tocsr()


BRIDGE = (1, 2)
NODES = [101, 102, 103]
RANK_A = [(2, 0)]  # the 'A1 footprint' (bridge and trainable edge are NOT A1)


class StubRun:
    """Stub TrainingRun: run_trial mimics the engine's behaviour (plasticity
    strengthens the trainable edge (0,1) toward the cue) WITHOUT any
    simulation - a deterministic mutation, no LIF, no substrate."""

    instances = []

    def __init__(self, matrix, node_ids, plasticity, guard, readout, run_id,
                 ckpt, lif_params=None):
        self.matrix = matrix
        self.plasticity = plasticity
        self.run_id = run_id
        self.specs = []
        StubRun.instances.append(self)

    def run_trial(self, spec):
        self.specs.append(spec)
        if self.plasticity is not None:  # engine ENABLED: train co-firing edge
            self.matrix[0, 1] = float(self.matrix[0, 1]) + 1.0
        return {"guard_fired": None}


@pytest.fixture(autouse=True)
def _reset_stubs(monkeypatch):
    StubRun.instances = []
    monkeypatch.setattr(H, "TrainingRun", StubRun)
    yield


def _noop_log(ev):
    pass


def _ledger():
    led = {"trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 1}
    return led, (lambda: None)


# ---- v5 arm construction: verified at the ACTUAL construction site ----
def test_arm_plasticity_rule():
    rule = object()
    assert H.arm_plasticity("T", rule) is rule
    assert H.arm_plasticity("C2", rule) is rule   # C2 DOES get the rule
    assert H.arm_plasticity("C1", rule) is None   # C1 gets None


def test_construct_arm_passes_correct_plasticity_per_arm():
    rule = object()
    guard = object()
    H.construct_arm("T", rule, guard, NODES, _tiny(), "rep", None)
    H.construct_arm("C2", rule, guard, NODES, _tiny(), "rep", None)
    H.construct_arm("C1", rule, guard, NODES, _tiny(), "rep", None)
    got = {s.run_id.split("-")[-1]: s.plasticity for s in StubRun.instances}
    assert got["T"] is rule
    assert got["C2"] is rule          # the v5 correction: C2 is NOT None
    assert got["C1"] is None
    # each arm must start from its OWN copy of the base matrix
    m0 = StubRun.instances[0].matrix
    m0[0, 1] = 999.0
    assert float(StubRun.instances[1].matrix[0, 1]) == 5.0


# ---- C2 clamp and C1 separation through the REAL trial loop ----
def _run_arm(arm, stub, led, commit, episodes=1):
    stats = {"episodes_run": 0, "probe_points": {}, "bridge_trajectory": []}
    H.run_arm_trials(stub, arm, stats, "rep", 1, 1, episodes,
                     BRIDGE, {(2, 0): -3.0}, RANK_A, led, commit,
                     _noop_log)
    return stats


def test_c2_clamp_applied_after_every_trial_in_real_loop():
    led, commit = _ledger()
    stub = StubRun(_tiny(), NODES, object(), None, H.MN9_L, "rep-C2", None)
    stats = _run_arm("C2", stub, led, commit, episodes=2)
    # 40 trials, the stub trains (0,1) each trial; the BRIDGE is untouched by
    # the stub but the clamp must still have been APPLIED and VERIFIED after
    # every trial:
    assert len(stats["bridge_trajectory"]) == 40
    assert all(rec["clamped"] is False and rec["pre_clamp"] == pytest.approx(7.0)
               for rec in stats["bridge_trajectory"])
    assert float(stub.matrix[BRIDGE]) == pytest.approx(7.0)


def test_c2_clamp_restores_a_trained_bridge_in_real_loop():
    led, commit = _ledger()
    stub = StubRun(_tiny(), NODES, object(), None, H.MN9_L, "rep-C2", None)

    original = StubRun.run_trial

    def train_bridge(self, spec):   # stub variant that also trains the BRIDGE
        self.matrix[0, 1] = float(self.matrix[0, 1]) + 1.0
        self.matrix[BRIDGE] = float(self.matrix[BRIDGE]) + 2.5
        return {"guard_fired": None}

    StubRun.run_trial = train_bridge
    try:
        stats = _run_arm("C2", stub, led, commit, episodes=1)
    finally:
        StubRun.run_trial = original
    assert all(rec["clamped"] is True for rec in stats["bridge_trajectory"])
    assert all(rec["pre_clamp"] == pytest.approx(7.0 + 2.5)
               for rec in stats["bridge_trajectory"])
    assert float(stub.matrix[BRIDGE]) == pytest.approx(7.0)  # restored EXACTLY


def test_c1_unchanged_check_is_separate_and_raises(monkeypatch):
    led, commit = _ledger()
    stub = StubRun(_tiny(), NODES, None, None, H.MN9_L, "rep-C1", None)
    stats = _run_arm("C1", stub, led, commit, episodes=1)
    assert all(rec["pre_clamp"] == pytest.approx(7.0)
               for rec in stats["bridge_trajectory"])
    # C1 received NO plasticity and NO clamp: give it a changed bridge ->
    # the separate unchanged check must raise, not silently clamp
    led2, commit2 = _ledger()
    stub2 = StubRun(_tiny(), NODES, None, None, H.MN9_L, "rep-C1b", None)

    def touch_bridge(self, spec):
        self.matrix[BRIDGE] = 50.0
        return {"guard_fired": None}

    monkeypatch.setattr(StubRun, "run_trial", touch_bridge)
    with pytest.raises(Suspend, match="C1"):
        _run_arm("C1", stub2, led2, commit2, episodes=1)


def test_c1_never_receives_plasticity_and_never_clamps():
    led, commit = _ledger()
    rule = object()
    stub = StubRun(_tiny(), NODES, H.arm_plasticity("C1", rule), None,
                   H.MN9_L, "rep-C1", None)
    assert stub.plasticity is None
    stats = _run_arm("C1", stub, led, commit)
    # nothing may restore the bridge in C1 (no clamp call path):
    assert all(rec.get("clamped", False) is False
               for rec in stats["bridge_trajectory"])


# ---- preregistered statistic / stopping (wording corrections) ----
def test_pair_statistic_is_minimum_not_median():
    vals = [0.0, 90.0]
    assert H.pair_statistic(vals) == 0.0
    assert float(np.median(vals)) == 45.0
    assert H.pair_statistic(vals) != float(np.median(vals))


def test_repetition_stops_only_when_all_three_arms_reach_criterion():
    assert H.repetition_stop_decision({"T": 42.0, "C2": 41.5, "C1": 44.0})
    assert not H.repetition_stop_decision({"T": 42.0, "C2": 41.0, "C1": 44.0})
    with pytest.raises(KeyError):
        H.repetition_stop_decision({"T": 50.0, "C2": 50.0})  # C1 missing


# ---- P3 shuffled control: MEASURED, not hardcoded ----
# control fixture: real body ids (the control maps the frozen constants)
NODES_CTRL = [14094, 919942, 12364, 10331, 201, 202]  # idx: cue,pre,post,mn9
BRIDGE_CTRL = (1, 2)   # 919942 -> 12364
RANK_A_CTRL = [(3, 4)]  # a fake 'A1' edge (10331 -> 201)


def _tiny_ctrl():
    m = sparse.lil_matrix((6, 6))
    m[0, 1] = 5.0   # trainable non-protected edge (cue -> bridge_pre)
    m[1, 2] = 7.0   # THE bridge
    m[3, 4] = -3.0  # A1 edge
    return m.tocsr()


def test_shuffled_cue_selection_excludes_protected_structures():
    # synthetic fixture mapping the frozen constants onto indices
    monkey_nodes = [14094, 919942, 12364, 10331] + list(range(200, 206))
    rank = [(1, 2), (3, 4)]  # A1-like edges (endpoints must be excluded)
    base = sparse.lil_matrix((10, 10))
    base[1, 2] = 7.0
    base[3, 4] = 5.0
    base = base.tocsr()
    for seed in (1, 34460461, 37569964, 999_999):
        cue = H.select_shuffled_cue(seed, monkey_nodes, base, rank)
        assert monkey_nodes[cue] not in (14094, 919942, 12364, 10331)
        assert cue not in {1, 2, 3, 4}  # no A1 endpoint
        # deterministic:
        assert H.select_shuffled_cue(seed, monkey_nodes, base, rank) == cue


def test_shuffled_control_measures_and_records_engine_diff(monkeypatch):
    led, commit = _ledger()
    base = _tiny_ctrl()
    # stub control run: plasticity ON -> trains (0,1), bridge untouched
    result = H.run_shuffled_control("rep", 1, NODES_CTRL, base,
                                    RANK_A_CTRL, object(),
                                    None, None, led, commit, _noop_log)
    assert result["bridge_bit_identical"] is True
    assert result["a1_bit_identical"] is True
    assert result["cue_presented_body"] not in (14094, 919942, 12364, 10331)
    # the engine diff is MEASURED: the stub's training on (0,1) must appear
    assert result["engine_diff_n_edges"] == 1
    diff = result["engine_diff_edges"][0]
    assert (diff["row"], diff["col"]) == (0, 1)
    assert diff["base"] == pytest.approx(5.0)
    assert diff["control"] == pytest.approx(25.0)  # +1.0 x 20 trials


def test_shuffled_control_raises_when_bridge_changes(monkeypatch):
    led, commit = _ledger()
    base = _tiny_ctrl()

    class BridgeTouchingRun(StubRun):
        def run_trial(self, spec):
            self.matrix[0, 1] = float(self.matrix[0, 1]) + 1.0
            self.matrix[BRIDGE_CTRL] = float(self.matrix[BRIDGE_CTRL]) + 0.25
            return {"guard_fired": None}

    monkeypatch.setattr(H, "TrainingRun", BridgeTouchingRun)
    with pytest.raises(Suspend, match="shuffled-control invariance violation"):
        H.run_shuffled_control("rep", 1, NODES_CTRL, base, RANK_A_CTRL,
                               object(), None, None, led, commit, _noop_log)


def test_shuffled_control_raises_when_a1_edge_changes(monkeypatch):
    led, commit = _ledger()
    base = _tiny_ctrl()

    class A1TouchingRun(StubRun):
        def run_trial(self, spec):
            self.matrix[3, 4] = float(self.matrix[3, 4]) - 0.1  # an A1 edge
            return {"guard_fired": None}

    monkeypatch.setattr(H, "TrainingRun", A1TouchingRun)
    with pytest.raises(Suspend, match="shuffled-control invariance violation"):
        H.run_shuffled_control("rep", 1, NODES_CTRL, base, RANK_A_CTRL,
                               object(), None, None, led, commit, _noop_log)


# ---- seed domains: distinct, verified-disjoint (review correction #1) ----
def test_control_seed_domain_disjoint_from_arms_and_probes():
    # the FROZEN rep seeds from the manifest - the complete deterministic
    # domains across ALL 8 frozen repetitions
    man = json.loads((ROOT / "results/arc_wp01/bridge_probe_manifest.json")
                     .read_text())
    rep_seeds = man["seed_space"]["rep_seeds"]
    assert len(rep_seeds) == 8
    rep = assert_disjoint_and_return(rep_seeds)
    # sanity on the domain sizes: 3 arms share the matched schedule, so
    # arm seeds are per (episode, trial); control has its own 20/rep
    assert rep["n_arm_seeds"] == 8 * 8 * 20
    assert rep["n_probe_seeds"] == 8 * 2 * 2
    assert rep["n_control_seeds"] == 8 * 20


def assert_disjoint_and_return(rep_seeds):
    arms, probes, controls = H.collect_seed_sets(rep_seeds)
    assert not (arms & probes), "arm/probe seed collision"
    assert not (arms & controls), "arm/control seed collision"
    assert not (probes & controls), "probe/control seed collision"
    report = H.assert_seed_disjointness(rep_seeds)
    assert report["disjoint"] is True
    return report


def test_control_offset_collides_with_nothing_in_arm_domain():
    # the arm domain spans rep_seed + 10_001 .. rep_seed + 80_020 and the
    # probe domain is rep_seed + 50_4xx/50_8xx; the control domain
    # rep_seed + 90_001..90_020 must clear both
    for t in range(1, 21):
        assert H.control_trial_seed(0, t) == 90_000 + t
        assert H.control_trial_seed(0, t) > 80_020          # clear of arms
        assert H.control_trial_seed(0, t) not in {50_400, 50_401,
                                                  50_800, 50_801}
    # the OLD domain (rep_seed + 20_000 + t) DID collide - regression guard:
    old = {20_000 + t for t in range(1, 21)}
    arms, _, _ = H.collect_seed_sets([0])
    assert old <= arms  # proves the old domain was inside the arm domain


def test_seed_disjointness_verifier_raises_on_collision(monkeypatch):
    monkeypatch.setattr(H, "CONTROL_SEED_OFFSET", 20_000)  # the old collision
    with pytest.raises(Suspend, match="seed domain collision"):
        H.assert_seed_disjointness([0])


def test_probe_seeds_use_their_own_domain():
    # probe seeds sit at +50_4xx/+50_8xx - inside neither the arm-block
    # arithmetic nor the control domain
    for ep, k in ((4, 0), (4, 1), (8, 0), (8, 1)):
        s = H.probe_seed(0, ep, k)
        assert s == 50_000 + 100 * ep + k
        assert 50_001 > s or s > 80_020 or s % 10_000 not in range(1, 21)


# ---- review-3 cardinality guard: duplicates WITHIN a domain must suspend ----
def test_cardinality_guard_passes_on_frozen_seeds():
    man = json.loads((ROOT / "results/arc_wp01/bridge_probe_manifest.json")
                     .read_text())
    rep_seeds = man["seed_space"]["rep_seeds"]
    report = H.assert_seed_disjointness(rep_seeds)
    assert report["expected_cardinality"] == {"arms": 1_280, "probes": 32,
                                              "controls": 160}
    assert report["n_arm_seeds"] == 1_280
    assert report["n_probe_seeds"] == 32
    assert report["n_control_seeds"] == 160
    assert report["disjoint"] is True


def test_cardinality_guard_suspends_on_intra_arm_collision():
    # two repetitions exactly one episode-block apart: rep2's episode-1 arm
    # seeds (R+10_000+10_001..10_020) coincide with rep1's episode-2 arm
    # seeds (R+20_001..20_020) -> 20 duplicates INSIDE the arm domain.
    # Cross-category intersection checks would still pass; the cardinality
    # guard must suspend (2,540 unique != expected 2,560).
    with pytest.raises(Suspend, match="seed cardinality mismatch"):
        H.assert_seed_disjointness([1_000_000, 1_000_000 + 10_000])


def test_cardinality_guard_suspends_on_probe_collision():
    # rep seeds 400 apart: rep2's episode-4 probe seeds equal rep1's
    # episode-8 probe seeds (2 duplicates inside the probe domain:
    # 6 unique != expected 8)
    with pytest.raises(Suspend, match="seed cardinality mismatch"):
        H.assert_seed_disjointness([2_000_000, 2_000_000 + 400])


def test_cardinality_guard_suspends_on_control_collision():
    # rep seeds 5 apart: the control blocks overlap by 15 (305 unique
    # != expected 320)
    with pytest.raises(Suspend, match="seed cardinality mismatch"):
        H.assert_seed_disjointness([3_000_000, 3_000_000 + 5])


def test_cardinality_guard_counts_scale_with_rep_count():
    # a single repetition must expect exactly its own domain sizes
    report = H.assert_seed_disjointness([7_000_000])
    assert report["expected_cardinality"] == {"arms": 160, "probes": 4,
                                              "controls": 20}


# ---- full engine diffs for ALL arms (review correction #2) ----
def test_arm_engine_diff_recorded_for_t_c2_and_c1():
    base = _tiny()
    rule = object()
    diffs = {}
    for arm in ("T", "C2", "C1"):
        stub = StubRun(_tiny(), NODES, H.arm_plasticity(arm, rule), None,
                       H.MN9_L, f"rep-{arm}", None)
        _run_arm(arm, stub, *_ledger())
        d = H.record_arm_engine_diff(stub, base)
        diffs[arm] = d
    # T and C2 trained the non-bridge edge: full diff shows base -> final
    for arm in ("T", "C2"):
        assert diffs[arm]["n_edges"] == 1
        e = diffs[arm]["edges"][0]
        assert (e["row"], e["col"]) == (0, 1)
        assert e["base"] == pytest.approx(5.0)
        assert e["final"] == pytest.approx(25.0)  # +1.0 x 20 trials
    # C1 (plasticity None): EMPTY diff - measured, not assumed
    assert diffs["C1"]["n_edges"] == 0
    assert diffs["C1"]["edges"] == []


def test_engine_diff_reports_added_and_removed_edges():
    base = sparse.lil_matrix((4, 4))
    base[0, 1] = 5.0
    base[2, 3] = 1.0
    base = base.tocsr()
    now = sparse.lil_matrix((4, 4))
    now[0, 1] = 9.0      # changed
    now[1, 2] = 3.0      # added
    # (2,3) removed entirely
    now = now.tocsr()
    d = H.engine_diff(now, base)
    got = {(e["row"], e["col"]): (e["base"], e["final"]) for e in d}
    assert got[(0, 1)] == (pytest.approx(5.0), pytest.approx(9.0))
    assert got[(1, 2)] == (pytest.approx(0.0), pytest.approx(3.0))
    assert got[(2, 3)] == (pytest.approx(1.0), pytest.approx(0.0))
    assert len(d) == 3


def test_run_repetition_records_diffs_for_every_arm():
    src = (ROOT / "scripts/arc_wp01_bridge_exec.py").read_text()
    # the wiring must record a diff per arm via the measured helper
    assert "record_arm_engine_diff(" in src
    assert 'for arm in ARMS:\n        out["arms"][arm]["engine_diff"]' in src


# ---- amended v5 identities and budget arithmetic ----
def test_amended_ceiling_and_budget():
    assert H.CEILING["trials"] == 4000
    arms = 160 * 3 * 8
    control = 20 * 8
    assert arms + control == H.CEILING["trials"]  # 3,840 + 160 = 4,000
    assert H.GRANT_SCOPE_FROZEN == {"trials": 4000, "probes": 160,
                                    "erasure_stages": 0, "repetitions": 8}


def test_frozen_identities_v6():
    assert H.BRIDGE_COMBINED == ("4e55ac1ea17eab559362ea9f9b65a7cd03433884d"
                                 "885dd8e41179bcd9134e7fd")
    assert H.V5_SUPERSEDED_COMBINED == ("630ddfe7d035f3194c12d821747983a43e4"
                                        "65a183ace85ef1b75b76514ef6fcd")
    assert H.V4_SUPERSEDED_COMBINED == ("940c04fa82991dea941b3498620a2c5367e0"
                                        "f06dbaf05fb08fb74e0804ae9424")
    assert H.SHARED_EPISODE4_FINAL_PROBE_POINT is True
    proto = json.loads((ROOT / "results/arc_wp01/bridge_probe_protocol.json")
                       .read_text())
    assert proto["execution_authorized"] is False
    assert proto["ceilings"]["trials"] == 4000
    assert proto["status"].startswith("FROZEN v6")
    assert proto["amendment"]["supersedes_combined_digest"] == \
        H.V5_SUPERSEDED_COMBINED
    # v6: window_hops=2 pinned for ALL arms
    assert proto["design"]["window_hops"]["value"] == 2
    assert "ALL THREE arms" in proto["design"]["window_hops"]["pinned"]
    man = json.loads((ROOT / "results/arc_wp01/bridge_probe_manifest.json")
                     .read_text())
    assert man["combined_binding_digest"] == H.BRIDGE_COMBINED
    assert man["supersedes"][-1]["combined_binding_digest"] == \
        H.V5_SUPERSEDED_COMBINED
    assert man["execution_authorized"] is False


def test_v6_window_hops_pinned_in_the_harness():
    src = (ROOT / "scripts/arc_wp01_bridge_exec.py").read_text()
    assert "window_hops=WINDOW_HOPS_PINNED" in src
    assert "WINDOW_HOPS_PINNED = 2" in src
    assert "assert spec_template.window_hops == 2" in src
    assert H.WINDOW_HOPS_PINNED == 2
    # the pin must come from the protocol ruling, not the engine default
    assert "r_cue_hz=200.0" in src and "window_hops=WINDOW_HOPS_PINNED" in src


def test_no_undefined_names_or_hardcoded_invariance():
    src = (ROOT / "scripts/arc_wp01_bridge_exec.py").read_text()
    assert "_spec_template" not in src
    assert "not run in this probe" not in src   # the old waiver stays gone
    assert '"a1_bit_identical": True' not in src  # no hardcoded invariance


# ---- dry-run finding: R1CK preflight must use the BRIDGE freeze recipe ----
def test_preflight_r1ck_recipe_matches_the_freeze_recipe():
    src = (ROOT / "scripts/arc_wp01_bridge_exec.py").read_text()
    assert "r1ck_digest_freeze(" in src
    assert "r1ck_digest(R1CK)" not in src, (
        "b1_exec.r1ck_digest uses a DIFFERENT recipe (pipe-joined, "
        "OS-native paths) and must never be used against the bridge "
        "frozen record (dry-run finding)")
    # live (read-only hashing): the freeze recipe reproduces the recorded
    # frozen manifest digest over the CURRENT on-disk content
    main_dir = ROOT.parent / "fly-cognition"
    if not main_dir.exists():
        main_dir = ROOT
    r1ck = main_dir / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
    assert H.r1ck_digest_freeze(r1ck) == H.R1CK_DIR_DIGEST
