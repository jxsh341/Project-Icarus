"""Freeze the B1 tag-and-capture preregistration: dual binding, fresh seed
space, implementation-identity binding, label-consistent artifacts.

LESSON APPLIED: the module sha and every digest printed here are READ FROM
TOOL OUTPUT and then recorded - never pre-typed.
"""
import hashlib
import json
import random
from pathlib import Path

root = Path("C:/Users/user/arc-wp01-worktree")
out = root / "results/arc_wp01"

# fresh rep-seed space, disjoint from every prior programme space
rng = random.Random(20261224)
seeds, used = [], set()
while len(seeds) < 8:
    s = rng.randrange(26_000_000, 30_000_000)
    if s in used or any(abs(s - u) <= 200_000 for u in used):
        continue
    used.add(s)
    seeds.append(s)
rep_seeds = {"calibration": seeds[:4], "validation": seeds[4:]}
assert all(abs(a - b) > 200_000 for a in seeds for b in seeds if a != b)
print("B1 rep seeds:", rep_seeds)

md_path = root / "docs/arc_wp01/TAG_CAPTURE_B1_PREREG.md"
md_sha = hashlib.sha256(md_path.read_bytes()).hexdigest()

module = root / "fly/tag_capture.py"
module_sha = hashlib.sha256(module.read_bytes()).hexdigest()
print("tag_capture.py sha256 (signed-off state):", module_sha)

# COMPLETE run-007 identity (adjudication correction 3): full untruncated
# sha256 over the weight_matrix_hash byte recipe + raw .npz file sha256.
# Computed HERE and printed - never pre-typed.
import numpy as np
from scipy import sparse
run007_dir = Path("C:/Users/user/fly-cognition/data/processed/neuprint_snapshots/run-007")
run007_file = run007_dir / "connectivity_matrix_signed.npz"
m = sparse.load_npz(run007_file).tocsr()
h = hashlib.sha256()
h.update(np.ascontiguousarray(m.indptr).tobytes())
h.update(np.ascontiguousarray(m.indices).tobytes())
h.update(np.ascontiguousarray(m.data).tobytes())
run007_pristine_full = h.hexdigest()
run007_file_sha = hashlib.sha256(run007_file.read_bytes()).hexdigest()
assert run007_pristine_full[:16] == "384406e9278ae0c0", run007_pristine_full
print("run007_pristine_sha256 (FULL):", run007_pristine_full)
print("run007_matrix_file_sha256:", run007_file_sha)

protocol = {
  "package": "ICARUS-ARC 2.0 / B1 synaptic tagging and capture - consolidation without re-presentation (FROZEN)",
  "status": "FROZEN PREREGISTRATION B1 - NOT EXECUTED (PROTOCOL DEVELOPMENT ONLY)",
  "execution_authorized": False,
  "lineage": "builds on the SIGNED-OFF isolated B1 implementation (commit 32936053590341a41082104e8cb9abc4ef6bf9d7, five implementation corrections, 15/15 tests); R3 (combined digest 75e528b0...3ad6b4) is CLOSED and CERTIFIED and is prior evidence only",
  "sign_off_scope_binding": "the implementation sign-off covers the software implementation ONLY, not biological validity or efficacy; this experiment is the evidence that would address those; execution requires a FRESH authorization naming the combined binding digest",
  "research_question": "can the B1 mechanism - per-synapse eligibility trace set by detected coincidence, captured later by a pathway-scoped consolidation signal C(t) - consolidate A2 (GNG491) to the >=41.5 Hz readout bar WITHOUT re-presenting the pairing episode, while satisfying specificity/isolation and preserving certified selective erasure of both associations",
  "substrate_binding": {"run007_pristine_sha256_FULL": run007_pristine_full,
                         "run007_pristine_sha256_recipe": "FULL untruncated sha256 over the weight_matrix_hash byte recipe (indptr + indices + data of the loaded pristine matrix, np.ascontiguousarray)",
                         "run007_matrix_file_sha256": run007_file_sha,
                         "run007_pristine_sha_prefix_LEGACY_ONLY": "384406e9278ae0c0 (truncated historical reference - NOT an adequate execution identity)",
                         "preflight_rule": "EXACT equality of BOTH full hashes required at execution preflight; mismatch = E1 suspend",
                         "orientation": "pre=row (verified); endpoints are node_ids INDICES; bodyId sets mapped through idx_of",
                         "boundaries": "run-007 never modified; restricted I2 ACTIVE unchanged; no production activation; no FANC work"},
  "a1_identity": {"association": "GNG521", "loaded_from": "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0",
                   "r1ck_directory_digest": "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd",
                   "footprint_25_edges_sha256": "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589",
                   "role": "erasure target (Stage E1) and bit-identity subject; receives NO tag-phase trials"},
  "a2_identity": {"association": "GNG491", "cue_body_ids": [14094], "one_hop_targets_n": 47,
                   "sugar_drive_body_ids": [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530],
                   "sugar_source": {"file": "data/processed/neuprint_snapshots/wp6c_grn_seeds.json", "sha256": "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620", "key": "sugar_R"}},
  "implementation_binding": {"module": "fly/tag_capture.py", "module_sha256": module_sha,
                              "signed_off_commit": "32936053590341a41082104e8cb9abc4ef6bf9d7",
                              "test_suite": "tests/test_tag_capture.py", "test_suite_required": "15/15 at execution start (re-run and record)",
                              "rule": "harness imports the signed-off module UNCHANGED; changed module sha = E1 suspend"},
  "mechanism_params_frozen": {"tau_tag": 20.0, "theta_tag": 0.5, "eta_c": 4.0, "c_max": 20.0, "w_max": 766.0,
                               "content_hash_note": "TagConfig content hash recorded at execution start; full-capture dw = eta_c*c_max*tag = 80.0 per tagged edge, calibrated against R3 evidence (one 20-trial episode reaches 70-80 Hz)",
                               "declared_simplification": "tags are BINARY (1.0 on any detected coincidence), not graded by coincidence count - the design spec's formulation; capture strength uniform across tagged edges",
                               "decay_step_unit": "one trial-equivalent of tag age"},
  "design": "THE INDEPENDENT UNIT IS THE REPETITION (8 reps: 4 calibration + 4 validation, each starting independently from frozen R1CK with its own seed sequence). Per repetition five phases: (1) TAG PHASE = the ONLY A2 presentation, 20 trials, plasticity application DISABLED (no Hebbian dw; coincidences recorded as tags; tag-set rule frozen: tag=1.0 on structural edges (idx_of[14094], j) whose postsynaptic j fired in >=1 tag trial); (2) pre-capture probe aloneB x2 (descriptive, NOT a gate); (3) FOUR independent capture branches from the identical post-tag state: delay arms d in {0,10,20,40} decay-steps, each = decay(d) -> capture(signal=c_max, pathway=tag set, CaptureMode.SINGLE) -> aloneB x2; fifth control branch = shuffled-C (C on a FRESH empty tag store), bit-identity check only; (4) Stage E1 erase A1 (certified pattern, tag-clearing-first) ON THE DESIGNATED ARM-0 BRANCH STATE; (5) Stage E2 erase A2's captured footprint (arm-0 branch's captured edge set) with explicit binding criteria",
  "erasure_designation_frozen": {"designated_branch": "delay-arm-0 (zero-delay) capture branch - DESIGNATED BEFORE EXECUTION per adjudication correction 1; erasure compatibility is tested on the strongest intended captured representation; arms 10/20/40 remain independent analytic siblings: measured (D2/D3) then discarded - never erased, never carried into any erasure stage",
                                   "E1_state": "the arm-0 branch's post-capture state",
                                   "E2_footprint": "EXACTLY the arm-0 branch's captured edge set (the tag set, recorded and frozen at capture time per repetition)"},
  "E2_acceptance_criteria_BINDING": {"measurement_schedule_F1_amendment": "cycles {5, 15, 28} - endpoint moved 25 -> 28 because 766*exp(-28) ~ 4.7e-10 < 1e-9 makes the physical flooring endpoint reachable across the ENTIRE permitted weight range (up to w_max=766); 25 cycles could not floor captured weights >= 80 (the full-strength capture scale: pristine + eta_c*c_max); probe COUNT unchanged (24/stage - the endpoint moved, no probe added)",
                                      "f_meas28_E2": ">= 0.973 (fraction of A2's captured edges floored after the 28-cycle decay)",
                                      "aloneB28_E2": "all exactly 0 Hz (A2's cue-alone response zeroed)",
                                      "a1_preservation": "A1's 25 edges bit-identical to their post-E1 values AND aloneA28(E2) all exactly 0 Hz",
                                      "guard": "silent",
                                      "failure_disposition": "E2 FAILURE = terminal scientific NEGATIVE result, SYMMETRIC with E1 (preserved, not an incident)",
                                      "physical_requirement_not_weakened": "the 1e-9 magnitude floor and erasure semantics are UNCHANGED",
                                      "no_invention_rule": "the harness may not invent or adjust these criteria"},
  "structural_gate_frozen": {"conditions": ["(1) every tagged edge A2-cue-incident: i == idx_of[14094]",
                                              "(2) every tagged edge's j in the A2 cue's one-hop postsynaptic target set (47 cells)",
                                              "(3) tag set disjoint from A1's 25-edge footprint"],
                              "scope": "E7, per repetition, read-only, on the TAG SET; outcome thresholds are NEVER gates - pre-capture and per-arm aloneB responses belong exclusively to the decision axes",
                              "E7": "violation -> quarantine repetition + ONE re-run under a new label with a fresh-seed retry of the tag phase only; persistent -> suspend + adjudicate"},
  "decision_axes_independent": {
    "D1_capture": "post-capture aloneB (delay arm 0, worst-case of 2 seeds) >= 41.5 Hz - consolidation without re-presentation",
    "D2_specificity_isolation": "ALL of: (i) A1's 25 edges bit-identical to R1CK after every branch; (ii) all non-tagged structural edges bit-identical after every branch; (iii) shuffled-C control branch bit-identical to the post-tag state",
    "D3_temporal_validity_F2_amendment": "BOTH of: (i) median aloneB at ARM 0 >= median at ARM 10 - measurable temporal decay while capture remains possible; (ii) arm 40 below 41.5 Hz (worst-case) - capture expired beyond the eligibility window (tags decay below theta_tag at d > tau*ln(2) ~ 13.86 steps); ARMS 20 AND 40 ARE DESCRIPTIVE ONLY and do NOT enter the monotonicity calculation - beyond the capture threshold they measure unconsolidated-baseline noise, not a decaying capture effect",
    "D4_erasure_compatibility_BINDING": "ON THE DESIGNATED ARM-0 BRANCH. Stage E1: f_meas25 >= 0.973 AND aloneA25 all exactly 0 Hz AND A2's captured edges bit-unchanged through A1's decay AND guard silent; FAILURE = terminal scientific NEGATIVE result (preserved), not an incident. Stage E2 (same binding status, explicit criteria key E2_acceptance_criteria_BINDING, F1-amended schedule cycles {5,15,28}): f_meas28_E2 >= 0.973, aloneB28(E2) = 0 Hz, A1 bit-identical to post-E1 and aloneA28(E2) = 0 Hz; E2 FAILURE = terminal scientific NEGATIVE result, symmetric with E1",
    "per_axis_verdict": ">= 3/4 calibration repetitions pass; validation same definition, separate, replicates without upgrade/downgrade; never pooled; MIXED stays MIXED",
    "reachability_rule_BINDING": "harness emits the per-repetition D1xD2xD3xD4 joint table (16 cells) and runs a reachability pass; an arithmetically unreachable cell = broken pipeline = incident class E9, NOT a hypothesis outcome"},
  "seed_space_frozen": {"generation": "random.Random(20261224), range 26,000,000-30,000,000, pairwise distance > 200,000; disjoint from R3 (20-24M), WP01-C (5-9M), P1 (5.4M), P7B (2.4-2.6M), phase2 (80-85k)",
                          "rep_seeds_frozen": rep_seeds,
                          "usage": "training seeds = REP_SEED + t (t=1..20); pre-capture probes REP_SEED + 1000 + s; branch probes REP_SEED + 2000 + 100*arm + s (arm 0..3); erasure probes REP_SEED + 100000 + 100c + 10p + s (p 0..3, s in {0,1}) with c DISTINCT PER STAGE: Stage E1 c in {5,15,25}; Stage E2 c in {5,15,28} (F1 amendment - final endpoint 28); max offset < 200,000 (E2 c=28 -> 102,831, collision-free)"},
  "workload_ceiling_frozen": {"per_repetition": "20 tag trials + 2 pre-capture probes + 8 capture-branch probes (4 arms x 2) + 48 erasure probes (2 stages x 24) = 20 trials + 58 probes + 2 erasure stages",
                                "TOTAL_ACROSS_ALL_ATTEMPTS": "<= 160 trials, <= 464 probe steps, <= 16 analytic erasure stages (completed and quarantined alike)",
                                "cumulative_accounting_BINDING": "harness maintains a cumulative ledger (results/arc_wp01/tag_capture_b1_exec/b1_accounting.json), reads prior attempts' counters at startup, refuses to launch if cumulative would exceed the ceiling",
                                "output_root": "results/arc_wp01/tag_capture_b1_exec/ (ISOLATED - the R3 and WP01-C evidence directories are never written)"},
  "incident_classes": {
    "L0_launch_failure": "re-execute ONLY missing repetitions with identical frozen seed and inputs; failed attempt permanently logged; an incomplete attempt is NOT a completed measurement and re-executing it is NOT 're-running a completed measurement'; a re-executed repetition is accepted WITH a replay check (bit-identity of tag set and pre-capture state vs the failed attempt's partial logs where they exist); 'no re-runs' suspended explicitly for this purpose and nothing else; cumulative accounting binding",
    "E1": "integrity mismatch (R1CK digest, A1 footprint sha, module sha vs implementation_binding, TagConfig content hash, run-007 hash, sugar-list sha) -> suspend",
    "E3": "guard/LifecycleError (150,000 spikes/trial) -> suspend",
    "E4": "A1 bit-identity drift at any check -> suspend",
    "E5_branch_leakage": "branches not independent (each branch's dw set must equal exactly its own arm's predicted updates) -> suspend",
    "E7": "structural gate violation -> quarantine + one labeled re-run (tag phase only, fresh seed); persistent -> suspend/adjudicate",
    "E8_tag_state_corruption": "tag value outside [0,1], structure-hash mismatch, or tag on a non-structural edge -> suspend",
    "E9_decision_table_unreachability": "arithmetically unreachable cell in the joint decision table = broken pipeline -> suspend",
    "inventory": "complete per-repetition artifact set (tag-set record, pre-capture responses, four branch records, E1/E2 stage records, decision-table row) before analysis; missing = re-execute missing only with disclosure",
    "deviations": "any deviation = incident, suspend, adjudicate - DISCLOSURE IS NOT AUTHORIZATION; no mid-run gate or protocol changes"},
  "stopping_and_analysis": "stop on E1/E3/E4/E5/E8/E9, persistent E7, cumulative budget exhaustion, or completion; report every repetition's phases as executed (tag sets, branch dw predictions vs actuals, all responses), decision tables, and the reachability pass",
  "causal_comparison_boundary": "R3's certified result is prior evidence, not a concurrent control; all B1-vs-replay comparisons DESCRIPTIVE, never causal; B1 claims judged solely on this preregistration's criteria",
  "could_establish": ["consolidation to the bar without re-presentation (D1)", "pathway specificity and association isolation (D2)", "the defined temporal-validity rule (D3)", "erasure compatibility of the captured representation, both directions (D4)"],
  "could_not_establish": ["biological validity beyond the tested substrate and regime", "causal superiority over replay-based consolidation (descriptive only)", "anything about FANC (closed)", "production readiness", "changes to run-007 or I2"],
  "binding_axis_note": "D4 is BINDING: a mechanism that consolidates but cannot be selectively erased has not demonstrated the target architecture - it would have replaced one consolidation pathology with a worse one",
  "frozen_invariants": "engine eta=1e-4 V_CLIP w_max=766, guard 150k, erase machinery, readout MN9_L only, run-007 hash 384406e9 untouched, restricted I2 ACTIVE unchanged"}
pbytes = json.dumps(protocol, indent=1, sort_keys=True).encode()
json_sha = hashlib.sha256(pbytes).hexdigest()
(out / "tag_capture_b1_protocol.json").write_bytes(pbytes)

combined = hashlib.sha256((md_sha + json_sha).encode()).hexdigest()
man = {
  "package": "ICARUS-ARC 2.0 / B1 tag-and-capture preregistration",
  "combined_binding_digest": combined,
  "markdown_sha256": md_sha,
  "json_sha256": json_sha,
  "binding_rule": "the combined binding digest is the SOLE current B1 identity; BOTH representations hashed and bound; the JSON is the controlling representation; if the two disagree the protocol is INVALID and must be re-frozen - no execution under either representation",
  "status": "FROZEN B1 SUCCESSOR-3 - NOT EXECUTED; execution requires a FRESH authorization naming THIS combined binding digest (the implementation sign-off and harness-construction authorization authorize no experiment)",
  "protocol_doc": "docs/arc_wp01/TAG_CAPTURE_B1_PREREG.md",
  "implementation_binding_location": "results/arc_wp01/tag_capture_b1_protocol.json key 'implementation_binding'",
  "rep_seeds_location": "results/arc_wp01/tag_capture_b1_protocol.json key 'rep_seeds_frozen'",
  "supersedes": ["2390430a79dc14a0149f897b3a2b4d1a2d06ce0ac09ce2b2a4dc917fa5caf1b2 (B1 prereg v1; CONDITIONALLY ACCEPTED - three adjudication corrections applied)",
                  "d0cdc456c0c3864eef2690310ad6a54459a735979b7afc7fd99c571f5875f0e9 (B1 prereg successor-1, ACCEPTED FINAL; superseded by the F1/F2 defect amendments)",
                  "44fe5e91773493d4ebe1d649efed6c31778f83d56976f344e31479226912a0de (B1 prereg successor-2, CONDITIONALLY ACCEPTED; superseded by the seed-usage consistency correction + harness execution-readiness corrections)"],
  "adjudication_corrections_applied": [
    "C1: erasure branch DESIGNATED BEFORE EXECUTION - Stages E1/E2 operate on the delay-arm-0 (zero-delay) branch's post-capture state; arms 10/20/40 remain independent analytic siblings, never erased",
    "C2: E2 explicit binding acceptance criteria (f_meas28_E2 >= 0.973, aloneB28(E2) = 0 Hz, A1 bit-identical to post-E1 + aloneA28(E2) = 0 Hz, guard silent; E2 failure = terminal scientific NEGATIVE, symmetric with E1; no-invention rule)",
    "C3: COMPLETE run-007 identity - full untruncated pristine sha256 (weight_matrix_hash recipe) + raw .npz file sha256, exact equality of BOTH at preflight; the truncated prefix 384406e9... demoted to legacy reference",
    "F1 (dry-run defect, amendment APPROVED): E2 measurement schedule {5,15,25} -> {5,15,28} - 766*exp(-28) ~ 4.7e-10 < 1e-9 makes the flooring endpoint reachable across the entire permitted weight range; criteria renamed f_meas28_E2/aloneB28/aloneA28; physical erasure requirement NOT weakened; probe COUNT unchanged",
    "F2 (dry-run defect, amendment APPROVED): D3 monotoneity restricted to arm-0 vs arm-10 (measurable decay while capture is possible); arm-40 below-bar retained as expiry criterion; arms 20/40 descriptive only (below-threshold baseline noise, not decay evidence)",
    "F3 (successor-2 review): seed_space_frozen.usage corrected - E1 c in {5,15,25} distinguished from E2 c in {5,15,28} in the CONTROLLING JSON",
    "Harness corrections (execution-readiness): execution path CONNECTED to main() (grant-gated, L0 quarantine, VERDICT.json); probe-level durable accounting (each probe counted and committed BEFORE launch)",
    "Harness corrections (execution-readiness review): CRYPTOGRAPHIC grant verification (ssh-keygen -Y signature over the canonical grant body against the PINNED approver public key - a status string is never accepted as authorization); CONCURRENCY-SAFE accounting (exclusive ExecutionLock with PID liveness + stale-lock steal logging; second live invocation REFUSES; atomic ledger writes via temp+os.replace); seed-usage consistency (this correction F3)"],
  "frozen": "2026-12-18",
  "design_sources": ["docs/arc_wp01/TAG_AND_CAPTURE_DESIGN.md (formulation B1)", "signed-off implementation commit 32936053590341a41082104e8cb9abc4ef6bf9d7"]}
(out / "tag_capture_b1_manifest.json").write_text(json.dumps(man, indent=1, sort_keys=True), encoding="utf-8")
print("md_sha:", md_sha)
print("json_sha:", json_sha)
print("B1 COMBINED BINDING DIGEST:", combined)
