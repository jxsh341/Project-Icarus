"""ICARUS-ARC operational evidence series (ACTIVE restricted I2 scope, ea10281).

Independent authorized runs of the validated workload (20 trials + sugar drive,
I2, parameters unchanged), each with probe criterion, sidecar checkpoint,
detach flush, and an identical detached baseline comparator. Appends one
machine-readable record per run to operational_evidence.jsonl. No erase
workload: persistence expectations under consolidated erase are not yet
operationally defined (flagged in the programme status doc).

Usage: python scripts/ica_arc_operational_series.py --run 0 --seed-base 4700000
"""
import argparse
import json
from pathlib import Path

from fly.api import FlySubstrate, InputEvent, StimulusPort
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/production_readiness"
CUE = (15957, 16327)


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def acquire(sub, sugar, base_seed):
    for t in range(1, 21):
        sub.run_trial(InputEvent(duration_ms=1000.0, seed=base_seed + t, ports=(
            StimulusPort("cue", CUE, 200.0, slot=1, role="cue"),
            StimulusPort("sugar", sugar, 200.0, slot=2, role="drive"))))


def fresh():
    s = FlySubstrate.from_snapshot()
    s.initialize(); s.resume(); s.learning.arm()
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--seed-base", type=int, required=True)
    args = ap.parse_args()
    sugar = sugar_bodies()
    sub = fresh()
    arc = ArcRegulator(ArcConfig(enable_consolidation=True,
                                 enable_homeostasis=False, persistent_C=True))
    sub.attach_consolidation(arc)
    acquire(sub, sugar, args.seed_base)
    probe = sub.present_cue(CUE, seed=args.seed_base + 100)
    sidecar = OUT / f"op_series_sidecar_run{args.run}.json"
    sub.save_arc_checkpoint(sidecar)
    idx = {n: i for i, n in enumerate(sub.node_ids)}
    snap = fresh()
    changed = []
    for cid in CUE:
        si = snap.node_ids.index(cid)
        for j in snap.matrix.getrow(si).indices:
            post = snap.node_ids[int(j)]
            if float(sub.matrix[idx[cid], idx[post]]) != float(snap.matrix[si, snap.node_ids.index(post)]):
                changed.append((cid, post))
    kappa = sum(arc.protection_for(e) for e in changed) / max(1, len(changed))
    prod_hash = weight_matrix_hash(sub.matrix)
    sub.detach_consolidation()
    flushed = sub._arc is None
    base = fresh()
    acquire(base, sugar, args.seed_base)
    base_probe = base.present_cue(CUE, seed=args.seed_base + 100)
    rec = {"run": args.run, "seed_base": args.seed_base, "regime": "20 trials + sugar drive",
           "readout_hz": probe["readout_hz"], "retrieved": probe["retrieved"],
           "criterion_met": probe["readout_hz"] >= 41.5,
           "footprint_n": len(changed), "mean_kappa": kappa,
           "n_C": len(arc.state.C), "n_M": len(arc.state.M),
           "detach_flushed": flushed,
           "baseline_readout_hz": base_probe["readout_hz"],
           "baseline_hash_matches": weight_matrix_hash(base.matrix) == prod_hash,
           "sidecar": sidecar.name}
    with (OUT / "operational_evidence.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    if not (rec["criterion_met"] and flushed and rec["baseline_hash_matches"]):
        with (OUT / "incidents.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": "operational_series_anomaly", "detail": rec}) + "\n")
        rec["status"] = "SUSPENDED"
    else:
        rec["status"] = "NOMINAL"
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
