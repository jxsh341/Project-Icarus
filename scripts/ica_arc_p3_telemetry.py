"""ICARUS-ARC P3 per-neuron-rate telemetry (AUTHORIZED vs digest decea6d4).

Passive-telemetry replay of the frozen ARC-03B Stage F configuration for
readout 648...825924 ONLY: 8 runs, frozen Random(20261218) seeds and split
assignment, identical build/regime/trials/probes; the ONLY addition is
read-only per-neuron rate observation at the five existing probe stages.
State-hash guards around every snapshot (E1). Exact-equality replay
comparators vs the frozen Stage F record (E2 quarantine). One pass.
"""
import argparse
import importlib.util
import json

import numpy as np

from fly.api import FlySubstrate, InputEvent, StimulusPort, LifecycleError
from fly.fanc import FancSubstrate, ARC03
from fly.training import weight_matrix_hash

_spec = importlib.util.spec_from_file_location(
    "f03b", str(ARC03.parents[1].parent / "scripts/ica_arc_fanc03b.py"))
f03b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(f03b)

READOUT = 648518346459825924
OTHER_READOUT = 648518346459956996
J = [648518346496387157, 648518346491789423, 648518346494558834]
OUT = ARC03 / "p3_telemetry"


def build():
    s7 = FlySubstrate.from_snapshot(); s7.initialize(); s7.resume()
    h7 = weight_matrix_hash(s7.matrix)
    med7 = float(np.median(s7.matrix.data[s7.matrix.data > 0]))
    f = FancSubstrate.load(run007_median_nonzero_weight=med7)
    return f, h7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["calibration", "validation"], required=True)
    ap.add_argument("--run", type=int, required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    seeds = f03b.seed_plan()
    seed = seeds[args.split][args.run]
    screen = json.loads((ARC03 / "functional_03b/stage_s_screening.json").read_text())
    rate, size = screen["selected"]["rate"], screen["selected"]["size"]
    nom = json.loads((ARC03 / "functional/nomination.json").read_text())
    gusp1 = next(c for c in nom["cue_candidates"] if c["name"] == "GUSP1")
    gusp0 = next(c for c in nom["cue_candidates"] if c["name"] == "GUSP0_wrongcue")
    members = sorted(gusp1["members"])[:size]

    frozen = json.loads((ARC03 / f"functional_03b/r{READOUT}_{args.split}_run{args.run}.json").read_text())
    rec = {"split": args.split, "run": args.run, "seed": seed,
           "digest": "decea6d453b62caf17bcaf32fe775ff1c9be2a134b8f3db2600844d1559fb996",
           "rate": rate, "size": size, "incidents": [], "quarantined": False,
           "comparators": {}, "telemetry": {}, "integrity": {}}

    try:
        f, h7 = build()
        rec["integrity"]["run007_hash"] = h7
        rec["integrity"]["run007_ok"] = h7 == frozen.get("run007_hash", h7) if "run007_hash" in frozen else h7.startswith("384406e9")
        pristine = weight_matrix_hash(f.matrix)
        rec["integrity"]["pristine_hash"] = pristine
        idx = {n: i for i, n in enumerate(f.node_ids)}
        member_rows = [idx[m] for m in members]
        # eligible set: all (member -> direct successor) edges, row-ordered (P1-identical)
        elig = []  # (i, j, w_pre)
        row_cols = {}
        for m, r in zip(members, member_rows):
            row = f.matrix.getrow(r)
            row_cols[r] = row.indices.tolist()
            for c, w in zip(row.indices.tolist(), row.data.tolist()):
                elig.append((m, int(f.node_ids[c]), float(w)))
        # 1-hop target set (ref set)
        ref_set = sorted({j for (_, j, _) in elig})

        eng = FlySubstrate(f.matrix.copy(), f.node_ids, readout_body_id=READOUT)
        eng.initialize(); eng.resume()

        def snap_pre_post():
            """Read-only eligible-submatrix snapshot with state-hash guards."""
            h_before = weight_matrix_hash(eng.matrix)
            vals = {}
            for r, cols in row_cols.items():
                row = eng.matrix.getrow(r)
                data = dict(zip(row.indices.tolist(), row.data.tolist()))
                for c in cols:
                    vals[(int(f.node_ids[r]), int(f.node_ids[c]))] = float(data.get(c, 0.0))
            h_after = weight_matrix_hash(eng.matrix)
            return vals, h_before, h_after

        def tele(obs):
            rates = obs.rates_hz
            return {"n_spikes": obs.n_spikes,
                    "j*_fired": rates.get(J[0], 0.0) > 0.0,
                    "j_rates_hz": {str(j): rates.get(j, 0.0) for j in J},
                    "readouts_hz": {str(READOUT): rates.get(READOUT, 0.0),
                                     str(OTHER_READOUT): rates.get(OTHER_READOUT, 0.0)},
                    "w1hop_rates_nonzero": {str(k): v for k, v in rates.items()
                                             if k in set(ref_set) and v > 0.0},
                    "w1hop_firing_count": int(sum(1 for x in ref_set if rates.get(x, 0.0) > 0.0))}

        w_pre_map, hb, ha = snap_pre_post()
        rec["integrity"]["snapshot_guard_ok"] = (hb == ha == pristine)
        if hb != ha or pristine != weight_matrix_hash(f.matrix):
            rec["incidents"].append("E1:state-hash-mismatch")

        # S: spontaneous
        obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed))
        rec["telemetry"]["S"] = tele(obs)
        rec["comparators"]["spontaneous_hz"] = obs.rates_hz.get(READOUT, 0.0)
        # P1: pre-acq cue probe
        obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
            StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
        rec["telemetry"]["P1"] = tele(obs)
        rec["comparators"]["pre_acq_readout_hz"] = obs.rates_hz.get(READOUT, 0.0)
        rec["comparators"]["pre_acq_ref_firing"] = rec["telemetry"]["P1"]["w1hop_firing_count"]
        # acquisition: 20 trials, aggregate n_spikes only
        eng.learning.arm()
        trials = []
        for t in range(20):
            o = eng.run_trial(InputEvent(duration_ms=1000.0,
                                          seed=5_300_000 + seed % 1000 + t,
                                          ports=(StimulusPort("cue", tuple(members), float(rate),
                                                              slot=1, role="cue"),)))
            trials.append(o.n_spikes)
        rec["telemetry"]["trial_n_spikes"] = trials
        # replayed engagement
        w_post_map, hb2, ha2 = snap_pre_post()
        rec["integrity"]["post_snapshot_guard_ok"] = (hb2 == ha2)
        engage = [{"i": i, "j": j, "w_pre": w_pre_map[(i, j)], "w_post": w_post_map[(i, j)],
                   "dw": w_post_map[(i, j)] - w_pre_map[(i, j)]}
                  for (i, j, _) in elig if w_post_map[(i, j)] > w_pre_map[(i, j)]]
        rec["telemetry"]["replayed_engagement"] = engage
        rec["telemetry"]["n_eligible"] = len(elig)
        # P2: post-acq cue probe (H2-critical)
        obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
            StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
        rec["telemetry"]["P2"] = tele(obs)
        rec["comparators"]["post_acq_readout_hz"] = obs.rates_hz.get(READOUT, 0.0)
        rec["comparators"]["post_acq_ref_firing"] = rec["telemetry"]["P2"]["w1hop_firing_count"]
        rec["comparators"]["ref_set_size"] = len(ref_set)
        # W: wrong-cue
        obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 700_000, ports=(
            StimulusPort("cue", tuple(gusp0["members"]), float(rate), slot=1, role="cue"),)))
        rec["telemetry"]["W"] = tele(obs)
        rec["comparators"]["wrong_cue_hz"] = obs.rates_hz.get(READOUT, 0.0)
        # R: determinism repeat
        obs = eng.step(InputEvent(duration_ms=1000.0, seed=seed + 500_000, ports=(
            StimulusPort("cue", tuple(members), float(rate), slot=1, role="cue"),)))
        rec["telemetry"]["R"] = tele(obs)
        rec["comparators"]["repeat_hz"] = obs.rates_hz.get(READOUT, 0.0)
        rec["comparators"]["determinism_ok"] = rec["comparators"]["repeat_hz"] == rec["comparators"]["post_acq_readout_hz"]
    except LifecycleError as e:
        rec["incidents"].append(f"E3:{e}")

    # E2: exact-equality replay comparators vs frozen record
    checks = {
        "spontaneous_hz": rec["comparators"].get("spontaneous_hz") == frozen["spontaneous_hz"],
        "pre_acq_readout_hz": rec["comparators"].get("pre_acq_readout_hz") == frozen["pre_acq_readout_hz"],
        "post_acq_readout_hz": rec["comparators"].get("post_acq_readout_hz") == frozen["post_acq_readout_hz"],
        "wrong_cue_hz": rec["comparators"].get("wrong_cue_hz") == frozen["wrong_cue_hz"],
        "repeat_hz==post": rec["comparators"].get("repeat_hz") == rec["comparators"].get("post_acq_readout_hz"),
        "post_acq_ref_firing": rec["comparators"].get("post_acq_ref_firing") == frozen["post_acq_ref_firing"],
        "ref_set_size": rec["comparators"].get("ref_set_size") == frozen["ref_set_size"],
        "guard_silent": not any(i.startswith("E3") for i in rec["incidents"]),
    }
    rec["replay_checks"] = checks
    rec["quarantined"] = not all(checks.values()) or any(i.startswith(("E1", "E3")) for i in rec["incidents"])
    (OUT / f"{args.split}_run{args.run}.json").write_text(json.dumps(rec, indent=1))
    t2 = rec["telemetry"]["P2"]
    print(f"{args.split} run{args.run}: quarantine={rec['quarantined']} "
          f"j*_P2_fired={t2['j*_fired']} j_rates={t2['j_rates_hz']} "
          f"readout_P2={t2['readouts_hz']} ref1={t2['w1hop_firing_count']} "
          f"engaged={len(engage)}/{len(elig)} checks={all(checks.values())}")


if __name__ == "__main__":
    main()
