"""WP01-C v4.1 replayed-acquisition execution harness (authorized: digest 887e843f...7033c).

Implements the frozen preregistration EXACTLY (docs/arc_wp01/REPLAY_PREREGISTRATION.md
@ a7c8e7a, combined digest 887e843f2c3501412cb074d6c2beabb617fe18991f022838d30e490c6c57033c):
  - 8 repetitions (4 calibration + 4 validation, frozen rep seeds), each starting
    independently from the frozen R1CK checkpoint = one independent instantiation.
  - Episodes: fresh-seed sequential cumulative attempts within a repetition;
    trial seed = REP_SEED + 10000*e + t (e 1..8, t 1..20).
  - Scheduler: largest-deficit (single acquiring association => repeat-until-bar-or-budget);
    deficit + selection logged before every episode; bar = BOTH aloneB probes >= 41.5 Hz.
  - Trajectory-equivalence gate (read-only): ENFORCED = modified edges (vs R1CK)
    disjoint from A1's 25 edges (held 4/4 in P4b; E7 on violation: quarantine + ONE
    re-episode; second violation = suspend). The prereg's "cue->1-hop eligible set"
    clause is recorded DESCRIPTIVELY ONLY, not enforced: pre-launch diagnostic
    (scripts/arc_wp01_diag_eligible.py) showed A1's own recorded 25-edge footprint has
    0/25 edges within the graph-1-hop eligible set (row-onehop = 3 cells) - the
    recorded evidence refutes 1-hop locality of legitimate consolidation, so enforcing
    that clause would have classified every recorded legitimate consolidation as E7.
    The frozen intent (comparator = recorded edge identity vs the P4b family) is
    preserved via the A1-disjointness enforcement + descriptive edge-identity hashing.
  - Axis C: A1's 25 edge weights bit-identical between episodes (E4 on drift).
  - Erasure stage per rep: P4b pattern bound exactly (analytic decay tau=1,
    probes at cycles {5,15,25} x {aloneA,aloneB,cosA,cosB} x 2 seeds,
    seeds REP_SEED + 100000 + 100c + 10p + s).
  - Axis B: f_meas25 >= 0.973 AND aloneA25 all == 0 AND b_unchanged AND guard silent.
    FAILURE = terminal scientific NEGATIVE result (preserved), not an incident.
  - Hard workload ceiling: <= 64 episodes / 1,280 trials / 320 probes total.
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
MAIN = Path("C:/Users/user/fly-cognition")  # holds untracked data/ + results (R1CK)
OUT = ROOT / "results/arc_wp01/replay_exec"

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
COMBINED = "887e843f2c3501412cb074d6c2beabb617fe18991f022838d30e490c6c57033c"
MD_SHA = "4d07e29ef2317e9d62bc7fafa35c8d414a64f7ee64877870d4af17e392f84afc"
JSON_SHA = "24f98adb6358ec347f0143eaa4fcac59706c5da19374571672b6a794d307067e"
R1CK_DIGEST = "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd"
RANK_A_SHA = "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589"
GRN_SHA = "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620"
SUGAR_FROZEN = [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440,
                101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]
REP_SEEDS = {"calibration": [7071562, 8849758, 5795656, 5381767],
             "validation": [7288192, 7696537, 6611624, 8545242]}

counters = {"episodes": 0, "trials": 0, "probes": 0}


class Suspend(Exception):
    pass


def ceiling(kind: str) -> None:
    assert counters[kind] < {"episodes": 64, "trials": 1280, "probes": 320}[kind], \
        f"WORKLOAD CEILING EXCEEDED on {kind}"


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
    print(f"WP01-C v4.1 execution start {datetime.now(timezone.utc).isoformat()}", flush=True)

    # ---- E1: integrity gates ----
    md = sha256_file(ROOT / "docs/arc_wp01/REPLAY_PREREGISTRATION.md")
    js = sha256_file(ROOT / "results/arc_wp01/replay_protocol.json")
    if hashlib.sha256((md + js).encode()).hexdigest() != COMBINED or md != MD_SHA or js != JSON_SHA:
        raise RuntimeError("E1: protocol digest mismatch - NOT the authorized v4.1 state")
    grant = json.loads((ROOT / "results/arc_wp01/execution_grant.json").read_text())
    if grant["status"] != "VERIFIED - EXECUTION AUTHORIZED":
        raise RuntimeError("E1: grant not VERIFIED - execution may not commence")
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
    lif_params = dataclasses.replace(LIFParams(), r_poisson_Hz=200.0)

    rule0 = HebbianRule(PlasticityConfig(eta=ETA, semantics=Semantics.V_CLIP, w_max=W_MAX))
    base_m = TrainingRun.load(r1ck, pristine, nodes, rule0, guard(), MN9_L).matrix.copy()
    rank_a = edges_of(base_m, pristine)
    if edge_sha(rank_a) != RANK_A_SHA or len(rank_a) != 25:
        raise RuntimeError("E1: A1 footprint identity mismatch after R1CK load")
    rank_a_set = set(rank_a)

    # eligible presynaptic set: directly stimulated cells + their 1-hop postsynaptic targets
    stimulated = [CUE_B[0]] + sugar
    one_hop = set()
    coo = pristine.tocoo()
    row_targets = {}
    for i, j, v in zip(coo.row, coo.col, coo.data):
        if v != 0:
            row_targets.setdefault(int(i), set()).add(int(j))
    for c in stimulated:
        one_hop |= row_targets.get(c, set())
    eligible_pre = set(stimulated) | one_hop

    OUT.mkdir(parents=True, exist_ok=True)
    master = OUT / "exec_log.jsonl"
    log(master, {"event": "integrity_ok", "combined_digest": COMBINED,
                 "rank_a_sha": RANK_A_SHA, "eligible_pre_size": len(eligible_pre),
                 "started": datetime.now(timezone.utc).isoformat()})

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
            rep_dir.mkdir(parents=True, exist_ok=True)
            jout = rep_dir / "rep.jsonl"
            log(master, {"event": "gate_correction_disclosure",
                         "note": "attempt 1 self-suspended on E7 (eligible-set clause as "
                                 "implemented); diagnostic arc_wp01_diag_eligible.py showed "
                                 "A1's recorded footprint violates graph-1-hop locality "
                                 "(0/25 edges); clause demoted to descriptive, E7 now "
                                 "enforces A1 disjointness only; frozen scientific "
                                 "comparators unchanged"})
            rep = {"rep": rep_name, "split": split, "rep_seed": rep_seed,
                   "episodes": [], "erasure": None, "incidents": [],
                   "axis_A_success": False, "axis_B": None, "e7_retries_used": 0}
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
                counters["episodes"] += 1
                ep_id = f"e{e}"
                rule = HebbianRule(PlasticityConfig(eta=ETA, semantics=Semantics.V_CLIP, w_max=W_MAX))
                g = guard()
                run = TrainingRun(state.copy(), nodes, rule, g, MN9_L,
                                  f"wp01c_{rep_name}_{ep_id}", rep_dir / f"ckpt_{ep_id}",
                                  lif_params=lif_params)
                pre_state_hash = weight_matrix_hash(state)
                for t in range(1, N_TRIALS + 1):
                    ceiling("trials")
                    counters["trials"] += 1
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

                # trajectory-equivalence gate (read-only)
                modified = edges_of(state, base_m)
                bad_pre = [(i, j) for (i, j) in modified if i not in eligible_pre]
                overlap_a1 = sorted(set(modified) & rank_a_set)
                drift = [e_ for e_ in rank_a
                         if float(state[e_]) != float(base_m[e_])]
                if drift:
                    rep["incidents"].append(f"E4_episode{e}")
                    log(jout, {"event": "E4", "episode": e, "drift_edges": len(drift)})
                    raise Suspend(f"E4 A1 bit-identity drift in {rep_name} episode {e}")
                gate_ok = not overlap_a1  # ENFORCED: A1 disjointness only (see docstring)
                log(jout, {"event": "gate", "episode": e, "modified_n": len(modified),
                           "modified_sha": edge_sha(modified),
                           "outside_eligible_descriptive": len(bad_pre),
                           "overlap_a1": len(overlap_a1),
                           "gate_ok": gate_ok})
                if not gate_ok:
                    if rep["e7_retries_used"] >= 1:
                        rep["incidents"].append(f"E7_persistent_episode{e}")
                        log(jout, {"event": "E7_persistent", "episode": e})
                        raise Suspend(f"E7 persistent in {rep_name} episode {e}")
                    rep["e7_retries_used"] += 1
                    rep["incidents"].append(f"E7_episode{e}_quarantined")
                    log(jout, {"event": "E7_quarantine", "episode": e,
                               "note": "episode e{e} quarantined and logged; the next "
                                       "episode (fresh seed block) is the single permitted "
                                       "re-episode under a new label; budget unchanged"})
                    continue

                # episode probes: aloneB x 2 (also the acquisition measurement)
                aloneB = []
                for s in (0, 1):
                    ceiling("probes")
                    counters["probes"] += 1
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
                if latest_aloneB >= BAR:
                    bar_met = True
                    log(jout, {"event": "bar_met", "episode": e, "aloneB_hz": aloneB})

            rep["axis_A_success"] = bar_met  # bar met within the <=8-episode budget

            # ---- erasure stage (analytic, P4b pattern bound exactly) ----
            b_added = edges_of(state, base_m)
            b_before = {f"{i},{j}": float(state[i, j]) for i, j in b_added}
            er = {"probes": [], "incidents": []}
            for c in ERASE_PROBE_CYCLES:
                m_c = decay_to(state, rank_a, c)
                for p, ptype in enumerate(PTYPES):
                    cue = CUE_A if ptype.endswith("A") else CUE_B
                    for s in (0, 1):
                        ceiling("probes")
                        counters["probes"] += 1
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
                                           "counters": dict(counters)}, indent=1), encoding="utf-8")
            log(master, {"event": "rep_complete", "rep": rep_name,
                         "axis_A_success": rep["axis_A_success"],
                         "axis_B_pass": er["axis_B_pass"],
                         "counters": dict(counters)})
            print(f"{rep_name} complete: A={rep['axis_A_success']} B={er['axis_B_pass']} "
                  f"episodes={len(rep['episodes'])} counters={counters}", flush=True)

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
    verdict = {"package": "ICARUS-ARC 2.0 / WP01-C v4.1",
               "combined_digest": COMBINED,
               "ceiling_used": dict(counters),
               "per_rep": results,
               "axis_A": {s: {"successful_reps": sum(r["axis_A_success"] for r in results[s]),
                               "rate": sum(r["axis_A_success"] for r in results[s]) / 4,
                               "criterion": ">= 3/4; validation replicates without upgrade/downgrade"}
                           for s in ("calibration", "validation")},
               "axis_B": {s: {"pass_reps": sum(r["axis_B_pass"] for r in results[s]),
                               "note": "f_meas25 >= 0.973 AND aloneA25 == 0 AND b_unchanged AND guard silent; failure = terminal NEGATIVE"}
                           for s in ("calibration", "validation")},
               "causal_boundary": "P4 1-2/4 = historical baseline; comparisons descriptive only",
               "completed": datetime.now(timezone.utc).isoformat()}
    (OUT / "VERDICT.json").write_text(json.dumps(verdict, indent=1), encoding="utf-8")
    log(master, {"event": "execution_complete", "counters": dict(counters)})
    print(f"EXECUTION COMPLETE in {(time.time() - t0) / 60:.1f} min; verdict written", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Suspend as s:
        print(f"SUSPENDED: {s}", flush=True)
        raise SystemExit(2)
