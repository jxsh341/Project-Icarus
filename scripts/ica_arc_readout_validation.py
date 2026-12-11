"""ICARUS-ARC readout validation V1-V6 (AUTHORIZED vs amended digest a09c1a6,
commit 3afa4d4). MN9_R=16949 vs MN9_L=10331, PAIRED readouts from the same
probe observations. 4 calibration + 4 held-out validation seeds (disjoint).
Threshold chosen on calibration only, FROZEN before validation is examined.
The contingent generalization study is NOT authorized and is not run here.
"""
import argparse
import json
import math
import random
from pathlib import Path

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/readout_validation"
PRISTINE = "384406e9278ae0c0"
MN9_L, MN9_R = 10331, 16949
CUES = {"GNG521": (15957, 16327), "GNG491": (14094,), "GNG557": (12595,),
        "GNG380": (50843, 53901, 103327, 129624, 556072, 559464)}


def seed_plan():
    rng = random.Random(20261216)
    seeds, used = [], set()
    while len(seeds) < 8:
        s = rng.randrange(5_100_000, 5_110_000)
        if s in used or s <= 5_000_000 or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    return {"calibration": seeds[:4], "validation": seeds[4:]}


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def run(cue_name, split, run_idx, amount):
    cue = CUES[cue_name]
    seed = seed_plan()[split][run_idx]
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
    rec = {"cue": cue_name, "split": split, "run": run_idx, "seed": seed,
           "amount": amount, "guard_fired": False, "incidents": []}

    def probe(c, offset):
        obs = sub.step(InputEvent(duration_ms=1000.0, seed=seed + 1000 + offset, ports=(
            StimulusPort("cue", tuple(c), 200.0, slot=1, role="cue"),)))
        return {"L": obs.rates_hz.get(MN9_L, 0.0), "R": obs.rates_hz.get(MN9_R, 0.0)}

    try:
        rec["innate"] = probe(cue, 0)  # V2: silent baseline, both readouts
        for t in range(1, 21):
            sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed + t, ports=(
                StimulusPort("cue", tuple(cue), 200.0, slot=1, role="cue"),
                StimulusPort("sugar", sugar, 200.0, slot=2, role="drive"))))
        rec["post_acq"] = probe(cue, 1)
        rec["post_acq_repeat"] = probe(cue, 1)  # V5: determinism, identical seed
        rec["determinism_ok"] = rec["post_acq"] == rec["post_acq_repeat"]
        if amount is not None:  # GNG521 partial-erase levels, protected
            changed = []
            for cid in cue:
                row = snap.matrix.getrow(idx_snap[cid])
                for j in row.indices:
                    post = snap.node_ids[int(j)]
                    w0 = float(snap.matrix[idx_snap[cid], idx_snap[post]])
                    if float(sub.matrix[idx[cid], idx[post]]) != w0:
                        changed.append((cid, post))
            rec["footprint_n"] = len(changed)
            rec["kappa_mean"] = sum(arc.protection_for(e) for e in changed) / max(1, len(changed))
            for e in changed:
                k = arc.protection_for(e)
                v = float(sub.matrix[idx[e[0]], idx[e[1]]]) * math.exp(-25.0 * amount * (1.0 - k))
                coo = sub.matrix.tocoo(copy=True)
                hit = (coo.row == idx[e[0]]) & (coo.col == idx[e[1]])
                coo.data[hit] = 0.0 if 0.0 < v < 1e-9 else v
                sub.matrix = coo.tocsr()
            rec["post_erase"] = probe(cue, 2)
        sub.detach_consolidation()
        rec["detach_flushed"] = sub._arc is None
        if not rec["determinism_ok"]:
            rec["incidents"].append("nondeterministic_readout")
        if not rec["detach_flushed"]:
            rec["incidents"].append("detach_flush_failure")
    except LifecycleError as e:
        rec["guard_fired"] = True
        rec["incidents"].append(f"guard: {e}")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cue", required=True, choices=list(CUES))
    ap.add_argument("--split", required=True, choices=["calibration", "validation"])
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--amount", type=float, default=None)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rec = run(args.cue, args.split, args.run, args.amount)
    name = f"{args.cue}_{args.split}_run{args.run}" + (f"_a{args.amount:.1f}" if args.amount is not None else "")
    (OUT / f"{name}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({"name": name, "post_acq": rec.get("post_acq"),
                      "post_erase": rec.get("post_erase"), "incidents": rec["incidents"]}))


if __name__ == "__main__":
    main()
