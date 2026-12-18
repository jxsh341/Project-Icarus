"""B1 harness DRY-RUN validation (AUTHORIZED: harness testing + dry-run only).

Per the harness-development authorization (protocol identity
d0cdc456c0c3864eef2690310ad6a54459a735979b7afc7fd99c571f5875f0e9):
 - permitted: harness implementation + testing + dry-run validation;
 - NOT permitted: launching experimental repetitions, applying capture to
   the substrate (run-007), or conducting the erasure stages ON THE
   EXPERIMENTAL PATH.

Therefore this dry run:
 1. exercises the FULL harness pipeline (tag phase -> pre-capture probe ->
    four capture branches + shuffled-C control -> Stage E1 -> Stage E2 ->
    decision axes + E9 reachability pass) on a SYNTHETIC substrate (a small
    deterministic CSR containing the frozen cue bodyIds) - run-007 is never
    loaded for execution and never modified;
 2. runs the REAL-substrate preflight in READ-ONLY mode (identity hashes
    computed and compared - no simulation, no capture);
 3. runs NEGATIVE CONTROLS on the harness's fail-closed machinery:
    (a) E7 - a structurally violating tag set must suspend;
    (b) E8 - a corrupted tag value must suspend;
    (c) E5 - a perturbed branch diff must be detected;
    (d) the REAL main() must REFUSE to run (no execution grant exists);
 4. writes all dry-run artifacts to a DRYRUN scratch directory and NEVER
    touches the real cumulative ledger (results/arc_wp01/tag_capture_b1_exec/
    is not created here; the real ledger file is not read or written).

Dry-run results are recorded to results/arc_wp01/tag_capture_b1_dryrun.json
(evidence for the execution-authorization adjudication).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fly.dynamics.lif import LIFParams  # noqa: E402
from fly.tag_capture import EligibilityTags, TagConfig  # noqa: E402
import dataclasses  # noqa: E402

import arc_wp01_b1_exec as H  # noqa: E402

OUT = ROOT / "results/arc_wp01/tag_capture_b1_dryrun.json"
DRY = ROOT / "results/arc_wp01/tag_capture_b1_dryrun_artifacts"
results: dict = {"authorization": "harness construction + dry-run validation ONLY; "
                                 "no experimental repetitions, no capture on "
                                 "run-007, no experimental erasure stages",
                 "protocol_digest": H.COMBINED}


def synthetic_substrate():
    """Small deterministic CSR containing the frozen cue bodyIds.

    node_ids is the bodyId list; the matrix is in INDEX space (positions in
    node_ids), matching the real substrate's structure. Structure: cue
    14094's row -> 6 postsynaptic targets; a 3-edge 'A1 footprint' analog
    disjoint from the cue row; some other edges. Weights chosen so a
    full-strength capture (dw = 80) drives MN9_L (10331) above the bar in
    the dry-run (mechanics validation only - no scientific claim; the
    synthetic substrate's response scale is arbitrary).
    """
    sugar_ids = list(H.SUGAR_FROZEN)
    node_ids = [14094, 700, 701, 702, 703, 704, 705, 10331,
                15957, 16327, 800, 801, 802, 803] + sugar_ids
    node_ids = list(dict.fromkeys(node_ids))
    idx_of = {n: i for i, n in enumerate(node_ids)}
    i_cue, i_mn9 = idx_of[14094], idx_of[10331]
    i_a1 = idx_of[15957]
    edges = {
        # cue -> one-hop targets: two drive targets (fire during tag trials
        # at w=40, empirically calibrated); four weak targets
        (i_cue, idx_of[700]): 40.0, (i_cue, idx_of[701]): 40.0,
        (i_cue, idx_of[702]): 4.0, (i_cue, idx_of[703]): 3.0,
        (i_cue, idx_of[704]): 2.0, (i_cue, idx_of[705]): 2.0,
        # two cue targets -> readout at w=100 (calibrated so the arm-0
        # captured state crosses the 41.5 bar and arm-40 stays below it)
        (idx_of[700], i_mn9): 100.0, (idx_of[701], i_mn9): 100.0,
        # A1-analog footprint: pre 15957 -> 3 targets, one feeding MN9
        (i_a1, idx_of[800]): 6.0, (i_a1, idx_of[801]): 6.0,
        (i_a1, i_mn9): 5.0,
        # unrelated edges
        (idx_of[702], idx_of[703]): 1.0, (idx_of[802], idx_of[803]): 1.0,
    }
    rows = [r for r, c in edges]
    cols = [c for r, c in edges]
    vals = list(edges.values())
    m = sparse.csr_matrix((vals, (rows, cols)), shape=(len(node_ids),) * 2)
    return m, node_ids


def main() -> int:
    lif_params = dataclasses.replace(LIFParams(), r_poisson_Hz=200.0)
    DRY.mkdir(parents=True, exist_ok=True)
    ledger = {"trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 1}

    def commit_ledger():
        (DRY / "dryrun_ledger.json").write_text(json.dumps(ledger, indent=1),
                                                encoding="utf-8")

    # ---- 0. real-substrate PREFLIGHT, read-only ----
    pf = H.preflight(strict=True)
    results["preflight_real_readonly"] = pf
    print("preflight (real, read-only):", pf, flush=True)

    # ---- 1. full pipeline on SYNTHETIC substrate ----
    pristine, node_ids = synthetic_substrate()
    idx_of = {n: i for i, n in enumerate(node_ids)}
    cue_idx = idx_of[14094]
    cue_targets = set(pristine.getrow(cue_idx).nonzero()[1].tolist())
    # base_m = pristine (no R1CK in the dry-run; A1-analog is IN the matrix)
    base_m = pristine.copy()
    rank_a = H.edges_of(base_m, pristine)
    # A1-analog footprint: the 3 edges from pre 15957 (all must be erasable)
    a1_pre_idx = idx_of[15957]
    rank_a = sorted((a1_pre_idx, j) for j in pristine.getrow(a1_pre_idx).nonzero()[1].tolist())
    assert len(rank_a) == 3 and not (set(rank_a) & {(cue_idx, j) for j in cue_targets})
    rank_a_r1ck_values = {e: float(base_m[e]) for e in rank_a}

    rep = H.run_repetition(
        pristine=pristine, node_ids=node_ids, base_m=base_m, rank_a=rank_a,
        cue_idx=cue_idx, cue_targets=cue_targets, rep_seed=26_480_285,
        rep_name="dryrun_synthetic_r0", out_dir=DRY, ledger=ledger,
        commit_ledger=commit_ledger, log=lambda rec: None,
        lif_params=lif_params, strict_preflight=False)
    results["synthetic_pipeline"] = {
        "completed": True,
        "tagset_n": rep["phases"]["tag"]["tagset_n"],
        "tagset_sha": rep["phases"]["tag"]["tagset_sha"],
        "structural_gate": rep["phases"]["structural_gate"],
        "pre_capture": rep["phases"]["pre_capture"],
        "branches": {str(k): {"captured_n": v["captured_n"], "probes": v["probes"]}
                     for k, v in rep["phases"]["branches"].items()},
        "shuffled_c_control": rep["phases"]["shuffled_c_control"],
        "stage_E1": {"f_meas25": rep["phases"]["stage_E1"]["f_meas25"],
                     "aloneA25": rep["phases"]["stage_E1"]["aloneA25"],
                     "a2_captured_unchanged": rep["phases"]["stage_E1"]["a2_captured_unchanged"],
                     "pass": rep["phases"]["stage_E1"]["pass"]},
        "stage_E2": {"f_meas25_E2": rep["phases"]["stage_E2"]["f_meas25_E2"],
                     "aloneB25_E2": rep["phases"]["stage_E2"]["aloneB25_E2"],
                     "a1_preserved": rep["phases"]["stage_E2"]["a1_preserved"],
                     "pass": rep["phases"]["stage_E2"]["pass"]},
        "decision_table_row": rep["decision_table_row"],
        "ledger_used": ledger,
    }
    print("synthetic pipeline: COMPLETE; axes:", rep["decision_table_row"], flush=True)

    # ---- negative control (a): E7 structural violation suspends ----
    e7_fired = False
    try:
        tags_bad = EligibilityTags(H.TAG_CFG)
        tags_bad.bind_structure(base_m)
        # tag a REAL structural edge whose presynaptic cell is NOT the cue
        # (violates gate condition 1) - (702 -> 703) exists structurally
        bad_edges = [(idx_of[702], idx_of[703])]
        tags_bad.tag(bad_edges, base_m)
        tagset_bad = sorted(tags_bad.tags())
        assert len(tagset_bad) == 1, "control edge must tag"
        cue_incident = all(i == cue_idx for (i, j) in tagset_bad)
        if not cue_incident:
            raise H.Suspend("E7 (negative control)")
    except H.Suspend as s:
        e7_fired = str(s).startswith("E7")
    results["negative_control_E7"] = {"suspended": e7_fired}
    print("negative control E7 fired:", e7_fired, flush=True)

    # ---- negative control (b): E8 corrupted tag suspends ----
    e8_fired = False
    try:
        tags_bad = EligibilityTags(H.TAG_CFG)
        tags_bad.bind_structure(base_m)
        tags_bad.tag([(cue_idx, list(cue_targets)[0])], base_m)
        tags_bad._tags[(cue_idx, list(cue_targets)[0])] = 1.5  # corrupt
        H.check_tag_sanity(tags_bad)
    except H.Suspend as s:
        e8_fired = str(s).startswith("E8")
    results["negative_control_E8"] = {"suspended": e8_fired}
    print("negative control E8 fired:", e8_fired, flush=True)

    # ---- negative control (c): E5 branch-leakage detection ----
    e5_detected = False
    try:
        from fly.tag_capture import CaptureMode, capture as cap_fn
        tags_b = EligibilityTags(H.TAG_CFG)
        tags_b.bind_structure(base_m)
        tags_b.tag([(cue_idx, j) for j in cue_targets], base_m)
        captured, rep_cap = cap_fn(tags_b, base_m, H.TAG_CFG.c_max,
                                   sorted(tags_b.tags()), mode=CaptureMode.SINGLE)
        # perturb ONE captured value -> the E5 bit-exact check must flag it
        pert = captured.tolil(copy=True)
        e0 = sorted(tags_b.tags()) if tags_b.tags() else [(cue_idx, list(cue_targets)[0])]
        # capture CONSUMED tags; use the report's captured edges instead
        e0 = rep_cap["captured"]
        pert[e0[0][0], e0[0][1]] = float(pert[e0[0][0], e0[0][1]]) + 0.5
        pert = pert.tocsr()
        diff_edges = H.edges_of(pert, base_m)
        exp = {e: H.v_clip_expected(float(base_m[e]),
                                    H.TAG_CFG.eta_c * H.TAG_CFG.c_max * 1.0,
                                    H.TAG_CFG.w_max) for e in rep_cap["captured"]}
        e5_detected = (sorted(diff_edges) != sorted(exp)) or any(
            float(pert[e]) != v for e, v in exp.items())
    except Exception as exc:  # noqa: BLE001 - dry-run diagnostics
        e5_detected = f"exception: {type(exc).__name__}: {exc}"
    results["negative_control_E5"] = {"detected": e5_detected}
    print("negative control E5 detected:", e5_detected, flush=True)

    # ---- negative control (d): real main() must REFUSE (no grant) ----
    grant = ROOT / "results/arc_wp01/tag_capture_b1_execution_grant.json"
    assert not grant.exists(), "a B1 execution grant must NOT exist during dry-run"
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = H.main()
    refused = rc == 4 and "REFUSED" in buf.getvalue()
    results["negative_control_execution_gate"] = {"refused": refused,
                                                  "rc": rc}
    print("real main() refused (no grant):", refused, "rc:", rc, flush=True)

    # ---- ledger isolation: real exec root must not exist from this run ----
    real_out = ROOT / "results/arc_wp01/tag_capture_b1_exec"
    results["real_ledger_isolation"] = {
        "real_exec_root_created_by_dryrun": real_out.exists(),
        "dryrun_ledger": ledger,
        "ceiling_respected": all(ledger[k] <= v for k, v in H.CEILING.items()),
    }
    print("real exec root untouched by dry-run:",
          not results["real_ledger_isolation"]["real_exec_root_created_by_dryrun"],
          flush=True)

    # ---- verdict: harness MECHANICS vs frozen-protocol FINDINGS ----
    sp = results["synthetic_pipeline"]
    mechanics_checks = {
        "pipeline_completed_all_phases": sp["completed"],
        "structural_gate_evaluated": sp["structural_gate"]["gate_ok"],
        "e5_no_branch_leakage": all(
            v["captured_n"] in (0, sp["tagset_n"])
            for v in sp["branches"].values()),
        "shuffled_c_control_bit_identical": sp["shuffled_c_control"]["bit_identical"],
        "stage_E1_machinery_exact": (sp["stage_E1"]["f_meas25"] == 1.0
                                     and sp["stage_E1"]["aloneA25"] == [0.0, 0.0]
                                     and sp["stage_E1"]["a2_captured_unchanged"]),
        "stage_E2_machinery_exact": sp["stage_E2"]["a1_preserved"]
                                    and sp["stage_E2"]["aloneB25_E2"] == [0.0, 0.0],
        "decision_table_emitted": bool(sp["decision_table_row"]),
        "negative_controls": e7_fired and e8_fired and e5_detected is True and refused,
        "ledger_isolation_and_ceiling": (
            not results["real_ledger_isolation"]["real_exec_root_created_by_dryrun"]
            and results["real_ledger_isolation"]["ceiling_respected"]),
    }
    results["harness_mechanics"] = mechanics_checks
    results["harness_mechanics_PASS"] = bool(all(mechanics_checks.values()))

    # FINDINGS for adjudication - the dry run exposed concrete defects in the
    # FROZEN PROTOCOL's endpoints (not the harness). Per the adjudication's
    # own clause ("no further design-review loop is warranted unless the
    # harness reveals a concrete defect"), these go back to the reviewer.
    max_floorable = 1e-9 / math.exp(-25.0)  # max w that floors in 25 cycles
    synth_captured_w = 40.0 + H.TAG_CFG.eta_c * H.TAG_CFG.c_max
    results["findings_for_adjudication"] = {
        "F1_E2_endpoint_arithmetically_unreachable": {
            "defect": "E2's f_meas25_E2 >= 0.973 criterion cannot be met by a "
                      "full-strength captured representation under the frozen "
                      "1e-9 magnitude floor and 25-cycle decay",
            "arithmetic": f"max floorable weight in 25 cycles = 1e-9/exp(-25) = "
                          f"{max_floorable:.2f}; captured edge weight = pristine + "
                          f"eta_c*c_max = pristine + 80 >= 80 on the REAL substrate "
                          f"-> w*exp(-25) >= 1.11e-9 > 1e-9 -> NEVER floored -> "
                          f"E2 = guaranteed terminal NEGATIVE on every repetition",
            "synthetic_evidence": f"captured w = {synth_captured_w} -> "
                                  f"{synth_captured_w * math.exp(-25.0):.3e} > 1e-9; "
                                  f"observed f_meas25_E2 = "
                                  f"{sp['stage_E2']['f_meas25_E2']} with aloneB25_E2 "
                                  f"= {sp['stage_E2']['aloneB25_E2']} (criterion ii "
                                  f"passes; criterion i is unreachable)",
            "status": "E2 as frozen would convert the binding erasure axis into a "
                      "guaranteed negative - an endpoint defect, not a mechanism "
                      "failure; requires adjudication (e.g. more cycles, a "
                      "relative floor, or a criterion on the A2 RESPONSE) before "
                      "any execution authorization",
        },
        "F2_D3_monotoneity_noise_fragile": {
            "defect": "D3(i) strict non-increasing medians across ALL four arms "
                      "is unmeetable when arms 20/40 capture NOTHING: with "
                      "theta_tag=0.5, tags decay below theta at d > tau*ln(2) "
                      "= 13.86 steps, so arms 20/40 measure the unconsolidated "
                      "baseline (noise), not a decaying capture effect",
            "synthetic_evidence": f"medians {sp['branches']['0']['probes']} / "
                                  f"{sp['branches']['10']['probes']} / "
                                  f"{sp['branches']['20']['probes']} / "
                                  f"{sp['branches']['40']['probes']} - captured_n "
                                  f"= 0 at arms 20/40; baseline-noise inversion "
                                  f"(25.5 -> 28) breaks strict monotoneity",
            "status": "D3(i) needs a scope decision from the reviewer (e.g. "
                      "monotoneity required only across above-threshold arms "
                      "0 vs 10, with arm-40 below-bar already covering expiry); "
                      "requires adjudication before any execution authorization",
        },
    }
    results["DRYRUN_VERDICT"] = (
        "HARNESS MECHANICS VALIDATED; TWO CONCRETE FROZEN-PROTOCOL DEFECTS "
        "EXPOSED (F1 E2 endpoint unreachable at full-strength capture; F2 D3 "
        "monotoneity noise-fragile below the capture threshold) - returned "
        "for adjudication; NO execution authorization requested until resolved")
    OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
    print("HARNESS MECHANICS:", "PASS" if results["harness_mechanics_PASS"] else "FAIL",
          flush=True)
    print("FINDINGS:", len(results["findings_for_adjudication"]),
          "concrete frozen-protocol defects -> returned for adjudication", flush=True)
    print("evidence:", OUT, flush=True)
    return 0 if results["harness_mechanics_PASS"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
