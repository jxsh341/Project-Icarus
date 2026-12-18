"""Replay C/R3 PRE-LAUNCH GATE VALIDATION (binding launch precondition).

FAIL-CLOSED (adjudication correction): the validator requires EXACTLY the four
named P4b states and the eight named WP01-C states. A missing checkpoint,
missing state, unexpected state, or duplicate is a HARD validation failure -
the validator can never report ALL_PRECEDENTS_PASS without complete 12-state
coverage. Pure artifact analysis, NO substrate execution. Must PASS before any
R3 launch (REPLAY_R3_PREREG.md section 2, pre-launch validation binding):
  (i)  P4b recorded episode states (results/phase7p4b/rep_r{0..3}/combined.npz vs R1CK)
  (ii) WP01-C recorded episode states (results/arc_wp01/replay_exec/{8 named reps}/ckpt_e1 finals vs R1CK)
Gate (enforced, per the frozen R3 protocol):
  (1) every modified edge (vs R1CK) A2-cue-incident: i == idx_of[14094]
  (2) every modified edge's post j in the A2 cue's one-hop postsynaptic target set
  (3) modified-edge set disjoint from A1's 25-edge footprint
A failure here = NO LAUNCH; the defect goes to adjudication.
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
R1CK_DIGEST = "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd"

# EXACTLY the required precedent states - fail closed on anything else
EXPECTED_P4B = [f"p4b_rep_r{r}" for r in range(4)]
EXPECTED_WP01C = [f"wp01c_{split}_r{rk}" for split in ("calibration", "validation") for rk in range(4)]
EXPECTED_ALL = EXPECTED_P4B + EXPECTED_WP01C
assert len(EXPECTED_ALL) == 12 and len(set(EXPECTED_ALL)) == 12

base_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
pristine = sparse.load_npz(base_dir / "connectivity_matrix_signed.npz").tocsr()
node_ids = np.load(base_dir / "connectivity_nodes.npy").tolist()
idx_of = {n: i for i, n in enumerate(node_ids)}
cue_idx = idx_of[14094]
cue_targets = set(pristine.getrow(cue_idx).nonzero()[1].tolist())

rule = HebbianRule(PlasticityConfig(eta=ETA, semantics=Semantics.V_CLIP, w_max=W_MAX))
g = PlasticityGuard(StabilityThresholds(max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
                                        inh_weight_drift_frac=0.20))
r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
parts = []
for p in sorted(r1ck.rglob("*")):
    if p.is_file():
        parts.append(f"{p.relative_to(r1ck)}:{hashlib.sha256(p.read_bytes()).hexdigest()}")
assert hashlib.sha256("|".join(parts).encode()).hexdigest() == R1CK_DIGEST, "E1: R1CK digest mismatch"
base_m = TrainingRun.load(r1ck, pristine, node_ids, rule, g, MN9_L).matrix.copy()
d = (base_m - pristine).tocoo()
rank_a = sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data) if v != 0.0)
assert hashlib.sha256(json.dumps(rank_a).encode()).hexdigest() == RANK_A_SHA, "E1: rank_a mismatch"
rank_a_set = set(rank_a)
print(f"R1CK + A1 footprint verified (rank_a 25 edges, cue row targets {len(cue_targets)})")

results: dict = {"orientation": "pre=row (verified); endpoints are node_ids INDICES",
                 "required_state_names": EXPECTED_ALL,
                 "precedents": {}}
precedents: dict = results["precedents"]
hard_failures: list = []


def check(name: str, mod) -> dict:
    v = {"n": len(mod),
         "cue_incident": all(i == cue_idx for (i, j) in mod),
         "one_hop_confined": all(j in cue_targets for (i, j) in mod),
         "a1_disjoint": not any(e in rank_a_set for e in mod)}
    v["pass"] = v["cue_incident"] and v["one_hop_confined"] and v["a1_disjoint"]
    v["sha"] = hashlib.sha256(json.dumps(mod).encode()).hexdigest()[:16]
    precedents[name] = v
    return v


# (i) P4b: exactly the four named states; missing checkpoint = HARD failure
for name in EXPECTED_P4B:
    ck = MAIN / f"results/phase7p4b/rep_r{name[-1]}/combined.npz"
    if not ck.exists():
        hard_failures.append(f"{name}: missing checkpoint {ck}")
        continue
    m = sparse.load_npz(ck).tocsr()
    d2 = (m - base_m).tocoo()
    check(name, sorted((int(i), int(j)) for i, j, v in zip(d2.row, d2.col, d2.data) if v != 0.0))

# (ii) WP01-C: exactly the eight named states; missing/unexpected = HARD failure
exec_root = ROOT / "results/arc_wp01/replay_exec"
found = {p.name for p in exec_root.glob("*_r*")} if exec_root.exists() else set()
unexpected = found - {n.replace("wp01c_", "") for n in EXPECTED_WP01C}
if unexpected:
    hard_failures.append(f"unexpected state dirs in WP01-C output root: {sorted(unexpected)}")
for name in EXPECTED_WP01C:
    rep_dir = exec_root / name.replace("wp01c_", "")
    cks = sorted((rep_dir / "ckpt_e1").glob("weights_trial_*.npz")) if (rep_dir / "ckpt_e1").exists() else []
    if not cks:
        hard_failures.append(f"{name}: missing checkpoint (no weights_trial_*.npz in {rep_dir / 'ckpt_e1'}")
        continue
    m = sparse.load_npz(cks[-1]).tocsr()
    d2 = (m - base_m).tocoo()
    check(name, sorted((int(i), int(j)) for i, j, v in zip(d2.row, d2.col, d2.data) if v != 0.0))

# FAIL-CLOSED coverage assertion: exactly the 12 named states, no duplicates, none missing
if len(results["precedents"]) != 12:
    hard_failures.append(f"coverage: checked {len(results['precedents'])} states, required exactly 12")
if sorted(results["precedents"]) != sorted(EXPECTED_ALL):
    hard_failures.append(f"coverage: state-name set mismatch vs required 12")
all_gate_pass = all(v["pass"] for v in results["precedents"].values()) if results["precedents"] else False
results["ALL_PRECEDENTS_PASS"] = bool(all_gate_pass and not hard_failures and len(results["precedents"]) == 12)
results["hard_failures"] = hard_failures

for name in EXPECTED_ALL:
    v = results["precedents"].get(name)
    print(f"{name}: " + (f"n={v['n']} cue_incident={v['cue_incident']} one_hop={v['one_hop_confined']} "
                         f"a1_disjoint={v['a1_disjoint']} -> {'PASS' if v['pass'] else 'FAIL'} ({v['sha']})"
                         if v else "MISSING (hard failure)"))
if hard_failures:
    print("HARD FAILURES:", hard_failures)
print("PRE-LAUNCH VALIDATION:", "PASS - launch permitted (12/12 states, fail-closed coverage)"
      if results["ALL_PRECEDENTS_PASS"] else "FAIL - NO LAUNCH, defect goes to adjudication")
out = ROOT / "results/arc_wp01/replay_r3_prelaunch_validation.json"
out.write_text(json.dumps(results, indent=1), encoding="utf-8")
print("written:", out)
sys.exit(0 if results["ALL_PRECEDENTS_PASS"] else 3)
