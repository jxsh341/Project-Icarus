# ICARUS-ARC-01 Gate 1 — Real-Substrate I2 Replication Package (FROZEN PROTOCOL — NOT EXECUTED)

**Scope authorized:** package preparation only. Execution, substrate modification, and production integration are NOT authorized. **Treatment is consolidation-only (I2): no homeostasis anywhere in this package** (g ≡ 1, so w_eff = w and retrieval dynamics are untouched).

Machine-readable twin: `results/ica_arc/gate1_protocol.json`; digest in `gate1_manifest.json`.

## 1. Substrate and conditions

- Substrate: run-007 (`FlySubstrate.from_snapshot()`), pristine weight hash `384406e9278ae0c0` pinned. Frozen L1 (`V_CLIP`, cue→1-hop, eta=1e-4, w_max=766), frozen guard (150,000 spikes/trial), frozen MN9_L threshold 41.5 Hz. None are modified.
- Conditions (paired by seed): **I0** = Arc disabled (baseline); **I2** = `ArcConfig(enable_consolidation=True, enable_homeostasis=False, persistent_C=True)`.
- Cue A = GNG521 [15957, 16327]; cue B = GNG491 [14094]; wrong cue = GNG557 [12595] (never acquired); sugar drive = sugar_R 17 bodies. Cue rate 200 Hz, trials 1000 ms, 20 acquisition trials — the characterized regime (ICA-M1-1/P2).

## 2. Arc attachment (consolidation only)

Per acquisition trial, Arc consumes the measured per-trial rates: induction for cue neurons, eligibility over the cue→1-hop eligible pairs, consolidation C per footprint edge, M bookkeeping relative to pristine. Attenuation of opposite-signed Hebbian updates uses the stock `HebbianRule` path (factor scales the pre-rate). **Protection enters only through decay/interference pressure** (analytic, per §3): applied decay = base_rate × (1 − κ), κ = kappa_max·C where M ≠ 0 and C > C_thresh, else 0. Homeostasis is disabled, so nothing else about the simulation changes.

## 3. Experiments (paired I0 vs I2)

### B — Retention under decay interruption
1. Acquire A (20 trials, real LIF).
2. Post-acquisition probe: `present_cue(A)` → R_post.
3. **30 analytic blank-decay steps** (no LIF simulation, per the P3 analytic-decay convention): Arc state decay + footprint decay λ = 0.05 × (1 − κ) per step on the 25-edge footprint only.
4. Retrieval probe: `present_cue(A)` → R_after_blanks.
Primary endpoint: **R_after_blanks, paired I2−I0.** Secondary: footprint weight-retention fraction, R_post, non-footprint weight hash (must be unchanged apart from footprint decay), Arc C/κ summaries.

### C — Interference resistance
1. Acquire A (20 trials). 2. Acquire B (20 trials, real LIF) while A's footprint receives interference pressure λ_int = 0.1 × (1 − κ) per B-trial (analytic).
3. Probes: `present_cue(A)` → R_A_after_B (primary, paired I2−I0); `present_cue(B)` → R_B (binding control: **R_B ≥ I0 R_B − 5 Hz**, otherwise "retention" is refusal to learn and is reported as such); `present_cue(GNG557)` → wrong-cue control (must be < 41.5 Hz in every condition).

## 4. Analysis plan

- n = **8 paired repetitions** (same seed → same acquisition seeds in both conditions). Power note: n=8 paired detects d_z ≈ 1.1 at 80 % power; smaller effects reported as INCONCLUSIVE, not null.
- Primary contrasts (2): B R_after_blanks and C R_A_after_B, paired I2−I0, **BCa 95 % CI (10,000 resamples, seed pinned)** + Cohen's d_z; **Holm–Bonferroni across the 2 primary endpoints**, family α = 0.05. Secondary endpoints unadjusted/exploratory.
- Verdicts non-aggregating per experiment: POSITIVE / NEGATIVE / INCONCLUSIVE. No post-hoc tuning, no selective seed exclusion, no aggregation hiding contradictory outcomes.

## 5. Execution design and integrity gates

- **Seeds:** `random.Random(20261211)`, range 4_100_000–4_110_000, asserted disjoint from ALL prior spaces (≤ 3.53M incl. WP4-G1, and Phase 4's 4.0M–4.01M) and within-draw; failure stops before any trial. Per-rep acq seed base + probe seeds recorded.
- **Integrity gate before any acquisition:** pristine hash, API version, package digest, Arc module commit, numpy 1.26.4/scipy 1.17.1 (Icarus venv, `env -u PYTHONPATH`).
- Per-rep machine-readable JSON records (`results/ica_arc/gate1/rep_XX.json` + `gate1_results.json`); **artefacts are force-added to git at close-out** (the WP4-G1 unrecoverable-artefact failure must not recur).
- Guard events: any guard firing → rep = GUARD_FAILURE (not a success), aggregate capped; incomplete reps quarantined, never deleted, never rerun under the same id; replacements use a new id with the same seed slot and preserve the original.
- Parallelism (infrastructure only): up to 4 worker processes, BLAS pinned, per-rep fresh process/substrate; per-trial seeding makes dynamics scheduling-independent.
- Estimated runtime: ~46 LIF trials × 2 conditions × 8 reps ≈ 736 trials ≈ 3–4 h at ~15–20 s/trial.

## 6. Evidence requirements (what this replication must establish)

1. The retention effect (synthetic I2 +15.2 Hz) survives on the real substrate with real eligible-edge distribution and activity.
2. Interference resistance survives the real connectivity and dynamics, with task-B acquisition intact.
3. Reproducibility across 8 independent paired repetitions, with raw artefacts committed.
4. No effect claimed if binding controls fail, if the guard fires, or if non-footprint weights change unexpectedly.

Negative and inconclusive results are reported as such; a null here does not invalidate the synthetic result, it bounds its scope.

## 7. Authorization record

Package prepared by Icarus agent, 2026-12-10. **Execution is NOT authorized by this package.** Execution requires independent review of this document + `gate1_protocol.json` + `gate1_manifest.json` (which records the protocol SHA-256 and scope) and an explicit execution authorization naming that digest. No homeostasis is introduced; integration remains a separate, later decision.
