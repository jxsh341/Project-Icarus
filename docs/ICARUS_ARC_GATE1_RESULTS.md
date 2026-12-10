# ICARUS-ARC-01 Gate 1 — Real-Substrate I2 Replication Results (EXECUTED)

**Package:** `gate1_protocol.json` sha `fcbc5342…`. **Execution:** user "continue" 2026-12-10 against that digest. **Substrate:** run-007 (40,290 neurons, pristine hash pinned). **Treatment:** consolidation-only I2 vs baseline I0, paired n=8, **no homeostasis anywhere** (g ≡ 1). All acquisition and probes used the frozen LIF/Hebbian/V_CLIP path and frozen MN9_L 41.5 Hz threshold; guard never fired in any rep. Artifacts: `results/ica_arc/gate1/rep_XX_{I0,I2}.json` (16 per-rep records), `results/ica_arc/gate1_results.json` (aggregate).

## Primary endpoints (paired I2−I0, BCa 95% CI, Holm–Bonferroni over 2)

| Endpoint | I0 mean | I2 mean | Diff | 95% CI | Cohen d_z | p (Holm) | Verdict |
|---|---|---|---|---|---|---|---|
| B retention (R after 30 blank-decay steps) | 8.5 Hz | 81.75 Hz | **+73.25 Hz** | [63.0, 80.5] | 5.55 | 1.03e-06 | **POSITIVE** |
| C interference (R_A after task B) | 0.0 Hz | 70.25 Hz | **+70.25 Hz** | [63.4, 73.4] | 10.21 | 3.08e-08 | **POSITIVE** |

Acquisition itself is unchanged: R_post_acq = 83.25 Hz in both conditions (identical), innate baseline 0.0 Hz, wrong cue 0.0 Hz in every rep, 25-edge footprint, κ_mean = 0.79 on the footprint in every I2 rep.

## Binding controls — DEVIATION DISCLOSED

- Wrong-cue control: PASS everywhere (0.0 Hz).
- **R_B binding control: FAILED in 2/8 reps** (rep0 −8 Hz, rep2 −15 Hz against the frozen band R_B(I2) ≥ R_B(I0) − 5). Mean R_B difference is −2.0 Hz (I0 72.875 vs I2 70.875). **R_B stays ≥ 63 Hz in every rep of both conditions** — task-B acquisition is functionally intact everywhere (all ≥ 1.5× the 41.5 Hz threshold), so this is not refusal-to-learn; the band failures reflect probe-level readout variability (R_B spans 65–78 in I0 and 63–79 in I2), plausibly amplified by retained-A drive onto the shared readout. The deviation is reported as a **qualification of the C result**, not hidden: the C verdict is **POSITIVE with a binding-control deviation in 2/8 reps**. Whether the 5 Hz band was miscalibrated relative to natural R_B variance is a reviewer decision, not something this report re-scores post-hoc.

## Interpretation (bounded)

The synthetic-testbed consolidation result **survives contact with the real Icarus substrate**: activity-dependent consolidation protects a learned 25-edge association against both decay interruption and interference pressure, with task-B acquisition functionally intact and no change to the acquisition mechanism itself. This is evidence about persistence regulation of an existing association — not about improved task performance, general memory, or cognition, and not about homeostasis (excluded by design).

## Limitations

- n=8 paired reps; the R_B control deviation in 2/8 reps qualifies C.
- Interference/decay pressure is analytic (P3 convention), not an emergent substrate mechanism; the baseline shows near-total loss under this pressure, so the contrast is large by construction of the pressure regime.
- No reversal-learning or multi-association generality claim; one cue pair (GNG521/GNG491) in the characterized regime.

## Recommended next gates

1. Reviewer adjudication of the R_B binding-control deviation (band calibration vs accepted qualification).
2. Gate 2 (homeostasis-timescale study) to resolve the Phase-4 flexibility cost independently.
3. Only then an integration proposal for the consolidation-only arm.
