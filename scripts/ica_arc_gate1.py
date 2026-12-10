"""ICARUS-ARC-01 Gate 1: real-substrate I2 replication (package sha fcbc5342).

Execution authorized by user "continue" 2026-12-10 against that digest.
Consolidation-only (I2) vs baseline (I0), paired by seed, n=8. Homeostasis is
OFF everywhere (g == 1): retrieval dynamics are untouched. Protection enters
only through analytic decay/interference pressure on the A footprint
(P3 analytic-decay convention). Frozen LIF/Hebbian/guard/threshold unchanged.

Usage:
  python scripts/ica_arc_gate1.py --rep 0     # one paired rep (I0 and I2)
  python scripts/ica_arc_gate1.py --analyze   # aggregate 8 reps
"""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import numpy as np
from scipy import stats as sstats

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/gate1"
PRISTINE = "384406e9278ae0c0"
CUE_A, CUE_B, CUE_WRONG = (15957, 16327), (14094,), (12595,)
MN9 = 10331
N_REPS = 8


def seed_plan():
    rng = random.Random(20261211)
    reps, used = [], set()
    while len(reps) < N_REPS:
        s = rng.randrange(4_100_000, 4_110_000)
        if s in used or s <= 3_530_000 or 4_000_000 <= s <= 4_010_000:
            continue
        if any(abs(s - u) <= 40 for u in used):  # trial blocks must not overlap
            continue
        used.add(s)
        reps.append(s)
    return reps


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def run_condition(cond, rep_seed):
    t0 = time.perf_counter()
    arc = ArcRegulator(enabled=False) if cond == "I0" else ArcRegulator(
        ArcConfig(enable_consolidation=True, enable_homeostasis=False, persistent_C=True))
    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume()
    if weight_matrix_hash(sub.matrix) != PRISTINE:
        raise RuntimeError("pristine hash mismatch")
    sub.learning.arm()
    idx_of = {n: i for i, n in enumerate(sub.node_ids)}
    sugar = sugar_bodies()
    probe_seed = rep_seed + 1000
    rec = {"condition": cond, "rep_seed": rep_seed, "guard_fired": False}

    def get_w(e):
        return float(sub.matrix[idx_of[e[0]], idx_of[e[1]]])

    def set_w(e, v):
        coo = sub.matrix.tocoo(copy=True)
        hit = (coo.row == idx_of[e[0]]) & (coo.col == idx_of[e[1]])
        coo.data[hit] = v
        sub.matrix = coo.tocsr()

    snap = FlySubstrate.from_snapshot()
    idx_snap = {n: i for i, n in enumerate(snap.node_ids)}

    def pristine_w(e):
        return float(snap.matrix[idx_snap[e[0]], idx_snap[e[1]]])

    prev_w = {}

    def acquire(cue, base, interference=()):
        for t in range(1, 21):
            ev = InputEvent(duration_ms=1000.0, seed=base + t, ports=(
                StimulusPort("cue", tuple(cue), 200.0, slot=1, role="cue"),
                StimulusPort("sugar", sugar, 200.0, slot=2, role="drive")))
            obs = sub.run_trial(ev)
            rates = obs.rates_hz
            pairs = []
            for cid in cue:
                if cid not in idx_of:
                    continue
                row = sub.matrix.getrow(idx_of[cid])
                for j in row.indices:
                    post = sub.node_ids[int(j)]
                    y = rates.get(post, 0.0)
                    if y > 0.0:
                        pairs.append((cid, post))
            x = 200.0
            raw = {p: 1e-4 * x * rates.get(p[1], 0.0) for p in pairs}
            if cond != "I0":
                arc.observe_activity(rates)
                arc.update_eligibility([(p[0], p[1], x, rates.get(p[1], 0.0)) for p in pairs])
                arc.update_consolidation(raw)
                for p in pairs:
                    w_new = get_w(p)
                    w_old = prev_w.get(p, pristine_w(p))
                    arc.record_applied(p, w_new - w_old, w_new - pristine_w(p))
                    prev_w[p] = w_new
            for e in interference:
                k = arc.protection_for(e)
                set_w(e, get_w(e) * (1.0 - 0.1 * (1.0 - k)))
        return pairs

    def probe(cue, offset):
        return sub.present_cue(tuple(cue), seed=probe_seed + offset)["readout_hz"]

    try:
        rec["innate_hz"] = probe(CUE_A, 0)
        acquire(CUE_A, rep_seed)
        rec["R_post_acq"] = probe(CUE_A, 1)
        # footprint = changed edges vs pristine snapshot
        changed = []
        for cid in CUE_A:
            row = snap.matrix.getrow(idx_snap[cid])
            for j in row.indices:
                post = snap.node_ids[int(j)]
                w0 = float(snap.matrix[idx_snap[cid], idx_snap[post]])
                if get_w((cid, post)) != w0:
                    changed.append((cid, post))
        rec["footprint_n"] = len(changed)
        rec["footprint_sha"] = weight_matrix_hash(sub.matrix)[:16]
        w_acq = sum(get_w(e) for e in changed)
        # ---- B: 30 analytic blank-decay steps ----
        for _ in range(30):
            if cond != "I0":
                arc.observe_activity({})
                arc.update_eligibility([])
                arc.update_consolidation({})
            for e in changed:
                k = arc.protection_for(e)
                set_w(e, get_w(e) * (1.0 - 0.05 * (1.0 - k)))
        rec["R_after_blanks"] = probe(CUE_A, 2)
        w_blank = sum(get_w(e) for e in changed)
        rec["weight_retention_frac"] = (w_blank / w_acq) if w_acq else 0.0
        rec["kappa_mean_footprint"] = float(np.mean([arc.protection_for(e) for e in changed])) if cond != "I0" else 0.0
        # ---- C: acquire B with interference on A footprint ----
        acquire(CUE_B, rep_seed + 2000, interference=changed)
        rec["R_A_after_B"] = probe(CUE_A, 3)
        rec["R_B"] = probe(CUE_B, 4)
        rec["R_wrong"] = probe(CUE_WRONG, 5)
        rec["runtime_s"] = time.perf_counter() - t0
    except LifecycleError as e:
        rec["guard_fired"] = True
        rec["error"] = str(e)
    return rec


def bca_ci(diffs, n_boot=10000, seed=12345):
    d = np.asarray(diffs, float)
    if d.std(ddof=1) == 0.0:
        m = float(d.mean())
        return [m, m]
    n = len(d)
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, size=(n_boot, n), replace=True).mean(axis=1)
    theta = d.mean()
    z0 = sstats.norm.ppf((boots < theta).mean())
    jk = np.array([(d.sum() - d[i]) / (n - 1) for i in range(n)])
    jm = jk.mean()
    den = 6.0 * (((jm - jk) ** 2).sum() ** 1.5)
    acc = ((jm - jk) ** 3).sum() / den if den else 0.0
    def q(p):
        return sstats.norm.cdf(z0 + (z0 + sstats.norm.ppf(p)) / (1 - acc * (z0 + sstats.norm.ppf(p))))
    return [float(x) for x in np.quantile(boots, [q(0.025), q(0.975)])]


def analyze():
    reps = []
    for k in range(N_REPS):
        for cond in ("I0", "I2"):
            reps.append(json.loads((OUT / f"rep_{k:02d}_{cond}.json").read_text()))
    by = {c: [r for r in reps if r["condition"] == c] for c in ("I0", "I2")}
    guard = any(r.get("guard_fired") for r in reps)
    out = {}
    for name, key in (("B_retention", "R_after_blanks"), ("C_interference", "R_A_after_B")):
        d = np.array([r[key] for r in by["I2"]]) - np.array([r[key] for r in by["I0"]])
        mean = float(d.mean())
        sd = float(d.std(ddof=1))
        t, p = sstats.ttest_rel(d, np.zeros(len(d))) if sd > 0 else (0.0, 1.0 if mean == 0 else 0.0)
        out[name] = {"n": len(d), "mean_diff": mean, "cohen_dz": mean / sd if sd > 0 else 0.0,
                     "ci95_bca": bca_ci(d), "p_raw": float(p)}
    names = sorted(out, key=lambda k: out[k]["p_raw"])
    prev = 0.0
    for i, name in enumerate(names):
        out[name]["p_holm"] = min(1.0, max(prev, (len(names) - i) * out[name]["p_raw"]))
        prev = out[name]["p_holm"]
    means = {c: {k: float(np.mean([r[k] for r in by[c]])) for k in
                 ("R_after_blanks", "R_A_after_B", "R_B", "R_wrong", "R_post_acq")} for c in by}
    agg = {"package_sha256": "fcbc5342b8a110b706157129300b1d1cb79151147f39c0da66269fa0c13cf8c6",
           "execution_authorization": 'user "continue" 2026-12-10 against that digest',
           "n_reps": N_REPS, "guard_fired_any": guard, "means": means,
           "analysis": out,
           "binding_controls": {
               "R_B_intact": all(r2["R_B"] >= r0["R_B"] - 5.0 for r2, r0 in zip(by["I2"], by["I0"])),
               "wrong_cue_below_threshold": all(r["R_wrong"] < 41.5 for r in reps)}}
    (ROOT / "results/ica_arc/gate1_results.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    print(json.dumps(agg, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rep", type=int)
    ap.add_argument("--analyze", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.analyze:
        analyze()
    else:
        reps = seed_plan()
        seed = reps[args.rep]
        for cond in ("I0", "I2"):
            rec = run_condition(cond, seed)
            p = OUT / f"rep_{args.rep:02d}_{cond}.json"
            p.write_text(json.dumps(rec, indent=1), encoding="utf-8")
            print(f"rep {args.rep} {cond}: R_blank={rec.get('R_after_blanks')} "
                  f"R_A={rec.get('R_A_after_B')} R_B={rec.get('R_B')} "
                  f"guard={rec['guard_fired']} ({rec.get('runtime_s', 0):.0f}s)", flush=True)
