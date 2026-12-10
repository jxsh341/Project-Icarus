# ICARUS-ARC-01 Gate 2 — Homeostasis-Timescale Study Package (FROZEN PROTOCOL — NOT EXECUTED)

**Scope authorized:** package design only. Execution is NOT authorized. **Isolation:** consolidation is DISABLED in every arm (C/M inert, κ = 0). This study cannot alter, and makes no claim about, the replicated Gate-1 I2 consolidation result, which stands as adjudicated (positive with binding-control deviation in 2/8 reps).

Machine-readable twin: `results/ica_arc/gate2_protocol.json`; digest in `gate2_manifest.json`.

## 1. Objective

Determine whether slower/weaker homeostatic updates preserve the Phase-4 activity-regulation benefit (−44 % sustained-activity proxy) **without the Phase-4 flexibility penalty** (+0.938 trials-to-adapt). Two co-primary endpoints; an arm succeeds only by satisfying BOTH.

## 2. Testbed and arms

Frozen Phase-4 synthetic testbed harness (`scripts/ica_arc_phase4.py`, experiments D and E only), unchanged acquisition/decay/readout definitions. Homeostasis-only arms (consolidation off):

| Arm | N_episode | η_exc | η_inh | Role |
|---|---|---|---|---|
| H0 | — | — | — | no homeostasis (baseline) |
| H1 | 5 | 0.02 | 0.005 | Phase-4 settings (cost-bearing reference) |
| H2 | 20 | 0.02 | 0.005 | slower timescale only |
| H3 | 5 | 0.005 | 0.00125 | weaker scaling only |
| H4 | 20 | 0.005 | 0.00125 | slower + weaker |

All other Arc parameters frozen (A*, bounds, rho_A/gamma unchanged). g-bounds 0.5–2.0 unchanged; positive scaling, sign-preserving.

## 3. Co-primary endpoints and decision rule (predeclared)

- **Regulation (D):** activity proxy at end of sustained phase. Target: **≥ 30 % reduction vs H0**, with the paired BCa 95 % CI lower bound below −30 % of H0 mean.
- **Flexibility (E):** trials-to-adapt vs H0. Target: **equivalence within ±0.25 trials**, with the paired 95 % CI entirely inside [−0.25, +0.25].
- **PASS requires both.** Otherwise FAIL (no partial-credit aggregation). Retained obligations from Phase 4: retrieval survival R_post/R_pre ≥ 0.8 and E/I ratio within [0.25, 4]×H0 at end-sustained; violation = FAIL regardless of endpoints.

## 4. Analysis plan

- n = **16 paired repetitions**, identical seeds across arms; condition order randomized per rep. Fresh seed space `random.Random(20261212)`, range 4_200_000–4_210_000, asserted disjoint from ALL prior spaces (≤ 3.53M, Phase 4 4.0M–4.01M, Gate 1 4.1M–4.11M) and within-draw.
- Paired BCa 95 % CIs (10,000 resamples, seed pinned) + Cohen's d_z for each arm vs H0 on both endpoints.
- **Multiplicity:** Holm–Bonferroni across the 8 arm×endpoint tests (4 homeostatic arms × 2 endpoints), family α = 0.05. H1 is a reference arm, not a success candidate.
- Verdicts non-aggregating per arm: PASS / FAIL with both endpoint CIs reported; no post-hoc parameter tuning, no selective seed exclusion, no rescoring of frozen Phase-4 results.

## 5. Execution design and integrity

- Same integrity gates as Phase 4 (module commit, harness sha, numpy/scipy pins, `env -u PYTHONPATH`).
- Per-rep machine-readable JSON records + aggregate `results/ica_arc/gate2_results.json`; artefacts force-added to git at close-out.
- Expected runtime: seconds–minutes (synthetic testbed; no real-substrate trials in this package).

## 6. Evidence requirements

The study must show, for any PASS arm: (1) activity regulation retained at ≥ 30 % reduction, (2) adaptation speed statistically equivalent to baseline within ±0.25 trials, (3) retrieval-survival and E/I obligations met, (4) reproducibility across 16 paired reps with committed artefacts. A study in which no arm passes is a NEGATIVE result and is reported as such; it would motivate redesign (e.g., activity-gated scaling), not silent parameter search.

## 7. Authorization record

Package prepared by Icarus agent, 2026-12-10, under the Gate-1 adjudication ("Gate 2 package design approved; execution remains unauthorized"). Execution requires independent review of this document + `gate2_protocol.json` + `gate2_manifest.json` and explicit execution authorization naming the recorded protocol SHA-256. Consolidation remains out of scope; Gate 3 integration remains deferred.
