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

- **Δs_equiv_ij = expm1((w_pre_ij + Δw_ij)/K) − s_pre_ij**: the weight change expressed as an equivalent integer synapse-count change under the frozen normalization `w = log1p(s)·K` with **K = 2.8853900817779268, unchanged**. K converts weights into interpretable units; it is **never adjusted, refitted, or re-derived** to fit observed changes — any such adjustment is a protocol incident.
- Reported per seed: fraction of eligible edges with Δw > 0; median and max Δw; median and max Δs_equiv; count of clipped edges; per-trial engagement trajectory summary.
- **Frozen interpretation bands (fixed here, before any execution; no calibration-dependent choice exists in P1):**
  - **(a) NO ENGAGEMENT:** zero eligible edges with Δw > 0 across all 8 seeds.
  - **(b) SUB-THRESHOLD ENGAGEMENT:** Δw > 0 on ≥1 edge, but **median Δs_equiv among engaged edges < 1** (changes below one-synapse equivalence — arithmetically incapable of the propagation magnitude a single real synapse provides).
  - **(c) ENGAGEMENT:** **median Δs_equiv among engaged edges ≥ 1** (weight changes equivalent to ≥ 1 synapse on the median engaged edge).
- The band is evaluated per split and overall; **calibration seeds are examined and the band determination recorded BEFORE any validation observation is examined**; validation is a replication of the same frozen measurement (no threshold exists to calibrate, so the calibration/validation asymmetry reduces to split-reporting discipline — both splits reported separately, never pooled).

## 4. Decision interpretation — what each outcome does and does not establish

- **Band (c) establishes learning-rule engagement ONLY**: the rule fires and produces synapse-equivalent weight changes on FANC. It does **not** establish memory formation, behavioural adaptation, readout expression, or consolidation transfer. L4/L5 remain separate open levels.
- **Band (b) establishes sub-threshold engagement**: the rule fires but with changes below one-synapse equivalence at engine defaults — locating the FANC gap inside L3 and making any readout re-attempt irrational without a preregistered schedule change.
- **Band (a) establishes non-engagement** at engine defaults on FANC — the L3 failure is primary, and cross-substrate work shifts to regime redesign or alternative candidates (BANC remains registered).
- **All three outcomes are terminal-valid and end P1 in one pass.** No re-runs, no schedule changes, no follow-on probes within this protocol.

## 5. Integrity boundaries

Substrate FANC v1816 extended graph (frozen); stimulus regime 100 Hz × 20 exactly as frozen in `stage_s_screening.json`; **K unchanged**; acquisition = engine defaults (20 trials, 1000 ms, armed), identical to ARC-03B Stage F; seeds `Random(20261219)`, 5_400_000–5_410_000, disjoint from all prior spaces, asserted pre-trial, 4 calibration + 4 validation; no readout gates, no threshold calibration, no consolidation, no homeostasis, no run-007 changes, no HebbianRule/V_CLIP/guard changes; run-007 pristine hash verified before and after; any incident suspends everything. Historical ARC-03/03B records immutable. No experiment is authorized by this document.
