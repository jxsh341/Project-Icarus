"""ICARUS-ARC erase-semantics execution (AUTHORIZED vs protocol digest 28f288f,
preregistration commit 3761672). C1-C4 x 4 paired runs, exact preregistered ops.

Residual relation r_prot = r_base^(1-kappa) is evaluated PRE-SNAP (where the
exponential decay makes it exact); W_EPS post-snap outcomes reported separately
(baseline a=1.0 zeroes the footprint; protected erase retains ~6.4%).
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
OUT = ROOT / "results/ica_arc/erase_semantics"
PRISTINE = "384406e9278ae0c0"
CUE, WRONG = (15957, 16327), (12595,)
N_RUNS = 4


def seed_plan():
    rng = random.Random(20261213)
    seeds, used = [], set()
    while len(seeds) < N_RUNS:
        s = rng.randrange(4_800_000, 4_810_000)
        if s in used or s <= 4_700_000 or any(abs(s - u) <= 200 for u in used):
            continue
        used.add(s)
        seeds.append(s)
    return seeds


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def run(cond, seed):
    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume()
    if weight_matrix_hash(sub.matrix) != PRISTINE:
        raise RuntimeError("pristine hash mismatch")
    attached = cond != "C4"
    arc = ArcRegulator(ArcConfig(enable_consolidation=True,
                                 enable_homeostasis=False, persistent_C=True),
                       enabled=attached)
    sub.attach_consolidation(arc)
    sub.learning.arm()
    sugar = sugar_bodies()
    idx = {n: i for i, n in enumerate(sub.node_ids)}
    snap = FlySubstrate.from_snapshot()
    idx_snap = {n: i for i, n in enumerate(snap.node_ids)}
    rec = {"condition": cond, "seed": seed, "guard_fired": False, "incidents": []}

    def get_w(e):
        return float(sub.matrix[idx[e[0]], idx[e[1]]])

    def set_w(e, v):
        coo = sub.matrix.tocoo(copy=True)
        hit = (coo.row == idx[e[0]]) & (coo.col == idx[e[1]])
        coo.data[hit] = 0.0 if 0.0 < v < 1e-9 else v  # W_EPS snap
        sub.matrix = coo.tocsr()

    def probe(cue, offset):
        return sub.present_cue(tuple(cue), seed=seed + 1000 + offset)["readout_hz"]

    def footprint_hash_excluded(footprint):
        coo = sub.matrix.tocoo(copy=True)
        fp = {(idx[e[0]], idx[e[1]]) for e in footprint}
        keep = [(r, c, v) for r, c, v in zip(coo.row, coo.col, coo.data) if (int(r), int(c)) not in fp]
        import numpy as np
        from scipy import sparse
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
        rec["kappa_mean"] = sum(arc.protection_for(e) for e in changed) / max(1, len(changed)) if attached else 0.0
        nf_hash_before = footprint_hash_excluded(changed)
        sidecar = OUT / f"sidecar_{cond}_{seed}.json"
        if attached:
            sub.save_arc_checkpoint(sidecar)
        rec["sidecar_sha"] = weight_matrix_hash(sub.matrix)[:16]

        def erase(protected):
            for e in changed:
                k = arc.protection_for(e) if protected else 0.0
                f = math.exp(-25.0 * (1.0 - k))
                set_w(e, get_w(e) * f)

        if cond == "C1":
            erase(protected=True)  # E1 only
            rec["r_prot_measured"] = sum(get_w(e) for e in changed) / w_before
            rec["r_base_raw_expected"] = math.exp(-25.0)
            rec["r_prot_raw_expected"] = math.exp(-25.0 * (1.0 - rec["kappa_mean"]))
            rec["R_after_erase"] = probe(CUE, 2)
        elif cond == "C2":
            for e in changed:  # E2: explicit protection clearing (operator action)
                arc.state.C[e] = 0.0
                arc.state.M[e] = 0.0
            rec["E2_cleared"] = all(arc.protection_for(e) == 0.0 for e in changed)
            erase(protected=False)  # E1 with kappa=0
            rec["R_after_erase"] = probe(CUE, 2)
        elif cond == "C3":
            from icarus_arc.arc_state import ArcState
            arc.state = ArcState()  # E3: sidecar/state cleared, weights untouched
            rec["R_after_sidecar_clear"] = probe(CUE, 2)
            rec["association_intact_after_E3"] = rec["R_after_sidecar_clear"] >= 41.5
            erase(protected=False)  # subsequent E1 must behave as C2
            rec["R_after_erase"] = probe(CUE, 3)
        else:  # C4 detached baseline
            erase(protected=False)
            rec["R_after_erase"] = probe(CUE, 2)
        rec["residual_post_snap"] = sum(get_w(e) for e in changed) / w_before
        rec["wrong_cue_hz"] = probe(WRONG, 4)
        rec["nonfootprint_hash_unchanged"] = footprint_hash_excluded(changed) == nf_hash_before
        # E4 delayed: 10 further authorized trials (blank, no ports) then re-probe
        for t in range(10):
            sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed + 5000 + t, ports=()))
        rec["R_delayed"] = probe(CUE, 5)
        sub.detach_consolidation()
        rec["detach_flushed"] = sub._arc is None
        # incident classification per preregistration
        if cond in ("C2", "C4") and (rec["R_after_erase"] >= 41.5 or rec["R_delayed"] >= 41.5):
            rec["incidents"].append("unexpected_persistence_after_deprotected_erase")
        if cond == "C3" and not rec["association_intact_after_E3"]:
            rec["incidents"].append("sidecar_clear_erased_association")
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
    ap.add_argument("--cond", required=True, choices=["C1", "C2", "C3", "C4"])
    ap.add_argument("--run", type=int, required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    seed = seed_plan()[args.run]
    rec = run(args.cond, seed)
    (OUT / f"{args.cond}_run{args.run}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("condition", "seed", "R_post_acq", "R_after_erase",
                                          "R_delayed", "incidents")}, indent=1))


if __name__ == "__main__":
    main()
