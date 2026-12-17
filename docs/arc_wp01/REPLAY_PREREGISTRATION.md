# ICARUS-ARC 2.0 / WP01-C — Deficit-Triggered Replayed Acquisition Preregistration (REVISED v4.1 — FROZEN — NOT EXECUTED, PROTOCOL DEVELOPMENT ONLY)

**Research question (amended per the final design clarification):** does **repeated instantiation of A2's (GNG491) acquisition protocol** — same frozen stimulus schedule, a fresh stochastic realisation per repetition — acquire A2 reliably (**≥ 3/4 of independent repetitions** reaching ≥ 41.5 Hz within the episode budget) in A1's (GNG521, loaded from frozen R1CK) presence, **while preserving certified erasure** of A1, where Phase 7 P4's combined 8-trial acquisition succeeded in only 1–2/4?

**Design clarification (binding):** the eight repetitions are **repeated instantiations of the acquisition protocol, NOT literal replay of the identical stochastic trace**. With a deterministic engine, identical start + identical training seeds would make every rep the same trajectory; this protocol therefore freezes an **independent training-seed sequence per repetition** (§2b). The stored P1 trace supplies the frozen stimulus schedule and the acquisition-provenance anchors — it is not re-executed seed-for-seed.

Machine-readable twin: `results/arc_wp01/replay_protocol.json`. **Dual binding:** this Markdown and the JSON are hashed separately; the manifest records both hashes plus the combined binding digest — **the sole current protocol identity** (v1/v2/v3 digests recorded as superseded history only). The JSON is the controlling representation; disagreement = protocol INVALID, re-freeze required, no execution under either representation.

**Protocol development only — execution requires separate authorization naming the combined binding digest.**

## 1. Determinism basis (item 1 — established from recorded evidence, no new execution)

Seeded training execution on the frozen engine **is deterministic**: identical-seed probes are bit-identical (V5 determinism criterion, verified in `docs/ICARUS_ARC02_READOUT_QUALIFICATION.md`); retention blocks are bit-identical end-of-acquisition → end-of-retention by weight-hash (12/12, `results/phase2` Task B R1); the P3 analytic fast path is bit-identical to per-cycle simulation (probe mn9 + weight hashes, `tests/test_phase7p3.py`); same-seed re-execution reproduced identical outcomes in the phase7p3 amendment record. Consequently, v3's construction (same R1CK start + same 20 training seeds in every rep) would have produced eight identical acquisition trajectories — a reproducibility check, not replication. This protocol adopts the repeated-instantiation design (item 3) so that the acquisition endpoint estimates a genuine independent-replication rate; option 2 (literal trace replay as a reproducibility check) is recorded as a possible future descriptive add-on and is out of scope here.

## 2. Frozen acquisition-protocol schedule (from the P1 trace — unchanged bindings)

| Field | Value |
|---|---|
| Association | GNG491; cue `CUE = [14094]` (phase7b `PAIRS["GNG491"]`, identical to P4b `CUE_B`) |
| Stimulus schedule | 20 trials per episode, r_cue 200 Hz + sugar drive 200 Hz, 1000 ms per trial (`TrialSpec`) |
| Sugar drive identity | **17 bodyIds [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]** from `data/processed/neuprint_snapshots/wp6c_grn_seeds.json` (sha256 `1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620`, key `sugar_R`) |
| P1 provenance anchors (recorded, not executed) | original train seeds t = 1…20 = 2401584–2401603 (train_base 2401583); rep-r1 seeds 2402895–2402914; probe bases 2413298 / 2409127; original outcome: acquired, `cue_alone_t20 = [72, 77]` Hz; footprint 37 edges sha `d27905a168750fc47ce37b78f184e633fa2c655e3bcfa0d94b8a296e32515878` |
| Start state | pristine substrate in P1; **A1-loaded substrate (R1CK) in this study** |
| Source evidence | `scripts/phase7b_harness.py` + `scripts/phase7b_launcher.py` @ `0b912b6`; `results/phase7b/launcher_manifest.json`; `results/phase7b/P1_VERDICT.json` |

**A1 = GNG521**, loaded from `results/phase2/taskB_r1/ckpt_l1_gng521_feed_0` — **bound: R1CK directory digest `f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd`** (sha256 over `relative_path:file_sha256` for all 30 files, sorted), verified before episode 1 of every repetition. A1's 25-edge footprint: `43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589`. A1 has no acquisition episodes.

## 2b. Independent per-repetition training seeds (the core v4 change)

For repetition k with seed REP_SEED_k, episode e ∈ 1…8, trial t ∈ 1…20:

**training seed = REP_SEED_k + 10,000·e + t** (max offset 80,020 < the 200,000 rep spacing — collision-free with the probe formulas below).

- The eight REP_SEED values are the **v3-frozen values, unchanged**: calibration [7071562, 8849758, 5795656, 5381767], validation [7288192, 7696537, 6611624, 8545242] (`Random(20261222)`, range 5–9 M, pairwise distance > 200,000; frozen in `results/arc_wp01/replay_protocol.json` key `rep_seeds_frozen`).
- **Episodes are fresh-seed, sequential cumulative attempts within a repetition:** episode e starts from the weight state left by episode e−1 (no rollback) and draws fresh seeds — an attempt **on an evolving substrate**, not itself an independent instantiation. **The independent unit is the repetition:** each repetition begins independently from the frozen R1CK checkpoint and is one independent instantiation of the acquisition protocol.
- **Probe seeds (unchanged):** episode probes `REP_SEED + 100·e + s` (aloneB × 2); erasure probes `REP_SEED + 100,000 + 100·c + 10·p + s` (c ∈ {5,15,25}, p ∈ 0…3, s ∈ {0,1}).
- The P1 original seed sequence (2401584–2401603) is **not executed** in this study; it remains bound as schedule provenance (§2).

**Scheduler (unchanged):** largest current deficit wins; round-robin only breaks ties; deficit + selection logged before every episode; reduces to *repeat the episode until the bar is met or the budget is exhausted* for the single acquiring association. With fresh per-episode seeds the deficit trigger now does real work: a shortfall triggers a fresh-seed cumulative attempt within the same repetition.

## 3. Trajectory-equivalence gate (redesigned for the fresh-seed regime)

The v3 exact-hash comparator (`== d27905a1…`) was valid only for literal replay and is **withdrawn**. The gate now tests the structural properties that must hold for any legitimate consolidation:

1. **Pre-episode checkpoint:** R1CK loaded and verified by directory digest before episode 1 of every repetition; cumulative state thereafter.
2. **Structural comparator:** (a) all updates confined to A2's cue→1-hop eligible set (hash-verified); (b) the modified-edge set relative to R1CK **disjoint from A1's 25-edge footprint** (`overlap = 0` — held in all four P4b reps and required for Axis C to be meaningful); (c) post-episode aloneB response ≥ 41.5 Hz (acquisition).
3. **Descriptive reporting:** the observed edge-identity hash is reported against the recorded P4b family — 37-edge `d27905a1…` (3/4 reps) and 38-edge `f86003df…` (1/4, the documented outlier). A match or mismatch is **reported, neither suspends**.
4. **Read-only checks, E7 redefined:** edge-set/probe checks consume no RNG and do not change state (Observation-only rates, state-hash guards). A structural violation — updates outside the eligible set, or any overlap with A1's footprint — is a trajectory-equivalence failure: quarantine the episode set, one re-episode under a new label with the failed attempt permanently logged; persistent → E7 suspend + adjudicate. Legitimate consolidation (structural properties hold) and equivalence failure (structural violation) cannot be confused.

## 4. Complete workload ceiling (unchanged from v3)

≤ 8 episodes/rep × 8 reps = **64 episodes = 1,280 trials** (20 each) + **128 episode probes** (aloneB × 2 per episode — also the acquisition and equivalence measurements; no extra probes) + **192 erasure probes** (P4b pattern bound exactly: cycles {5,15,25} × ptypes {aloneA, aloneB, cosA, cosB} × 2 seeds = 24/stage) + **8 analytic erasure stages** (τ = 1, 25 cycles, sim-independent — no trials consumed). **Total: 1,280 trials + 320 probe steps + 8 erasure stages.** Nothing beyond is executable.

## 5. Endpoints (v4.1 qualification of Axis A)

- **Axis A — acquisition (revised; denominator explicit):** a **repetition is successful if A2 reaches ≥ 41.5 Hz within its permitted episode budget (≤ 8 episodes)**. The calibration acquisition rate = (number of successful independent repetitions) / 4; **≥ 3/4 is the calibration verdict criterion** — explicitly comparable (descriptively) to P4's 1–2/4 across its 4 independent reps. **Validation uses the same per-repetition success definition** over its own four independent repetitions and remains separate from calibration (replicates without upgrade/downgrade). Never pooled.
- **Axis B — erasure-after-replay (binding, unchanged):** rank-targeted decay (τ = 1, L6b parameters) on A1's sha-pinned 25-edge footprint: f_floor ≥ 0.973, A1 cue-alone at its innate/zeroed criterion, **A2's modified edges bit-unchanged** (weight-hash), guard silent. **Erasure failure = terminal scientific NEGATIVE result (preserved), not an incident.** Under fresh-seed consolidation this now tests erasure against weights laid down by *different* stochastic realisations — a stronger test than literal replay would provide.
- **Axis C — bit-identity (unchanged, stronger):** A1's footprint edges hash-identical between every episode, across genuinely different acquisition trajectories; drift = E4 suspend.

## 6. Incident classes, stopping, and analysis (unchanged from v3)

L0 (pre-build launch failure; re-run missing runs only, identical frozen inputs, failed attempt logged — an incomplete attempt is not a completed measurement); E1 (integrity → suspend); E3 (guard → suspend); E4 (bit-identity drift → suspend); E7 (trajectory-equivalence structural violation → quarantine + one labeled re-episode; persistent → suspend/adjudicate); inventory-completion clause; deviation rule (any deviation = incident, suspend, adjudicate, no silent corrections). Calibration determines the verdict; validation replicates (no upgrade/downgrade); MIXED stays MIXED; stop on E1/E3/E4, persistent E7, budget exhaustion, or completion. Report every rep's schedule as executed (deficits + selections logged), all responses, observed edge-identity hashes vs the P4b family, floors, bit-identity hashes.

**Causal-comparison boundary (unchanged):** P4's 1–2/4 is a historical baseline, not a concurrently executed control; any superiority claim is descriptive, not causal.

## 7. What this could and could not establish (unchanged)

**Could:** whether repeated instantiation of the acquisition protocol acquires A2 ≥ 3/4 in A1's presence; whether certified erasure survives weights consolidated across independent realisations; whether A1 remains bit-intact under replayed-acquisition scheduling. **Could not:** prove causal superiority over P4 (descriptive only); anything about FANC (closed); B1 claims (design-stage); production activation; run-007 changes; literal-replay reproducibility of the P1 trace (out of scope, recorded as a possible future add-on). **The erasure axis is binding.**
