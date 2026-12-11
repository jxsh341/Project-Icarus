"""ICARUS-ARC boundary generalization (AUTHORIZED vs digest a4641b2, prereg 266dfbf).

3 cues x {0.2,0.4,0.6} x {PROTECTED,DEPROTECTED} x 4 paired runs = 72 runs.
GNG521 is the reference and is NOT re-run. Per-cue a* and STABLE/SHIFTED
verdicts exactly as preregistered. No extrapolation beyond tested amounts.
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
OUT = ROOT / "results/ica_arc/boundary_gen"
PRISTINE = "384406e9278ae0c0"
CUES = {"GNG491": (14094,), "GNG557": (12595,),
        "GNG380": (50843, 53901, 103327, 129624, 556072, 559464)}
REFERENCE = (15957, 16327)  # GNG521, wrong-cue control only
N_RUNS = 4


def seed_plan():
    rng = random.Random(20261215)
    seeds, used = [], set()
    while len(seeds) < N_RUNS:
        s = rng.randrange(5_000_000, 5_010_000)
        if s in used or s <= 4_910_000 or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    return seeds


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def run(cue_name, amount, protected, seed):
    cue = CUES[cue_name]
    wrongs = [c for n, c in CUES.items() if n != cue_name] + [REFERENCE]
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
    rec = {"cue": cue_name, "amount": amount, "condition": "PROTECTED" if protected else "DEPROTECTED",
           "seed": seed, "guard_fired": False, "incidents": []}

    def get_w(e):
        return float(sub.matrix[idx[e[0]], idx[e[1]]])

    def set_w(e, v):
        coo = sub.matrix.tocoo(copy=True)
        hit = (coo.row == idx[e[0]]) & (coo.col == idx[e[1]])
        coo.data[hit] = 0.0 if 0.0 < v < 1e-9 else v
        sub.matrix = coo.tocsr()

    def probe(c, offset):
        return sub.present_cue(tuple(c), seed=seed + 1000 + offset)["readout_hz"]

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
                StimulusPort("cue", tuple(cue), 200.0, slot=1, role="cue"),
                StimulusPort("sugar", sugar, 200.0, slot=2, role="drive"))))
        rec["R_post_acq"] = probe(cue, 1)
        changed = []
        for cid in cue:
            if cid not in idx_snap:
                continue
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
            for e in changed:
                arc.state.C[e] = 0.0
                arc.state.M[e] = 0.0
        cycles = 25.0 * amount
        for e in changed:
            k = arc.protection_for(e) if protected else 0.0
            set_w(e, get_w(e) * math.exp(-cycles * (1.0 - k)))
        rec["residual_post_snap"] = sum(get_w(e) for e in changed) / w_before if w_before else 0.0
        rec["residual_raw_expected"] = math.exp(-cycles * (1.0 - rec["kappa_mean"])) if protected else math.exp(-cycles)
        rec["R_after_erase"] = probe(cue, 2)
        rec["wrong_cue_hz"] = {str(c[0]): probe(c, 3 + i) for i, c in enumerate(wrongs)}
        rec["nonfootprint_hash_unchanged"] = nf_hash(changed) == nf_before
        for t in range(10):
            sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed + 5000 + t, ports=()))
        rec["R_delayed"] = probe(cue, 6)
        sub.detach_consolidation()
        rec["detach_flushed"] = sub._arc is None
        if not protected and amount > 0 and (rec["R_after_erase"] >= 41.5 or rec["R_delayed"] >= 41.5):
            rec["incidents"].append("deprotected_retrieval_persisted_blocking_defect")
        if not rec["nonfootprint_hash_unchanged"]:
            rec["incidents"].append("nonfootprint_weight_change")
        if any(v >= 41.5 for v in rec["wrong_cue_hz"].values()):
            rec["incidents"].append("wrong_cue_above_threshold")
        if not rec["detach_flushed"]:
            rec["incidents"].append("detach_flush_failure")
    except LifecycleError as e:
        rec["guard_fired"] = True
        rec["incidents"].append(f"guard: {e}")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cue", required=True, choices=list(CUES))
    ap.add_argument("--amount", type=float, required=True)
    ap.add_argument("--cond", required=True, choices=["P", "D"])
    ap.add_argument("--run", type=int, required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    seed = seed_plan()[args.run]
    rec = run(args.cue, args.amount, args.cond == "P", seed)
    (OUT / f"{args.cue}_a{args.amount:.1f}_{args.cond}_run{args.run}.json").write_text(
        json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: rec.get(k) for k in ("cue", "amount", "condition", "R_post_acq",
                                              "R_after_erase", "R_delayed", "incidents")}))


if __name__ == "__main__":
    main()
