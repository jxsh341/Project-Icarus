"""ICARUS-ARC-03B stimulus-regime execution (AUTHORIZED vs amended digest
a73122cf, governing commit 487146a).

Stage S: 9-combination grid (sizes {1,5,20} x rates {25,50,100}) screened on
4 calibration seeds ONLY; mechanical lexicographic selection (max rate, then
max size) over three fully-denominated conditions; selection FROZEN before
Stage F. Stage F: engine-default acquisition at the selected combination
(O2 gate: guard silent), then V1-V6 with disjoint 4+4 seeds, threshold frozen
from calibration before validation is examined, zero held-out disagreements.

K frozen (2.8853900817779268 via normalization_K.json). No MN9_L import.
Historical ARC-03 failures immutable. Incidents suspend everything.
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.fanc import FancSubstrate, ARC03

OUT = ARC03 / "functional_03b"
GUARD_LIMIT = 150_000
RECRUITMENT_LIMIT = 75_000
SIZES = [1, 5, 20]
RATES = [25, 50, 100]
N_TRIALS = 20
SEED_BASE = 5_300_000


def seed_plan():
    rng = random.Random(20261218)
    seeds, used = [], set()
    while len(seeds) < 8:
        s = rng.randrange(5_300_000, 5_310_000)
        if s in used or s <= 5_200_000 or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    return {"calibration": seeds[:4], "validation": seeds[4:]}


def build():
    s7 = FlySubstrate.from_snapshot(); s7.initialize(); s7.resume()
    med7 = float(np.median(s7.matrix.data[s7.matrix.data > 0]))
    return FancSubstrate.load(run007_median_nonzero_weight=med7)


def engine(f, readout_id):
    eng = FlySubstrate(f.matrix.copy(), f.node_ids, readout_body_id=readout_id)
    eng.initialize(); eng.resume()
    return eng


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["screening", "stagef"])
    ap.add_argument("--readout", type=int, default=None)
    ap.add_argument("--split", choices=["calibration", "validation"], default=None)
    ap.add_argument("--run", type=int, default=None)
    ap.add_argument("--rate", type=float, default=None)
    ap.add_argument("--size", type=int, default=None)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    nom = json.loads((ARC03 / "functional/nomination.json").read_text())
    gusp1 = next(c for c in nom["cue_candidates"] if c["name"] == "GUSP1")
    gusp0 = next(c for c in nom["cue_candidates"] if c["name"] == "GUSP0_wrongcue")
    readouts = [648518346459825924, 648518346459956996]
    seeds = seed_plan()
    K = json.loads((ARC03 / "normalization_K.json").read_text())["K"]

    if args.stage == "screening":
        f = build()
        eng = engine(f, readouts[0])
        rows = []
        for rate in RATES:
            for size in SIZES:
                members = sorted(gusp1["members"])[:size]
                ref_set = set()
                idx = {n: i for i, n in enumerate(f.node_ids)}
                for m in members:
                    row = f.matrix.getrow(idx[m])
                    ref_set |= {f.node_ids[int(j)] for j in row.indices}
                for si, seed in enumerate(seeds["calibration"]):
                    sp = eng.step(InputEvent(duration_ms=1000.0, seed=seed))
                    obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
                        StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
                    ref_firing = int(sum(1 for r in ref_set if obs.rates_hz.get(r, 0.0) > 0.0))
                    rows.append({"rate": rate, "size": size, "seed": seed,
                                 "n_spikes": obs.n_spikes,
                                 "readout_hz": {r: obs.rates_hz.get(r, 0.0) for r in readouts},
                                 "ref_firing": ref_firing, "ref_set_size": len(ref_set)})
                    print(f"rate={rate} size={size} seed={si} spikes={obs.n_spikes} "
                          f"readouts={ {r: obs.rates_hz.get(r,0.0) for r in readouts} } ref1={ref_firing}")
        # mechanical selection
        qualified = []
        for rate in RATES:
            for size in SIZES:
                rs = [r for r in rows if r["rate"] == rate and r["size"] == size]
                if (all(r["n_spikes"] < RECRUITMENT_LIMIT for r in rs)
                        and all(all(v == 0.0 for v in r["readout_hz"].values()) for r in rs)
                        and all(r["ref_firing"] >= 1 for r in rs)):
                    qualified.append((rate, size))
        selected = max(qualified, key=lambda t: (t[0], t[1])) if qualified else None
        rec = {"K": K, "seeds_calibration": seeds["calibration"], "rows": rows,
               "qualified_combinations": [list(q) for q in qualified],
               "selected": {"rate": selected[0], "size": selected[1]} if selected else None,
               "frozen_before_stage_F": True,
               "outcome": "qualified" if selected else "regime-qualification gap - terminate"}
        (OUT / "stage_s_screening.json").write_text(json.dumps(rec, indent=1))
        print("SELECTED:", rec["selected"], "| qualified:", rec["qualified_combinations"])
        return

    # Stage F
    screen = json.loads((OUT / "stage_s_screening.json").read_text())
    assert screen.get("selected"), "no qualified regime - Stage F must not run"
    rate, size = screen["selected"]["rate"], screen["selected"]["size"]
    members = sorted(gusp1["members"])[:size]
    idx = {n: i for i, n in enumerate(f_node_ids())} if False else None
    f = build()
    idx = {n: i for i, n in enumerate(f.node_ids)}
    ref_set = set()
    for m in members:
        row = f.matrix.getrow(idx[m])
        ref_set |= {f.node_ids[int(j)] for j in row.indices}
    seed = seeds[args.split][args.run]
    rec = {"readout": args.readout, "split": args.split, "run": args.run, "seed": seed,
           "rate": rate, "size": size, "ref_set_size": len(ref_set), "K": K, "incidents": []}
    try:
        eng = engine(f, args.readout)
        rec["spontaneous_hz"] = eng.step(InputEvent(duration_ms=1000.0, seed=seed)) \
            .rates_hz.get(args.readout, 0.0)
        pre = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
            StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
        rec["pre_acq_readout_hz"] = pre.rates_hz.get(args.readout, 0.0)
        rec["pre_acq_ref_firing"] = int(sum(1 for r in ref_set if pre.rates_hz.get(r, 0.0) > 0.0))
        eng.learning.arm()
        for t in range(N_TRIALS):
            eng.run_trial(InputEvent(duration_ms=1000.0, seed=SEED_BASE + seed % 1000 + t,
                                     ports=(StimulusPort("cue", tuple(members), float(rate),
                                                         slot=1, role="cue"),)))
        post = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
            StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
        rec["post_acq_readout_hz"] = post.rates_hz.get(args.readout, 0.0)
        rec["post_acq_ref_firing"] = int(sum(1 for r in ref_set if post.rates_hz.get(r, 0.0) > 0.0))
        wc = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 700_000, ports=(
            StimulusPort("cue", tuple(gusp0["members"]), float(rate), slot=1, role="cue"),)))
        rec["wrong_cue_hz"] = wc.rates_hz.get(args.readout, 0.0)
        rep = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
            StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
        rec["repeat_hz"] = rep.rates_hz.get(args.readout, 0.0)
        rec["determinism_ok"] = rec["repeat_hz"] == rec["post_acq_readout_hz"]
        if not rec["determinism_ok"]:
            rec["incidents"].append("nondeterministic_readout")
    except LifecycleError as e:
        rec["incidents"].append(f"guard: {e}")
    name = f"r{args.readout}_{args.split}_run{args.run}.json"
    (OUT / name).write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec))


def f_node_ids():
    return []


if __name__ == "__main__":
    main()
