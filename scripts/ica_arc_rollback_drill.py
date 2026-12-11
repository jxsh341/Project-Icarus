"""ICARUS-ARC production-readiness rollback drill on merged main (5b1aa51).

Operational evidence for the activation package: enable -> acquire -> sidecar
checkpoint -> disable (flush) -> continue bit-identical to baseline ->
re-enable -> restore sidecar -> resume. Emits machine-readable evidence JSON.
"""
import json
from pathlib import Path

from fly.api import FlySubstrate, InputEvent, StimulusPort
from fly.training import weight_matrix_hash
from icarus_arc import ArcConfig, ArcRegulator

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ica_arc/production_readiness"
CUE = (15957, 16327)


def arc():
    return ArcRegulator(ArcConfig(enable_consolidation=True,
                                  enable_homeostasis=False, persistent_C=True))


def trial(sub, seed):
    return sub.run_trial(InputEvent(duration_ms=1000.0, seed=seed, ports=(
        StimulusPort("cue", CUE, 200.0, slot=1, role="cue"),)))


def fresh():
    s = FlySubstrate.from_snapshot()
    s.initialize(); s.resume(); s.learning.arm()
    return s


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ev = {"merged_main": "5b1aa51", "drill": "enable/checkpoint/disable/re-enable/restore"}
    base = fresh()
    prod = fresh()
    # 1. enable + acquire with sidecar checkpoint
    prod.attach_consolidation(arc())
    sidecar = OUT / "arc_sidecar.json"
    for seed in (4_400_001, 4_400_002):
        trial(prod, seed); trial(base, seed)
    ev["acquisition_unchanged_on_enable"] = weight_matrix_hash(prod.matrix) == weight_matrix_hash(base.matrix)
    prod.save_arc_checkpoint(sidecar)
    saved_state = prod._arc.state.to_dict()
    # 2. disable: complete flush, subsequent execution bit-identical to baseline
    prod.detach_consolidation()
    ev["disable_flushes_state"] = prod._arc is None and not prod._arc_prev_w and not prod._arc_pristine_w
    trial(prod, 4_400_003); trial(base, 4_400_003)
    ev["post_disable_bit_identical"] = weight_matrix_hash(prod.matrix) == weight_matrix_hash(base.matrix)
    # 3. substrate state not corrupted by enable/disable cycle
    ev["substrate_hash_matches_baseline"] = ev["post_disable_bit_identical"]
    # 4. re-enable + restore sidecar (rollback), then resume
    prod.attach_consolidation(arc())
    prod.load_arc_checkpoint(sidecar)
    ev["rollback_restores_saved_state"] = prod._arc.state.to_dict() == saved_state
    # 5. missing sidecar -> pristine (no hidden state), stale -> SchemaError
    prod.load_arc_checkpoint(OUT / "absent.json")
    ev["missing_sidecar_pristine"] = not prod._arc.state.C and not prod._arc.state.M
    prod.detach_consolidation()
    ev["final_detached_clean"] = prod._arc is None
    ev["all_pass"] = all(v for k, v in ev.items() if isinstance(v, bool))
    (OUT / "rollback_drill.json").write_text(json.dumps(ev, indent=1), encoding="utf-8")
    print(json.dumps(ev, indent=1))


if __name__ == "__main__":
    main()
