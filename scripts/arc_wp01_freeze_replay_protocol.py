"""Freeze ARC-WP01-C replay preregistration v4: repeated-instantiation design."""
import hashlib
import json
from pathlib import Path

root = Path("C:/Users/user/arc-wp01-worktree")
out = root / "results/arc_wp01"

md_path = root / "docs/arc_wp01/REPLAY_PREREGISTRATION.md"
md_sha = hashlib.sha256(md_path.read_bytes()).hexdigest()

protocol = {
  "package": "ICARUS-ARC 2.0 / WP01-C deficit-triggered replayed acquisition (REVISED v4.1)",
  "status": "FROZEN PREREGISTRATION v4.1 - NOT EXECUTED (PROTOCOL DEVELOPMENT ONLY)",
  "execution_authorized": False,
  "research_question": "does repeated instantiation of A2's (GNG491) acquisition protocol - same frozen stimulus schedule, a fresh stochastic realisation per repetition - acquire A2 reliably (>=3/4 of independent repetitions reaching >=41.5 Hz within the episode budget) in A1's (GNG521, loaded from frozen R1CK) presence while preserving certified erasure of A1, where P4's combined 8-trial acquisition succeeded in only 1-2/4",
  "design_clarification_BINDING": "the eight repetitions are REPEATED INSTANTIATIONS of the acquisition protocol, NOT literal replay of the identical stochastic trace; independent training-seed sequence per repetition (determinism would otherwise make all reps identical trajectories); THE INDEPENDENT UNIT IS THE REPETITION - each repetition begins independently from the frozen R1CK checkpoint and is one independent instantiation; episodes within a repetition are fresh-seed, sequential cumulative attempts on an evolving substrate, not themselves independent instantiations; the stored P1 trace supplies the frozen stimulus schedule and provenance anchors only",
  "determinism_basis_recorded": ["V5 determinism verified: identical-seed probes bit-identical (docs/ICARUS_ARC02_READOUT_QUALIFICATION.md)",
                                  "12/12 retention blocks bit-identical end-acq -> end-retention by weight-hash (results/phase2 Task B R1)",
                                  "P3 fast path bit-identical to per-cycle simulation (probe mn9 + weight hashes, tests/test_phase7p3.py)",
                                  "same-seed re-execution reproduced identical outcomes (phase7p3 amendment record)"],
  "option_selected": "item 3 (repeated instantiation); item 2 (literal trace replay as reproducibility check) recorded as possible future descriptive add-on, out of scope",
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
        "r1_train_seeds": list(range(2402895, 2402915)), "original_probe_bases": {"r0": 2413298, "r1": 2409127},
        "original_outcome": "acquired; cue_alone_t20 [72,77] Hz; footprint 37 edges sha d27905a168750fc47ce37b78f184e633fa2c655e3bcfa0d94b8a296e32515878"},
    "source_evidence": {"harness": "scripts/phase7b_harness.py @ 0b912b6", "launcher": "scripts/phase7b_launcher.py @ 0b912b6",
                         "records": ["results/phase7b/launcher_manifest.json", "results/phase7b/P1_VERDICT.json"]}},
  "rep_seeds_frozen": {"calibration": [7071562, 8849758, 5795656, 5381767], "validation": [7288192, 7696537, 6611624, 8545242]},
  "per_rep_training_seeds_BINDING": "training seed = REP_SEED + 10000*e + t (episode e in 1..8, trial t in 1..20; max offset 80,020 < 200,000 rep spacing - collision-free); episodes are fresh-seed SEQUENTIAL CUMULATIVE attempts within a repetition (episode e starts from the state left by e-1, no rollback) - attempts run on an evolving substrate and are NOT themselves independent instantiations; the REPETITION is the independent instantiation",
  "rep_seed_usage": {
    "generation": "v3-frozen values UNCHANGED (Random(20261222), range 5-9M, pairwise distance > 200,000)",
    "episode_probes": "seeds REP_SEED + 100*e + s, e=1..8, s in {0,1}, ptype aloneB",
    "erasure_probes": "seeds REP_SEED + 100000 + 100c + 10p + s, c in {5,15,25}, p in 0..3, s in {0,1}"},
  "scheduler_frozen": "before each episode: deficit = max(0, 41.5 - latest aloneB response); selection = largest current deficit, round-robin only breaks ties, deficit + selection logged before every episode; reduces to repeat-until-bar-or-budget for the single acquiring association; fresh per-episode seeds make the deficit trigger a fresh-seed cumulative attempt within the same repetition",
  "trajectory_equivalence_gate": {
    "v3_exact_hash_comparator": "WITHDRAWN (valid only for literal replay)",
    "structural_comparator": "(a) all updates confined to A2's cue->1-hop eligible set (hash-verified); (b) modified-edge set relative to R1CK DISJOINT from A1's 25-edge footprint (overlap = 0; held 4/4 in P4b; required for Axis C); (c) post-episode aloneB response >= 41.5 Hz",
    "descriptive_reporting": "observed edge-identity hash reported against the recorded P4b family: 37-edge d27905a1... (3/4 reps) and 38-edge f86003df... (1/4, documented outlier); match or mismatch REPORTED, neither suspends",
    "check_is_read_only": "edge-set/probe checks consume no RNG and do not change state (Observation-only rates, state-hash guards)",
    "E7_redefined": "structural violation (updates outside eligible set OR any overlap with A1's footprint) = trajectory-equivalence failure: quarantine episode set + ONE re-episode under a new label (failed attempt permanently logged); persistent -> suspend + adjudicate"},
  "workload_ceiling_frozen": {
    "episodes": "<= 8 per rep x 8 reps = 64 episodes = 1280 acquisition trials (20 each)",
    "episode_probes": "aloneB x 2 seeds per episode = 128 probe steps (also the acquisition + equivalence measurements; no extra)",
    "erasure_probes": "P4b pattern bound exactly: cycles {5,15,25} x ptypes {aloneA,aloneB,cosA,cosB} x 2 seeds = 24/stage = 192 across 8 stages",
    "erasure_decay": "rank-targeted multiplicative decay tau=1, 25 cycles/stage, analytic sim-independent (P3/P4b-validated); no trials consumed",
    "TOTAL": "1280 trials + 320 probe steps + 8 analytic erasure stages - nothing beyond is executable"},
  "axes": {"A_acquisition_v4_DENOMINATOR_EXPLICIT": "a repetition is SUCCESSFUL if A2 reaches >=41.5 Hz within its permitted episode budget (<=8 episodes); the calibration acquisition rate = (number of successful independent repetitions) / 4; >=3/4 is the calibration verdict criterion - descriptively comparable to P4's 1-2/4 across its 4 independent reps; VALIDATION uses the same per-repetition success definition over its own four independent repetitions and remains separate from calibration (replicates without upgrade/downgrade); never pooled",
            "B_erasure_after_replay_BINDING": "rank-targeted decay tau=1 on A1's sha-pinned 25-edge footprint: f_floor >= 0.973, A1 cue-alone at innate/zeroed criterion, A2's modified edges bit-unchanged (weight-hash), guard silent; FAILURE = terminal scientific NEGATIVE result (preserved), not an incident; under fresh-seed consolidation this tests erasure against weights from DIFFERENT stochastic realisations - stronger than literal replay",
            "C_bit_identity": "A1 footprint edges hash-identical between every episode, across genuinely different acquisition trajectories; drift = E4 suspend"},
  "incident_classes": {"L0": "pre-build launch failure; re-launch missing runs only, identical frozen inputs, failed attempt logged; incomplete attempt != completed measurement",
                        "E1": "integrity/hash mismatch -> suspend", "E3": "guard/LifecycleError -> suspend",
                        "E4": "bit-identity drift -> suspend",
                        "E7": "trajectory-equivalence structural violation -> quarantine + one labeled re-episode; persistent -> suspend/adjudicate",
                        "inventory": "complete inventory before analysis; missing = re-execute missing only with disclosure; no completed measurement ever redone",
                        "deviations": "any deviation = incident, suspend, adjudicate; no silent corrections"},
  "stopping_and_analysis": "calibration determines verdict; validation replicates (cannot upgrade/downgrade); MIXED stays MIXED (non-aggregating); stop on E1/E3/E4, persistent E7, budget exhaustion, or completion; report every rep's schedule as executed (deficits + selections logged), all responses, observed edge-identity hashes vs the P4b family, floors, bit-identity hashes",
  "causal_comparison_boundary": "P4's 1-2/4 is a HISTORICAL BASELINE, not a concurrently executed control; any superiority claim is DESCRIPTIVE, not causal - stated in every report",
  "could_establish": ["repeated instantiation (per repetition) acquires A2 in >=3/4 of independent repetitions (each reaching the bar within its episode budget)", "certified erasure survives weights consolidated across independent realisations", "A1 bit-intact under replayed-acquisition scheduling"],
  "could_not_establish": ["causal superiority over P4 (descriptive only)", "anything about FANC (closed)", "B1 claims (design-stage)", "production activation", "run-007 changes", "literal-replay reproducibility of the P1 trace (out of scope, possible future add-on)"],
  "frozen_invariants": "engine eta=1e-4 V_CLIP w_max=766, guard 150k, erase machinery, readout MN9_L only, run-007 hash 384406e9 untouched, restricted I2 ACTIVE unchanged",
}
pbytes = json.dumps(protocol, indent=1, sort_keys=True).encode()
json_sha = hashlib.sha256(pbytes).hexdigest()
(out / "replay_protocol.json").write_bytes(pbytes)

combined = hashlib.sha256((md_sha + json_sha).encode()).hexdigest()
man = {
  "package": "ARC-WP01-C replay preregistration v4.1",
  "combined_binding_digest": combined,
  "markdown_sha256": md_sha,
  "json_sha256": json_sha,
  "binding_rule": "the combined binding digest is the SOLE current protocol identity; BOTH representations hashed and bound; the JSON is the controlling representation; if the two disagree the protocol is INVALID and must be re-frozen - no execution under either representation",
  "status": "FROZEN v4.1 - NOT EXECUTED; execution requires separate authorization naming the combined binding digest",
  "supersedes": ["eb0b4db0fd2cc3e8cbbf9507827a2b7439f26bfa4494b53ac190fe83a9919cd4 (v1)",
                  "bc70bace0af66714b1355eb39b01655e152015b30e494bc27dc864b9de756af3 (v2)",
                  "c36e5cad87989e94b360c99bdc61e6b15b57dc39874574917454221bf3fa2661 (v3; superseded by the determinism/repeated-instantiation clarification - v3's identical-seed reps would have been reproducibility checks, not replication)"],
  "protocol_doc": "docs/arc_wp01/REPLAY_PREREGISTRATION.md",
  "rep_seeds_location": "results/arc_wp01/replay_protocol.json key 'rep_seeds_frozen' (v3 values unchanged)",
  "frozen": "2026-12-17",
  "clarification_applied": [
    "release-identity alignment (v4.1 across Markdown, JSON and manifest; NO scientific content changes - labels only)",
    "final wording correction (v4.1): the independent unit is the REPETITION, not the episode - episodes are fresh-seed sequential cumulative attempts on an evolving substrate; per-repetition success defined explicitly (A2 >=41.5 Hz within the episode budget; rate = successful repetitions / 4; validation same definition, separate); seeds, workload, criteria otherwise unchanged",
    "item 1 determinism: established from recorded evidence (V5 identical-seed probes bit-identical; 12/12 retention weight-hash checks; P3 fast==full bit-identity); no new execution",
    "item 3 selected: repeated instantiation - independent per-rep training seeds (REP_SEED + 10000*e + t), episodes sequential cumulative, P1 trace = schedule provenance only (not executed)",
    "trajectory-equivalence gate redesigned: structural comparator (eligible-set confinement + A1-overlap = 0 + bar); exact-hash comparator withdrawn to descriptive reporting vs the P4b family",
    "Axis A endpoint qualified: independent-replication acquisition rate, descriptively comparable to P4; erasure/bit-identity axes now stronger tests",
    "everything else preserved: R1CK digest, sugar binding, v3 rep seeds, probe formulas, workload ceiling (1280 + 320 + 8), incident classes, causal boundary"]}
(out / "replay_manifest.json").write_text(json.dumps(man, indent=1, sort_keys=True), encoding="utf-8")
print("md_sha:", md_sha)
print("json_sha:", json_sha)
print("COMBINED BINDING DIGEST:", combined)
