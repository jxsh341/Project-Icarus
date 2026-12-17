"""Freeze the ARC-WP01-C replay preregistration v2: dual binding + frozen seeds."""
import hashlib
import json
import random
from pathlib import Path

root = Path("C:/Users/user/arc-wp01-worktree")
out = root / "results/arc_wp01"

rng = random.Random(20261222)
seeds, used = [], set()
while len(seeds) < 8:
    s = rng.randrange(5_500_000, 5_510_000)
    if s in used or any(abs(s - u) <= 200 for u in used):
        continue
    used.add(s)
    seeds.append(s)
rep_seeds = {"calibration": seeds[:4], "validation": seeds[4:]}
print("frozen rep seeds:", rep_seeds)

md_path = root / "docs/arc_wp01/REPLAY_PREREGISTRATION.md"
md_sha = hashlib.sha256(md_path.read_bytes()).hexdigest()

protocol = {
  "package": "ICARUS-ARC 2.0 / WP01-C interleaved deficit-triggered replay (REVISED v2)",
  "status": "FROZEN PREREGISTRATION v2 - NOT EXECUTED (PROTOCOL DEVELOPMENT ONLY)",
  "execution_authorized": False,
  "research_question": "does replaying A2's (GNG491) stored acquisition trace acquire A2 reliably (>=3/4) in A1's (GNG521, loaded from frozen R1CK) presence while preserving certified erasure of A1, where P4's combined 8-trial acquisition succeeded in only 1-2/4",
  "design_clarification": "A1 is LOADED from results/phase2/taskB_r1/ckpt_l1_gng521_feed_0 (as P4 did) - NO acquisition episodes for A1; only A2's stored trace is replayed; scheduler therefore reduces to repeat-episode-until-bar-or-budget for the single acquiring association (general largest-deficit rule documented)",
  "scheduler_frozen": "before each episode: deficit = max(0, 41.5 - latest cue-alone response); selection = association with the LARGEST current deficit; round-robin ONLY breaks ties; deficit and selection decision LOGGED before every episode; no alternation constraint",
  "a2_trace_frozen": {
    "association": "GNG491", "cue_body_ids": [14094], "r_cue_hz": 200.0,
    "r_drive_hz": 200.0, "drive": "sugar", "trials_per_episode": 20,
    "duration_ms_per_trial": 1000.0,
    "per_trial_seeds": list(range(20)),
    "original_outcome": "acquired; cue_alone_t20 [72,77] Hz; footprint 37 edges sha d27905a1... (pinned in results/phase7b/P1_VERDICT.json)",
    "source_evidence": {"harness": "scripts/phase7b_harness.py @ 0b912b6", "verdict": "results/phase7b/P1_VERDICT.json @ 0b912b6"}},
  "a1_identity_frozen": {"association": "GNG521", "checkpoint": "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0",
                          "footprint": "25 edges, sha-pinned in Phase 6/P4 records", "episodes": "NONE (loaded, not replayed)"},
  "rep_seeds_frozen": rep_seeds,
  "episode_budget_frozen": {"episodes_per_rep_max": 8, "episodes_per_association_per_rep": "A2: 8, A1: 0",
                             "reps": 8, "max_episodes_total": 64, "max_trials_total": 1280,
                             "plus_probes": "<= 128 probe steps + 8 erasure stages (<= 25 cycles each)"},
  "replay_equivalence_gate": {
    "pre_replay_checkpoint": "study substrate loaded from R1CK, verified at run-007 pristine hash 384406e9 + R1CK state identity, before episode 1 of EVERY repetition",
    "expected_transition": "Hebbian updates (eta=1e-4, V_CLIP) ONLY within A2's cue->1-hop eligible set; post-episode modified-edge set relative to R1CK must equal A2's recorded 37-edge footprint identity (sha256 of sorted edge list = d27905a1...)",
    "comparator": "(a) modified-edge-set hash == recorded footprint hash (EXACT); (b) post-episode cue-alone response >= 41.5 Hz (acquisition); response VALUE reported descriptively (A1 presence may legitimately shift it; the 72-77 Hz original was pristine-substrate)",
    "check_is_read_only": "footprint hash + probes: Observation-only rates, state-hash guards before/after, no RNG consumption - the check does NOT change state",
    "distinction": "legitimate consolidation = expected footprint match; replay-equivalence failure = unexpected edge set - they cannot be confused because the comparator is the recorded edge identity",
    "on_failure": "quarantine episode set + ONE re-episode under a new label (failed attempt permanently logged); persistent -> E7 suspend + adjudicate"},
  "axes": {"A_acquisition": "A2 acquired (>=41.5 Hz) in >=3/4 calibration reps; A1 response reported descriptively (loaded, not acquired); never pooled",
            "B_erasure_after_replay_BINDING": "rank-targeted decay tau=1 (L6b params) on A1's sha-pinned 25-edge footprint: f_floor >= 0.973, A1 cue-alone at innate/zeroed criterion, A2's 37 edges bit-unchanged (weight-hash), guard silent; FAILURE = terminal scientific NEGATIVE result (preserved), not an incident",
            "C_bit_identity": "A1 footprint edges hash-identical between every episode; drift = E4 suspend"},
  "incident_classes": {"L0": "pre-build launch failure; re-launch missing runs only, identical frozen inputs, failed attempt logged; incomplete attempt != completed measurement",
                        "E1": "integrity/hash mismatch -> suspend", "E3": "guard/LifecycleError -> suspend",
                        "E4": "bit-identity drift -> suspend",
                        "E7": "replay-equivalence failure -> quarantine + one labeled re-episode; persistent -> suspend/adjudicate",
                        "inventory": "complete inventory before analysis; missing = re-execute missing only with disclosure; no completed measurement ever redone",
                        "deviations": "any deviation = incident, suspend, adjudicate; no silent corrections"},
  "stopping_and_analysis": "calibration determines verdict; validation replicates (cannot upgrade/downgrade); MIXED stays MIXED (non-aggregating); stop on E1/E3/E4, persistent E7, budget exhaustion, or completion; report every rep's schedule as executed (deficits + selections logged), all responses, floors, bit-identity hashes",
  "causal_comparison_boundary": "P4's 1-2/4 is a HISTORICAL BASELINE, not a concurrently executed control; this study establishes whether the replay approach meets its own criteria; any superiority claim over P4's approach is DESCRIPTIVE, not causal - stated in every report",
  "could_establish": ["replay of a stored successful trace acquires A2 >=3/4 in A1's presence", "certified erasure survives replay-consolidated weights", "A1 bit-intact under replay scheduling"],
  "could_not_establish": ["causal superiority over P4 (descriptive only)", "anything about FANC (closed)", "B1 claims (design-stage)", "production activation", "run-007 changes"],
  "frozen_invariants": "engine eta=1e-4 V_CLIP w_max=766, guard 150k, erase machinery, readout MN9_L only, run-007 hash 384406e9 untouched, restricted I2 ACTIVE unchanged",
}
pbytes = json.dumps(protocol, indent=1, sort_keys=True).encode()
json_sha = hashlib.sha256(pbytes).hexdigest()
(out / "replay_protocol.json").write_bytes(pbytes)

combined = hashlib.sha256((md_sha + json_sha).encode()).hexdigest()
man_path = out / "replay_manifest.json"
man = json.loads(man_path.read_text()) if man_path.exists() else {}
man.update({
  "package": "ARC-WP01-C replay preregistration v2",
  "markdown_sha256": md_sha,
  "json_sha256": json_sha,
  "combined_binding_digest": combined,
  "binding_rule": "BOTH representations hashed and bound; the JSON is the controlling representation; if the two disagree the protocol is INVALID and must be re-frozen - no execution under either representation",
  "status": "FROZEN v2 - NOT EXECUTED; execution requires separate authorization naming the combined binding digest",
  "supersedes": "eb0b4db0fd2cc3e8cbbf9507827a2b7439f26bfa4494b53ac190fe83a9919cd4 (v1, returned for narrow correction)",
  "protocol_doc": "docs/arc_wp01/REPLAY_PREREGISTRATION.md",
  "frozen": "2026-12-17",
  "corrections_applied": [
    "C1 scheduler: single frozen algorithm (largest deficit; round-robin only for ties; deficit+decision logged before each episode); design clarified: A1 loaded not replayed",
    "C2 trace provenance: A2 trace inputs bound NOW (cue 14094, rates 200/200, 20 trials, seeds 0-19, 1000ms; source hashes); rep seed lists generated and frozen (Random(20261222))",
    "C3 replay equivalence: pre-replay checkpoint = R1CK state at pristine hash; expected transition = A2's recorded 37-edge footprint identity; read-only check; consolidation-vs-failure distinguished by edge-identity hash",
    "C4 dual binding: md_sha + json_sha + combined digest; disagreement = invalid, re-freeze required",
    "C5 episode budget: <= 8 episodes/rep (A2 only), 8 reps, max 64 episodes = 1280 trials + <= 128 probes + 8 erasure stages"],
  "causal_comparison_boundary": "P4 = historical baseline, descriptive comparison only"})
man_path.write_text(json.dumps(man, indent=1, sort_keys=True), encoding="utf-8")
print("md_sha:", md_sha)
print("json_sha:", json_sha)
print("COMBINED BINDING DIGEST:", combined)
