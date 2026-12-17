# ICARUS-ARC 2.0 / WP01-C — Interleaved Deficit-Triggered Replay Preregistration (REVISED v3 — FROZEN — NOT EXECUTED, PROTOCOL DEVELOPMENT ONLY)

**Research question (unchanged):** does replaying a stored acquisition trace acquire the second association (A2 = GNG491) reliably — **while preserving certified erasure** of the first (A1 = GNG521) — where Phase 7 P4's combined 8-trial acquisition succeeded in only 1–2/4 reps?

Machine-readable twin: `results/arc_wp01/replay_protocol.json`. **Dual binding:** this Markdown and the JSON are hashed separately; the manifest records both hashes plus the combined binding digest. The JSON is the controlling representation; if the two disagree, the protocol is INVALID and must be re-frozen — no execution under either representation. The **combined binding digest is the sole current protocol identity** (v1 digest `eb0b4db0…` is recorded only as superseded history).

**Protocol development only — execution requires separate authorization naming the combined binding digest.**

## 1. Design (unchanged): A1 is loaded, not replayed

- **A1 = GNG521**, loaded from the frozen checkpoint `results/phase2/taskB_r1/ckpt_l1_gng521_feed_0` — **explicitly bound: R1CK directory digest `f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd`** (sha256 over `relative_path:file_sha256` for all 30 files — `history.jsonl`, `run_state.json`, `weights_trial_0001–0030.npz` — sorted by relative path). A1 has no acquisition episodes. Its roles: present from start (Axis C bit-identity) and the erasure target (Axis B). Its 25-edge footprint identity: `43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589` (verified by P4b against R1CK at load in all four reps).
- **A2 = GNG491**, acquired via replay episodes of its own stored trace — the only replayed material.
- Scheduler: largest current deficit wins; round-robin only breaks ties; deficit + selection logged before every episode. With a single acquiring association this reduces to *repeat the episode until the bar is met or the budget is exhausted*.

## 2. Frozen A2 trace identity (Correction 1 — actual original seeds, from the phase7b launcher manifest + harness @ `0b912b6`)

The phase7b acquire stage runs `t = 1…20` with `seed = TRAIN_SEED_BASE + t` (harness line 98–99: `for t in range(1, N_ACQ_TRIALS + 1)`); the launcher injected per-rep bases (recorded in `results/phase7b/launcher_manifest.json`). v2's "seeds 0–19" was WRONG and is corrected.

**Canonical replay trace = the GNG491 rep-r0 acquisition episode** (the first successful acquisition; its footprint sha equals rep-r1's — `d27905a1…5878` — so the edge identity is rep-invariant):

| Field | Value |
|---|---|
| Association | GNG491; cue `CUE = [14094]` (phase7b `PAIRS["GNG491"]`, identical to P4b `CUE_B`) |
| Training seeds (t = 1…20) | train_base `2401583` → **2401584, 2401585, 2401586, 2401587, 2401588, 2401589, 2401590, 2401591, 2401592, 2401593, 2401594, 2401595, 2401596, 2401597, 2401598, 2401599, 2401600, 2401601, 2401602, 2401603** |
| Corroborating rep-r1 seeds | train_base `2402894` → 2402895…2402914 (same footprint identity; recorded for provenance, not replayed) |
| Original probe bases | r0: `2413298`; r1: `2409127` (recorded; the study does not re-run original probes) |
| Co-present drive | sugar: **17 bodyIds [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]**, derived from `data/processed/neuprint_snapshots/wp6c_grn_seeds.json` (sha256 `1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620`, key `sugar_R`) |
| Rates / durations | r_cue 200 Hz, r_drive 200 Hz, 1000 ms per trial (`TrialSpec`), 20 trials per episode |
| Start state | pristine substrate (as in phase7b); re-executed **on the A1-loaded substrate** in this study |
| Original outcome | acquired; `cue_alone_t20 = [72, 77]` Hz; footprint 37 edges, sha256 `d27905a168750fc47ce37b78f184e633fa2c655e3bcfa0d94b8a296e32515878` |
| Source evidence | `scripts/phase7b_harness.py` + `scripts/phase7b_launcher.py` @ `0b912b6`; `results/phase7b/launcher_manifest.json`; `results/phase7b/P1_VERDICT.json` |

**Repetition seeds (regenerated and frozen — v2 list superseded):** `random.Random(20261222)`, range 5,000,000–9,000,000, pairwise distance > 200,000 (so every probe-seed formula below is collision-free across reps); the eight values are frozen in `results/arc_wp01/replay_protocol.json` under **`rep_seeds_frozen`** (this file, not the manifest — first 4 = calibration, last 4 = validation). **Usage (exact):** a repetition seed is the *probe-seed base* for its rep —
- episode probes (after episode e ∈ 1…8): seeds `REP_SEED + 100·e + s`, s ∈ {0, 1}, ptype aloneB;
- erasure-stage probes: seeds `REP_SEED + 100,000 + 100·c + 10·p + s`, c ∈ {5, 15, 25}, p ∈ 0…3, s ∈ {0, 1};
- the 20 training trials inside every episode use the trace's own frozen seeds (2401584…2401603) — never the rep seed — so every episode is the identical stored trace.

## 3. Replay-equivalence gate (Correction 2 — bound to the R1CK-relative evidence)

The P1 37-edge footprint is **pristine-relative**; this study starts from R1CK. The expected R1CK-relative transition is therefore **not** assumed from P1 — it is bound to the **P4b B-added footprint evidence** (`results/phase7p4b/rep_r{0,1,3}/footprints.json`): when A2 was acquired on the R1CK-loaded substrate in P4b, the added-edge set relative to R1CK was **37 edges with sha256 `d27905a1…5878` — identical to the P1 pristine-relative identity, with `overlap_a_b = 0`** (disjoint from A1's 25 edges; P4b rep-r2's 38-edge `f86003df…` is the documented outlier and is NOT the comparator).

1. **Pre-replay checkpoint:** substrate loaded from R1CK, **verified by the R1CK directory digest `f93cfd24…042dd`** before episode 1 of every repetition; the R1CK-relative starting matrix is the checkpoint's final weights (`weights_trial_0030.npz` as loaded by `TrainingRun.load`).
2. **Expected state transition:** Hebbian updates (η = 1e-4, V_CLIP) only within A2's cue→1-hop eligible set; **post-episode modified-edge set relative to R1CK must equal the P4b B-added identity `d27905a1…5878` (37 edges, exact hash)** — the same identity P1 established pristine-relative and P4b re-established R1CK-relative in 3/4 reps.
3. **Comparator:** (a) modified-edge-set hash == `d27905a1…5878` (exact); (b) post-episode aloneB response ≥ 41.5 Hz (acquisition). The response *value* is reported descriptively.
4. **The check does not change state:** edge-set hash and probes are read-only (Observation-only rates, state-hash guards before/after, no RNG consumption). Failure → quarantine the episode set; one re-episode under a new label with the failed attempt permanently logged; persistent mismatch → E7 suspend + adjudicate. Legitimate consolidation (expected footprint match) and replay-equivalence failure (unexpected edge set) cannot be confused — the comparator is the recorded edge identity.

## 4. Complete workload ceiling (Correction 3 — all probes included)

| Component | Pattern (bound) | Maximum |
|---|---|---|
| Acquisition episodes | ≤ 8 per rep × 8 reps; 20 trials each | 64 episodes = **1,280 trials** |
| Episode probes (deficit + acquisition + equivalence comparator) | aloneB × 2 seeds per episode (`REP_SEED + 100e + s`) | **128 probe steps** |
| Erasure-stage probes | **P4b pattern, bound exactly:** cycles {5, 15, 25} × ptypes {aloneA, aloneB, cosA, cosB} × 2 seeds = 24/stage (seeds `REP_SEED + 100000 + 100c + 10p + s`) — the pattern that yields 192 across 8 stages | **192 probe steps** |
| Erasure decay | rank-targeted multiplicative decay τ = 1, 25 cycles/stage — **analytic, sim-independent** (validated in P3/P4b); consumes no trials | 8 stages |
| **Total** | | **1,280 trials + 320 probe steps + 8 analytic erasure stages** |

Nothing beyond this ceiling is executable under this protocol. Erasure failure remains a **terminal scientific NEGATIVE result (preserved), not an incident**; A2's 37 edges must be bit-unchanged after A1's erasure (weight-hash); A1's footprint edges hash-identical between every episode (drift = E4 suspend).

## 5. Incident classes, stopping, and analysis (unchanged from v2)

L0 (pre-build launch failure; re-run missing runs only, identical frozen inputs, failed attempt logged — an incomplete attempt is not a completed measurement); E1 (integrity → suspend); E3 (guard → suspend); E4 (bit-identity drift → suspend); E7 (replay-equivalence → quarantine + one labeled re-episode; persistent → suspend/adjudicate); inventory-completion clause; deviation rule (any deviation = incident, suspend, adjudicate, no silent corrections). Calibration determines the verdict; validation replicates (no upgrade/downgrade); MIXED stays MIXED; stop on E1/E3/E4, persistent E7, budget exhaustion, or completion. Report every rep's schedule as executed (deficits + selections logged), all responses, floors, bit-identity hashes.

**Causal-comparison boundary (unchanged):** P4's 1–2/4 is a historical baseline, not a concurrently executed control; any superiority claim is descriptive, not causal.

## 6. What this could and could not establish (unchanged)

**Could:** whether replay of the stored successful trace acquires A2 ≥ 3/4 in A1's presence; whether certified erasure survives replay-consolidated weights; whether A1 remains bit-intact under replay scheduling. **Could not:** prove causal superiority over P4; anything about FANC (closed); B1 claims (design-stage); production activation; run-007 changes. **The erasure axis is binding.**
