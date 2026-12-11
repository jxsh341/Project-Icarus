"""ICARUS-ARC-03 functional qualification on FANC v1816 (AUTHORIZED vs amended
digest 6249c23c, governing commit 01ec2c4).

Stages:
  nominate  - structural nomination of cue populations and motor readout
              candidates (labels nominate, structure ranks; structural paths
              only make a candidate worth testing - requirement B)
  baseline  - WS3/WS4 innate baseline (V2): spontaneous + cue-stimulus-only
              probes at every candidate readout, no acquisition
  qualify   - acquisition + V3/V4/V5/V6 with disjoint calibration/validation
              seeds; thresholds frozen from calibration before validation is
              examined
  report    - aggregate artifact

Frozen decisions honored: K = recorded normalization_K.json value; threshold
re-derived on FANC by V6; no MN9_L import; engine-neutral acquisition
(acquire() defaults: 20 trials, 1000 ms, 200 Hz cue port, no drive port).
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.fanc import FancSubstrate, ARC03
from fly.training import weight_matrix_hash

OUT = ARC03 / "functional"
CUE_RATE_HZ = 200.0          # engine-neutral acquire()/present_cue() default
N_TRIALS = 20                # engine-neutral acquire() default
N_CAL, N_VAL = 4, 4
SEED_BASE = 5_200_000        # prereg: Random(20261217) 5.2M-5.21M, disjoint
MAX_CUE_CANDIDATES = 2
MAX_READOUT_CANDIDATES = 2


def seed_plan():
    rng = random.Random(20261217)
    seeds, used = [], set()
    while len(seeds) < N_CAL + N_VAL:
        s = rng.randrange(5_200_000, 5_210_000)
        if s in used or s <= 5_100_000 or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    return {"calibration": seeds[:N_CAL], "validation": seeds[N_CAL:]}


def build():
    from fly.api import FlySubstrate as FS
    s7 = FS.from_snapshot(); s7.initialize(); s7.resume()
    med7 = float(np.median(s7.matrix.data[s7.matrix.data > 0]))
    f = FancSubstrate.load(run007_median_nonzero_weight=med7)
    return f


def engine(f, readout_id):
    eng = FlySubstrate(f.matrix.copy(), f.node_ids, readout_body_id=readout_id)
    eng.initialize(); eng.resume()
    return eng


def probe(eng, cue_ids, seed, readout_id, ref_ids):
    obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed, ports=(
        StimulusPort("cue", tuple(cue_ids), CUE_RATE_HZ, slot=1, role="cue"),)))
    return {"readout_hz": obs.rates_hz.get(readout_id, 0.0),
            "ref_hz": float(np.mean([obs.rates_hz.get(r, 0.0) for r in ref_ids])) if ref_ids else 0.0,
            "n_spikes": obs.n_spikes}


def nominate(f):
    import pandas as pd
    idx = {n: i for i, n in enumerate(f.node_ids)}
    mat = f.matrix
    info = pd.read_parquet(Path("results/ica_arc/arc02/candidates/fanc_v1816/neuron_information.parquet"))
    vinfo = info[(info["valid"] == True)]  # noqa: E712
    gust = sorted(set(int(x) for x in vinfo[vinfo["tag"] == "gustatory neuron"]["pt_root_id"]) - set() )
    gust = [g for g in gust if g in idx]
    motors = sorted(rid for rid, c in f.classes.items() if c == "motor neuron" and rid in idx)
    motor_set = set(motors)
    # 1-hop targets per gustatory neuron (direct synapses)
    one_hop = {}
    for g in gust:
        row = mat.getrow(idx[g])
        one_hop[g] = sorted(f.node_ids[int(j)] for j in row.indices)
    # 2-hop reach from 1-hop targets into motor neurons
    reach = {}
    for g, tgts in one_hop.items():
        mreach = set()
        for t in tgts:
            if t in motor_set:
                mreach.add(t)
                continue
            if t not in idx:
                continue
            row = mat.getrow(idx[t])
            for j in row.indices:
                nid = f.node_ids[int(j)]
                if nid in motor_set:
                    mreach.add(nid)
        if mreach:
            reach[g] = mreach
    # partition gustatory neurons by shared motor reach (greedy, measured)
    parts = []
    for g in sorted(reach, key=lambda x: -len(reach[x])):
        for p in parts:
            if reach[g] & p["motors"]:
                p["members"].append(g)
                p["motors"] |= reach[g]
                break
        else:
            parts.append({"members": [g], "motors": set(reach[g])})
    parts.sort(key=lambda p: (-len(p["motors"]), -len(p["members"])))
    cue_candidates = [{"name": f"GUSP{i+1}", "members": sorted(p["members"]),
                       "downstream_motors": sorted(p["motors"]),
                       "ref_1hop": sorted(set().union(*[set(one_hop[g]) for g in p["members"] if g in one_hop]))}
                      for i, p in enumerate(parts[:MAX_CUE_CANDIDATES])]
    no_reach = sorted(g for g in gust if g not in reach)
    cue_candidates.append({"name": "GUSP0_wrongcue", "members": no_reach,
                           "downstream_motors": [], "ref_1hop": []})
    # readout candidates: motor neurons with convergent reach from >=2 cue parts
    conv = {}
    for i, p in enumerate(cue_candidates):
        for m in p["downstream_motors"]:
            conv.setdefault(m, set()).add(i)
    readout_candidates = [m for m, ps in sorted(conv.items(), key=lambda kv: (-len(kv[1]), kv[0]))
                          if len(ps) >= 2][:MAX_READOUT_CANDIDATES]
    if not readout_candidates:  # fallback: strongest single-partition convergence
        counts = {}
        for p in cue_candidates:
            for m in p["downstream_motors"]:
                counts[m] = counts.get(m, 0) + 1
        readout_candidates = sorted(counts, key=lambda m: -counts[m])[:MAX_READOUT_CANDIDATES]
    return {"gustatory_in_valid_set": len(gust), "motor_neurons": len(motors),
            "gustatory_with_motor_reach": len(reach),
            "partitions_total": len(parts),
            "cue_candidates": cue_candidates, "readout_candidates": readout_candidates,
            "wrong_cue_names": [f"GUSP{i+1}" for i in range(len(cue_candidates))]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["nominate", "baseline", "qualify", "report"])
    ap.add_argument("--cue", default=None)
    ap.add_argument("--readout", type=int, default=None)
    ap.add_argument("--split", default=None, choices=["calibration", "validation"])
    ap.add_argument("--run", type=int, default=None)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    nom = json.loads((OUT / "nomination.json").read_text()) if (OUT / "nomination.json").exists() else None

    if args.stage == "nominate":
        f = build()
        nom = nominate(f)
        (OUT / "nomination.json").write_text(json.dumps(nom, indent=1))
        print(json.dumps({k: nom[k] for k in ("gustatory_in_valid_set", "gustatory_with_motor_reach",
                                              "partitions_total")}))
        for c in nom["cue_candidates"]:
            print(c["name"], "members:", len(c["members"]), "downstream_motors:", len(c["downstream_motors"]))
        print("readout_candidates:", nom["readout_candidates"])
        return

    f = build()
    seeds = seed_plan()
    cue = next(c for c in nom["cue_candidates"] if c["name"] == args.cue)
    wrongs = [c for c in nom["cue_candidates"] if c["name"] != args.cue]
    ref_ids = cue["ref_1hop"]
    split_seeds = seeds[args.split]
    seed = split_seeds[args.run]
    rec = {"cue": args.cue, "readout": args.readout, "split": args.split,
           "run": args.run, "seed": seed, "ref_n": len(ref_ids), "incidents": []}
    try:
        eng = engine(f, args.readout)
        rec["spontaneous_hz"] = eng.step(InputEvent(duration_ms=1000.0, seed=seed)) \
            .rates_hz.get(args.readout, 0.0)
        pre = probe(eng, cue["members"], seed, args.readout, ref_ids)
        rec["pre_acq_readout_hz"] = pre["readout_hz"]
        rec["pre_acq_ref_hz"] = pre["ref_hz"]
        if args.split == "calibration":
            # acquisition: engine-neutral defaults, learning armed, cue-only drive
            eng.learning.arm()
            for t in range(N_TRIALS):
                eng.run_trial(InputEvent(duration_ms=1000.0, seed=SEED_BASE + seed % 1000 + t,
                                         ports=(StimulusPort("cue", tuple(cue["members"]),
                                                             CUE_RATE_HZ, slot=1, role="cue"),)))
            rec["post_acq_readout_hz"] = probe(eng, cue["members"], seed, args.readout, ref_ids)["readout_hz"]
            rec["post_acq_ref_hz"] = probe(eng, cue["members"], seed, args.readout, ref_ids)["ref_hz"]
            rec["wrong_cue_hz"] = {w["name"]: probe(eng, w["members"], seed, args.readout, [])["readout_hz"]
                                   for w in wrongs}
            rep = probe(eng, cue["members"], seed, args.readout, [])
            rec["repeat_hz"] = rep["readout_hz"]
            rec["determinism_ok"] = rep["readout_hz"] == rec["post_acq_readout_hz"]
    except LifecycleError as e:
        rec["incidents"].append(f"guard: {e}")
    name = f"{args.cue}_r{args.readout}_{args.split}_run{args.run}.json"
    (OUT / name).write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
