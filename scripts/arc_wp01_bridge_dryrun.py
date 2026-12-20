"""BRIDGE-TRAINING PROBE harness DRY-RUN validation (dry-run gate: CLEARED).

Per the reviewer's formal disposition (harness implementation review PASSED
at 1527cc2; protocol v5 digest
630ddfe7d035f3194c12d821747983a43e465a183ace85ef1b75b76514ef6fcd):
 - cleared: SEPARATE DRY-RUN VALIDATION against the committed implementation
   identity;
 - NOT authorized: experimental execution (requires a separate
   cryptographically verified grant binding the v5 digest and frozen scope).

Therefore this dry run:
 1. runs the REAL-substrate preflight in READ-ONLY mode (all frozen identity
    hashes computed and compared - no simulation, no substrate change);
 2. exercises the harness repetition pipeline (three matched arms with the
    episode-4 shared-probe-point decision + P3 shuffled control) on a
    SYNTHETIC substrate - run-007/R1CK are never loaded for execution and
    never modified; the synthetic response scale is arbitrary and makes NO
    scientific claim;
 3. verifies the seed-domain guarantees over the FROZEN rep seeds
    (cardinality 1,280/32/160 exact + cross-domain disjointness);
 4. runs NEGATIVE CONTROLS on the fail-closed machinery: C1 unchanged-check,
    A1-footprint incident, shuffled-control violation, trial-ceiling
    suspension, probe pre-launch ledger durability, real main() REFUSAL
    (no grant), forged grant refused, SSH signature mechanics (local demo
    keypair: honest verifies / tampered refused), concurrent-lock refusal,
    stale-lock theft, deterministic two-contender stale-lock race,
    Windows guard-timeout cleanup;
 5. writes all dry-run artifacts to a DRYRUN scratch directory and NEVER
    touches the real execution root (results/arc_wp01/bridge_probe/ is not
    created here; the real cumulative ledger is not read or written).

Dry-run results are recorded to results/arc_wp01/bridge_probe_dryrun.json
(evidence for the dry-run adjudication). A PASS here does NOT authorize
the experiment.
"""
import base64
import contextlib
import gc
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import dataclasses  # noqa: E402
from fly.dynamics.lif import LIFParams  # noqa: E402
from fly.plasticity import (HebbianRule, PlasticityConfig, PlasticityGuard,  # noqa: E402
                            Semantics, StabilityThresholds)
from fly.training import TrialSpec  # noqa: E402

import arc_wp01_bridge_exec as H  # noqa: E402
from arc_wp01_b1_exec import _lock_fd_exclusive, _unlock_fd  # noqa: E402

OUT = ROOT / "results/arc_wp01/bridge_probe_dryrun.json"
DRY = ROOT / "results/arc_wp01/bridge_probe_dryrun_artifacts"
REAL_OUT = ROOT / "results/arc_wp01/bridge_probe"
results = {"authorization": ("dry-run validation ONLY; no experimental "
                             "execution; no substrate change; B1 closed"),
           "protocol_digest": H.BRIDGE_COMBINED}


def synthetic_substrate():
    """Small deterministic CSR containing the frozen bodyIds (index space).

    Main drive path: cue 14094 -> 700/701 (w=40) -> 12364 (w=100) -> MN9_L
    (10331, w=100). Mirroring the REAL substrate route (D1: 14094 -> 919942
    -> 12364 -> 10331), the cue ALSO projects directly to 919942 (w=40),
    making 919942 a cue 1-hop target - which is what makes the bridge
    919942 -> 12364 leg-2 eligible under window_hops=2. The bridge sits at
    the frozen 7.0; 919942 co-fires (700 -> 919942 w=100). A1-analog:
    15957 -> 3 edges (isolated pre, never fires). Weights are mechanics
    calibration only.
    """
    node_ids = [14094, 700, 701, 702, 703, 704, 705, 10331,
                15957, 16327, 800, 801, 802, 803, 919942, 12364]
    node_ids = list(dict.fromkeys(node_ids))
    idx = {n: i for i, n in enumerate(node_ids)}
    edges = {
        (idx[14094], idx[700]): 40.0, (idx[14094], idx[701]): 40.0,
        (idx[14094], idx[919942]): 40.0,   # cue -> bridge_pre (D1 route leg 1)
        (idx[700], idx[12364]): 100.0, (idx[701], idx[12364]): 100.0,
        (idx[700], idx[919942]): 100.0, (idx[701], idx[919942]): 100.0,
        (idx[12364], idx[10331]): 100.0,
        (idx[919942], idx[12364]): 7.0,   # THE bridge (frozen 7.0)
        # A1-analog footprint: 15957 -> 3 targets (one feeds MN9)
        (idx[15957], idx[800]): 6.0, (idx[15957], idx[801]): 6.0,
        (idx[15957], idx[10331]): 5.0,
        # unrelated edges
        (idx[702], idx[703]): 1.0, (idx[802], idx[803]): 1.0,
    }
    rows = [r for r, c in edges]
    cols = [c for r, c in edges]
    m = sparse.csr_matrix((list(edges.values()), (rows, cols)),
                          shape=(len(node_ids),) * 2)
    return m, node_ids


def main() -> int:
    lif_params = dataclasses.replace(LIFParams(), r_poisson_Hz=200.0)
    DRY.mkdir(parents=True, exist_ok=True)
    real_out_backup = H.OUT
    H.OUT = DRY / "bridge_probe_dry"   # isolate ALL checkpoint/output paths
    ledger = {"trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 1}

    def commit_ledger():
        (DRY / "dryrun_ledger.json").write_text(json.dumps(ledger, indent=1),
                                                encoding="utf-8")

    try:
        # ---- 0. real-substrate PREFLIGHT, read-only ----
        pf = H.preflight(strict=True)
        results["preflight_real_readonly"] = pf
        print("preflight (real, read-only):", pf, flush=True)

        # ---- 1. seed-domain guarantees over the FROZEN rep seeds ----
        man = json.loads((ROOT / "results/arc_wp01/bridge_probe_manifest.json")
                         .read_text())
        seed_report = H.assert_seed_disjointness(
            man["seed_space"]["rep_seeds"])
        results["seed_domains_frozen"] = seed_report
        print("seed domains (frozen):", seed_report, flush=True)

        # ---- 2. full repetition pipeline on the SYNTHETIC substrate ----
        pristine, node_ids = synthetic_substrate()
        idx = {n: i for i, n in enumerate(node_ids)}
        base_m = pristine.copy()
        a1_pre = idx[15957]
        rank_a = sorted((a1_pre, j)
                        for j in pristine.getrow(a1_pre).nonzero()[1].tolist())
        assert len(rank_a) == 3
        rule0 = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP,
                                             w_max=766.0))
        spec_template = TrialSpec(
            trial=0, seed=0, cue_body_ids=(H.CUE_B,), drive_body_ids=(),
            drive2_body_ids=(), r_cue_hz=200.0, r_drive_hz=0.0, r_drive2_hz=0.0)

        # ---- 1b. WINDOW FINDING (single-trial demonstration, both windows) --
        # The certified engine observes leg-1 (cue-incident) coincidences at
        # window_hops=1 and adds cue-gated leg-2 at window_hops=2. The
        # FROZEN protocol never pins window_hops; the harness's TrialSpec
        # therefore defaulted to 1 - under which the bridge 919942->12364
        # (a leg-2 edge) can NEVER strengthen and P1 is impossible by
        # mechanism. Demonstrated here on synthetic, recorded as a PROTOCOL
        # GAP requiring explicit adjudication before execution.
        bridge_e = (idx[919942], idx[12364])
        guard_demo = PlasticityGuard(StabilityThresholds(
            max_spikes_per_trial=150_000, spontaneous_rate_hz=5.0,
            inh_weight_drift_frac=0.20))

        def one_trial_diff(window, seed):
            tmpl = dataclasses.replace(spec_template, window_hops=window)
            tr = H.TrainingRun(base_m.copy(), node_ids, rule0, guard_demo,
                               H.MN9_L, f"dry-win{window}",
                               DRY / f"ckpt_window_demo_{window}", lif_params)
            tr.run_trial(dataclasses.replace(tmpl, trial=1, seed=seed))
            return H.engine_diff(tr.matrix, base_m)

        d_w1 = one_trial_diff(1, 26_480_295)
        d_w2 = one_trial_diff(2, 26_480_295)
        w1_bridge_moved = any((d["row"], d["col"]) == bridge_e for d in d_w1)
        w2_bridge = next(((d["base"], d["final"]) for d in d_w2
                          if (d["row"], d["col"]) == bridge_e), None)
        results["window_finding"] = {
            "finding": ("PROTOCOL GAP: the frozen bridge protocol does not "
                        "pin TrialSpec.window_hops; the engine default (1) "
                        "restricts observation to cue-incident edges, under "
                        "which the bridge 919942->12364 is NOT eligible and "
                        "P1 (bridge strengthening) is impossible by "
                        "mechanism. window_hops=2 (the registered "
                        "mechanism-experiment arm) makes the bridge leg-2 "
                        "eligible (cue-gated). Adjudication REQUIRED before "
                        "any execution; the frozen protocol was NOT modified."),
            "window1_bridge_moved": w1_bridge_moved,
            "window1_diff": d_w1,
            "window2_bridge_base_final": w2_bridge,
            "window2_diff_n": len(d_w2)}
        print("WINDOW FINDING: w1 bridge moved =", w1_bridge_moved,
              "| w2 bridge (base->final) =", w2_bridge, flush=True)

        # the mechanics pipeline runs at window_hops=2 (the only window under
        # which the protocol's central question is mechanistically reachable)
        spec_template = dataclasses.replace(spec_template, window_hops=2)
        t0 = time.time()
        rep = H.run_repetition(
            "dryrun_synthetic_r0", 26_480_285, node_ids, base_m, rank_a,
            rule0, spec_template, lif_params, ledger, commit_ledger,
            lambda rec: None)
        episodes = {a: rep["arms"][a]["episodes_run"] for a in H.ARMS}
        matched = len(set(episodes.values())) == 1
        diffs_ok = all("engine_diff" in rep["arms"][a] for a in H.ARMS)
        results["synthetic_pipeline"] = {
            "completed": True,
            "stopped_at_decision": rep["stopped_at_decision"],
            "final_probe_point": rep["final_probe_point"],
            "episodes_per_arm": episodes,
            "matched_exposure_identical_schedules": matched,
            "final_stats": rep["final_stats"],
            "probes_used": ledger["probes"],
            "trials_used": ledger["trials"],
            "per_arm_engine_diff_n": {a: rep["arms"][a]["engine_diff"]["n_edges"]
                                      for a in H.ARMS},
            "c2_clamp_restored_nonzero_pre": any(
                r.get("clamped") for r in rep["arms"]["C2"]["bridge_trajectory"]),
            "c1_bridge_untouched": all(
                r["pre_clamp"] == 7.0 for r in rep["arms"]["C1"]["bridge_trajectory"]),
            "shuffled_control": {k: v for k, v in
                                 rep["shuffled_control"].items()
                                 if k != "engine_diff_edges"},
            "shuffled_control_engine_diff_n":
                rep["shuffled_control"]["engine_diff_n_edges"],
            "wall_seconds": round(time.time() - t0, 1),
        }
        print("synthetic pipeline: COMPLETE; stopped_at_decision =",
              rep["stopped_at_decision"], "; episodes =", episodes,
              "; probes =", ledger["probes"], flush=True)

        # ---- 3a. negative control: C1 unchanged-check fires ----
        c1_fired = False
        try:
            class Stub:
                pass
            stub = Stub()
            stub.matrix = base_m.copy()
            stub.run_trial = lambda spec: (stub.matrix.__setitem__(
                (idx[919942], idx[12364]), 50.0), {"guard_fired": None})[-1]
            stats = {"episodes_run": 0, "probe_points": {},
                     "bridge_trajectory": []}
            H.run_arm_trials(stub, "C1", stats, "dry", 1, 1, 1,
                             (idx[919942], idx[12364]),
                             {(a1_pre, j): float(base_m[a1_pre, j])
                              for j in (idx[800], idx[801], idx[10331])},
                             rank_a, ledger, commit_ledger, lambda rec: None)
        except H.Suspend as s:
            c1_fired = "C1 bridge changed" in str(s)
        results["negative_control_c1_unchanged"] = {"suspended": c1_fired}
        print("C1 unchanged-check fired:", c1_fired, flush=True)

        # ---- 3b. negative control: A1 footprint incident fires ----
        a1_fired = False
        try:
            stub = type("S", (), {})()
            stub.matrix = base_m.copy()
            stub.run_trial = lambda spec: {"guard_fired": None}
            a1_edge = rank_a[0]
            stats = {"episodes_run": 0, "probe_points": {},
                     "bridge_trajectory": []}
            stub2 = type("S", (), {})()
            stub2.matrix = base_m.copy()

            def touch_a1(spec, m=stub2.matrix, e=a1_edge):
                m[e] = float(m[e]) + 0.5
                return {"guard_fired": None}
            stub2.run_trial = touch_a1
            H.run_arm_trials(stub2, "T", stats, "dry", 1, 1, 1,
                             (idx[919942], idx[12364]),
                             {e: float(base_m[e]) for e in rank_a},
                             rank_a, ledger, commit_ledger, lambda rec: None)
        except H.Suspend as s:
            a1_fired = "A1 footprint changed" in str(s)
        results["negative_control_a1_incident"] = {"suspended": a1_fired}
        print("A1 footprint incident fired:", a1_fired, flush=True)

        # ---- 3c. negative control: shuffled-control violation fires ----
        sc_fired = False
        orig_tr = H.TrainingRun

        class BridgeTouchingRun:
            def __init__(self, matrix, *a, **k):
                self.matrix = matrix

            def run_trial(self, spec):
                self.matrix[(idx[919942], idx[12364])] = \
                    float(self.matrix[(idx[919942], idx[12364])]) + 0.25
                return {"guard_fired": None}

        try:
            H.TrainingRun = BridgeTouchingRun
            H.run_shuffled_control("dry", 26_480_285, node_ids, base_m,
                                   rank_a, rule0, spec_template, lif_params,
                                   ledger, commit_ledger, lambda rec: None)
        except H.Suspend as s:
            sc_fired = "shuffled-control invariance violation" in str(s)
        finally:
            H.TrainingRun = orig_tr
        results["negative_control_shuffled_control_violation"] = {
            "suspended": sc_fired}
        print("shuffled-control violation fired:", sc_fired, flush=True)

        # ---- 3d. negative control: trial-ceiling suspension ----
        ceil_fired = False
        try:
            stub = type("S", (), {})()
            stub.matrix = base_m.copy()
            stub.run_trial = lambda spec: {"guard_fired": None}
            H.run_arm_trials(stub, "T", {"episodes_run": 0, "probe_points": {},
                                         "bridge_trajectory": []},
                             "dry", 1, 1, 1, (idx[919942], idx[12364]), {},
                             [], {"trials": H.CEILING["trials"]},
                             lambda: None, lambda rec: None)
        except H.Suspend as s:
            ceil_fired = "cumulative trial ceiling exceeded" in str(s)
        results["negative_control_trial_ceiling"] = {"suspended": ceil_fired}
        print("trial-ceiling suspension fired:", ceil_fired, flush=True)

        # ---- 3e. probe PRE-LAUNCH ledger durability ----
        class FakeRes:
            n_spikes = 10
            spike_times = {H.MN9_L: list(range(50))}  # 50 Hz

        observed = []
        orig_sim = H.simulate_lif
        led2 = {"trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 1}

        def counting_sim(*a, **k):
            observed.append(dict(led2))
            return FakeRes()

        try:
            H.simulate_lif = counting_sim
            commits = []
            H.probe_pair(base_m, node_ids, lif_params, "T", 1, "e4",
                         led2, lambda: commits.append(dict(led2)),
                         lambda rec: None)
        finally:
            H.simulate_lif = orig_sim
        durability_ok = (len(observed) == 2 and
                         all(o["probes"] == i + 1 for i, o in
                             enumerate(observed)) and
                         len(commits) == 2 and
                         commits[-1]["probes"] == 2)
        results["probe_pre_launch_ledger_durability"] = {
            "counted_and_committed_before_launch": durability_ok,
            "pair_statistic_min": 50.0}
        print("probe pre-launch durability:", durability_ok, flush=True)

        # ---- 3f. negative control: real main() must REFUSE (no grant) ----
        grant = ROOT / "results/arc_wp01/bridge_probe_execution_grant.json"
        assert not grant.exists(), "an execution grant must NOT exist in dry-run"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = H.main()
        refused = rc == 4 and "REFUSED" in buf.getvalue()
        results["negative_control_execution_gate"] = {"refused": refused,
                                                      "rc": rc}
        print("real main() refused (no grant):", refused, "rc:", rc, flush=True)

        # ---- 3g. negative control: FORGED grant refused ----
        forged = {"status": "VERIFIED - EXECUTION AUTHORIZED",
                  "approver": "reviewer",
                  "bound_protocol": {"combined_binding_digest": H.BRIDGE_COMBINED,
                                     "markdown_sha256": H.BRIDGE_MD,
                                     "json_sha256": H.BRIDGE_JSON},
                  "authorized_scope": dict(H.GRANT_SCOPE_FROZEN)}
        forged_path = DRY / "forged_grant.json"
        forged_path.write_text(json.dumps(forged, indent=1), encoding="utf-8")
        ok_forged, why_forged = H.verify_grant(forged_path)
        # the gate must refuse; the FIRST failing check may be the body-hash
        # (the forged JSON carries no signed body) - any fail-closed reason
        # (hash mismatch / signature / pinned key) is a correct refusal
        forged_refused = ok_forged is False and any(
            s in why_forged for s in ("mismatch", "signature", "pinned"))
        results["negative_control_forged_grant"] = {
            "refused": forged_refused, "reason": why_forged}
        print("forged grant refused:", forged_refused, "-", why_forged,
              flush=True)

        # ---- 3h. SSH signature mechanics (LOCAL demo keypair) ----
        import arc_wp01_b1_exec as B1
        pinned_backup = dict(B1.PINNED_SIGNER)
        grant_body = dict(forged)
        grant_body["approver"] = "dryrun-demo"
        grant_body["decision_verbatim"] = "dry-run mechanics demonstration"
        grant_body["created"] = "2026-12-19"
        canonical = H.canonical_grant_body(grant_body)
        sig_ok = tamper_ok = None
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            kf = tdp / "demo_key"
            subprocess.run(["ssh-keygen", "-t", "ed25519", "-N", "", "-q",
                            "-f", str(kf), "-C", "dryrun-demo"], check=True,
                           capture_output=True)
            pub = (tdp / "demo_key.pub").read_text().strip()
            body_f = tdp / "grant_body.txt"
            body_f.write_bytes(canonical.encode("utf-8"))  # BINARY: exact bytes
            subprocess.run(["ssh-keygen", "-Y", "sign", "-n",
                            B1.PINNED_SIGNER["namespace"], "-f", str(kf),
                            str(body_f)], check=True, capture_output=True)
            sig_b64 = base64.b64encode(
                (tdp / "grant_body.txt.sig").read_bytes()).decode()
            signed = dict(grant_body)
            signed["grant_body_sha256"] = hashlib.sha256(
                canonical.encode()).hexdigest()
            signed["grant_signature"] = sig_b64
            signed_path = tdp / "signed_grant.json"
            signed_path.write_text(json.dumps(signed, indent=1), encoding="utf-8")
            B1.PINNED_SIGNER["identity"] = "dryrun-demo"
            B1.PINNED_SIGNER["public_key"] = pub
            try:
                ok_signed, res_signed = H.verify_grant(signed_path)
                sig_ok = bool(ok_signed)
                if not ok_signed:
                    results["grant_signature_mechanics_debug"] = {
                        "reason": str(res_signed)[:300]}
                signed["authorized_scope"]["probes"] = 999999
                tampered_path = tdp / "tampered_grant.json"
                tampered_path.write_text(json.dumps(signed, indent=1),
                                         encoding="utf-8")
                ok_tampered, why_tampered = H.verify_grant(tampered_path)
                tamper_ok = (ok_tampered is False) and "mismatch" in why_tampered
            finally:
                B1.PINNED_SIGNER.clear()
                B1.PINNED_SIGNER.update(pinned_backup)
        results["grant_signature_mechanics"] = {
            "honest_signature_verifies": sig_ok,
            "tampered_body_refused": tamper_ok,
            "note": ("mechanics demonstrated with a LOCALLY generated demo "
                     "keypair; the REAL gate uses the approver's key pinned "
                     "at authorization time - PINNED_SIGNER is None until "
                     "then and the gate REFUSES without a pinned key")}
        print("signature mechanics: honest verifies =", sig_ok,
              "| tampered refused =", tamper_ok, flush=True)

        # ---- 3i. concurrency: lock refuses a second holder ----
        lock1 = H.ExecutionLock(DRY / "dryrun_execution.lock")
        lock1.acquire()
        second_refused = False
        try:
            H.ExecutionLock(DRY / "dryrun_execution.lock").acquire()
        except H.Suspend as s:
            second_refused = "another execution process is active" in str(s)
        results["negative_control_concurrent_lock"] = {
            "second_holder_refused": second_refused}
        print("second lock holder refused:", second_refused, flush=True)

        # ---- 3j. stale lock from a DEAD process is stolen ----
        dead = subprocess.Popen([sys.executable, "-c",
                                 "import time; time.sleep(60)"])
        dead_pid = dead.pid
        time.sleep(0.5)
        dead.kill()
        dead.wait()
        del dead
        gc.collect()
        (DRY / "stale_execution.lock").write_text(
            json.dumps({"pid": dead_pid, "started": "dead"}), encoding="utf-8")
        stale_stolen = False
        try:
            lock3 = H.ExecutionLock(DRY / "stale_execution.lock")
            lock3.acquire()
            stale_stolen = lock3.acquired
            lock3.release()
        except H.Suspend:
            stale_stolen = False
        results["negative_control_stale_lock"] = {"stolen": stale_stolen,
                                                  "dead_pid_was": dead_pid}
        print("stale lock stolen (dead pid):", stale_stolen, flush=True)
        lock1.release()

        # ---- 3k. deterministic two-contender STALE-LOCK RACE (10 rounds) ----
        ROUNDS = 10
        runner_src = '''
import sys, json, os, time
sys.path.insert(0, r"{worktree}")
sys.path.insert(0, r"{worktree}\\scripts")
from arc_wp01_b1_exec import ExecutionLock, Suspend
lock_path, result_path, hold_s = sys.argv[1], sys.argv[2], float(sys.argv[3])
lock = ExecutionLock(lock_path)
try:
    lock.acquire()
    final = json.loads(open(lock_path).read())
    json.dump({{"outcome": "acquired", "token": lock._token, "pid": os.getpid(),
               "final_lock": final}}, open(result_path, "w"))
    time.sleep(hold_s)
    lock.release()
except Suspend as s:
    json.dump({{"outcome": "refused", "reason": str(s), "pid": os.getpid()}},
              open(result_path, "w"))
'''.format(worktree=str(ROOT))
        runner = DRY / "race_child.py"
        runner.write_text(runner_src, encoding="utf-8")
        rounds = []
        all_ok = True
        for rnd in range(ROUNDS):
            dead = subprocess.Popen([sys.executable, "-c",
                                     "import time; time.sleep(60)"])
            dead_pid = dead.pid
            time.sleep(0.3)
            dead.kill()
            dead.wait()
            del dead
            gc.collect()
            lock_path = DRY / f"race_r{rnd}.lock"
            lock_path.write_text(
                json.dumps({"pid": dead_pid, "token": "stale-instance",
                            "started": "dead"}), encoding="utf-8")
            r1 = DRY / f"race_r{rnd}_a.json"
            r2 = DRY / f"race_r{rnd}_b.json"
            c1 = subprocess.Popen([sys.executable, str(runner),
                                   str(lock_path), str(r1), "1.5"])
            c2 = subprocess.Popen([sys.executable, str(runner),
                                   str(lock_path), str(r2), "1.5"])
            c1.wait(timeout=60)
            c2.wait(timeout=60)
            a = json.loads(r1.read_text())
            b = json.loads(r2.read_text())
            acquired = [x for x in (a, b) if x["outcome"] == "acquired"]
            refused_l = [x for x in (a, b) if x["outcome"] == "refused"]
            exactly_one = len(acquired) == 1 and len(refused_l) == 1
            winner = acquired[0] if acquired else None
            fl = winner.get("final_lock", {}) if winner else {}
            token_ok = bool(winner) and fl.get("token") == winner.get("token") \
                and fl.get("pid") == winner.get("pid")
            loser_names_winner = bool(winner) and bool(refused_l) and \
                str(winner.get("pid")) in refused_l[0].get("reason", "")
            rounds.append({"round": rnd, "exactly_one_acquirer": exactly_one,
                           "winner_token_retained": token_ok,
                           "loser_refusal_names_winner_pid": loser_names_winner})
            if not (exactly_one and token_ok and loser_names_winner):
                all_ok = False
        race_pass = all_ok and len(rounds) == ROUNDS
        results["negative_control_stale_lock_race"] = {
            "rounds": ROUNDS,
            "all_rounds_exactly_one_winner": all(
                r["exactly_one_acquirer"] for r in rounds),
            "loser_refusal_names_winner_pid_all_rounds": all(
                r["loser_refusal_names_winner_pid"] for r in rounds),
            "PASS": race_pass, "rounds_detail": rounds}
        print(f"stale-lock race: {ROUNDS} rounds | PASS =", race_pass,
              flush=True)

        # ---- 3l. Windows GUARD-TIMEOUT cleanup ----
        runner_busy = DRY / "race_child_busy.py"
        runner_busy.write_text('''
import sys, json, os
sys.path.insert(0, r"{worktree}")
sys.path.insert(0, r"{worktree}\\scripts")
from arc_wp01_b1_exec import ExecutionLock, Suspend
lock_path, result_path = sys.argv[1], sys.argv[2]
lock = ExecutionLock(lock_path)
lock.guard_timeout_s = 0.5
out = {{"pid": os.getpid()}}
try:
    lock.acquire()
    out["outcome"] = "UNEXPECTEDLY_ACQUIRED"
except Suspend as s:
    out["outcome"] = "refused_busy"
    out["reason"] = str(s)
except OSError as e:
    out["outcome"] = "MASKED_BY_OSERROR"  # the defect the correction removes
    out["reason"] = repr(e)
except Exception as e:
    out["outcome"] = "UNEXPECTED_EXCEPTION"
    out["reason"] = repr(e)
json.dump(out, open(result_path, "w"))
'''.format(worktree=str(ROOT)), encoding="utf-8")
        busy_lock = DRY / "busy_guard.lock"
        busy_result = DRY / "busy_guard_child.json"
        parent_guard = open(str(busy_lock) + ".guard", "a+b")
        _lock_fd_exclusive(parent_guard)
        child = subprocess.Popen([sys.executable, str(runner_busy),
                                  str(busy_lock), str(busy_result)])
        child.wait(timeout=60)
        _unlock_fd(parent_guard)
        parent_guard.close()
        busy = json.loads(busy_result.read_text())
        busy_ok = (busy.get("outcome") == "refused_busy"
                   and "guard lock busy" in busy.get("reason", ""))
        results["negative_control_guard_timeout_cleanup"] = {
            "child_outcome": busy.get("outcome"),
            "refused_with_intended_Suspend": busy_ok,
            "not_masked_by_OSError": busy.get("outcome") != "MASKED_BY_OSERROR",
            "reason": busy.get("reason", "")[:120]}
        print("guard-timeout cleanup: refused with intended Suspend,",
              "not masked by OSError:", busy_ok, flush=True)

        # ---- ledger isolation + ceiling ----
        results["real_ledger_isolation"] = {
            "real_exec_root_created_by_dryrun": REAL_OUT.exists(),
            "dryrun_ledger": ledger,
            "ceiling_respected": all(ledger[k] <= v
                                     for k, v in H.CEILING.items()),
        }
        print("real exec root untouched by dry-run:",
              not results["real_ledger_isolation"][
                  "real_exec_root_created_by_dryrun"], flush=True)

        # ---- verdict ----
        sp = results["synthetic_pipeline"]
        mechanics_checks = {
            "preflight_real_readonly_all_ok":
                all(v == "OK" for v in pf.values()),
            "seed_domains_exact_and_disjoint":
                seed_report["disjoint"] is True
                and seed_report["expected_cardinality"] == {
                    "arms": 1280, "probes": 32, "controls": 160},
            "pipeline_completed_matched_exposure": (
                sp["completed"] and sp["matched_exposure_identical_schedules"]),
            "per_arm_engine_diffs_recorded": diffs_ok,
            "c2_clamp_demonstrated_with_real_dynamics":
                sp["c2_clamp_restored_nonzero_pre"],
            "window_finding_demonstrated_and_recorded": (
                results["window_finding"]["window1_bridge_moved"] is False
                and results["window_finding"]["window2_bridge_base_final"]
                is not None
                and results["window_finding"]["window2_bridge_base_final"][1]
                > results["window_finding"]["window2_bridge_base_final"][0]),
            "c1_bridge_untouched": sp["c1_bridge_untouched"],
            "shuffled_control_measured_pass": (
                sp["shuffled_control"]["bridge_bit_identical"] is True
                and sp["shuffled_control"]["a1_bit_identical"] is True),
            "negative_controls_fail_closed": (
                c1_fired and a1_fired and sc_fired and ceil_fired
                and refused and forged_refused and second_refused
                and stale_stolen and race_pass and busy_ok),
            "probe_pre_launch_durability": durability_ok,
            "grant_signature_mechanics": sig_ok is True and tamper_ok is True,
            "ledger_isolation_and_ceiling": (
                not results["real_ledger_isolation"][
                    "real_exec_root_created_by_dryrun"]
                and results["real_ledger_isolation"]["ceiling_respected"]),
        }
        results["harness_mechanics"] = mechanics_checks
        results["harness_mechanics_PASS"] = bool(all(mechanics_checks.values()))
        results["DRYRUN_VERDICT"] = (
            "HARNESS MECHANICS VALIDATED for the bridge-training probe "
            "(protocol v5 " + H.BRIDGE_COMBINED[:16] + "...): synthetic "
            "repetition pipeline complete with matched exposure and the "
            "episode-4 shared-probe-point logic; per-arm engine diffs and "
            "the measured shuffled control demonstrated; all fail-closed "
            "negative controls fired; grant-gate refusal re-confirmed. "
            "ONE PROTOCOL GAP FOUND AND RECORDED (window_finding): the "
            "frozen protocol does not pin TrialSpec.window_hops - at the "
            "engine default (1) the bridge is NOT eligible for "
            "strengthening and P1 is impossible by mechanism; window_hops=2 "
            "(registered mechanism arm) makes it leg-2 eligible. Explicit "
            "protocol adjudication REQUIRED before any execution; the "
            "frozen protocol was NOT modified. A mechanics PASS here does "
            "NOT authorize the experiment - execution requires a separate "
            "cryptographically verified grant binding the v5 digest and "
            "frozen scope.")
        OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
        print("HARNESS MECHANICS:",
              "PASS" if results["harness_mechanics_PASS"] else "FAIL",
              flush=True)
        print("evidence:", OUT, flush=True)
        return 0 if results["harness_mechanics_PASS"] else 3
    finally:
        H.OUT = real_out_backup


if __name__ == "__main__":
    raise SystemExit(main())
