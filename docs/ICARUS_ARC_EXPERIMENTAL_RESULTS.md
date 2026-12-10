# ICARUS-ARC-01 Phase 4 — Experimental Results (EXECUTED on the synthetic testbed)

**Package:** `phase4_protocol.json` sha `7e74f05a…`. **Execution:** user "continue" 2026-12-10 against that digest. **Testbed:** 16-neuron synthetic network, scripted rate sequences, stock `HebbianRule`/`V_CLIP` for all potentiative writes. **Not** the 40,290-neuron substrate; synthetic readout R (not MN9_L), threshold 41.5 Hz reused. 16 paired reps × 5 conditions = 80 condition-runs; runtime 6.0 s. Artifacts: `results/ica_arc/phase4_results.json` (all per-rep records + analysis), `phase4_metrics.json`.

Per-rep/per-trial rate jitter (±20 %) makes repetitions independent draws; condition order randomized per rep; seeds `Random(20261210)` in 4.0M–4.01M, disjoint from all prior spaces.

## 1. Primary endpoints (paired contrasts vs I0, BCa 95 % CI, Holm–Bonferroni over 5)

| Endpoint | Contrast | Mean diff | 95 % CI | Cohen d_z | p (Holm) | Verdict |
|---|---|---|---|---|---|---|
| B retention (R after 30 blanks) | I2−I0 | **+15.23 Hz** | [15.07, 15.37] | 46.99 | 4.1e-26 | POSITIVE |
| C interference (R_A after task B) | I1−I0 | **+20.11 Hz** | [19.98, 20.29] | 62.79 | ~0 | POSITIVE |
| D homeostasis (activity proxy end-sustained) | I3−I0 | **−937.3** (−44 %) | [−948.9, −922.4] | −33.82 | ~0 | POSITIVE |
| E flexibility (trials-to-adapt) | I1−I0 | **+0.938 trials (slower)** | [0.625, 1.0] | 3.75 | ~0 | NEGATIVE (cost) |
| A stability (clipping) | I1−I0 | 0.0 | [0, 0] | 0 | 1.0 | no effect |

## 2. Condition means (n=16 each)

| Metric | I0 | I1 (full) | I2 (consol.) | I3 (homeo.) | I4 (non-persistent C) |
|---|---|---|---|---|---|
| B: R after blanks (Hz) | 77.64 | 86.69 | **92.87** | 63.46 | 63.46 |
| C: R_A after task B (Hz) | 66.00 | 86.11 | **92.54** | 49.26 | 49.26 |
| C: R_B (binding control) | 94.16 | 91.12 | 94.16 | 91.12 | 91.12 |
| D: activity proxy | 2122.5 | 1185.2 | 2122.5 | **1185.2** | 1185.2 |
| D: retrieval survival R_post/R_pre | 1.0 | 0.991 | 1.0 | 0.991 | 0.991 |
| E: trials-to-adapt | 1.125 | 2.062 | **1.125** | 2.062 | 2.062 |

## 3. Findings (non-aggregating)

1. **Consolidation alone (I2) is the strongest arm.** Retention +15.2 Hz over baseline and interference resistance +26.5 Hz (I2−I0 = 92.54−66.00) with **zero flexibility cost** (E = 1.125 = baseline). B/C benefits survive the binding control (R_B identical to I0 in I2).
2. **Homeostasis works but costs adaptation speed.** Sustained-activity proxy −44 % with retrieval survival 0.991 ≥ 0.8 and E/I ratio inside the preregistered band (I1 series 36.0→30.1 vs band [20.5, 327.8]); but E adaptation slows by ~0.94 trials, attributable to homeostatic scaling of effective weights (I1 and I3/I4 share the cost; I2 has none).
3. **Persistent C is the active ingredient of protection.** I4 (C recomputed fresh, M never accumulated) is functionally identical to I3 (no consolidation): B 63.46, C 49.26 — *worse than baseline*, because homeostasis still shrinks weights with no protection. The persistence contrast I1−I4 = +23.2 Hz (B) and +36.9 Hz (C), unadjusted secondary.
4. **No effect on synaptic-stability metrics in A** (no clipping anywhere; weight distributions bounded).
5. **Negative/limiting results preserved:** E cost is real and statistically significant; I4/I3 are worse than I0 on B and C (unprotected homeostatic shrinkage); these are not hidden by aggregation.

## 4. Analysis/execution notes (deviations and honesty items)

- Zero-variance endpoints handled explicitly (A_stability p = 1.0).
- I4 ≡ I3 functionally: with M never accumulating, `protection_for` returns 0 in both; the protocol's intended persistence isolation is therefore delivered by the I1−I4 contrast instead (declared, not silently reinterpreted).
- I0's E/I ratio (~82) is high by testbed construction (exc mass dominates); the ratio band is relative to I0, and I1's ratio declines within it.
- Per-trial overhead: total runtime 6.0 s for 80 condition-runs; Arc-state memory per run < 2 MB worst case (dense x/A over 16 neurons trivial here).

## 5. What this does NOT establish

No claim on the real connectome substrate, on MN9_L, on task performance beyond the synthetic readout, or on general cognition. Retention ≠ task performance; these are module-level mechanics on a declared synthetic testbed.
