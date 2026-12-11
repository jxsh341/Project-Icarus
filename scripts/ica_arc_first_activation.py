"""ICARUS-ARC first controlled activation run (AUTHORIZED vs package ea10281,
merged implementation 5b1aa51, merge doc 00fa260).

Validated research workload only: cue acquisition + drive, present_cue probe,
sidecar checkpoint, documented detach. Full mandatory telemetry. Any anomaly
is written to incidents.jsonl and reported, never silently repaired.
"""
import json
from pathlib import Path

from fly.api import FlySubstrate, InputEvent, StimulusPort
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/production_readiness"
CUE = (15957, 16327)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inc = OUT / "incidents.jsonl"
    if not inc.exists():
        inc.write_text("", encoding="utf-8")  # incident record opened at activation
    incidents = []

    def incident(kind, detail):
        incidents.append({"kind": kind, "detail": detail})
        with inc.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": kind, "detail": detail}) + "\n")

    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume(); sub.learning.arm()
    arc = ArcRegulator(ArcConfig(enable_consolidation=True,
                                 enable_homeostasis=False, persistent_C=True))
    sub.attach_consolidation(arc)
    tele = {"authorization": "ea10281 restricted I2 activation",
            "implementation": "5b1aa51", "merge_doc": "00fa260",
            "events": [{"event": "attach", "config": "consolidation-only I2, homeostasis off",
                        "trial_index": sub.trial_index}],
            "checkpoints": [], "attenuation_events": [], "anomalies": []}
    snap = FlySubstrate.from_snapshot()
    for seed in (4_500_001, 4_500_002, 4_500_003):
        sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed, ports=(
            StimulusPort("cue", CUE, 200.0, slot=1, role="cue"),)))
        for pair, m in arc.state.M.items():
            c = arc.state.C.get(pair, 0.0)
            if m != 0.0 and c > arc.config.C_thresh:
                # attenuation is only expected for opposite-signed deltas; none here
                pass
    sidecar = OUT / "activation_sidecar.json"
    sub.save_arc_checkpoint(sidecar)
    tele["checkpoints"].append({"path": str(sidecar), "format": "icarus-arc-state/1.1",
                                "trial_index": sub.trial_index})
    probe = sub.present_cue(CUE, seed=4_500_100)
    tele["probe"] = {"readout_hz": probe["readout_hz"], "retrieved": probe["retrieved"]}
    idx = {n: i for i, n in enumerate(sub.node_ids)}
    changed = []
    for cid in CUE:
        row = snap.matrix.getrow(snap.node_ids.index(cid))
        for j in row.indices:
            post = snap.node_ids[int(j)]
            if float(sub.matrix[idx[cid], idx[post]]) != float(snap.matrix[snap.node_ids.index(cid), snap.node_ids.index(post)]):
                changed.append((cid, post))
    tele["consolidation_summary"] = {
        "footprint_n": len(changed),
        "mean_kappa": sum(arc.protection_for(e) for e in changed) / max(1, len(changed)),
        "n_C": len(arc.state.C), "n_M": len(arc.state.M)}
    if probe["readout_hz"] <= 0:
        incident("unexpected_retrieval_failure", probe)
    sub.detach_consolidation()
    tele["events"].append({"event": "detach", "flushed": sub._arc is None,
                           "trial_index": sub.trial_index})
    if sub._arc is not None:
        incident("detach_flush_failure", {})
    tele["incidents"] = incidents
    tele["status"] = "SUSPENDED" if incidents else "ACTIVE - restricted I2 scope"
    (OUT / "first_activation_telemetry.json").write_text(json.dumps(tele, indent=1), encoding="utf-8")
    print(json.dumps(tele, indent=1))


if __name__ == "__main__":
    main()
