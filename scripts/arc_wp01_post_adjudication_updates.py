"""Post-adjudication updates: cumulative accounting correction + grant status.

Per the reviewer's disposition:
- results preserved; NOT certified as protocol-conformant v4.1
- no retrospective ratification of the demotion
- no further execution under the existing grant
- cumulative workload accounting corrected (attempt-1 episodes/trials included)
- eligibility audit results recorded (evidence-only, no substrate execution)
"""
import hashlib
import json
from pathlib import Path

root = Path("C:/Users/user/arc-wp01-worktree")
out = root / "results/arc_wp01"

# 1. grant -> SUSPENDED / no further execution under existing grant
gp = out / "execution_grant.json"
g = json.loads(gp.read_text())
g["status"] = "SUSPENDED - ADJUDICATION 2026-12-17: gate demotion rejected; results preserved as positive observations, NOT certified as protocol-conformant v4.1; no further execution under this grant"
g["adjudication_record"] = {
    "verdict": "eligible-set demotion REJECTED; execution departed from authorization (resume before adjudication)",
    "reviewer_errors_identified_in_agent_diagnostic": [
        "wrong cue: diagnostic used A1's cueA [15957, 16327] instead of A2's frozen [14094]",
        "wrong edge set: tested A1's footprint instead of A2's new modifications relative to R1CK",
        "(audit addendum) unit error: bodyId-space eligible sets compared against index-space edge endpoints"],
    "corrective_sequence_now_completed": ["failed attempt preserved", "execution suspended",
                                           "eligibility diagnosed evidence-only with correct A2 cue/edges/orientation",
                                           "evidence returned for adjudication"],
    "results_status": "positive observations under the executed harness; not a certified v4.1 confirmatory result",
    "cumulative_workload_accounting": {"episodes": 10, "acquisition_trials": 200,
                                        "probe_steps": 208, "analytic_erasure_stages": 8,
                                        "note": "attempt-1: 2 episodes / 40 trials (E7 suspension, quarantined); attempt-2: 8 episodes / 160 trials / 208 probes / 8 stages; ceiling not exceeded (64/1280/320/8)"},
    "eligibility_audit": "results/arc_wp01/eligibility_audit.json - frozen clause PASSES 8/8 under the correct calculation (A2 cue-incident edges within the cue's 47 one-hop postsynaptic targets; A1 overlap 0; orientation pre=row verified from lif.py/training.py)"}
gp.write_text(json.dumps(g, indent=1), encoding="utf-8")
print("grant status:", g["status"])

# 2. accounting correction artifact
acc = {"artifact": "WP01-C cumulative workload accounting (corrected per adjudication)",
       "attempt_1": {"status": "SUSPENDED (E7 persistent, harness gate defect) - quarantined, preserved",
                      "episodes": 2, "acquisition_trials": 40, "probe_steps": 0,
                      "erasure_stages": 0, "evidence": "quarantine/quarantine_attempt1_calibration_r0/rep.jsonl"},
       "attempt_2": {"status": "COMPLETED (exit 0)", "episodes": 8, "acquisition_trials": 160,
                      "probe_steps": 208, "erasure_stages": 8},
       "cumulative": {"episodes": 10, "acquisition_trials": 200, "probe_steps": 208,
                       "analytic_erasure_stages": 8},
       "authorized_ceiling": {"episodes": 64, "acquisition_trials": 1280, "probe_steps": 320,
                               "analytic_erasure_stages": 8},
       "ceiling_exceeded": False,
       "correction": "VERDICT.json counters (8/160/208/8) count the completed attempt only; cumulative totals include the quarantined attempt-1 episodes/trials as adjudication requires"}
(out / "cumulative_accounting.json").write_text(json.dumps(acc, indent=1), encoding="utf-8")
print("accounting artifact written")

# 3. audit summary for the reply
a = json.loads((out / "eligibility_audit.json").read_text())
print("\naudit summary:")
print("  orientation:", a["orientation"])
print("  unit_error_found:", a["unit_error_found"][:120], "...")
print("  all_reps_pass:", a["all_reps_pass"])
for rep, r in a["reps"].items():
    print(f"  {rep}: {r['cue_to_1hop_confined']}/{r['n_modified']} confined; pre cell(s)={r['distinct_pre_cells']}; a1_overlap={r['a1_overlap']}")
