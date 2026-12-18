"""Replay C/R3 execution harness (AUTHORIZED: R3 combined digest 75e528b0...3ad6b4,
grant verified at 23635c8). Implements the frozen REPLAY_R3_PREREG.md exactly:

  - 8 repetitions (4 calibration + 4 validation, FRESH R3 rep seeds), each starting
    independently from frozen R1CK = one independent instantiation.
  - Episodes: fresh-seed sequential cumulative attempts; trial seed = REP_SEED + 10000*e + t.
  - Scheduler: largest-deficit (single acquiring association => repeat-until-bar-or-budget);
    deficit + selection logged before every episode; episode 1 always runs.
  - STRUCTURAL ELIGIBILITY GATE (conditions 1-3 ONLY, per episode, read-only; E7):
    (1) every modified edge (vs R1CK) A2-cue-incident: i == idx_of[14094]
    (2) every modified edge's post j in the A2 cue's one-hop postsynaptic target set
    (3) modified-edge set disjoint from A1's 25-edge footprint
    The aloneB response is the ACQUISITION OUTCOME (Axis A) - explicitly NOT a gate:
    a below-bar episode with clean structure lets the scheduler continue within budget.
  - Axis C: A1's 25 edges bit-identical to R1CK values between episodes (E4 on drift).
  - Erasure stage per rep: P4b pattern bound exactly (analytic decay tau=1, probes at
    cycles {5,15,25} x {aloneA,aloneB,cosA,cosB} x 2 seeds, REP_SEED + 100000 + 100c + 10p + s).
  - Axis B (binding): f_meas25 >= 0.973 AND aloneA25 all == 0 AND b_unchanged AND guard
    silent. FAILURE = terminal scientific NEGATIVE result (preserved), not an incident.
  - CUMULATIVE ACCOUNTING (binding): all attempts count toward the ceiling via the
    persistent ledger results/arc_wp01/replay_r3_exec/r3_accounting.json; the harness
    refuses to launch if the cumulative total would exceed 64/1280/320/8.
  - ISOLATED OUTPUT ROOT: results/arc_wp01/replay_r3_exec/ only; the WP01-C evidence
    directory is never written.
  - L0 resumability: per-rep completion markers; incomplete reps quarantined, never deleted.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import sparse

from fly.dynamics.lif import LIFParams, simulate_lif
from fly.plasticity import (HebbianRule, PlasticityConfig, PlasticityGuard,
                            Semantics, StabilityThresholds)
from fly.training import TrainingRun, TrialSpec, weight_matrix_hash

ROOT = Path(__file__).resolve().parents[1]
MAIN = Path("C:/Users/user/fly-cognition")  # untracked data + R1CK live here (read-only)
OUT = ROOT / "results/arc_wp01/replay_r3_exec"  # ISOLATED R3 output root

MN9_L = 10331
CUE_A = [15957, 16327]          # GNG521 (A1, loaded - never stimulated here)
CUE_B = [14094]                 # GNG491 (A2, the acquiring association)
BAR = 41.5
ETA, W_MAX, W_EPS, TAU = 1e-4, 766.0, 1e-9, 1.0
N_TRIALS, N_EPISODES, N_REPS = 20, 8, 8
N_CYCLES = 25
ERASE_PROBE_CYCLES = (5, 15, 25)
PTYPES = ("aloneA", "aloneB", "cosA", "cosB")
BAND = (75, 95)                  # P4b innate cosugar band (descriptive record)
F_MIN = 0.973                    # frozen Axis-B floor criterion
COMBINED = "75e528b0d5df31e1967a1646f1edce5196f859d41df2da3f51cc2db7ca3ad6b4"
MD_SHA = "889ced3bcb187fee2153d47330f7e6f15693cbfa4416aee64b19e5380e690828"
JSON_SHA = "cdf4432c13effdf33c9beb7b1e695aa0f7593bc3d34bd07c78c9865110757a0f"
R1CK_DIGEST = "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd"
RANK_A_SHA = "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589"
GRN_SHA = "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620"
SUGAR_FROZEN = [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440,
                101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]
REP_SEEDS = {"calibration": [22800445, 22304007, 20286896, 23068325],
             "validation": [23306485, 20493349, 20701486, 21148840]}
CEILING = {"episodes": 64, "trials": 1280, "probes": 320, "erasure_stages": 8}

ledger = {"episodes": 0, "trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 0}


class Suspend(Exception):
    pass


def ceiling(kind: str) -> None:
    if ledger[kind] + 1 > CEILING[kind]:
        raise Suspend(f"CUMULATIVE CEILING EXCEEDED on {kind} (ledger {ledger})")


def commit_ledger() -> None:
    (OUT / "r3_accounting.json").write_text(json.dumps(ledger, indent=1), encoding="utf-8")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def edges_of(m, ref):
    d = (m - ref).tocoo()
    return sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data) if v != 0.0)


def edge_sha(edges) -> str:
    return hashlib.sha256(json.dumps(edges).encode()).hexdigest()


def r1ck_digest(r1ck: Path) -> str:
    parts = []
    for p in sorted(r1ck.rglob("*")):
        if p.is_file():
            parts.append(f"{p.relative_to(r1ck)}:{hashlib.sha256(p.read_bytes()).hexdigest()}")
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def decay_to(matrix, rank, cycles):
    f = math.exp(-cycles / TAU)
    coo = matrix.tocoo()
    idx = {(int(i), int(j)): k for k, (i, j) in enumerate(zip(coo.row, coo.col))}
    data = coo.data.copy()
    for e in rank:
        k = idx.get(e)
        if k is not None:
            v = float(data[k]) * f
            data[k] = 0.0 if v < W_EPS else v
    out = sparse.coo_matrix((data, (coo.row, coo.col)), shape=coo.shape).tocsr()
    out.sum_duplicates()
    return out


def log(path: Path, rec: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def guard():
    return PlasticityGuard(StabilityThresholds(
        max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0, inh_weight_drift_frac=0.20))


def main() -> int:
    t0 = time.time()
    print(f"Replay C/R3 execution start {datetime.now(timezone.utc).isoformat()}", flush=True)

    # ---- E1: integrity gates (R3 identities) ----
    md = sha256_file(ROOT / "docs/arc_wp01/REPLAY_R3_PREREG.md")
    js = sha256_file(ROOT / "results/arc_wp01/replay_r3_protocol.json")
    if hashlib.sha256((md + js).encode()).hexdigest() != COMBINED or md != MD_SHA or js != JSON_SHA:
        raise RuntimeError("E1: R3 protocol digest mismatch - NOT the authorized frozen state")
    grant = json.loads((ROOT / "results/arc_wp01/replay_r3_execution_grant.json").read_text())
    if grant["status"] != "VERIFIED - EXECUTION AUTHORIZED":
        raise RuntimeError("E1: R3 grant not VERIFIED - execution may not commence")
    val = json.loads((ROOT / "results/arc_wp01/replay_r3_prelaunch_validation.json").read_text())
    if not val.get("ALL_PRECEDENTS_PASS") or len(val.get("precedents", {})) != 12:
        raise RuntimeError("E1: pre-launch gate validation not PASSED (12/12 required)")
    grn_p = MAIN / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json"
    if sha256_file(grn_p) != GRN_SHA:
        raise RuntimeError("E1: wp6c_grn_seeds.json sha mismatch")
    sugar = [r["bodyId"] for r in json.loads(grn_p.read_text(encoding="utf-8"))["sugar_R"]]
    if sugar != SUGAR_FROZEN:
        raise RuntimeError("E1: sugar bodyIds differ from the frozen list")
    r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
    if r1ck_digest(r1ck) != R1CK_DIGEST:
        raise RuntimeError("E1: R1CK directory digest mismatch")

    base_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
    pristine = sparse.load_npz(base_dir / "connectivity_matrix_signed.npz").tocsr()
    nodes = np.load(base_dir / "connectivity_nodes.npy").tolist()
    idx_of = {n: i for i, n in enumerate(nodes)}
    lif_params = dataclasses.replace(LIFParams(), r_poisson_Hz=200.0)

    rule0 = HebbianRule(PlasticityConfig(eta=ETA, semantics=Semantics.V_CLIP, w_max=W_MAX))
    base_m = TrainingRun.load(r1ck, pristine, nodes, rule0, guard(), MN9_L).matrix.copy()
    rank_a = edges_of(base_m, pristine)
    if edge_sha(rank_a) != RANK_A_SHA or len(rank_a) != 25:
        raise RuntimeError("E1: A1 footprint identity mismatch after R1CK load")
    rank_a_set = set(rank_a)

    # structural-gate reference sets (index space; orientation pre=row, verified)
    cue_idx = idx_of[CUE_B[0]]
    cue_targets = set(pristine.getrow(cue_idx).nonzero()[1].tolist())

    OUT.mkdir(parents=True, exist_ok=True)
    master = OUT / "exec_log.jsonl"
    acc_path = OUT / "r3_accounting.json"
    if acc_path.exists():  # CUMULATIVE across attempts
        ledger.update(json.loads(acc_path.read_text()))
    ledger["attempts"] += 1
    commit_ledger()
    log(master, {"event": "integrity_ok", "combined_digest": COMBINED,
                 "rank_a_sha": RANK_A_SHA, "cue_targets": len(cue_targets),
                 "ledger_at_start": dict(ledger),
                 "started": datetime.now(timezone.utc).isoformat()})
    if any(ledger[k] > CEILING[k] for k in CEILING):
        raise RuntimeError(f"E1: cumulative ledger already at/over ceiling: {ledger}")

    for split in ("calibration", "validation"):
        for rk, rep_seed in enumerate(REP_SEEDS[split]):
            rep_name = f"{split}_r{rk}"
            rep_dir = OUT / rep_name
            marker = rep_dir / "COMPLETE.json"
            if marker.exists():
                print(f"{rep_name}: pre-existing COMPLETE - skip", flush=True)
                continue
            if rep_dir.exists():  # L0: quarantine incomplete, never delete
                q = OUT / "quarantine" / f"{rep_name}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
                q.mkdir(parents=True, exist_ok=True)
                rep_dir.rename(q / rep_dir.name)
                log(master, {"event": "L0_quarantine", "rep": rep_name})
                commit_ledger()
            rep_dir.mkdir(parents=True, exist_ok=True)
            jout = rep_dir / "rep.jsonl"
            rep = {"rep": rep_name, "split": split, "rep_seed": rep_seed,
                   "episodes": [], "erasure": None, "incidents": [],
                   "axis_A_success": False, "e7_retries_used": 0}
            log(jout, {"event": "rep_start", "rep_seed": rep_seed,
                       "r1ck_digest": R1CK_DIGEST})

            state = base_m.copy()
            latest_aloneB = 0.0
            bar_met = False
            for e in range(1, N_EPISODES + 1):
                deficit = max(0.0, BAR - latest_aloneB)
                decision = ("bar_met_no_further_episodes" if bar_met else
                            f"run_episode_e{e}_largest_deficit_{round(deficit, 2)}")
                log(jout, {"event": "scheduler_decision", "episode": e,
                           "deficit": round(deficit, 2), "decision": decision})
                if bar_met:
                    break
                ceiling("episodes")
                ledger["episodes"] += 1
                commit_ledger()
                rule = HebbianRule(PlasticityConfig(eta=ETA, semantics=Semantics.V_CLIP, w_max=W_MAX))
                g = guard()
                run = TrainingRun(state.copy(), nodes, rule, g, MN9_L,
                                  f"r3_{rep_name}_e{e}", rep_dir / f"ckpt_e{e}",
                                  lif_params=lif_params)
                pre_state_hash = weight_matrix_hash(state)
                for t in range(1, N_TRIALS + 1):
                    ceiling("trials")
                    ledger["trials"] += 1
                    spec = TrialSpec(trial=t, seed=rep_seed + 10_000 * e + t,
                                     cue_body_ids=(CUE_B[0],), drive_body_ids=tuple(sugar),
                                     drive2_body_ids=(), r_cue_hz=200.0, r_drive_hz=200.0,
                                     r_drive2_hz=0.0)
                    rec = run.run_trial(spec)
                    run.save()
                    if rec.get("guard_fired"):
                        rep["incidents"].append(f"E3_trial_e{e}_t{t}")
                        log(jout, {"event": "E3", "episode": e, "trial": t})
                        raise Suspend(f"E3 guard fired in {rep_name} episode {e} trial {t}")
                    log(jout, {"event": "trial", "episode": e, "trial": t,
                               "seed": spec.seed, "readout_hz": rec["readout_hz"],
                               "weight_hash": weight_matrix_hash(run.matrix)})
                state = run.matrix.copy()

                # STRUCTURAL ELIGIBILITY GATE (conditions 1-3 ONLY - read-only)
                modified = edges_of(state, base_m)
                cue_incident = all(i == cue_idx for (i, j) in modified)
                confined = all(j in cue_targets for (i, j) in modified)
                overlap_a1 = sorted(set(modified) & rank_a_set)
                drift = [e_ for e_ in rank_a if float(state[e_]) != float(base_m[e_])]
                if drift:
                    rep["incidents"].append(f"E4_episode{e}")
                    log(jout, {"event": "E4", "episode": e, "drift_edges": len(drift)})
                    raise Suspend(f"E4 A1 bit-identity drift in {rep_name} episode {e}")
                gate_ok = cue_incident and confined and not overlap_a1
                log(jout, {"event": "structural_gate", "episode": e,
                           "modified_n": len(modified),
                           "modified_sha": edge_sha(modified),
                           "cue_incident": cue_incident, "one_hop_confined": confined,
                           "overlap_a1": len(overlap_a1), "gate_ok": gate_ok})
                if not gate_ok:
                    if rep["e7_retries_used"] >= 1:
                        rep["incidents"].append(f"E7_persistent_episode{e}")
                        log(jout, {"event": "E7_persistent", "episode": e})
                        raise Suspend(f"E7 persistent in {rep_name} episode {e}")
                    rep["e7_retries_used"] += 1
                    rep["incidents"].append(f"E7_episode{e}_quarantined")
                    log(jout, {"event": "E7_quarantine", "episode": e,
                               "note": f"episode e{e} quarantined and logged; the next "
                                       "episode (fresh seed block) is the single permitted "
                                       "re-episode under a new label; budget unchanged"})
                    continue
                # aloneB response = ACQUISITION OUTCOME (Axis A), NOT a gate:
                below_bar = latest_aloneB > 0 and latest_aloneB < BAR
                # (first episode has no prior measurement -> always runs)

                aloneB = []
                for s in (0, 1):
                    ceiling("probes")
                    ledger["probes"] += 1
                    commit_ledger()
                    pseed = rep_seed + 100 * e + s
                    res = simulate_lif(state, nodes, lif_params, 1000.0,
                                       stimulated=list(CUE_B), stimulated2=None,
                                       r_poisson2_Hz=None, seed=pseed)
                    hz = float(len(res.spike_times.get(MN9_L, [])))
                    if res.n_spikes >= 150_000:
                        rep["incidents"].append(f"E3_probe_e{e}_s{s}")
                        log(jout, {"event": "E3", "probe": True, "episode": e})
                        raise Suspend(f"E3 guard in {rep_name} probe e{e}")
                    aloneB.append(hz)
                    log(jout, {"event": "probe", "episode": e, "ptype": "aloneB",
                               "seed": pseed, "mn9_hz": hz})
                latest_aloneB = min(aloneB)  # worst-case reading of the 2 probe seeds
                rep["episodes"].append({"episode": e, "aloneB_hz": aloneB,
                                        "state_hash": weight_matrix_hash(state),
                                        "pre_state_hash": pre_state_hash,
                                        "modified_n": len(modified),
                                        "modified_sha": edge_sha(modified)})
                log(jout, {"event": "acquisition_outcome", "episode": e,
                           "aloneB_hz": aloneB, "worst_case": latest_aloneB,
                           "axis_A_note": "outcome only - below-bar continues within budget"})
                if latest_aloneB >= BAR:
                    bar_met = True
                    log(jout, {"event": "bar_met", "episode": e, "aloneB_hz": aloneB})
                _ = below_bar

            rep["axis_A_success"] = bar_met  # bar met within the <=8-episode budget

            # ---- erasure stage (analytic, P4b pattern bound exactly) ----
            ceiling("erasure_stages")
            ledger["erasure_stages"] += 1
            commit_ledger()
            b_added = edges_of(state, base_m)
            b_before = {f"{i},{j}": float(state[i, j]) for i, j in b_added}
            er = {"probes": [], "incidents": []}
            for c in ERASE_PROBE_CYCLES:
                m_c = decay_to(state, rank_a, c)
                for p, ptype in enumerate(PTYPES):
                    cue = CUE_A if ptype.endswith("A") else CUE_B
                    for s in (0, 1):
                        ceiling("probes")
                        ledger["probes"] += 1
                        commit_ledger()
                        pseed = rep_seed + 100_000 + 100 * c + 10 * p + s
                        res = simulate_lif(m_c, nodes, lif_params, 1000.0,
                                           stimulated=list(cue),
                                           stimulated2=(list(sugar) if ptype.startswith("cos") else None),
                                           r_poisson2_Hz=(200.0 if ptype.startswith("cos") else None),
                                           seed=pseed)
                        hz = float(len(res.spike_times.get(MN9_L, [])))
                        if res.n_spikes >= 150_000:
                            er["incidents"].append(f"E3_erase_c{c}_{ptype}_s{s}")
                            log(jout, {"event": "E3", "erasure_probe": True, "cycle": c})
                            raise Suspend(f"E3 guard in {rep_name} erasure probe")
                        er["probes"].append({"cycle": c, "ptype": ptype, "seed": pseed,
                                             "mn9_hz": hz,
                                             "weight_hash": weight_matrix_hash(m_c)})
            m25 = decay_to(state, rank_a, N_CYCLES)
            f_meas = sum(1 for e_ in rank_a if float(m25[e_]) == 0.0) / len(rank_a)
            f_pred = sum(1 for e_ in rank_a if float(state[e_]) * math.exp(-N_CYCLES / TAU) < W_EPS) / len(rank_a)
            aloneA25 = sorted(x["mn9_hz"] for x in er["probes"] if x["ptype"] == "aloneA" and x["cycle"] == 25)
            aloneB25 = sorted(x["mn9_hz"] for x in er["probes"] if x["ptype"] == "aloneB" and x["cycle"] == 25)
            cos_all = [x["mn9_hz"] for x in er["probes"] if x["ptype"].startswith("cos") and x["cycle"] == 25]
            b_unchanged = all(float(m25[i, j]) == v for (i, j), v in
                              ((tuple(map(int, k.split(","))), v) for k, v in b_before.items()))
            er.update({"f_meas25": round(f_meas, 4), "f_pred25": round(f_pred, 4),
                       "aloneA25": aloneA25, "aloneB25": aloneB25,
                       "cosA25": sorted(x["mn9_hz"] for x in er["probes"] if x["ptype"] == "cosA" and x["cycle"] == 25),
                       "cosB25": sorted(x["mn9_hz"] for x in er["probes"] if x["ptype"] == "cosB" and x["cycle"] == 25),
                       "b_unchanged": b_unchanged, "b_added_n": len(b_added),
                       "b_added_sha": edge_sha(b_added),
                       "rank_a_final_all_zero": all(float(m25[e_]) == 0.0 for e_ in rank_a),
                       "final_hash": weight_matrix_hash(m25)})
            er["axis_B_pass"] = bool(f_meas >= F_MIN and all(v == 0.0 for v in aloneA25)
                                      and b_unchanged and not er["incidents"])
            er["band_check_descriptive"] = bool(all(BAND[0] <= v <= BAND[1] for v in cos_all))
            if not er["axis_B_pass"]:
                er["verdict"] = "NEGATIVE (terminal scientific result - preserved, not an incident)"
            rep["erasure"] = er
            log(jout, {"event": "erasure_done", **{k: er[k] for k in
                       ("f_meas25", "f_pred25", "aloneA25", "aloneB25", "b_unchanged",
                        "axis_B_pass", "band_check_descriptive")}})

            (rep_dir / "rep_result.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
            marker.write_text(json.dumps({"rep": rep_name, "complete": True,
                                           "axis_A_success": rep["axis_A_success"],
                                           "axis_B_pass": er["axis_B_pass"],
                                           "ledger": dict(ledger)}, indent=1), encoding="utf-8")
            log(master, {"event": "rep_complete", "rep": rep_name,
                         "axis_A_success": rep["axis_A_success"],
                         "axis_B_pass": er["axis_B_pass"],
                         "ledger": dict(ledger)})
            print(f"{rep_name} complete: A={rep['axis_A_success']} B={er['axis_B_pass']} "
                  f"episodes={len(rep['episodes'])} ledger={ledger}", flush=True)

    # ---- aggregate verdict (non-aggregating; splits separate) ----
    results = {"calibration": [], "validation": []}
    for split in ("calibration", "validation"):
        for rk in range(4):
            rj = json.loads((OUT / f"{split}_r{rk}" / "rep_result.json").read_text())
            results[split].append({"rep": rj["rep"], "axis_A_success": rj["axis_A_success"],
                                    "axis_B_pass": rj["erasure"]["axis_B_pass"],
                                    "episodes_used": len(rj["episodes"]),
                                    "f_meas25": rj["erasure"]["f_meas25"],
                                    "b_unchanged": rj["erasure"]["b_unchanged"],
                                    "incidents": rj["incidents"]})
    verdict = {"package": "ICARUS-ARC 2.0 / Replay C/R3",
               "combined_digest": COMBINED,
               "cumulative_ledger": dict(ledger),
               "ceiling": CEILING,
               "per_rep": results,
               "axis_A": {s: {"successful_reps": sum(r["axis_A_success"] for r in results[s]),
                               "rate": sum(r["axis_A_success"] for r in results[s]) / 4,
                               "criterion": ">= 3/4; validation replicates without upgrade/downgrade"}
                           for s in ("calibration", "validation")},
               "axis_B": {s: {"pass_reps": sum(r["axis_B_pass"] for r in results[s]),
                               "note": "f_meas25 >= 0.973 AND aloneA25 == 0 AND b_unchanged AND guard silent; failure = terminal NEGATIVE"}
                           for s in ("calibration", "validation")},
               "causal_boundary": "P4 1-2/4 AND the WP01-C observations are historical/prior; comparisons descriptive only",
               "completed": datetime.now(timezone.utc).isoformat()}
    (OUT / "VERDICT.json").write_text(json.dumps(verdict, indent=1), encoding="utf-8")
    commit_ledger()
    log(master, {"event": "execution_complete", "ledger": dict(ledger)})
    print(f"EXECUTION COMPLETE in {(time.time() - t0) / 60:.1f} min; verdict written", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Suspend as s:
        print(f"SUSPENDED: {s}", flush=True)
        commit_ledger()
        raise SystemExit(2)
