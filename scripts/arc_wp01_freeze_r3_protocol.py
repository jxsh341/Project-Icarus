"""Freeze Replay C/R3: dual binding, fresh seed space, label-consistent artifacts."""
import hashlib
import json
import random
from pathlib import Path

root = Path("C:/Users/user/arc-wp01-worktree")
out = root / "results/arc_wp01"

# fresh rep-seed space, disjoint from all prior programme spaces
rng = random.Random(20261223)
seeds, used = [], set()
while len(seeds) < 8:
    s = rng.randrange(20_000_000, 24_000_000)
    if s in used or any(abs(s - u) <= 200_000 for u in used):
        continue
    used.add(s)
    seeds.append(s)
rep_seeds = {"calibration": seeds[:4], "validation": seeds[4:]}
assert all(abs(a - b) > 200_000 for a in seeds for b in seeds if a != b)
print("R3 rep seeds:", rep_seeds)

md_path = root / "docs/arc_wp01/REPLAY_R3_PREREG.md"
md_sha = hashlib.sha256(md_path.read_bytes()).hexdigest()

protocol = {
  "package": "ICARUS-ARC 2.0 / Replay C/R3 - deficit-triggered replayed acquisition (FROZEN)",
  "status": "FROZEN PREREGISTRATION R3 - NOT EXECUTED (PROTOCOL DEVELOPMENT ONLY)",
  "execution_authorized": False,
  "lineage": "successor to WP01-C v4.1 (combined digest 887e843f...7033c, executed uncertified, grant SUSPENDED); R3 carries the WP01-C run's lessons as corrections; the WP01-C observations are prior evidence only",
  "research_question": "does repeated instantiation of A2's (GNG491) acquisition protocol - same frozen stimulus schedule, a fresh stochastic realisation per repetition - acquire A2 reliably (>=3/4 of independent repetitions reaching >=41.5 Hz within the episode budget) in A1's (GNG521, loaded from frozen R1CK) presence while preserving certified erasure of A1 (P4 historical: 1-2/4)",
  "purpose": "protocol-conformant certified execution of the accepted design; R3 is judged solely on its own preregistered criteria with a FRESH repetition-seed space (independent replication, not a deterministic same-seed rerun)",
  "design": "THE INDEPENDENT UNIT IS THE REPETITION: each repetition starts independently from frozen R1CK with its own training-seed sequence; episodes are fresh-seed sequential cumulative attempts (no rollback), not themselves independent instantiations; A1 LOADED (no episodes), A2 acquired via replayed-acquisition episodes",
  "r1ck_identity": {"path": "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0",
                     "directory_digest": "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd",
                     "digest_recipe": "sha256 over 'relative_path:file_sha256' for all 30 files sorted by relative path",
                     "verified_before": "episode 1 of EVERY repetition"},
  "a1_identity": {"association": "GNG521", "footprint_25_edges_sha256": "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589",
                   "episodes": "NONE (loaded, not replayed)"},
  "acquisition_schedule_frozen": {
    "association": "GNG491", "cue_body_ids": [14094],
    "trials_per_episode": 20, "r_cue_hz": 200.0, "r_drive_hz": 200.0, "duration_ms_per_trial": 1000.0,
    "sugar_drive_body_ids": [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530],
    "sugar_source": {"file": "data/processed/neuprint_snapshots/wp6c_grn_seeds.json",
                      "sha256": "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620", "key": "sugar_R"},
    "p1_provenance_anchors_not_executed": {"original_train_seeds_t1_t20": list(range(2401584, 2401604)),
        "original_outcome": "acquired; cue_alone_t20 [72,77] Hz; footprint 37 edges sha d27905a168750fc47ce37b78f184e633fa2c655e3bcfa0d94b8a296e32515878"},
    "source_evidence": {"harness": "scripts/phase7b_harness.py @ 0b912b6", "records": ["results/phase7b/launcher_manifest.json", "results/phase7b/P1_VERDICT.json"]}},
  "scheduler_frozen": "before each episode: deficit = max(0, 41.5 - latest aloneB response); largest-deficit wins, round-robin only breaks ties, deficit + selection logged before every episode; reduces to repeat-until-bar-or-budget for the single acquiring association; episode 1 always runs (deficit = 41.5)",
  "rep_seeds_frozen": rep_seeds,
  "rep_seed_space": {"generation": "random.Random(20261223), range 20,000,000-24,000,000, pairwise distance > 200,000; disjoint from every prior programme space (P7B 2.4-2.6M, phase2 80-85k, P1 5.4M, WP01-C 5-9M)",
                      "role": "rep seed = probe-seed base ONLY; episode training seeds = REP_SEED + 10000*e + t (max offset 80,020)",
                      "episode_probes": "seeds REP_SEED + 100*e + s, e=1..8, s in {0,1}, ptype aloneB (worst-case both >= 41.5 = bar met)",
                      "erasure_probes": "seeds REP_SEED + 100000 + 100c + 10p + s, c in {5,15,25}, p in 0..3, s in {0,1}"},
  "trajectory_gate_frozen_R3": {
    "orientation_verified": "(i,j) = presynaptic i -> postsynaptic j (fly/dynamics/lif.py kick delivery getrow(i); fly/training.py leg-1 observe_rate_pair(ci, tgt_idx)); ALL edge endpoints are INDICES into node_ids - bodyId sets mapped through idx_of before comparison",
    "structural_eligibility_gate_ENFORCED_per_episode_readonly": ["(1) every modified edge (vs R1CK) A2-cue-incident: i == idx_of[14094]",
                                       "(2) every modified edge's postsynaptic target j in the A2 cue's one-hop postsynaptic target set (47 cells, index space)",
                                       "(3) modified-edge set disjoint from A1's 25-edge footprint (overlap = 0)"],
    "acquisition_outcome_NOT_A_GATE": "the post-episode aloneB response (worst-case of the 2 probe seeds) belongs EXCLUSIVELY to Axis A's per-repetition success definition; a response below 41.5 Hz with clean structure (conditions 1-3 all pass) is NOT a violation and triggers nothing - the deficit stays positive and the scheduler launches the next episode, subject to the eight-episode budget; E7 is triggered by structural violations of conditions 1-3 only, NEVER by an unsuccessful acquisition episode",
    "E7": "violation of (1)-(3) -> quarantine episode set + ONE re-episode under a new label (failed attempt permanently logged); persistent -> suspend + adjudicate",
    "descriptive_reporting": "per-episode edge-identity hash reported against recorded families (P4b 37-edge d27905a1... 3/4, 38-edge f86003df... 1/4; WP01-C same two identities 8/8) - match/mismatch reported, neither suspends",
    "PRE_LAUNCH_GATE_VALIDATION_BINDING": "before ANY launch the gate code must PASS on recorded precedent artifacts: (i) P4b recorded episode states (results/phase7p4b/rep_r{0..3}/combined.npz vs R1CK), (ii) WP01-C recorded episode states (results/arc_wp01/replay_exec/*/ckpt_e1 finals vs R1CK); validation failure = NO LAUNCH, defect goes to adjudication"},
  "cumulative_accounting_BINDING": "workload accounting spans attempts: every launched attempt's episodes/trials/probes/stages count toward the ceiling whether completed or quarantined; ceiling-exceeded judged on the CUMULATIVE total; harness reads prior attempt counters from the output tree at startup and refuses to launch if the cumulative total would exceed the ceiling",
  "workload_ceiling_frozen": {
    "episodes": "<= 8 per rep x 8 reps = 64 episodes = 1280 acquisition trials (20 each)",
    "episode_probes": "aloneB x 2 seeds per episode = 128 probe steps",
    "erasure_probes": "P4b pattern bound exactly: cycles {5,15,25} x ptypes {aloneA,aloneB,cosA,cosB} x 2 seeds = 24/stage = 192 across 8 stages",
    "erasure_decay": "rank-targeted analytic decay tau=1, 25 cycles/stage, sim-independent (P3/P4b-validated); no trials consumed",
    "TOTAL_ACROSS_ALL_ATTEMPTS": "1280 trials + 320 probe steps + 8 analytic erasure stages"},
  "axes": {"A_acquisition": "per-repetition success = A2 >= 41.5 Hz (worst-case both probe seeds) within the <=8-episode budget; calibration rate = successful reps / 4, >=3/4 criterion; validation same definition, separate, replicates without upgrade/downgrade; never pooled; MIXED stays MIXED",
            "B_erasure_after_replay_BINDING": "rank-targeted decay tau=1 on A1's 25-edge footprint: f_meas25 >= 0.973, aloneA25 all exactly 0 Hz (P4b c1 recipe), A2's modified edges bit-unchanged (exact weight equality), guard silent; FAILURE = terminal scientific NEGATIVE result (preserved), not an incident; P4b innate cosugar band (75-95 Hz) recorded descriptively",
            "C_bit_identity": "A1's 25 edges bit-identical to R1CK values between every episode; drift = E4 suspend"},
  "incident_classes": {"L0": "pre-build launch failure; re-run missing runs only, identical frozen inputs, failed attempt logged; incomplete attempt != completed measurement; CUMULATIVE accounting per the binding rule",
                        "E1": "integrity/hash mismatch -> suspend", "E3": "guard/LifecycleError -> suspend",
                        "E4": "bit-identity drift -> suspend",
                        "E7": "trajectory-gate violation -> quarantine + one labeled re-episode; persistent -> suspend/adjudicate",
                        "inventory": "complete inventory before analysis; missing = re-execute missing only with disclosure; no completed measurement ever redone",
                        "deviations": "any deviation = incident, suspend, adjudicate - DISCLOSURE IS NOT AUTHORIZATION; no mid-run gate or protocol changes"},
  "stopping_and_analysis": "calibration determines verdict; validation replicates (cannot upgrade/downgrade); MIXED stays MIXED (non-aggregating); stop on E1/E3/E4, persistent E7, cumulative budget exhaustion, or completion; report every repetition's schedule as executed (deficits + selections logged), all responses, edge-identity hashes vs recorded families, floors, bit-identity hashes",
  "causal_comparison_boundary": "P4's 1-2/4 AND the WP01-C observations are historical/prior results, not concurrent controls; all superiority claims DESCRIPTIVE, never causal",
  "could_establish": ["protocol-conformant certified answer: acquisition (replayed acquisition >=3/4?)", "interference (A2 strengthening leaves A1 bit-intact?)", "erasure compatibility (A1's certified erasure leaves A2 bit-intact?)"],
  "could_not_establish": ["causal superiority over P4 (descriptive only)", "anything about FANC (closed)", "B1 claims (design-stage until this evidence exists)", "production activation", "run-007 changes"],
  "frozen_invariants": "engine eta=1e-4 V_CLIP w_max=766, guard 150k, erase machinery, readout MN9_L only, run-007 hash 384406e9 untouched, restricted I2 ACTIVE unchanged",
}
pbytes = json.dumps(protocol, indent=1, sort_keys=True).encode()
json_sha = hashlib.sha256(pbytes).hexdigest()
(out / "replay_r3_protocol.json").write_bytes(pbytes)

combined = hashlib.sha256((md_sha + json_sha).encode()).hexdigest()
man = {
  "package": "ICARUS-ARC 2.0 / Replay C/R3 preregistration",
  "combined_binding_digest": combined,
  "markdown_sha256": md_sha,
  "json_sha256": json_sha,
  "binding_rule": "the combined binding digest is the SOLE current R3 identity; BOTH representations hashed and bound; the JSON is the controlling representation; if the two disagree the protocol is INVALID and must be re-frozen - no execution under either representation",
  "status": "FROZEN R3 - NOT EXECUTED; execution requires a FRESH authorization naming the combined binding digest (the suspended WP01-C grant authorizes nothing)",
  "supersedes": ["eb0b4db0fd2cc3e8cbbf9507827a2b7439f26bfa4494b53ac190fe83a9919cd4 (WP01-C v1)",
                  "bc70bace0af66714b1355eb39b01655e152015b30e494bc27dc864b9de756af3 (v2)",
                  "c36e5cad87989e94b360c99bdc61e6b15b57dc39874574917454221bf3fa2661 (v3)",
                  "b5935b028dd88c0a523e677bbd6ce47bd8b01b8f38715957ccc3bd734e54fe59 (v4)",
                  "4e7963bff4c0446fc0e207462a32a11f323adf60a2942ea6ec5017c366606b45 (v4.1 wording)",
                  "887e843f2c3501412cb074d6c2beabb617fe18991f022838d30e490c6c57033c (v4.1 final; executed uncertified under grant 50180d0/93ad02e; grant SUSPENDED by adjudication)"],
  "protocol_doc": "docs/arc_wp01/REPLAY_R3_PREREG.md",
  "rep_seeds_location": "results/arc_wp01/replay_r3_protocol.json key 'rep_seeds_frozen'",
  "frozen": "2026-12-17",
  "r3_corrections": [
    "C1: eligibility gate defined precisely (cue-incident, one-hop target confinement, index space, verified orientation) - the WP01-C defect fixed",
    "C1b (adjudication correction): structural eligibility gate = conditions 1-3 ONLY (per-episode, enforced); the aloneB >= 41.5 acquisition criterion belongs EXCLUSIVELY to Axis A's per-repetition success definition - a below-bar episode with clean structure lets the scheduler continue within the 8-episode budget; E7 = structural violations of 1-3 only, never an unsuccessful acquisition episode",
    "C2: cumulative workload accounting across attempts (ceiling judged on the cumulative total)",
    "C3: PRE-LAUNCH GATE VALIDATION binding (gate must pass on recorded precedent artifacts before any launch)",
    "C4: fresh repetition-seed space (20261223, 20-24M) - independent replication, not a deterministic rerun",
    "C5: release designation R3 consistent across Markdown, JSON and manifest; supersedes chain complete"]}
(out / "replay_r3_manifest.json").write_text(json.dumps(man, indent=1, sort_keys=True), encoding="utf-8")
print("md_sha:", md_sha)
print("json_sha:", json_sha)
print("R3 COMBINED BINDING DIGEST:", combined)
