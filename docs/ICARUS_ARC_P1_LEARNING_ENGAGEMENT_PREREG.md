# ICARUS-ARC P1 — Learning-Engagement Measurement Preregistration (FROZEN — NOT EXECUTED)

**Research question:** does the armed engine-default plasticity rule measurably modify association-footprint weights on FANC under the frozen ARC-03B regime — and at what magnitude relative to the frozen weight scale? **This is a weight-level measurement, not a readout experiment.** Approved as a research direction (adjudication 2026-12-12); execution requires separate authorization naming the digest below.

Machine-readable twin: `results/ica_arc/arc03b/p1_learning_engagement_protocol.json`; digest in `results/ica_arc/arc03b/p1_manifest.json`.

## 1. Measurement definition — exactly which edges (no subset)

- **Eligible set E:** every directed edge (i, j) where i is a member of the selected ARC-03B cue subset (20 neurons, frozen in `stage_s_screening.json`) and j is a **direct graph successor of i in the frozen qualified graph** — i.e., the complete candidate set the engine's cue→1-hop learning rule can ever touch. Denominator = |E| = the sum of out-degrees of the 20 cue members within the 21,976-node graph, computed and recorded before execution. **All eligible edges are measured; no predefined subset, no sampling.**
- Edges whose endpoints fall outside the valid-cell graph cannot exist by construction (the graph is the valid-cell graph).

## 2. Baseline comparison — Δw computation, unchanged and clipped treatment

- **w_pre:** each eligible edge's weight in the frozen qualified graph (acquisition always starts from pristine; verified per run by full-matrix hash before trial 1).
- **w_post:** the same edge's weight after the 20-trial acquisition.
- **Δw_ij = w_post_ij − w_pre_ij**, recorded per edge per seed. Additionally, per-trial accumulation: the eligible submatrix is snapshotted after each of the 20 trials, giving a per-edge engagement trajectory (which trial(s) updated it).
- **Unchanged edges:** Δw = 0, categorized as "no co-active update occurred on this edge" — counted, reported in the denominator, never excluded.
- **Clipped edges:** any edge reaching the frozen V_CLIP ceiling (w_max = 766.0) is flagged `clipped=True` and reported separately (engagement saturated); clipping is an outcome to report, not an adjustment.
- **Zeroed edges:** any edge snapped to 0.0 flagged and reported (none expected; would be an incident under the frozen rule unless V_CLIP semantics produce it, in which case it is preserved and reported).

## 3. K-scale interpretation — K is a fixed unit of account, never a fitted parameter

- **Δs_equiv_ij = expm1((w_pre_ij + Δw_ij)/K) − s_pre_ij**: the weight change expressed as an **equivalent synapse-count change** (a real-valued, generally **fractional** quantity, not necessarily an integer) under the frozen normalization `w = log1p(s)·K` with **K = 2.8853900817779268, unchanged**. K converts weights into interpretable units; it is **never adjusted, refitted, or re-derived** to fit observed changes — any such adjustment is a protocol incident.
- Reported per seed: fraction of eligible edges with Δw > 0; median and max Δw; per-seed median Δs_equiv over that seed's engaged edges; count of clipped edges; per-trial engagement trajectory summary.
- **Aggregation rule (frozen; the seed is the experimental unit):**
  1. **Per-seed median:** for each seed independently, compute the median of Δs_equiv over **that seed's engaged edges only** (edges with Δw > 0 in that seed). No pooling across seeds; every seed contributes one median regardless of how many edges it engaged.
  2. **Per-seed classification:** a seed is **(a)** if it has zero engaged edges; **(c)** if its per-seed median Δs_equiv ≥ 1; **(b)** otherwise (≥ 1 engaged edge, median < 1).
  3. **Frozen across-seed decision rule (worst-case, conservative):**
     - Overall **(c) ENGAGEMENT** requires **all 4 calibration seeds classified (c)**.
     - Overall **(a) NO ENGAGEMENT** requires **all 4 calibration seeds classified (a)**.
     - Overall **(b) SUB-THRESHOLD/MIXED** is everything else — including any heterogeneous outcome (e.g., three seeds (c) and one seed (a): reported as (b) with the heterogeneity explicit; a strong seed can never conceal a failing one).
  4. Per-seed medians and classifications are reported for all seeds in every outcome, so no aggregation can hide a divergent seed.
- The band is evaluated on calibration seeds and recorded BEFORE any validation observation is examined; validation applies the same frozen per-seed + across-seed rule as a replication check (validation cannot upgrade or downgrade the frozen calibration determination; disagreement is reported, not resolved). Both splits reported separately, never pooled.

## 4. Decision interpretation — what each outcome does and does not establish

- **Band (c) establishes learning-rule engagement ONLY**: the rule fires and produces synapse-equivalent weight changes on FANC **on every calibration seed** (worst-case rule). It does **not** establish memory formation, behavioural adaptation, readout expression, or consolidation transfer. L4/L5 remain separate open levels.
- **Band (b) establishes sub-threshold engagement**: the rule fires but with changes below one-synapse equivalence at engine defaults — locating the FANC gap inside L3 and making any readout re-attempt irrational without a preregistered schedule change.
- **Band (a) establishes non-engagement** at engine defaults on FANC — the L3 failure is primary, and cross-substrate work shifts to regime redesign or alternative candidates (BANC remains registered).
- **All three outcomes are terminal-valid and end P1 in one pass.** No re-runs, no schedule changes, no follow-on probes within this protocol.

## 5. Integrity boundaries

Substrate FANC v1816 extended graph (frozen); stimulus regime 100 Hz × 20 exactly as frozen in `stage_s_screening.json`; **K unchanged**; acquisition = engine defaults (20 trials, 1000 ms, armed), identical to ARC-03B Stage F; seeds `Random(20261219)`, 5_400_000–5_410_000, disjoint from all prior spaces, asserted pre-trial, 4 calibration + 4 validation; no readout gates, no threshold calibration, no consolidation, no homeostasis, no run-007 changes, no HebbianRule/V_CLIP/guard changes; run-007 pristine hash verified before and after; any incident suspends everything. Historical ARC-03/03B records immutable. No experiment is authorized by this document.
