"""BRIDGE-TRAINING PROBE harness - frozen protocol v6 (AMENDED)
4e55ac1ea17eab559362ea9f9b65a7cd03433884d885dd8e41179bcd9134e7fd.

IMPLEMENTATION-IDENTITY CANDIDATE (to be frozen at harness review; no
execution is authorized by this file's existence). v6 supersedes the v5
combined digest 630ddfe7d035f3194c12d821747983a43e465a183ace85ef1b75b76514ef6fcd
per the reviewer's window ruling: TrialSpec.window_hops=2 EXPLICITLY PINNED
for ALL arms (the dry-run window finding: at the engine default 1 the
leg-2 bridge edge is not eligible and P1 is impossible by mechanism).
The v6 identity requires independent verification before any execution
authorization.

Design (controlling JSON results/arc_wp01/bridge_probe_protocol.json):
  - 8 repetitions (4 calibration + 4 validation), fresh R1CK start each,
    frozen rep seeds from the frozen manifest (Random(20261226), 34-38M).
  - Three matched arms per repetition: T (engine ENABLED, bridge free),
    C2 (engine ENABLED, 919942->12364 clamped to 7.0 after EVERY trial),
    C1 (engine DISABLED, plasticity None). v5 construction rule: T and C2
    receive the frozen plasticity rule; C1 receives None. All arms always
    run the identical episode schedule - NO arm-level stopping.
  - Episodes of 20 trials, cap 8 per arm; probe pairs (aloneB x2) ONLY at
    the episode-4 decision point and the final episode.
  - EPISODE-4 SHARED PROBE POINT (explicit implementation of the reviewer's
    question): when a repetition stops at episode 4, the episode-4 probe
    pair IS the repetition's final probe point - ONE shared probe point,
    NOT two separately scheduled pairs. The final-episode pair is executed
    ONLY when the repetition continues to episode 8. Stopped-at-4 reps use
    6 probes; continuing reps use 12. The frozen worst case (12/rep, 96
    total) is unchanged, and the frozen probe count can never be exceeded.
  - Probe-pair statistic: MINIMUM of the two probes (preregistered,
    conservative: a pair reaches criterion only if BOTH probes did). No
    median claim is made anywhere.
  - P3 SHUFFLED-PRESENTATION CONTROL (v5): one 20-trial episode per
    repetition on a THROWAWAY copy, plasticity ENABLED, deterministic
    shuffled cue (Random(rep_seed+777)) excluding the protected structures;
    MEASURED verification - bridge edge bit-identical, all 25 A1 edges
    bit-identical, FULL engine diff vs baseline recorded. Nothing hardcoded.
  - Ceilings: 4,000 trials (3,840 arms + 160 control), hard 160-probe
    ceiling enforced by the ledger (schedule 96), 0 erasure stages.
  - Criteria: P1 bridge trajectory; P2 T final-pair min >= 41.5 Hz
    (>= 3/4 cal, >= 3/4 val); P3 invariance (measured); P4 DESCRIPTIVE
    ONLY - per-group paired differences, positive counts, per-group
    medians, all individual values, NEVER pooled, no necessity claims.
  - Grant gate: same cryptographic mechanism as B1 (pinned approver key,
    SSH signature over the canonical grant body binding THIS protocol
    digest, exact frozen-scope match). Refuses rc=4 without a verified
    grant. Execution lock and cumulative ledger reused from B1 unmodified.
"""
import dataclasses
import hashlib
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy.sparse as sparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from fly.dynamics.lif import LIFParams, simulate_lif  # noqa: E402
from fly.plasticity import (HebbianRule, PlasticityConfig, PlasticityGuard,  # noqa: E402
                            Semantics, StabilityThresholds)
from fly.training import TrainingRun  # noqa: E402

# reusable, already-reviewed primitives from the B1 harness (unmodified).
# NOTE: b1_exec.r1ck_digest is deliberately NOT imported - it uses a
# DIFFERENT recipe (pipe-joined, OS-native paths) than the bridge freeze
# script (newline-joined, POSIX paths). Verify against the bridge frozen
# record with r1ck_digest_freeze() below ONLY.
from arc_wp01_b1_exec import (ExecutionLock, Suspend, _pid_alive,  # noqa: E402
                              canonical_grant_body, edge_sha, edges_of)


def r1ck_digest_freeze(r1ck: Path) -> str:
    """R1CK directory digest in EXACTLY the bridge freeze script's recipe
    (newline-joined 'relative_posix_path:sha256' per file). The recorded
    frozen manifest value (558c2ce6...e4ade) was computed with THIS recipe;
    b1_exec.r1ck_digest (pipe-joined, OS-native paths) yields a different
    digest over IDENTICAL content and must never be used against the
    bridge frozen record (dry-run finding, fixed)."""
    parts = []
    for p in sorted(r1ck.rglob("*")):
        if p.is_file():
            parts.append(f"{p.relative_to(r1ck).as_posix()}:"
                         f"{hashlib.sha256(p.read_bytes()).hexdigest()}")
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()

MAIN = ROOT.parent / "fly-cognition"
if not MAIN.exists():
    MAIN = ROOT
RUN007 = MAIN / "data/processed/neuprint_snapshots/run-007"
R1CK = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
OUT = ROOT / "results/arc_wp01/bridge_probe"

# ---- frozen protocol identity (AMENDED v6; supersedes 630ddfe7... (v5),
# which superseded 940c04fa... (v4) - per the reviewer's window ruling:
# TrialSpec.window_hops = 2 EXPLICITLY PINNED for ALL arms) ----
BRIDGE_COMBINED = "4e55ac1ea17eab559362ea9f9b65a7cd03433884d885dd8e41179bcd9134e7fd"
BRIDGE_MD = "0fd0105fa389a4e0354ee3ed508ea66315600f369d337245380a16c042e139b7"
BRIDGE_JSON = "cd583e9f1e8e3464e277f05667735d2d4f56f3342da3ad3e23486ba2dd829241"
V5_SUPERSEDED_COMBINED = "630ddfe7d035f3194c12d821747983a43e465a183ace85ef1b75b76514ef6fcd"
V4_SUPERSEDED_COMBINED = "940c04fa82991dea941b3498620a2c5367e0f06dbaf05fb08fb74e0804ae9424"
WINDOW_HOPS_PINNED = 2  # v6: leg-1 (cue-incident) + cue-gated leg-2; ALL arms
RUN007_RAW_NPZ_SHA = "48d01c780b07d3dd8d5bc6e8d86cc8bd224d82e74cd026ec42e286aef639dfc1"
RUN007_RECIPE_FULL = "384406e9278ae0c06a6dbb26e5aef9b8dc2bf1b008f436d521a5c002cdde0b9e"
R1CK_DIR_DIGEST = "558c2ce6209e2cf482c3744bc09f928a29a5d337f61ad2f270bc39ebb9ce4ade"
RANK_A_SHA_EXPECTED = "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589"

MN9_L = 10331
CUE_B = 14094
BRIDGE_PRE = 919942
BRIDGE_POST = 12364
BRIDGE_WEIGHT_FROZEN = 7.0
EPISODES_MAX = 8
TRIALS_PER_EPISODE = 20
DECISION_EPISODE = 4          # episode-4 decision point
PROBES_PER_PAIR = 2
REPS_CAL = 4
REPS_VAL = 4
CEILING = {"trials": 4000, "probes": 160, "erasure_stages": 0}
# budget arithmetic (amendment 1): 160/arm x 3 arms x 8 reps = 3,840 arms
# + 20/rep x 8 reps = 160 shuffled-control trials = 4,000
CRITERION_HZ = 41.5
ARMS = ("T", "C2", "C1")
# EPISODE-4 SHARED PROBE POINT (explicit): when a repetition stops at the
# decision episode, its episode-4 probe pair IS the final probe point. One
# shared point - never two separately scheduled pairs for the same episode.
SHARED_EPISODE4_FINAL_PROBE_POINT = True

GRANT_SCOPE_FROZEN = {"trials": 4000, "probes": 160, "erasure_stages": 0,
                      "repetitions": 8}

# ---- seed domains (REVIEW CORRECTION: distinct, verified-disjoint) ----
# arms:      rep_seed + 10_000*episode + trial          (protocol formula)
# probes:    rep_seed + 50_000 + 100*episode + k        (k = 0..1)
# control:   rep_seed + 90_000 + trial                  (DISTINCT domain - the
#             former rep_seed + 20_000 + t collided exactly with arm
#             episode-2 seeds; arm seeds end at +80_020, so +90_0xx is
#             disjoint from arms AND probes)
CONTROL_SEED_OFFSET = 90_000


def arm_trial_seed(rep_seed, episode, trial):
    return rep_seed + 10_000 * episode + trial


def probe_seed(rep_seed, episode, k):
    return rep_seed + 50_000 + 100 * episode + k


def control_trial_seed(rep_seed, trial):
    return rep_seed + CONTROL_SEED_OFFSET + trial


def collect_seed_sets(rep_seeds):
    """Complete deterministic seed sets across the frozen repetitions:
    (arm seeds, probe seeds, shuffled-control seeds)."""
    arms, probes, controls = set(), set(), set()
    for s in rep_seeds:
        for e in range(1, EPISODES_MAX + 1):
            for t in range(1, TRIALS_PER_EPISODE + 1):
                arms.add(arm_trial_seed(s, e, t))
        for ep in (DECISION_EPISODE, EPISODES_MAX):
            for k in range(PROBES_PER_PAIR):
                probes.add(probe_seed(s, ep, k))
        for t in range(1, TRIALS_PER_EPISODE + 1):
            controls.add(control_trial_seed(s, t))
    return arms, probes, controls


# Expected UNIQUE seed counts PER REPETITION (review-3 cardinality guard):
# sets silently drop duplicates, so cross-category intersection checks alone
# cannot detect an intra-domain collision between repetitions - the counts
# must be enforced as well.
PER_REP_SEED_COUNTS = {"arms": EPISODES_MAX * TRIALS_PER_EPISODE,   # 160
                       "probes": 2 * PROBES_PER_PAIR,               # 4
                       "controls": TRIALS_PER_EPISODE}              # 20


def assert_seed_disjointness(rep_seeds):
    """Review correction #1 (+ review-3 cardinality guard): verify ALL
    control seeds are disjoint from ALL experimental-arm seeds and probe
    seeds across the frozen repetitions AND that every domain has EXACTLY
    its expected unique cardinality (arms 160/rep, probes 4/rep, controls
    20/rep - for the 8 frozen reps: 1,280 / 32 / 160). A duplicate seed
    WITHIN a domain (e.g. two repetitions with overlapping arm sequences)
    collapses silently in a set - the cardinality check suspends on it."""
    arms, probes, controls = collect_seed_sets(rep_seeds)
    expected = {k: v * len(rep_seeds) for k, v in PER_REP_SEED_COUNTS.items()}
    actual = {"arms": len(arms), "probes": len(probes),
              "controls": len(controls)}
    if actual != expected:
        raise Suspend(
            "seed cardinality mismatch - duplicate seeds WITHIN a domain: "
            f"expected {expected}, got {actual}")
    ap, ac, pc = arms & probes, arms & controls, probes & controls
    if ap or ac or pc:
        raise Suspend(
            "seed domain collision: "
            f"arms&probes={sorted(ap)[:5]} arms&control={sorted(ac)[:5]} "
            f"probes&control={sorted(pc)[:5]}")
    return {"n_arm_seeds": len(arms), "n_probe_seeds": len(probes),
            "n_control_seeds": len(controls),
            "expected_cardinality": expected, "disjoint": True}


def full_recipe_sha(m) -> str:
    """FULL untruncated sha256 over the weight_matrix_hash byte recipe
    (indptr + indices + data) - the 16-char weight_matrix_hash prefix is
    NOT an adequate execution identity (B1 C3 lesson)."""
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(m.indptr).tobytes())
    h.update(np.ascontiguousarray(m.indices).tobytes())
    h.update(np.ascontiguousarray(m.data).tobytes())
    return h.hexdigest()


def preflight(strict: bool = True) -> dict:
    """Read-only preflight: protocol files, substrate hashes (exact match),
    R1CK digest, rank_a identity."""
    md_p = ROOT / "docs/arc_wp01/BRIDGE_TRAINING_PREREG.md"
    js_p = ROOT / "results/arc_wp01/bridge_probe_protocol.json"
    md_sha = hashlib.sha256(md_p.read_bytes()).hexdigest()
    js_sha = hashlib.sha256(js_p.read_bytes()).hexdigest()
    combined = hashlib.sha256((md_sha + js_sha).encode("utf-8")).hexdigest()
    proto_ok = combined == BRIDGE_COMBINED and md_sha == BRIDGE_MD and js_sha == BRIDGE_JSON
    pristine = sparse.load_npz(RUN007 / "connectivity_matrix_signed.npz").tocsr()
    raw_ok = (hashlib.sha256((RUN007 / "connectivity_matrix_signed.npz")
                             .read_bytes()).hexdigest() == RUN007_RAW_NPZ_SHA)
    recipe_ok = full_recipe_sha(pristine) == RUN007_RECIPE_FULL
    r1ck_ok = r1ck_digest_freeze(R1CK) == R1CK_DIR_DIGEST
    node_ids = np.load(RUN007 / "connectivity_nodes.npy").tolist()
    rule0 = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP,
                                         w_max=766.0))
    base_m = TrainingRun.load(R1CK, pristine, node_ids, rule0,
                              PlasticityGuard(StabilityThresholds(
                                  max_spikes_per_trial=150_000,
                                  spontaneous_rate_hz=5.0,
                                  inh_weight_drift_frac=0.20)),
                              MN9_L).matrix
    rank_a = edges_of(base_m, pristine)
    rank_ok = edge_sha(rank_a) == RANK_A_SHA_EXPECTED and len(rank_a) == 25
    res = {"protocol": "OK" if proto_ok else "MISMATCH",
           "run007_raw_npz": "OK" if raw_ok else "MISMATCH",
           "run007_recipe_full": "OK" if recipe_ok else "MISMATCH",
           "r1ck": "OK" if r1ck_ok else "MISMATCH",
           "rank_a": "OK" if rank_ok else "MISMATCH"}
    if strict and not all(v == "OK" for v in res.values()):
        raise Suspend(f"preflight FAILED (strict): {res}")
    return res


def load_frozen_seeds() -> dict:
    man = json.loads((ROOT / "results/arc_wp01/bridge_probe_manifest.json").read_text())
    seeds = man["seed_space"]["rep_seeds"]
    assert len(seeds) == 8
    return {"calibration": seeds[:4], "validation": seeds[4:]}


def verify_grant(grant_path: Path):
    """Same cryptographic grant gate as B1, bound to THIS protocol digest
    and frozen scope. Status is necessary, never sufficient."""
    if grant_path is None or not grant_path.exists():
        return False, "no execution grant file"
    grant = json.loads(grant_path.read_text())
    if grant.get("grant_body_sha256") != hashlib.sha256(
            canonical_grant_body(grant).encode("utf-8")).hexdigest():
        return False, "grant body hash mismatch (grant modified after signing)"
    bp = grant.get("bound_protocol", {})
    if (bp.get("combined_binding_digest") != BRIDGE_COMBINED
            or bp.get("markdown_sha256") != BRIDGE_MD
            or bp.get("json_sha256") != BRIDGE_JSON):
        return False, "grant is not bound to THIS frozen protocol identity"
    if grant.get("authorized_scope") != GRANT_SCOPE_FROZEN:
        return False, (f"grant scope != frozen scope {GRANT_SCOPE_FROZEN}: "
                       f"{grant.get('authorized_scope')}")
    if grant.get("status") != "VERIFIED - EXECUTION AUTHORIZED":
        return False, f"grant status not authorized: {grant.get('status')!r}"
    import subprocess
    import tempfile
    from arc_wp01_b1_exec import PINNED_SIGNER
    if not PINNED_SIGNER.get("identity") or not PINNED_SIGNER.get("public_key"):
        return False, "no approver key pinned - grant signature cannot be verified"
    if grant.get("approver") != PINNED_SIGNER["identity"]:
        return False, "grant approver identity does not match the pinned signer"
    import base64
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        body = canonical_grant_body(grant)
        (tdp / "body.txt").write_bytes(body.encode("utf-8"))  # BINARY: exact bytes
        (tdp / "body.sig").write_bytes(base64.b64decode(grant["grant_signature"]))
        signers = tdp / "allowed_signers"
        signers.write_text(
            f'{PINNED_SIGNER["identity"]} {PINNED_SIGNER["public_key"]}\n',
            encoding="utf-8")
        r = subprocess.run(
            ["ssh-keygen", "-Y", "verify", "-f", str(signers),
             "-n", PINNED_SIGNER["namespace"], "-s", str(tdp / "body.sig"),
             "-I", PINNED_SIGNER["identity"]],
            input=body.encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        return False, ("grant signature verification FAILED "
                       f"({r.stderr.decode(errors='replace').strip()[:200]})")
    return True, grant


def engine_diff(matrix, base_m, final_key="final"):
    """FULL engine diff vs baseline (measured, never hardcoded): every
    changed/added/removed edge with its baseline and final weight."""
    delta = (matrix != base_m).tocoo()
    return sorted(
        ({"row": int(r), "col": int(c),
          "base": float(base_m[r, c]), final_key: float(matrix[r, c])}
         for r, c in zip(delta.row, delta.col)),
        key=lambda d: (d["row"], d["col"]))


def record_arm_engine_diff(tr, base_m):
    """P3 (review correction #2): complete changed/added/removed edge diff
    with baseline and final weights, recorded for EVERY experimental arm."""
    edges = engine_diff(tr.matrix, base_m, final_key="final")
    return {"n_edges": len(edges), "edges": edges}


def pair_statistic(vals):
    """Preregistered probe-pair statistic: the MINIMUM of the two probes
    (conservative: a pair reaches criterion only if BOTH probes did).
    No median claim is made anywhere."""
    return min(vals)


def repetition_stop_decision(decision_stats, criterion=CRITERION_HZ):
    """Repetition-level stopping: stop at the decision episode only when ALL
    THREE arms reached criterion there (arms never stop individually)."""
    return all(decision_stats[a] >= criterion for a in ARMS)


def apply_c2_clamp(matrix, edge, frozen=BRIDGE_WEIGHT_FROZEN):
    """The frozen C2 intervention: restore the bridge edge to EXACTLY 7.0
    after every C2 trial. Returns (pre_clamp_value, was_restored)."""
    pre = float(matrix[edge])
    if abs(pre - frozen) > 1e-12:
        matrix[edge] = frozen
    post = float(matrix[edge])
    assert abs(post - frozen) <= 1e-12, f"clamp failed: w={post}"
    return pre, abs(pre - frozen) > 1e-12


def p4_group_report(deltas):
    """P4 per-group descriptive report (NEVER pooled across groups)."""
    return {"paired_differences": list(deltas),
            "positive_count": sum(1 for d in deltas if d > 0),
            "median_difference": float(np.median(deltas)),
            "n": len(deltas)}


def probe_pair(matrix, node_ids, lif_params, arm, seed_base, event,
               ledger, commit_ledger, log):
    """One aloneB probe PAIR (2 probes); returns the pair statistic (minimum)
    and both values. PROBE-LEVEL DURABLE ACCOUNTING: counted + committed
    BEFORE launch; hard ceiling enforced."""
    vals = []
    for k in range(PROBES_PER_PAIR):
        if ledger["probes"] + 1 > CEILING["probes"]:
            raise Suspend(f"cumulative probe ceiling exceeded: {ledger}")
        ledger["probes"] += 1
        commit_ledger()
        seed = seed_base + k
        res = simulate_lif(matrix, node_ids, lif_params, 1000.0,
                           stimulated=[CUE_B], seed=seed)
        if res.n_spikes >= 150_000:
            log({"event": "guard_probe", "arm": arm, "event": event, "seed": seed})
            raise Suspend(f"guard fired in probe {event}/{arm} (seed {seed})")
        hz = float(len(res.spike_times.get(MN9_L, [])))
        vals.append(hz)
        log({"event": "probe", "arm": arm, "point": event, "seed": seed,
             "mn9_hz": hz})
    return min(vals), vals  # preregistered pair statistic: MINIMUM


def arm_plasticity(arm, rule0):
    """Arm construction (v5 correction): T and C2 receive the FROZEN
    plasticity rule; C1 (sham) receives None."""
    return None if arm == "C1" else rule0


def construct_arm(arm, rule0, guard, node_ids, base_m, rep_name, lif_params):
    """Construct one arm's TrainingRun. Module-level (testable): tests can
    stub TrainingRun and verify the actual plasticity each arm receives."""
    return TrainingRun(
        base_m.copy(), node_ids, arm_plasticity(arm, rule0), guard,
        MN9_L, f"{rep_name}-{arm}",
        OUT / f"ckpt_{rep_name}_{arm}", lif_params)


def select_shuffled_cue(rep_seed, node_ids, base_m, rank_a):
    """Deterministic shuffled-cue selection for the P3 control. Excludes the
    protected structures (B cue, bridge pre/post, readout, every endpoint of
    the 25 A1 edges) so the control tests presentation-specificity rather
    than degenerate overlap with the measured structures."""
    idx_of = {n: i for i, n in enumerate(node_ids)}
    protected_idx = {idx_of[CUE_B], idx_of[BRIDGE_PRE], idx_of[BRIDGE_POST],
                     idx_of[MN9_L]}
    for e in rank_a:
        protected_idx.add(int(e[0]))
        protected_idx.add(int(e[1]))
    rng = random.Random(rep_seed + 777)
    for _ in range(10_000):
        cand = rng.randrange(len(node_ids))
        if cand not in protected_idx:
            return cand
    raise Suspend("no eligible shuffled-cue candidate found")


def run_shuffled_control(rep_name, rep_seed, node_ids, base_m, rank_a, rule0,
                         spec_template, lif_params, ledger, commit_ledger, log):
    """P3 shuffled-presentation control (amended protocol v5): ONE 20-trial
    episode, plasticity ENABLED, cue replaced by a deterministic shuffled
    selection, on a THROWAWAY copy (never merged into any arm). MEASURED
    verification - nothing hardcoded:
      (a) bridge edge bit-identical to baseline,
      (b) all 25 A1 edges bit-identical to baseline,
      (c) FULL engine diff vs baseline recorded (every changed/added/removed
          edge with baseline and control weights).
    Any (a)/(b) deviation is an incident (Suspend)."""
    idx_of = {n: i for i, n in enumerate(node_ids)}
    bridge_edge = (idx_of[BRIDGE_PRE], idx_of[BRIDGE_POST])
    cue_idx = select_shuffled_cue(rep_seed, node_ids, base_m, rank_a)
    tr = TrainingRun(
        base_m.copy(), node_ids, rule0,
        PlasticityGuard(StabilityThresholds(
            max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
            inh_weight_drift_frac=0.20)),
        MN9_L, f"{rep_name}-P3control",
        OUT / f"ckpt_{rep_name}_P3control", lif_params)
    for t in range(1, TRIALS_PER_EPISODE + 1):
        if ledger["trials"] + 1 > CEILING["trials"]:
            raise Suspend(f"cumulative trial ceiling exceeded: {ledger}")
        ledger["trials"] += 1
        commit_ledger()
        spec = (dataclasses.replace(
            spec_template, trial=t, seed=control_trial_seed(rep_seed, t),
            cue_body_ids=(node_ids[cue_idx],))
            if spec_template is not None else None)
        rec = tr.run_trial(spec)
        if rec.get("guard_fired"):
            log({"event": "guard_breach", "arm": "P3control", "trial": t,
                 "reason": rec["guard_fired"]})
            raise Suspend(f"guard breach in {rep_name}/P3control: "
                          f"{rec['guard_fired']}")
    # ---- measured verification against the baseline ----
    bridge_now = float(tr.matrix[bridge_edge])
    bridge_ok = bridge_now == float(base_m[bridge_edge])
    a1_now = {e: float(tr.matrix[e]) for e in rank_a}
    a1_base = {e: float(base_m[e]) for e in rank_a}
    a1_ok = a1_now == a1_base
    # full engine diff (measured): every edge whose weight differs
    diff_edges = engine_diff(tr.matrix, base_m, final_key="control")
    result = {"cue_presented_body": node_ids[cue_idx],
              "bridge_weight_after": bridge_now,
              "bridge_bit_identical": bridge_ok,
              "a1_bit_identical": a1_ok,
              "engine_diff_n_edges": len(diff_edges),
              "engine_diff_edges": diff_edges}
    log({"event": "p3_shuffled_control", "rep": rep_name,
         "bridge_ok": bridge_ok, "a1_ok": a1_ok,
         "engine_diff_n": len(diff_edges)})
    if not (bridge_ok and a1_ok):
        raise Suspend(f"shuffled-control invariance violation in {rep_name}: "
                      f"bridge_ok={bridge_ok} a1_ok={a1_ok} "
                      f"engine_diff_n={len(diff_edges)} (measured, not "
                      f"hardcoded - suspension pending adjudication)")
    return result


def run_arm_trials(tr, arm, stats, rep_name, rep_seed, ep_lo, ep_hi,
                   bridge_edge, a1_before, rank_a, ledger, commit_ledger,
                   log, spec_template=None):
    """Run episodes ep_lo..ep_hi (inclusive) for one arm - the REAL per-trial
    loop (module-level so tests can exercise it with stub runs, no
    simulation). Ledger accounting, per-trial bridge handling (T records,
    C2 clamps+verifies, C1 unchanged-check), guard and A1 checks."""
    for e in range(ep_lo, ep_hi + 1):
        for t in range(1, TRIALS_PER_EPISODE + 1):
            if ledger["trials"] + 1 > CEILING["trials"]:
                raise Suspend(f"cumulative trial ceiling exceeded: {ledger}")
            ledger["trials"] += 1
            commit_ledger()
            spec = (dataclasses.replace(
                spec_template, trial=(e - 1) * TRIALS_PER_EPISODE + t,
                seed=arm_trial_seed(rep_seed, e, t))
                if spec_template is not None else None)
            rec = tr.run_trial(spec)
            w_bridge = float(tr.matrix[bridge_edge])
            if arm == "T":
                stats["bridge_trajectory"].append(
                    {"episode": e, "trial": t, "weight": w_bridge})
            elif arm == "C2":
                # FROZEN C2 INTERVENTION: restore the bridge to exactly
                # 7.0 after every trial, then verify; record the pre-clamp
                pre, restored = apply_c2_clamp(tr.matrix, bridge_edge)
                stats["bridge_trajectory"].append(
                    {"episode": e, "trial": t, "pre_clamp": pre,
                     "clamped": restored})
                if abs(float(tr.matrix[bridge_edge])
                       - BRIDGE_WEIGHT_FROZEN) > 1e-12:
                    raise Suspend(f"C2 clamp verification failed in "
                                  f"{rep_name} (episode {e} trial {t})")
            else:
                # C1 (sham): the bridge must be UNCHANGED after every
                # trial - separate unchanged-weight check (no clamp)
                if abs(w_bridge - BRIDGE_WEIGHT_FROZEN) > 1e-12:
                    log({"event": "c1_unchanged_violation", "arm": arm,
                         "episode": e, "trial": t, "weight": w_bridge})
                    raise Suspend(
                        f"C1 bridge changed in {rep_name} "
                        f"(episode {e} trial {t}: w={w_bridge})")
            if rec.get("guard_fired"):
                log({"event": "guard_breach", "arm": arm,
                     "episode": e, "trial": t, "reason": rec["guard_fired"]})
                raise Suspend(f"guard breach in {rep_name}/{arm}: "
                              f"{rec['guard_fired']}")
        stats["episodes_run"] = e
        # A1 invariance checkpoint after every episode (P3, measured)
        if {ed: float(tr.matrix[ed]) for ed in rank_a} != a1_before:
            log({"event": "E_A1_footprint_change", "arm": arm, "episode": e})
            raise Suspend(f"A1 footprint changed in {rep_name}/{arm} "
                          f"(episode {e})")


def run_repetition(rep_name, rep_seed, node_ids, base_m, rank_a, rule0,
                   spec_template, lif_params, ledger, commit_ledger, log):
    """One repetition: three matched arms, identical schedule, no arm-level
    stopping, then the P3 shuffled control. Returns the per-arm records."""
    idx_of = {n: i for i, n in enumerate(node_ids)}
    bridge_edge = (idx_of[BRIDGE_PRE], idx_of[BRIDGE_POST])
    a1_before = {e: float(base_m[e]) for e in rank_a}
    out = {"rep": rep_name, "rep_seed": rep_seed, "arms": {}, "incidents": []}
    kept = {}       # arm -> TrainingRun (held for the possible final probes)
    decision_stats = {}
    guard = PlasticityGuard(StabilityThresholds(
        max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
        inh_weight_drift_frac=0.20))

    def make_arm(arm):
        # v5 correction: T and C2 receive the frozen rule; C1 receives None
        return construct_arm(arm, rule0, guard, node_ids, base_m, rep_name,
                             lif_params)

    def run_arm(arm, ep_lo, ep_hi):
        """Run episodes ep_lo..ep_hi for one arm - delegates to the real
        module-level trial loop (identical code the tests exercise)."""
        run_arm_trials(kept[arm], arm, out["arms"][arm], rep_name, rep_seed,
                       ep_lo, ep_hi, bridge_edge, a1_before, rank_a,
                       ledger, commit_ledger, log, spec_template)

    def probe_point(arm, episode):
        tr = kept[arm]
        stat, both = probe_pair(
            tr.matrix, node_ids, lif_params, arm,
            probe_seed(rep_seed, episode, 0), f"e{episode}",
            ledger, commit_ledger, log)
        out["arms"][arm]["probe_points"][f"e{episode}"] = both
        out["arms"][arm]["bridge_weight_final"] = float(tr.matrix[bridge_edge])
        return stat

    # ---- phase 1: episodes 1..4 for ALL arms, then the decision point ----
    for arm in ARMS:
        out["arms"][arm] = {"episodes_run": 0, "probe_points": {},
                            "bridge_trajectory": []}
        kept[arm] = make_arm(arm)
        run_arm(arm, 1, DECISION_EPISODE)
        decision_stats[arm] = probe_point(arm, DECISION_EPISODE)

    # ---- EPISODE-4 SHARED PROBE POINT decision (repetition-level) ----
    if all(decision_stats[a] >= CRITERION_HZ for a in ARMS):
        # the episode-4 probe pair IS the repetition's final probe point:
        # ONE shared point, never two separately scheduled pairs
        final_stats = dict(decision_stats)
        final_point = f"e{DECISION_EPISODE}"
        log({"event": "rep_stopped_at_decision", "rep": rep_name,
             "final_probe_point": final_point,
             "shared_probe_point": SHARED_EPISODE4_FINAL_PROBE_POINT})
    else:
        for arm in ARMS:
            run_arm(arm, DECISION_EPISODE + 1, EPISODES_MAX)
            final_stats_arm = probe_point(arm, EPISODES_MAX)
            decision_stats[arm] = decision_stats[arm]  # decision values kept
            out["arms"][arm]["final_pair_stat"] = final_stats_arm
        final_stats = {a: out["arms"][a]["final_pair_stat"] for a in ARMS}
        final_point = f"e{EPISODES_MAX}"
        log({"event": "rep_ran_to_final", "rep": rep_name})

    out["stopped_at_decision"] = final_point == f"e{DECISION_EPISODE}"
    out["final_probe_point"] = final_point
    out["final_stats"] = final_stats  # pair-minimum per arm (P2/P4 statistic)
    # ---- P3 full engine diffs for ALL THREE experimental arms (review
    # correction #2): complete changed/added/removed edge diffs with baseline
    # and final weights, measured against the baseline matrix ----
    for arm in ARMS:
        out["arms"][arm]["engine_diff"] = record_arm_engine_diff(
            kept[arm], base_m)
    # ---- P3 shuffled-presentation control (amended protocol v5) ----
    out["shuffled_control"] = run_shuffled_control(
        rep_name, rep_seed, node_ids, base_m, rank_a, rule0,
        spec_template, lif_params, ledger, commit_ledger, log)
    out["incidents"] = []
    return out


def main() -> int:
    grant_path = ROOT / "results/arc_wp01/bridge_probe_execution_grant.json"
    ok, reason = verify_grant(grant_path)
    if not ok:
        print(f"REFUSED: {reason}. The frozen protocol identity "
              f"{BRIDGE_COMBINED[:16]}... is NOT executable without a "
              f"cryptographically verified grant naming it.", flush=True)
        return 4
    print(f"grant VERIFIED cryptographically (approver {reason['approver']}, "
          f"digest {BRIDGE_COMBINED[:16]}...)", flush=True)
    t0 = time.time()
    pre = preflight(strict=True)
    print("preflight:", pre, flush=True)

    pristine = sparse.load_npz(RUN007 / "connectivity_matrix_signed.npz").tocsr()
    node_ids = np.load(RUN007 / "connectivity_nodes.npy").tolist()
    rule0 = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP,
                                         w_max=766.0))
    guard = PlasticityGuard(StabilityThresholds(
        max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
        inh_weight_drift_frac=0.20))
    lif_params = dataclasses.replace(LIFParams(), r_poisson_Hz=200.0)
    base_m = TrainingRun.load(R1CK, pristine, node_ids, rule0, guard,
                              MN9_L).matrix
    rank_a = edges_of(base_m, pristine)
    assert edge_sha(rank_a) == RANK_A_SHA_EXPECTED and len(rank_a) == 25

    from fly.training import TrialSpec
    # v6: window_hops=2 EXPLICITLY PINNED for ALL arms (reviewer ruling) -
    # leg-1 (cue-incident) + cue-gated leg-2 eligibility; the ONLY window
    # under which the bridge 919942->12364 (leg-2) can strengthen. Never
    # rely on the engine default (1) - that made P1 impossible by mechanism
    # (dry-run window finding).
    spec_template = TrialSpec(
        trial=0, seed=0, cue_body_ids=(CUE_B,), drive_body_ids=(),
        drive2_body_ids=(), r_cue_hz=200.0, r_drive_hz=0.0, r_drive2_hz=0.0,
        window_hops=WINDOW_HOPS_PINNED)
    assert spec_template.window_hops == 2

    OUT.mkdir(parents=True, exist_ok=True)
    log_path = OUT / "exec_log.jsonl"

    def log(ev):
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(ev) + "\n")

    ledger_path = OUT / "bridge_ledger.json"
    lock = ExecutionLock(OUT / "bridge_execution.lock")
    lock.acquire()
    ledger = {"trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 1}
    if ledger_path.exists():
        ledger.update(json.loads(ledger_path.read_text()))

    def commit_ledger():
        tmp = ledger_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(ledger), encoding="utf-8")
        import os
        os.replace(tmp, ledger_path)  # atomic (B1 pattern)

    # P3 shuffled-presentation control: IMPLEMENTED (amended protocol v5) -
    # run_shuffled_control executes inside every repetition; measured
    # verification, nothing hardcoded.

    seeds = load_frozen_seeds()
    # ---- seed-domain disjointness (review correction #1): verified over the
    # COMPLETE deterministic domains of ALL frozen repetitions before any
    # trial launches ----
    seed_report = assert_seed_disjointness(
        seeds["calibration"] + seeds["validation"])
    print("seed disjointness:", seed_report, flush=True)
    verdict = {
        "package": "ICARUS-ARC 2.0 / BRIDGE-TRAINING PROBE",
        "combined_digest": BRIDGE_COMBINED,
        "supersedes_combined_digest": V5_SUPERSEDED_COMBINED,
        "supersede_chain": [V4_SUPERSEDED_COMBINED, V5_SUPERSEDED_COMBINED],
        "seed_disjointness": seed_report,
        "ceiling": CEILING, "per_rep": [], "per_repetition": []}
    try:
        for split in ("calibration", "validation"):
            for rep_seed in seeds[split]:
                rep_name = f"{split}_{len(verdict['per_rep']) % REPS_CAL}"
                rep = run_repetition(rep_name, rep_seed, node_ids,
                                     base_m, rank_a, rule0,
                                     spec_template, lif_params,
                                     ledger, commit_ledger, log)
                verdict["per_rep"].append(rep)
                verdict["per_repetition"].append(
                    {"rep": rep_name, "split": split, "rep_seed": rep_seed,
                     "stopped_at_decision": rep["stopped_at_decision"],
                     "final_stats": rep["final_stats"],
                     "episodes_per_arm": {a: rep["arms"][a]["episodes_run"]
                                          for a in ARMS},
                     "shuffled_control": {k: v for k, v in
                                          rep["shuffled_control"].items()
                                          if k != "engine_diff_edges"},
                     "shuffled_control_engine_diff_n":
                         rep["shuffled_control"]["engine_diff_n_edges"],
                     "arm_engine_diff_n": {a: rep["arms"][a]["engine_diff"]["n_edges"]
                                           for a in ARMS}})
                print(f"{rep_name} complete: "
                      f"final={rep['final_stats']} "
                      f"stopped_at_decision={rep['stopped_at_decision']} "
                      f"ledger={ledger}", flush=True)
        # ---- non-aggregating VERDICT (frozen criteria, bounded wording) ----
        def pair_min(arm, rep):
            return rep["final_stats"][arm]

        p2 = {}
        for split, reps in (("calibration", verdict["per_rep"][:REPS_CAL]),
                            ("validation", verdict["per_rep"][REPS_CAL:])):
            passed = sum(1 for r in reps if pair_min("T", r) >= CRITERION_HZ)
            p2[split] = {"pass_reps": passed, "rate": passed / len(reps),
                         "criterion": ">= 3/4; validation replicates without upgrade/downgrade"}
        # P4: DESCRIPTIVE ONLY - per group, never pooled
        p4 = {"note": "descriptive only; per group; never pooled; no necessity claims"}
        for split, reps in (("calibration", verdict["per_rep"][:REPS_CAL]),
                            ("validation", verdict["per_rep"][REPS_CAL:])):
            deltas = [pair_min("T", r) - pair_min("C2", r) for r in reps]
            p4[split] = {"paired_differences": deltas,
                         "positive_count": sum(1 for d in deltas if d > 0),
                         "median_difference": float(np.median(deltas)),
                         "individual_T": [pair_min("T", r) for r in reps],
                         "individual_C2": [pair_min("C2", r) for r in reps],
                         "individual_C1": [pair_min("C1", r) for r in reps]}
        verdict["per_axis"] = {
            "P1": {"bridge_trajectory_reported": True,
                   "note": "per-trial w(919942->12364) in T is in each rep record"},
            "P2": p2,
            "P3": {"a1_bit_identical": ("verified: every A1 checkpoint in "
                                        "every arm/episode and the control "
                                        "MEASURES against the baseline and "
                                        "raises Suspend on any deviation - "
                                        "reaching this verdict means every "
                                        "measured checkpoint passed; never "
                                        "assumed"),
                   "guard_incidents": (
                       sum(1 for line in log_path.read_text(
                           encoding="utf-8").splitlines()
                           if '"guard_breach"' in line)
                       if log_path.exists() else "no log"),
                   "shuffled_control": ("MEASURED per repetition "
                                        "(amended protocol v5): bridge edge + "
                                        "all 25 A1 edges bit-identical "
                                        "REQUIRED, full engine diff vs "
                                        "baseline recorded in each rep "
                                        "record; any deviation is an "
                                        "incident, never hardcoded"),
                   "arm_engine_diffs": ("FULL changed/added/removed edge "
                                        "diffs with baseline and final "
                                        "weights recorded for T, C2 and C1 "
                                        "in every repetition (measured)")},
            "P4": p4}
        verdict["interpretation_table"] = {
            "P2_passes": "B expression is demonstrated under the tested training conditions",
            "T_consistently_exceeds_C2": "the observed pattern is CONSISTENT WITH a contribution from bridge strengthening; it does not establish that the bridge is necessary",
            "T_and_C2_both_express": "bridge strengthening was NOT necessary for expression under these tested conditions",
            "P2_fails": "evidence against this bridge under the tested training conditions only"}
        verdict["causal_boundary"] = ("failure is evidence against this bridge under "
                                      "the tested training conditions only; it does "
                                      "not prove cue-incident scope is the only limitation")
        verdict["cumulative_ledger"] = dict(ledger)
        verdict["completed"] = datetime.now(timezone.utc).isoformat()
        (OUT / "VERDICT.json").write_text(json.dumps(verdict, indent=1),
                                          encoding="utf-8")
        commit_ledger()
        print(f"EXECUTION COMPLETE in {round(time.time() - t0, 1)}s; "
              f"VERDICT.json written; ledger={ledger}", flush=True)
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
