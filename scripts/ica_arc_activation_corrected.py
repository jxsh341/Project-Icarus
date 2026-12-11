"""ICARUS-ARC corrected controlled activation run (AUTHORIZED 2026-12-11 after
adjudication ACTIVATION_HARNESS_REGIME_DEFECT, record commit dbe40c8).

Validated regime: 20 acquisition trials + sugar drive, I2 only, parameters
unchanged, retrieval criterion 41.5 Hz. Detached baseline comparator runs the
IDENTICAL workload. Full telemetry; any anomaly -> incidents.jsonl + SUSPENDED.
"""
import json
from pathlib import Path

from fly.api import FlySubstrate, InputEvent, StimulusPort
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/production_readiness"
CUE = (15957, 16327)
BASE_SEED = 4_600_000
PROBE_SEED = 4_600_100


def sugar_bodies():
    rec = json.loads((ROOT / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json").read_text())
    return tuple(r["bodyId"] for r in rec["sugar_R"])


def acquire(sub, sugar):
    for t in range(1, 21):
        sub.run_trial(InputEvent(duration_ms=1000.0, seed=BASE_SEED + t, ports=(
            StimulusPort("cue", CUE, 200.0, slot=1, role="cue"),
            StimulusPort("sugar", sugar, 200.0, slot=2, role="drive"))))


def fresh():
    s = FlySubstrate.from_snapshot()
    s.initialize(); s.resume(); s.learning.arm()
    return s


def main():
    sugar = sugar_bodies()
    inc = OUT / "incidents.jsonl"
    incidents = []

    def incident(kind, detail):
        incidents.append({"kind": kind, "detail": detail})
        with inc.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": kind, "detail": detail}) + "\n")

    sub = fresh()
    arc = ArcRegulator(ArcConfig(enable_consolidation=True,
                                 enable_homeostasis=False, persistent_C=True))
    sub.attach_consolidation(arc)
    tele = {"authorization": "corrected activation run, adjudication dbe40c8",
            "regime": "20 trials + sugar drive (validated)", "criterion_hz": 41.5}
    acquire(sub, sugar)
    probe = sub.present_cue(CUE, seed=PROBE_SEED)
    tele["probe"] = {"readout_hz": probe["readout_hz"], "retrieved": probe["retrieved"]}
    sidecar = OUT / "activation_corrected_sidecar.json"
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
    tele["consolidation_summary"] = {
        "footprint_n": len(changed),
        "mean_kappa": sum(arc.protection_for(e) for e in changed) / max(1, len(changed)),
        "n_C": len(arc.state.C), "n_M": len(arc.state.M)}
    prod_hash = weight_matrix_hash(sub.matrix)
    sub.detach_consolidation()
    tele["detach_flushed"] = sub._arc is None
    if not tele["detach_flushed"]:
        incident("detach_flush_failure", {})
    # detached baseline comparator, IDENTICAL corrected workload
    base = fresh()
    acquire(base, sugar)
    base_probe = base.present_cue(CUE, seed=PROBE_SEED)
    tele["baseline"] = {"readout_hz": base_probe["readout_hz"],
                        "weight_hash_matches": weight_matrix_hash(base.matrix) == prod_hash}
    if not tele["baseline"]["weight_hash_matches"]:
        incident("baseline_equivalence_failure", {"note": "acquisition hash differs under I2"})
    if probe["readout_hz"] < 41.5:
        incident("retrieval_below_criterion_validated_regime", probe)
    tele["incidents"] = incidents
    tele["status"] = "SUSPENDED" if incidents else "ACTIVE - restricted I2 scope (validated regime)"
    (OUT / "corrected_activation_telemetry.json").write_text(json.dumps(tele, indent=1), encoding="utf-8")
    print(json.dumps(tele, indent=1))


if __name__ == "__main__":
    main()
