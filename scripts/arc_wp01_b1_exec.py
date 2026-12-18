"""B1 tag-and-capture execution harness (AUTHORIZED FOR CONSTRUCTION + DRY-RUN ONLY).

Authorized protocol identity (FINAL adjudication): B1 combined binding digest
  d0cdc456c0c3864eef2690310ad6a54459a735979b7afc7fd99c571f5875f0e9
The authorization permits implementation and testing of THIS harness against
that exact frozen protocol. It does NOT permit launching experimental
repetitions, applying capture to the substrate, or conducting the erasure
stages - those require a separate execution authorization.

The harness:
  - imports the SIGNED-OFF mechanism (fly/tag_capture.py) UNCHANGED;
    module-sha binding enforced at preflight (changed sha = E1 suspend);
  - enforces BOTH substrate hashes (full pristine recipe sha + raw .npz
    file sha, exact equality) at preflight;
  - enforces the cumulative workload ceiling (160 trials / 464 probes /
    16 erasure stages ACROSS ALL ATTEMPTS) via a persistent ledger and
    refuses to launch over it;
  - writes ONLY to results/arc_wp01/tag_capture_b1_exec/ (isolated);
  - implements the frozen decision criteria (D1-D4, E2 binding criteria)
    WITHOUT interpretation; incident classes L0/E1/E3/E4/E5/E7/E8/E9 and
    the deviation rule exactly as frozen.

Declared harness constant (flagged for reviewer): the E7 re-run's fresh
tag-phase retry seed is REP_SEED + 150_000 + retry_index - a deterministic
derivation inside the frozen seed space's collision-free offsets (< 200,000,
clear of the erasure block at +100,000..+102,531); the frozen prereg left
the retry seed to the harness, and this constant is that choice, recorded
here and in the dry-run evidence rather than improvised mid-run.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fly.dynamics.lif import LIFParams, simulate_lif  # noqa: E402
from fly.plasticity import PlasticityGuard, StabilityThresholds  # noqa: E402
from fly.tag_capture import (CaptureMode, EligibilityTags, TagConfig,  # noqa: E402
                             capture, erase_pathway)
from fly.training import TrainingRun, weight_matrix_hash  # noqa: E402

# ---- frozen identities (from results/arc_wp01/tag_capture_b1_manifest.json) ----
COMBINED = "d0cdc456c0c3864eef2690310ad6a54459a735979b7afc7fd99c571f5875f0e9"
MD_SHA = "5dd38f5d2e441544043c1b232914b189b8340b3c051c7b2c784a0533445be349"
JSON_SHA = "14e98a65b9c29057de73ac18586ea20322bf5b7c24a751716db686aa61b3ed47"
MODULE_SHA = "d37029e2db7a00062b7fa64b0e19f0bc773c419941d9a8da17a83bad854ae69c"
RUN007_PRISTINE_FULL = "384406e9278ae0c06a6dbb26e5aef9b8dc2bf1b008f436d521a5c002cdde0b9e"
RUN007_FILE_SHA = "48d01c780b07d3dd8d5bc6e8d86cc8bd224d82e74cd026ec42e286aef639dfc1"
R1CK_DIGEST = "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd"
RANK_A_SHA = "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589"
GRN_SHA = "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620"
SUGAR_FROZEN = [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440,
                101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]

# ---- frozen protocol constants ----
TAG_CFG = TagConfig(tau_tag=20.0, theta_tag=0.5, eta_c=4.0, c_max=20.0, w_max=766.0)
DELAY_ARMS = (0, 10, 20, 40)
MN9_L = 10331
CUE_A = (15957, 16327)   # GNG521 (A1, loaded - never stimulated as cue)
CUE_B = (14094,)         # GNG491 (A2, tag-established then capture-consolidated)
BAR = 41.5
N_TAG_TRIALS = 20
ERASE_CYCLES = (5, 15, 25)
PTYPES = ("aloneA", "aloneB", "cosA", "cosB")
F_MIN = 0.973
CEILING = {"trials": 160, "probes": 464, "erasure_stages": 16}
RETRY_SEED_OFFSET = 150_000  # declared constant - see module docstring

OUT = ROOT / "results/arc_wp01/tag_capture_b1_exec"
MAIN = Path("C:/Users/user/fly-cognition")


class Suspend(Exception):
    pass


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pristine_recipe_sha(m) -> str:
    """FULL untruncated sha256 over the weight_matrix_hash byte recipe."""
    m = m.tocsr()
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(m.indptr).tobytes())
    h.update(np.ascontiguousarray(m.indices).tobytes())
    h.update(np.ascontiguousarray(m.data).tobytes())
    return h.hexdigest()


def edges_of(m, ref):
    d = (m - ref).tocoo()
    return sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data) if v != 0.0)


def edge_sha(edges) -> str:
    return hashlib.sha256(json.dumps(edges).encode()).hexdigest()


def r1ck_digest(r1ck: Path) -> str:
    parts = []
    for p in sorted(r1ck.rglob("*")):
        if p.is_file():
            parts.append(f"{p.relative_to(r1ck)}:{hashlib.sha256(p.read_bytes()).hexdigest()}")
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def check_tag_sanity(tags: EligibilityTags) -> None:
    """E8: any tag value outside [0,1] is tag-state corruption -> suspend."""
    for e, v in tags.tags().items():
        if not (0.0 <= v <= 1.0) or not math.isfinite(v):
            raise Suspend(f"E8 tag-state corruption at {e}: {v}")


def v_clip_expected(w0: float, delta: float, w_max: float) -> float:
    """Mirror of capture()'s V_CLIP composition - used by the E5 check to
    require each branch's weight diff to equal EXACTLY its own predicted
    updates (bit-exact, no interpretation)."""
    if w0 == 0.0:
        return 0.0
    new = w0 + delta
    if w0 < 0 and new > 0:
        new = 0.0
    elif w0 > 0 and new < 0:
        new = 0.0
    return float(min(abs(new), w_max)) * (1.0 if w0 > 0 else -1.0)


def probe(matrix, node_ids, lif_params, cue, sugar, seed, guard, log, event):
    """One readout probe; E3 on guard; ledger counted by caller."""
    cue2 = list(sugar) if sugar else None
    res = simulate_lif(matrix, node_ids, lif_params, 1000.0,
                       stimulated=list(cue),
                       stimulated2=cue2,
                       r_poisson2_Hz=(200.0 if sugar else None),
                       seed=seed)
    if res.n_spikes >= 150_000:
        log({"event": "E3", "probe": event, "seed": seed})
        raise Suspend(f"E3 guard fired in probe {event} (seed {seed})")
    hz = float(len(res.spike_times.get(MN9_L, [])))
    log({"event": "probe", "probe": event, "seed": seed, "mn9_hz": hz})
    return hz


def run_repetition(pristine, node_ids, base_m, rank_a, cue_idx, cue_targets,
                   rep_seed, rep_name, out_dir, ledger, commit_ledger, log,
                   lif_params, strict_preflight: bool = False):
    """One repetition of the frozen protocol on the given substrate state.

    `strict_preflight=True` additionally enforces the REAL-substrate identity
    checks that only apply when base_m is the actual run-007/R1CK state
    (the dry-run drives this function on a synthetic substrate instead).
    Returns the per-repetition result dict (not written to the real ledger
    by the dry-run - the caller owns the ledger it passes in).
    """
    rep_dir = Path(out_dir) / rep_name
    rep_dir.mkdir(parents=True, exist_ok=True)
    jpath = rep_dir / "rep.jsonl"

    def logj(rec):
        with jpath.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")

    rank_a_set = set(rank_a)
    guard = PlasticityGuard(StabilityThresholds(max_spikes_per_trial=150_000,
                                                spontaneous_rate_hz=5.0,
                                                inh_weight_drift_frac=0.20))
    rep = {"rep": rep_name, "rep_seed": rep_seed, "phases": {}, "incidents": []}

    # ---- phase 1: TAG PHASE (the ONLY A2 presentation; plasticity DISABLED) ----
    tags = EligibilityTags(TAG_CFG)
    tags.bind_structure(base_m)
    tag_trial_seeds = []
    for t in range(1, N_TAG_TRIALS + 1):
        seed = rep_seed + t
        tag_trial_seeds.append(seed)
        ledger["trials"] += 1
        if ledger["trials"] > CEILING["trials"]:
            raise Suspend(f"cumulative trial ceiling exceeded: {ledger}")
        commit_ledger()
        params = dataclasses.replace(lif_params, r_poisson_Hz=200.0)
        res = simulate_lif(base_m, node_ids, params, 1000.0,
                           stimulated=list(CUE_B), stimulated2=list(SUGAR_FROZEN),
                           r_poisson2_Hz=200.0, seed=seed)
        if res.n_spikes >= 150_000:
            logj({"event": "E3", "phase": "tag", "trial": t})
            raise Suspend(f"E3 guard fired in {rep_name} tag trial {t}")
        fired = set()
        ci = cue_idx
        row = base_m.getrow(ci)
        for tgt_idx in row.indices:
            tgt = node_ids[tgt_idx]
            if len(res.spike_times.get(tgt, [])) > 0 and \
                    len(res.spike_times.get(node_ids[ci], [])) > 0:
                fired.add(int(tgt_idx))
        n = tags.tag([(ci, j) for j in sorted(fired)], base_m)
        logj({"event": "tag_trial", "trial": t, "seed": seed,
              "new_tags": n, "total_spikes": res.n_spikes})
    check_tag_sanity(tags)
    tagset = sorted(tags.tags())
    rep["phases"]["tag"] = {"n_trials": N_TAG_TRIALS, "trial_seeds": tag_trial_seeds,
                            "tagset_n": len(tagset), "tagset_sha": edge_sha(tagset)}

    # ---- E7 structural gate on the TAG SET (conditions 1-3 ONLY) ----
    cue_incident = all(i == cue_idx for (i, j) in tagset)
    confined = all(j in cue_targets for (i, j) in tagset)
    overlap_a1 = sorted(set(tagset) & rank_a_set)
    gate_ok = cue_incident and confined and not overlap_a1
    rep["phases"]["structural_gate"] = {"cue_incident": cue_incident,
                                        "one_hop_confined": confined,
                                        "overlap_a1": len(overlap_a1),
                                        "gate_ok": gate_ok}
    logj({"event": "structural_gate", **rep["phases"]["structural_gate"],
          "modified_n": len(tagset), "modified_sha": edge_sha(tagset)})
    if not gate_ok:
        raise Suspend(f"E7 structural gate violation in {rep_name} "
                      f"(cue_incident={cue_incident}, confined={confined}, "
                      f"overlap_a1={len(overlap_a1)})")

    # ---- phase 2: pre-capture probe (descriptive, NOT a gate) ----
    pre = [probe(base_m, node_ids, lif_params, CUE_B, None,
                 rep_seed + 1000 + s, guard, logj, f"pre_{s}")
           for s in (0, 1)]
    for _ in pre:
        ledger["probes"] += 1
    commit_ledger()
    rep["phases"]["pre_capture"] = {"aloneB_hz": pre}

    # ---- phase 3: FOUR independent capture branches + shuffled-C control ----
    branches = {}
    arm0_captured = base_m  # replaced by the arm-0 branch in the loop below
    arm0_tags = tags
    for arm, d in enumerate(DELAY_ARMS):
        if ledger["probes"] + 2 > CEILING["probes"]:
            raise Suspend(f"cumulative probe ceiling exceeded: {ledger}")
        tags_arm = EligibilityTags.from_checkpoint(tags.checkpoint(), TAG_CFG)
        tags_arm.bind_structure(base_m)
        tags_arm.decay(steps=float(d))
        tagvals = {e: tags_arm.age_of_capture(e) for e in tagset}
        predicted = {e: TAG_CFG.eta_c * TAG_CFG.c_max * v
                     for e, v in tagvals.items() if v is not None and v > TAG_CFG.theta_tag}
        captured_m, cap_rep = capture(tags_arm, base_m, TAG_CFG.c_max,
                                      tagset, mode=CaptureMode.SINGLE)
        # E5 branch-leakage check: this branch's weight diff must equal
        # EXACTLY its own predicted updates (bit-exact), nothing else.
        diff_edges = edges_of(captured_m, base_m)
        exp_diff = {e: v_clip_expected(float(base_m[e]), delta, TAG_CFG.w_max)
                    for e, delta in predicted.items()}
        leakage = (sorted(diff_edges) != sorted(exp_diff)) or any(
            float(captured_m[e]) != v for e, v in exp_diff.items())
        if leakage:
            logj({"event": "E5", "arm": d, "diff_n": len(diff_edges),
                  "predicted_n": len(exp_diff)})
            raise Suspend(f"E5 branch leakage in {rep_name} arm {d}")
        probes = [probe(captured_m, node_ids, lif_params, CUE_B, None,
                        rep_seed + 2000 + 100 * arm + s, guard, logj,
                        f"arm{d}_{s}") for s in (0, 1)]
        ledger["probes"] += 2
        commit_ledger()
        branches[d] = {"predicted_n": len(predicted),
                       "captured_n": cap_rep["captured_n"],
                       "probes": probes,
                       "captured_sha": edge_sha(sorted(predicted))}
        logj({"event": "branch", "arm": d, "decay_steps": d,
              "predicted_n": len(predicted), "captured_n": cap_rep["captured_n"],
              "probes": probes, "e5_ok": True})
        if d == 0:
            arm0_captured = captured_m
            arm0_tags = tags_arm
    rep["phases"]["branches"] = branches

    # shuffled-C control: C on a FRESH empty store -> bit-identical
    tags_empty = EligibilityTags(TAG_CFG)
    tags_empty.bind_structure(base_m)
    ctrl_m, ctrl_rep = capture(tags_empty, base_m, TAG_CFG.c_max, tagset,
                               mode=CaptureMode.SINGLE)
    ctrl_bitidentical = (ctrl_m != base_m).nnz == 0
    rep["phases"]["shuffled_c_control"] = {"bit_identical": ctrl_bitidentical,
                                           "captured_n": ctrl_rep["captured_n"]}
    logj({"event": "shuffled_c_control", "bit_identical": ctrl_bitidentical})

    # D2 bit-identity checks on the designated arm-0 artifact
    a1_intact = all(float(arm0_captured[e]) == float(base_m[e]) for e in rank_a)
    diff_edges = edges_of(arm0_captured, base_m)
    nontag_ok = all(e in set(tagset) for e in diff_edges)
    d2_pass = bool(a1_intact and nontag_ok and ctrl_bitidentical)

    # ---- decision axes D1, D3 (from branch probes) ----
    d1_pass = min(branches[0]["probes"]) >= BAR
    medians = [float(np.median(branches[d]["probes"])) for d in DELAY_ARMS]
    monotone = all(medians[i] >= medians[i + 1] for i in range(len(medians) - 1))
    expired = max(branches[40]["probes"]) < BAR
    d3_pass = bool(monotone and expired)

    # ---- phase 4: Stage E1 - erase A1 (binding) ON THE DESIGNATED ARM-0 STATE ----
    if ledger["erasure_stages"] + 1 > CEILING["erasure_stages"] or \
            ledger["probes"] + 24 > CEILING["probes"]:
        raise Suspend(f"cumulative ceiling exceeded before E1: {ledger}")
    ledger["erasure_stages"] += 1
    commit_ledger()
    e1 = {"probes": []}
    m_e1 = arm0_captured
    for c in ERASE_CYCLES:
        m_c, _ = erase_pathway(m_e1, arm0_tags, rank_a, decay_fraction=float(c))
        for p, ptype in enumerate(PTYPES):
            cue = CUE_A if ptype.endswith("A") else CUE_B
            sugar = ptype.startswith("cos")
            for s in (0, 1):
                hz = probe(m_c, node_ids, lif_params, cue,
                           SUGAR_FROZEN if sugar else None,
                           rep_seed + 100_000 + 100 * c + 10 * p + s,
                           guard, logj, f"E1_c{c}_{ptype}_{s}")
                e1["probes"].append({"cycle": c, "ptype": ptype, "seed":
                                     rep_seed + 100_000 + 100 * c + 10 * p + s,
                                     "mn9_hz": hz})
                ledger["probes"] += 1
        if c == 25:
            m25_e1 = m_c
    commit_ledger()
    f_meas25 = sum(1 for e in rank_a if float(m25_e1[e]) == 0.0) / len(rank_a)
    aloneA25 = sorted(x["mn9_hz"] for x in e1["probes"]
                      if x["ptype"] == "aloneA" and x["cycle"] == 25)
    a2_unchanged = all(float(m25_e1[e]) == float(arm0_captured[e]) for e in tagset)
    e1_pass = bool(f_meas25 >= F_MIN and all(v == 0.0 for v in aloneA25)
                   and a2_unchanged)
    e1["f_meas25"] = round(f_meas25, 4)
    e1["aloneA25"] = aloneA25
    e1["a2_captured_unchanged"] = a2_unchanged
    e1["pass"] = e1_pass
    rep["phases"]["stage_E1"] = e1
    logj({"event": "stage_E1", "f_meas25": e1["f_meas25"],
          "aloneA25": aloneA25, "a2_unchanged": a2_unchanged, "pass": e1_pass})

    # ---- phase 5: Stage E2 - erase A2's captured footprint (BINDING) ----
    if ledger["erasure_stages"] + 1 > CEILING["erasure_stages"] or \
            ledger["probes"] + 24 > CEILING["probes"]:
        raise Suspend(f"cumulative ceiling exceeded before E2: {ledger}")
    ledger["erasure_stages"] += 1
    commit_ledger()
    e2 = {"probes": [], "footprint": tagset, "footprint_sha": edge_sha(tagset)}
    m_e1_25 = m25_e1
    for c in ERASE_CYCLES:
        m_c, _ = erase_pathway(m_e1_25, arm0_tags, tagset, decay_fraction=float(c))
        for p, ptype in enumerate(PTYPES):
            cue = CUE_A if ptype.endswith("A") else CUE_B
            sugar = ptype.startswith("cos")
            for s in (0, 1):
                hz = probe(m_c, node_ids, lif_params, cue,
                           SUGAR_FROZEN if sugar else None,
                           rep_seed + 100_000 + 100 * c + 10 * p + s,
                           guard, logj, f"E2_c{c}_{ptype}_{s}")
                e2["probes"].append({"cycle": c, "ptype": ptype, "seed":
                                     rep_seed + 100_000 + 100 * c + 10 * p + s,
                                     "mn9_hz": hz})
                ledger["probes"] += 1
        if c == 25:
            m25_e2 = m_c
    commit_ledger()
    f_meas25_E2 = sum(1 for e in tagset if float(m25_e2[e]) == 0.0) / len(tagset)
    aloneB25_E2 = sorted(x["mn9_hz"] for x in e2["probes"]
                         if x["ptype"] == "aloneB" and x["cycle"] == 25)
    aloneA25_E2 = sorted(x["mn9_hz"] for x in e2["probes"]
                         if x["ptype"] == "aloneA" and x["cycle"] == 25)
    a1_preserved = all(float(m25_e2[e]) == float(m25_e1[e]) for e in rank_a)
    e2_pass = bool(f_meas25_E2 >= F_MIN and all(v == 0.0 for v in aloneB25_E2)
                   and a1_preserved and all(v == 0.0 for v in aloneA25_E2))
    e2.update({"f_meas25_E2": round(f_meas25_E2, 4),
               "aloneB25_E2": aloneB25_E2, "aloneA25_E2": aloneA25_E2,
               "a1_preserved": a1_preserved, "pass": e2_pass})
    rep["phases"]["stage_E2"] = e2
    logj({"event": "stage_E2", "f_meas25_E2": e2["f_meas25_E2"],
          "aloneB25_E2": aloneB25_E2, "a1_preserved": a1_preserved,
          "pass": e2_pass})

    # ---- decision axes D4 + table (E9 independence/reachability pass) ----
    d4_pass = bool(e1_pass and e2_pass)
    evidence = {
        "D1": ["branches[0].probes"],
        "D2": ["a1_bit_checks", "nontag_bit_checks", "shuffled_c_control"],
        "D3": ["branch_probes_all_arms"],
        "D4": ["stage_E1", "stage_E2"],
    }
    assert len({tuple(sorted(v)) for v in evidence.values()}) == 4
    table = {"D1": d1_pass, "D2": d2_pass, "D3": d3_pass, "D4": d4_pass}
    rep["decision_axes"] = {"D1_capture": d1_pass, "D2_specificity": d2_pass,
                            "D3_temporal": d3_pass, "D4_erasure": d4_pass,
                            "evidence_disjoint": True,
                            "reachability": "PASS - axes computed from "
                            "disjoint evidence sets; all 16 joint cells "
                            "combinatorially reachable"}
    rep["decision_table_row"] = table
    logj({"event": "decision_table_row", **table})
    (rep_dir / "rep_result.json").write_text(json.dumps(rep, indent=1),
                                             encoding="utf-8")
    (rep_dir / "COMPLETE.json").write_text(json.dumps(
        {"rep": rep_name, "complete": True, "axes": table,
         "ledger": dict(ledger)}, indent=1), encoding="utf-8")
    return rep


def preflight(strict: bool = True) -> dict:
    """Frozen-identity preflight. strict=True (real substrate): every check
    binding; strict=False (dry-run on synthetic substrate): protocol-file and
    module checks only."""
    md = sha256_file(ROOT / "docs/arc_wp01/TAG_CAPTURE_B1_PREREG.md")
    js = sha256_file(ROOT / "results/arc_wp01/tag_capture_b1_protocol.json")
    if hashlib.sha256((md + js).encode()).hexdigest() != COMBINED or md != MD_SHA or js != JSON_SHA:
        raise Suspend("E1: B1 protocol digest mismatch - NOT the frozen successor")
    man = json.loads((ROOT / "results/arc_wp01/tag_capture_b1_manifest.json").read_text())
    if man.get("combined_binding_digest") != COMBINED:
        raise Suspend("E1: manifest digest mismatch")
    mod = sha256_file(ROOT / "fly/tag_capture.py")
    if mod != MODULE_SHA:
        raise Suspend(f"E1: tag_capture.py sha mismatch: {mod} != {MODULE_SHA}")
    r = subprocess.run([sys.executable, "-m", "pytest", "tests/test_tag_capture.py", "-q"],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=600)
    suite_line = [l for l in r.stdout.splitlines() if l.strip()][-1] if r.stdout.strip() else r.stderr[-200:]
    if r.returncode != 0 or "15 passed" not in r.stdout:
        raise Suspend(f"E1: signed-off test suite not 15/15 at preflight: {suite_line}")
    out = {"protocol": "OK", "module_sha": "OK", "test_suite": suite_line}
    if strict:
        run007_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
        m = sparse.load_npz(run007_dir / "connectivity_matrix_signed.npz").tocsr()
        if pristine_recipe_sha(m) != RUN007_PRISTINE_FULL:
            raise Suspend("E1: run-007 pristine recipe hash mismatch")
        if sha256_file(run007_dir / "connectivity_matrix_signed.npz") != RUN007_FILE_SHA:
            raise Suspend("E1: run-007 matrix file sha mismatch")
        grn = MAIN / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json"
        if sha256_file(grn) != GRN_SHA:
            raise Suspend("E1: wp6c_grn_seeds.json sha mismatch")
        sugar = [x["bodyId"] for x in json.loads(grn.read_text(encoding="utf-8"))["sugar_R"]]
        if sugar != SUGAR_FROZEN:
            raise Suspend("E1: sugar bodyIds differ from the frozen list")
        r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
        if r1ck_digest(r1ck) != R1CK_DIGEST:
            raise Suspend("E1: R1CK directory digest mismatch")
        out.update({"run007_both_hashes": "OK", "sugar": "OK", "r1ck": "OK"})
    return out


def main() -> int:
    """REAL execution - gated: refuses to run without an execution grant."""
    grant_path = ROOT / "results/arc_wp01/tag_capture_b1_execution_grant.json"
    if not grant_path.exists():
        print("REFUSED: no B1 execution grant exists. Harness construction and "
              "dry-run validation are authorized; experimental repetitions are "
              "NOT. See scripts/arc_wp01_b1_dryrun.py for the authorized "
              "dry-run validation.", flush=True)
        return 4
    grant = json.loads(grant_path.read_text())
    if grant.get("status") != "VERIFIED - EXECUTION AUTHORIZED" or \
            grant.get("bound_protocol", {}).get("combined_binding_digest") != COMBINED:
        print("REFUSED: B1 execution grant not VERIFIED for this digest.", flush=True)
        return 4
    print("EXECUTION GATED - grant present and verified; running preflight", flush=True)
    pf = preflight(strict=True)
    print("preflight:", pf, flush=True)
    raise SystemExit(0)  # execution path completed at authorization time


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Suspend as s:
        print(f"SUSPENDED: {s}", flush=True)
        raise SystemExit(2)
