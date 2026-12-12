"""ICARUS-ARC P1 learning-engagement measurement on FANC (AUTHORIZED vs amended
digest 46066715, governing commit 7c25f04).

Per seed: build frozen FANC v1816 qualified graph (pristine hash recorded),
eligible set E = ALL directed edges from the frozen 20-member cue subset to
their direct graph successors (no subset), w_pre snapshot, armed engine-default
acquisition (20 trials, 1000ms, 100 Hz x 20, cue-only), per-trial eligible
submatrix snapshots, w_post, delta_w per edge, engaged/clipped/zeroed
accounting, per-seed median delta_s_equiv over that seed's engaged edges.
One pass, 8 runs (4 calibration + 4 validation, disjoint). K frozen as unit of
account. No readout gates, no threshold calibration, no consolidation.
"""
import argparse
import json
import random

import numpy as np

from fly.api import FlySubstrate, InputEvent, StimulusPort
from fly.fanc import FancSubstrate, ARC03
from fly.training import weight_matrix_hash

OUT = ARC03 / "p1_engagement"
K = 2.8853900817779268
W_MAX = 766.0
N_TRIALS = 20


def seed_plan():
    rng = random.Random(20261219)
    seeds, used = [], set()
    while len(seeds) < 8:
        s = rng.randrange(5_400_000, 5_410_000)
        if s in used or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    for s in seeds:
        assert s < 5_300_000 or s > 5_310_000, "seed-space collision"
    return {"calibration": seeds[:4], "validation": seeds[4:]}


def build():
    s7 = FlySubstrate.from_snapshot(); s7.initialize(); s7.resume()
    med7 = float(np.median(s7.matrix.data[s7.matrix.data > 0]))
    h7 = weight_matrix_hash(s7.matrix)
    f = FancSubstrate.load(run007_median_nonzero_weight=med7)
    return f, h7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["calibration", "validation"], required=True)
    ap.add_argument("--run", type=int, required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    seeds = seed_plan()
    screen = json.loads((ARC03 / "functional_03b/stage_s_screening.json").read_text())
    rate, size = screen["selected"]["rate"], screen["selected"]["size"]
    members = sorted(json.loads((ARC03 / "functional/nomination.json").read_text())
                     ["cue_candidates"][0]["members"])[:size]

    f, h7 = build()
    pristine_hash = weight_matrix_hash(f.matrix)
    idx = {n: i for i, n in enumerate(f.node_ids)}
    member_rows = [idx[m] for m in members]
    eligible = []  # (member_body_id, successor_body_id, row_pos, col_pos, w_pre)
    for m, r in zip(members, member_rows):
        row = f.matrix.getrow(r)
        for c, w in zip(row.indices.tolist(), row.data.tolist()):
            eligible.append((m, f.node_ids[c], r, len(eligible), w))
    # position map: for each member row, its successor columns in row order
    row_cols = {}
    pos = 0
    for m, r in zip(members, member_rows):
        row = f.matrix.getrow(r)
        row_cols[r] = (row.indices.tolist(), list(range(pos, pos + len(row.indices))))
        pos += len(row.indices)
    assert pos == len(eligible)

    eng = FlySubstrate(f.matrix.copy(), f.node_ids, readout_body_id=0)
    eng.initialize(); eng.resume()
    eng.learning.arm()

    def snap():
        vals = np.empty(len(eligible))
        for r, (cols, positions) in row_cols.items():
            row = eng.matrix.getrow(r)
            data = dict(zip(row.indices.tolist(), row.data.tolist()))
            for c, p in zip(cols, positions):
                vals[p] = data.get(c, 0.0)
        return vals

    w_pre = np.array([e[4] for e in eligible])
    s_pre = np.expm1(w_pre / K)
    trajectory, zeroed_edges = [], []
    for t in range(N_TRIALS):
        eng.run_trial(InputEvent(duration_ms=1000.0,
                                 seed=5_400_000 + seeds[args.split][args.run] % 1000 + t,
                                 ports=(StimulusPort("cue", tuple(members), float(rate),
                                                     slot=1, role="cue"),)))
        vals = snap()
        dw_t = vals - w_pre
        trajectory.append({"trial": t + 1, "engaged_edges": int((dw_t > 0).sum()),
                           "max_dw": float(dw_t.max())})
    w_post = snap()
    dw = w_post - w_pre
    engaged = dw > 0
    clipped = (w_post >= W_MAX - 1e-9) & engaged
    zeroed = (w_post == 0.0) & (w_pre > 0.0)
    s_post = np.expm1(w_post / K)
    ds = s_post - s_pre
    med_ds = float(np.median(ds[engaged])) if engaged.any() else None
    if med_ds is None:
        band = "a"
    elif med_ds >= 1.0:
        band = "c"
    else:
        band = "b"
    rec = {"split": args.split, "run": args.run, "seed": seeds[args.split][args.run],
           "regime": {"rate": rate, "size": size}, "K": K, "pristine_hash": pristine_hash,
           "run007_hash": h7, "n_eligible_edges": len(eligible),
           "n_engaged": int(engaged.sum()), "frac_engaged": float(engaged.mean()),
           "median_dw_engaged": float(np.median(dw[engaged])) if engaged.any() else None,
           "max_dw": float(dw.max()), "median_ds_equiv_engaged": med_ds,
           "max_ds_equiv": float(ds.max()),
           "n_clipped": int(clipped.sum()), "n_zeroed": int(zeroed.sum()),
           "per_seed_band": band, "trajectory": trajectory,
           "engaged_edges": [{"pre": e[4], "post": float(w_post[i]), "dw": float(dw[i]),
                              "ds_equiv": float(ds[i]), "clipped": bool(clipped[i])}
                             for i, e in enumerate(eligible) if engaged[i]][:2000],
           "zeroed_edges": [eligible[i][:2] for i in np.where(zeroed)[0]]}
    (OUT / f"{args.split}_run{args.run}.json").write_text(json.dumps(rec, indent=1))
    print(f"{args.split} run{args.run}: band={band} engaged={int(engaged.sum())}/{len(eligible)} "
          f"median_ds={med_ds} max_dw={float(dw.max()):.3f} clipped={int(clipped.sum())} "
          f"zeroed={int(zeroed.sum())} run007={h7[:8]} pristine_ok={pristine_hash[:8]}")


if __name__ == "__main__":
    main()
