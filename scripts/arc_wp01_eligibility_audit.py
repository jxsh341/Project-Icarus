"""WP01-C evidence-only eligibility audit (NO substrate execution).

Adjudication task: establish the correct A2 eligibility calculation using
  (1) the ACTUAL A2 cue [14094],
  (2) the ACTUAL A2 modified edges relative to R1CK (recomputed from the
      run's own checkpoints - artifacts, not simulation),
  (3) the verified graph-matrix orientation (pre = row, from
      fly/dynamics/lif.py kick delivery + fly/training.py leg-1 updates),
  accounting for bodyId-vs-index space (the suspected unit error behind
  the rejected demotion).
"""
import dataclasses
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fly.plasticity import HebbianRule, PlasticityConfig, PlasticityGuard, Semantics, StabilityThresholds  # noqa: E402
from fly.training import TrainingRun  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MAIN = Path("C:/Users/user/fly-cognition")
MN9_L = 10331
W_MAX, W_EPS, TAU, ETA = 766.0, 1e-9, 1.0, 1e-4
RANK_A_SHA = "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589"

base_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
pristine = sparse.load_npz(base_dir / "connectivity_matrix_signed.npz").tocsr()
nodes = np.load(base_dir / "connectivity_nodes.npy").tolist()
node_ids = nodes
idx_of = {n: i for i, n in enumerate(node_ids)}

rule = HebbianRule(PlasticityConfig(eta=ETA, semantics=Semantics.V_CLIP, w_max=W_MAX))
g = PlasticityGuard(StabilityThresholds(max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
                                        inh_weight_drift_frac=0.20))
r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
base_m = TrainingRun.load(r1ck, pristine, nodes, rule, g, MN9_L).matrix.copy()

print("== orientation evidence ==")
print("lif.py: spiking i delivers kicks via weights_csr.getrow(i) -> row targets  => (i,j) = pre i -> post j")
print("training.py leg-1: observe_rate_pair(ci, tgt_idx) with ci = idx(cue)        => frozen L1 updates are cue-incident edges")

# index-space sanity: where are the cue cells?
print("\n== index mapping ==")
for b in (14094, 15957, 16327):
    print(f"bodyId {b} -> index {idx_of.get(b)}")

# A1's recorded footprint, in INDEX space, tested against the correct leg-1 semantics
d = (base_m - pristine).tocoo()
rank_a_idx = sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data) if v != 0.0)
print("\nrank_a sha check:", hashlib.sha256(json.dumps(rank_a_idx).encode()).hexdigest()[:16], "(expect 43313db60de5c3fa)")
a1_pre_idx = {idx_of[15957], idx_of[16327]}
a1_cue_incident = sum(1 for (i, j) in rank_a_idx if i in a1_pre_idx)
print(f"A1 footprint cue-incident (i in {{idx(15957), idx(16327)}}): {a1_cue_incident}/25")
non_incident = [(i, j) for (i, j) in rank_a_idx if i not in a1_pre_idx][:5]
print("sample non-incident A1 edges (index space):", non_incident)

# A2's ACTUAL modifications: recompute from run checkpoints (artifact analysis)
out = ROOT / "results/arc_wp01/replay_exec"
audit = {"orientation": "pre=row (lif.py kick delivery; training.py leg-1)",
         "unit_error_found": "earlier diagnostic compared bodyId-space eligible sets "
                             "against index-space edge endpoints; also used A1's cue and "
                             "A1's edge set instead of A2's",
         "reps": {}}
print("\n== A2 modified edges recomputed from checkpoints (index space) ==")
for s in ("calibration", "validation"):
    for rk in range(4):
        rep = f"{s}_r{rk}"
        ck = out / rep / "ckpt_e1" / "weights_trial_0020.npz"
        if not ck.exists():
            cands = sorted((out / rep / "ckpt_e1").glob("weights_trial_*.npz"))
            ck = cands[-1] if cands else None
        m = sparse.load_npz(ck).tocsr()
        d2 = (m - base_m).tocoo()
        mod = sorted((int(i), int(j)) for i, j, v in zip(d2.row, d2.col, d2.data) if v != 0.0)
        pre_idx = {i for (i, j) in mod}
        cue_inc = sum(1 for (i, j) in mod if i == idx_of[14094])
        a1_overlap = sum(1 for e in mod if e in set(rank_a_idx))
        post_body = [node_ids[j] for (i, j) in mod[:4]]
        audit["reps"][rep] = {"n_modified": len(mod), "distinct_pre_cells": sorted(pre_idx),
                               "cue_incident": cue_inc, "a1_overlap": a1_overlap,
                               "sha": hashlib.sha256(json.dumps(mod).encode()).hexdigest()[:16],
                               "sample_posts_bodyIds": post_body}
        print(f"{rep}: n={len(mod)} distinct_pre={sorted(pre_idx)} (idx(14094)={idx_of[14094]}) "
              f"cue_incident={cue_inc}/{len(mod)} a1_overlap={a1_overlap} sha={audit['reps'][rep]['sha']}")

# eligible-set test under the CORRECT reading of the frozen clause:
# "A2 cue->1-hop eligible" = edges FROM the A2 cue cell to its 1-hop postsynaptic targets
cue_idx = idx_of[14094]
cue_row_targets = set(pristine.getrow(cue_idx).nonzero()[1].tolist())
print(f"\nA2 cue row nnz (1-hop postsynaptic targets): {len(cue_row_targets)}")
for rep, a in audit["reps"].items():
    m = sparse.load_npz(sorted((out / rep / "ckpt_e1").glob("weights_trial_*.npz"))[-1]).tocsr()
    d2 = (m - base_m).tocoo()
    mod = sorted((int(i), int(j)) for i, j, v in zip(d2.row, d2.col, d2.data) if v != 0.0)
    in_elig = sum(1 for (i, j) in mod if i == cue_idx and j in cue_row_targets)
    a["cue_to_1hop_confined"] = in_elig
    a["eligible_set_size"] = len(cue_row_targets)
print("\n== frozen clause test (A2 cue->1-hop confinement) ==")
all_pass = True
for rep, a in audit["reps"].items():
    ok = a["cue_to_1hop_confined"] == a["n_modified"] and a["a1_overlap"] == 0
    all_pass &= ok
    print(f"{rep}: {a['cue_to_1hop_confined']}/{a['n_modified']} confined to A2-cue->1-hop; "
          f"A1 overlap {a['a1_overlap']} -> {'PASS' if ok else 'FAIL'}")
print("\nALL REPS PASS A2 CUE->1-HOP CONFINEMENT + A1 DISJOINTNESS:", all_pass)
audit["all_reps_pass"] = bool(all_pass)
(ROOT / "results/arc_wp01/eligibility_audit.json").write_text(json.dumps(audit, indent=1), encoding="utf-8")
print("audit written: results/arc_wp01/eligibility_audit.json")
