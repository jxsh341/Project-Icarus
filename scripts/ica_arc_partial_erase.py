"""ICARUS-ARC partial-erase dose-response (AUTHORIZED vs digest bd5ca7c, prereg 706f615).

6 amounts x {PROTECTED, DEPROTECTED} x 4 paired runs = 48 runs, identical seeds
per run index across all cells (paired design). a* = smallest amount with
protected immediate readout <41.5 Hz in ALL 4 runs. Residual relation evaluated
pre-snap; Jensen effects reported, never corrected. No protocol deviations.
"""
import argparse
import json
import math
import random
from pathlib import Path

import numpy as np
from scipy import sparse

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/partial_erase"
PRISTINE = "384406e9278ae0c0"
CUE, WRONG = (15957, 16327), (12595,)
AMOUNTS = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
N_RUNS = 4


def seed_plan():
    rng = random.Random(20261214)
    seeds, used = [], set()
    while len(seeds) < N_RUNS:
        s = rng.randrange(4_900_000, 4_910_000)
        if s in used or s <= 4_810_000 or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    return seeds


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def run(amount, protected, seed):
    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume()
    if weight_matrix_hash(sub.matrix) != PRISTINE:
        raise RuntimeError("pristine hash mismatch")
    arc = ArcRegulator(ArcConfig(enable_consolidation=True,
                                 enable_homeostasis=False, persistent_C=True))
    sub.attach_consolidation(arc)
    sub.learning.arm()
    sugar = sugar_bodies()
    idx = {n: i for i, n in enumerate(sub.node_ids)}
    snap = FlySubstrate.from_snapshot()
    idx_snap = {n: i for i, n in enumerate(snap.node_ids)}
    rec = {"amount": amount, "condition": "PROTECTED" if protected else "DEPROTECTED",
           "seed": seed, "guard_fired": False, "incidents": []}

    def get_w(e):
        return float(sub.matrix[idx[e[0]], idx[e[1]]])

    def set_w(e, v):
        coo = sub.matrix.tocoo(copy=True)
        hit = (coo.row == idx[e[0]]) & (coo.col == idx[e[1]])
        coo.data[hit] = 0.0 if 0.0 < v < 1e-9 else v  # W_EPS snap
        sub.matrix = coo.tocsr()

    def probe(cue, offset):
        return sub.present_cue(tuple(cue), seed=seed + 1000 + offset)["readout_hz"]

    def nf_hash(footprint):
        coo = sub.matrix.tocoo(copy=True)
        fp = {(idx[e[0]], idx[e[1]]) for e in footprint}
        keep = [(int(r), int(c), v) for r, c, v in zip(coo.row, coo.col, coo.data) if (int(r), int(c)) not in fp]
        m = sparse.coo_matrix((np.array([k[2] for k in keep]),
                               (np.array([k[0] for k in keep]), np.array([k[1] for k in keep]))),
                              shape=coo.shape).tocsr()
        return weight_matrix_hash(m)

    try:
        for t in range(1, 21):
            sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed + t, ports=(
                StimulusPort("cue", CUE, 200.0, slot=1, role="cue"),
                StimulusPort("sugar", sugar, 200.0, slot=2, role="drive"))))
        rec["R_post_acq"] = probe(CUE, 1)
        changed = []
        for cid in CUE:
            row = snap.matrix.getrow(idx_snap[cid])
            for j in row.indices:
                post = snap.node_ids[int(j)]
                if get_w((cid, post)) != float(snap.matrix[idx_snap[cid], idx_snap[post]]):
                    changed.append((cid, post))
        rec["footprint_n"] = len(changed)
        w_before = sum(get_w(e) for e in changed)
        rec["w_before"] = w_before
        rec["kappa_mean"] = sum(arc.protection_for(e) for e in changed) / max(1, len(changed))
        nf_before = nf_hash(changed)
        if not protected:
            for e in changed:  # E2: explicit deprotection before erase
                arc.state.C[e] = 0.0
                arc.state.M[e] = 0.0
        cycles = 25.0 * amount
        for e in changed:
            k = arc.protection_for(e) if protected else 0.0
            set_w(e, get_w(e) * math.exp(-cycles * (1.0 - k)))
        rec["residual_post_snap"] = sum(get_w(e) for e in changed) / w_before if w_before else 0.0
        rec["residual_raw_expected"] = math.exp(-cycles * (1.0 - rec["kappa_mean"])) if protected else math.exp(-cycles)
        rec["R_after_erase"] = probe(CUE, 2)
        rec["wrong_cue_hz"] = probe(WRONG, 3)
        rec["nonfootprint_hash_unchanged"] = nf_hash(changed) == nf_before
        for t in range(10):
            sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed + 5000 + t, ports=()))
        rec["R_delayed"] = probe(CUE, 4)
        sub.detach_consolidation()
        rec["detach_flushed"] = sub._arc is None
        if not protected and amount == 1.0 and (rec["R_after_erase"] >= 41.5 or rec["R_delayed"] >= 41.5):
            rec["incidents"].append("deprotected_a1_blocking_defect")
        if not rec["nonfootprint_hash_unchanged"]:
            rec["incidents"].append("nonfootprint_weight_change")
        if rec["wrong_cue_hz"] >= 41.5:
            rec["incidents"].append("wrong_cue_above_threshold")
        if not rec["detach_flushed"]:
            rec["incidents"].append("detach_flush_failure")
    except LifecycleError as e:
        rec["guard_fired"] = True
        rec["incidents"].append(f"guard: {e}")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--amount", type=float, required=True)
    ap.add_argument("--cond", required=True, choices=["P", "D"])
    ap.add_argument("--run", type=int, required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    seed = seed_plan()[args.run]
    rec = run(args.amount, args.cond == "P", seed)
    (OUT / f"a{args.amount:.1f}_{args.cond}_run{args.run}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: rec.get(k) for k in ("amount", "condition", "R_after_erase", "R_delayed", "incidents")}))


if __name__ == "__main__":
    main()
