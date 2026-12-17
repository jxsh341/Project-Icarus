"""Freeze ARC-WP01-C replay preregistration v3: 4 corrections, dual binding, clean manifest."""
import hashlib
import json
import random
from pathlib import Path

root = Path("C:/Users/user/arc-wp01-worktree")
out = root / "results/arc_wp01"

# regenerate rep seeds: spacing > 200,000 so all probe formulas are collision-free
rng = random.Random(20261222)
seeds, used = [], set()
while len(seeds) < 8:
    s = rng.randrange(5_000_000, 9_000_000)
    if s in used or any(abs(s - u) <= 200_000 for u in used):
        continue
    used.add(s)
    seeds.append(s)
rep_seeds = {"calibration": seeds[:4], "validation": seeds[4:]}
print("v3 rep seeds:", rep_seeds)

md_path = root / "docs/arc_wp01/REPLAY_PREREGISTRATION.md"
md_sha = hashlib.sha256(md_path.read_bytes()).hexdigest()

protocol = {
  "package": "ICARUS-ARC 2.0 / WP01-C interleaved deficit-triggered replay (REVISED v3)",
  "status": "FROZEN PREREGISTRATION v3 - NOT EXECUTED (PROTOCOL DEVELOPMENT ONLY)",
  "execution_authorized": False,
  "research_question": "does replaying A2's (GNG491) stored acquisition trace acquire A2 reliably (>=3/4) in A1's (GNG521, loaded from frozen R1CK) presence while preserving certified erasure of A1, where P4's combined 8-trial acquisition succeeded in only 1-2/4",
  "design": "A1 LOADED from frozen R1CK (no acquisition episodes for A1); only A2's stored trace is replayed; scheduler = largest current deficit wins, round-robin only breaks ties, deficit+selection logged before every episode (reduces to repeat-until-bar-or-budget for the single acquiring association)",
  "r1ck_identity": {"path": "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0",
                     "directory_digest": "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd",
                     "digest_recipe": "sha256 over 'relative_path:file_sha256' for all 30 files sorted by relative path (history.jsonl, run_state.json, weights_trial_0001-0030.npz)",
                     "verified_before": "episode 1 of EVERY repetition"},
  "a1_identity": {"association": "GNG521", "footprint_25_edges_sha256": "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589",
                   "episodes": "NONE (loaded, not replayed)"},
  "a2_trace_frozen": {
    "association": "GNG491", "cue_body_ids": [14094],
    "canonical_trace": "phase7b GNG491 rep-r0 acquisition episode (launcher_manifest.json; footprint sha == rep-r1's, rep-invariant identity)",
    "training_seeds_t1_t20": [2401584, 2401585, 2401586, 2401587, 2401588, 2401589, 2401590, 2401591, 2401592, 2401593, 2401594, 2401595, 2401596, 2401597, 2401598, 2401599, 2401600, 2401601, 2401602, 2401603],
    "train_base_r0": 2401583, "train_base_r1": 2402894, "r1_seeds_note": "2402895-2402914 (corroborating; not replayed)",
    "original_probe_bases": {"r0": 2413298, "r1": 2409127},
    "sugar_drive_body_ids": [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530],
    "sugar_source": {"file": "data/processed/neuprint_snapshots/wp6c_grn_seeds.json",
                      "sha256": "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620", "key": "sugar_R"},
    "r_cue_hz": 200.0, "r_drive_hz": 200.0, "duration_ms_per_trial": 1000.0, "trials_per_episode": 20,
    "original_outcome": "acquired; cue_alone_t20 [72,77] Hz; footprint 37 edges sha d27905a168750fc47ce37b78f184e633fa2c655e3bcfa0d94b8a296e32515878",
    "source_evidence": {"harness": "scripts/phase7b_harness.py @ 0b912b6 (t=1..20, seed=TRAIN_SEED_BASE+t)",
                         "launcher": "scripts/phase7b_launcher.py @ 0b912b6",
                         "records": ["results/phase7b/launcher_manifest.json", "results/phase7b/P1_VERDICT.json"]}},
  "rep_seeds_frozen": rep_seeds,
  "rep_seed_usage": {
    "generation": "random.Random(20261222), range 5,000,000-9,000,000, pairwise distance > 200,000 (v2 list superseded)",
    "role": "rep seed = probe-seed base ONLY; episode training trials use the trace's own frozen seeds 2401584-2401603 (never the rep seed)",
    "episode_probes": "seeds REP_SEED + 100*e + s, e=1..8, s in {0,1}, ptype aloneB",
    "erasure_probes": "seeds REP_SEED + 100000 + 100c + 10p + s, c in {5,15,25}, p in 0..3, s in {0,1}"},
  "replay_equivalence_gate": {
    "r1ck_relative_comparator_bound": "P4b B-added footprint evidence (results/phase7p4b/rep_r{0,1,3}/footprints.json): A2 acquired on the R1CK-loaded substrate added 37 edges relative to R1CK with sha256 d27905a1...5878 - IDENTICAL to the P1 pristine-relative identity, overlap_a_b = 0; P4b rep-r2 (38 edges, f86003df...) is the documented outlier and NOT the comparator",
    "pre_replay_checkpoint": "R1CK loaded and verified by directory digest f93cfd24...042dd before episode 1 of every repetition; starting matrix = checkpoint final weights",
    "expected_transition": "Hebbian updates (eta=1e-4, V_CLIP) only within A2's cue->1-hop eligible set; post-episode modified-edge set relative to R1CK must equal d27905a1...5878 (37 edges, exact hash)",
    "comparator": "(a) modified-edge-set hash == d27905a1...5878 (exact); (b) post-episode aloneB response >= 41.5 Hz; response VALUE reported descriptively",
    "check_is_read_only": "edge-set hash + probes: Observation-only rates, state-hash guards, no RNG consumption",
    "on_failure": "quarantine episode set + ONE re-episode under a new label (failed attempt permanently logged); persistent -> E7 suspend + adjudicate"},
  "workload_ceiling_frozen": {
    "episodes": "<= 8 per rep x 8 reps = 64 episodes = 1280 acquisition trials (20 trials each)",
    "episode_probes": "aloneB x 2 seeds per episode = 128 probe steps (deficit + acquisition + equivalence comparator (b); no extra probes)",
    "erasure_probes": "P4b pattern bound exactly: cycles {5,15,25} x ptypes {aloneA,aloneB,cosA,cosB} x 2 seeds = 24/stage = 192 across 8 stages",
    "erasure_decay": "rank-targeted multiplicative decay tau=1, 25 cycles/stage, analytic sim-independent (P3/P4b-validated); no trials consumed",
    "TOTAL": "1280 trials + 320 probe steps + 8 analytic erasure stages - nothing beyond is executable"},
  "axes": {"A_acquisition": "A2 acquired (>=41.5 Hz) in >=3/4 calibration reps; A1 response reported descriptively (loaded, not acquired); never pooled",
            "B_erasure_after_replay_BINDING": "rank-targeted decay tau=1 on A1's sha-pinned 25-edge footprint: f_floor >= 0.973, A1 cue-alone at innate/zeroed criterion, A2's 37 edges bit-unchanged (weight-hash), guard silent; FAILURE = terminal scientific NEGATIVE result (preserved), not an incident",
            "C_bit_identity": "A1 footprint edges hash-identical between every episode; drift = E4 suspend"},
  "incident_classes": {"L0": "pre-build launch failure; re-launch missing runs only, identical frozen inputs, failed attempt logged; incomplete attempt != completed measurement",
                        "E1": "integrity/hash mismatch -> suspend", "E3": "guard/LifecycleError -> suspend",
                        "E4": "bit-identity drift -> suspend",
                        "E7": "replay-equivalence failure -> quarantine + one labeled re-episode; persistent -> suspend/adjudicate",
                        "inventory": "complete inventory before analysis; missing = re-execute missing only with disclosure; no completed measurement ever redone",
                        "deviations": "any deviation = incident, suspend, adjudicate; no silent corrections"},
  "stopping_and_analysis": "calibration determines verdict; validation replicates (cannot upgrade/downgrade); MIXED stays MIXED (non-aggregating); stop on E1/E3/E4, persistent E7, budget exhaustion, or completion; report every rep's schedule as executed (deficits + selections logged), all responses, floors, bit-identity hashes",
  "causal_comparison_boundary": "P4's 1-2/4 is a HISTORICAL BASELINE, not a concurrently executed control; any superiority claim is DESCRIPTIVE, not causal - stated in every report",
  "could_establish": ["replay of the stored successful trace acquires A2 >=3/4 in A1's presence", "certified erasure survives replay-consolidated weights", "A1 bit-intact under replay scheduling"],
  "could_not_establish": ["causal superiority over P4 (descriptive only)", "anything about FANC (closed)", "B1 claims (design-stage)", "production activation", "run-007 changes"],
  "frozen_invariants": "engine eta=1e-4 V_CLIP w_max=766, guard 150k, erase machinery, readout MN9_L only, run-007 hash 384406e9 untouched, restricted I2 ACTIVE unchanged",
}
pbytes = json.dumps(protocol, indent=1, sort_keys=True).encode()
json_sha = hashlib.sha256(pbytes).hexdigest()
(out / "replay_protocol.json").write_bytes(pbytes)

combined = hashlib.sha256((md_sha + json_sha).encode()).hexdigest()
man = {
  "package": "ARC-WP01-C replay preregistration v3",
  "combined_binding_digest": combined,
  "markdown_sha256": md_sha,
  "json_sha256": json_sha,
  "binding_rule": "the combined binding digest is the SOLE current protocol identity; BOTH representations hashed and bound; the JSON is the controlling representation; if the two disagree the protocol is INVALID and must be re-frozen - no execution under either representation",
  "status": "FROZEN v3 - NOT EXECUTED; execution requires separate authorization naming the combined binding digest",
  "supersedes": ["eb0b4db0fd2cc3e8cbbf9507827a2b7439f26bfa4494b53ac190fe83a9919cd4 (v1, returned for narrow correction)",
                  "bc70bace0af66714b1355eb39b01655e152015b30e494bc27dc864b9de756af3 (v2, returned for 4 final corrections; v2 legacy protocol_sha256 field REMOVED from this manifest - v1/v2 digests recorded here as superseded history only)"],
  "protocol_doc": "docs/arc_wp01/REPLAY_PREREGISTRATION.md",
  "rep_seeds_location": "results/arc_wp01/replay_protocol.json key 'rep_seeds_frozen' (NOT in this manifest)",
  "frozen": "2026-12-17",
  "corrections_applied": [
    "C1: A2 trace provenance corrected - actual phase7b seeds (t=1..20, train_base 2401583 -> 2401584..2401603; v2's 0-19 was wrong); rep-seed usage bound exactly (probe-seed base only; training trials use trace's own seeds); sugar drive bound by 17 bodyIds + source sha 1131c0a5...",
    "C2: replay equivalence bound to the R1CK-relative P4b B-added evidence (37 edges, d27905a1..., overlap_a_b=0, reps r0/r1/r3); R1CK checkpoint identity explicitly bound (directory digest f93cfd24...)",
    "C3: complete workload ceiling - 1280 trials + 128 episode probes + 192 erasure probes (P4b pattern: 24/stage x 8) = 320 probes + 8 analytic erasure stages",
    "C4: legacy v1 protocol_sha256 field REMOVED from manifest; combined binding digest is the sole current identity; rep-seed storage location documented (protocol JSON 'rep_seeds_frozen')"]}
(out / "replay_manifest.json").write_text(json.dumps(man, indent=1, sort_keys=True), encoding="utf-8")
print("md_sha:", md_sha)
print("json_sha:", json_sha)
print("COMBINED BINDING DIGEST:", combined)
