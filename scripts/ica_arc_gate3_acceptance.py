"""ICARUS-ARC Gate 3 acceptance: Gate-1 B/C protocol rerun on the INTEGRATED
consolidation hook, identical seeds (Random(20261211), same as Gate 1).

Mandatory acceptance gate (authorization vs b7b3ad3): integrated results must
reproduce Gate-1 results; any unexplained divergence is a blocking defect.
Consolidation-only, homeostasis excluded, decay/interference remains a
validation procedure applied externally (not a production policy).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator
from scripts.ica_arc_gate1 import seed_plan, sugar_bodies, PRISTINE, CUE_A, CUE_B, CUE_WRONG, N_REPS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/gate3"


def run_condition(cond, rep_seed):
    t0 = time.perf_counter()
    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume()
    if weight_matrix_hash(sub.matrix) != PRISTINE:
        raise RuntimeError("pristine hash mismatch")
    arc = ArcRegulator(ArcConfig(enable_consolidation=True,
                                 enable_homeostasis=False, persistent_C=True),
                       enabled=(cond != "I0"))
    sub.attach_consolidation(arc)  # integrated hook; inert when disabled
    sub.learning.arm()
    idx_of = {n: i for i, n in enumerate(sub.node_ids)}
    snap = FlySubstrate.from_snapshot()
    idx_snap = {n: i for i, n in enumerate(snap.node_ids)}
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

    def acquire(cue, base, interference=()):
        for t in range(1, 21):
            ev = InputEvent(duration_ms=1000.0, seed=base + t, ports=(
                StimulusPort("cue", tuple(cue), 200.0, slot=1, role="cue"),
                StimulusPort("sugar", sugar, 200.0, slot=2, role="drive")))
            sub.run_trial(ev)  # integrated hook handles all Arc state updates
            for e in interference:
                k = arc.protection_for(e)
                set_w(e, get_w(e) * (1.0 - 0.1 * (1.0 - k)))

    def probe(cue, offset):
        return sub.present_cue(tuple(cue), seed=probe_seed + offset)["readout_hz"]

    try:
        rec["innate_hz"] = probe(CUE_A, 0)
        acquire(CUE_A, rep_seed)
        rec["R_post_acq"] = probe(CUE_A, 1)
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
        for _ in range(30):
            # Validation-procedure blank steps must drive Arc state decay
            # explicitly (the integrated hook only acts on run_trial, by design).
            # Initial version omitted these calls -> C frozen at kappa~0.89 vs
            # Gate-1's ~0.79; root-caused divergence, fixed, I2 rerun.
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
        acquire(CUE_B, rep_seed + 2000, interference=changed)
        rec["R_A_after_B"] = probe(CUE_A, 3)
        rec["R_B"] = probe(CUE_B, 4)
        rec["R_wrong"] = probe(CUE_WRONG, 5)
        rec["runtime_s"] = time.perf_counter() - t0
    except LifecycleError as e:
        rec["guard_fired"] = True
        rec["error"] = str(e)
    return rec


def compare():
    """Blocking-defect comparison against stored Gate-1 per-rep results."""
    g1 = ROOT / "results/ica_arc/gate1"
    rows, divergences = [], []
    for k in range(N_REPS):
        for cond in ("I0", "I2"):
            old = json.loads((g1 / f"rep_{k:02d}_{cond}.json").read_text())
            new = json.loads((OUT / f"rep_{k:02d}_{cond}.json").read_text())
            for key in ("R_post_acq", "R_after_blanks", "R_A_after_B", "R_B", "R_wrong",
                        "footprint_n", "innate_hz"):
                if old.get(key) != new.get(key):
                    divergences.append({"rep": k, "condition": cond, "key": key,
                                        "gate1": old.get(key), "gate3": new.get(key)})
            rows.append({"rep": k, "condition": cond,
                         "R_blank_g1": old["R_after_blanks"], "R_blank_g3": new["R_after_blanks"],
                         "R_A_g1": old["R_A_after_B"], "R_A_g3": new["R_A_after_B"]})
    verdict = {"n_divergences": len(divergences), "divergences": divergences, "rows": rows,
               "verdict": "REPRODUCED" if not divergences else "DIVERGENCE - BLOCKING DEFECT"}
    (ROOT / "results/ica_arc/gate3_acceptance.json").write_text(json.dumps(verdict, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in verdict.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rep", type=int)
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--i2-only", action="store_true",
                    help="rerun I2 only after the blank-step fix; I0 results unaffected")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.compare:
        compare()
    else:
        seed = seed_plan()[args.rep]
        conds = ("I0", "I2") if not args.i2_only else ("I2",)
        for cond in conds:
            rec = run_condition(cond, seed)
            (OUT / f"rep_{args.rep:02d}_{cond}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
            print(f"gate3 rep {args.rep} {cond}: R_blank={rec.get('R_after_blanks')} "
                  f"R_A={rec.get('R_A_after_B')} R_B={rec.get('R_B')} guard={rec['guard_fired']}", flush=True)
