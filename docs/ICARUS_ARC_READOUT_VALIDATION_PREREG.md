# ICARUS-ARC — Alternative-Readout Validation Preregistration (FROZEN — NOT EXECUTED)

**Objective:** independently validate an alternative readout, **MN9_R (bodyId 16949**, confirmed present in run-007 with `instance: "MN9_R"`, the contralateral homolog of the validated MN9_L/10331 readout), against the existing MN9_L measurement pathway — BEFORE any readout-generalization claim. A changed boundary measured on an unvalidated readout could reflect measurement failure rather than mechanism behaviour; this package prevents that confusion. Execution is NOT authorized by this document.

Machine-readable twin: `results/ica_arc/readout_validation_protocol.json`; digest in `readout_validation_manifest.json`.

## 1. Validation requirements (ALL must pass; any failure = readout REJECTED)

| Requirement | Operational definition | Pass criterion |
|---|---|---|
| V1 identity/trace | MN9_R present in run-007 with correct instance label; connectivity to the study cues' downstream pathways measured from the pristine matrix | Present, with nonzero downstream paths for ≥1 study cue; else REJECTED (no measurement pathway) |
| V2 silent innate baseline | `present_cue` at MN9_R with no acquisition, all study cues (GNG521, GNG491, GNG380, GNG557), 4 seeds each | 0 Hz throughout (matches MN9_L innate behaviour) |
| V3 acquisition response | Validated 20-trial + sugar-drive acquisition per cue; MN9_R readout measured in the SAME probes as MN9_L (paired measurement, no extra acquisition) | Above-baseline response for ≥2 cues with above-threshold MN9_L retrieval; if MN9_R is silent where MN9_L retrieves, REJECTED |
| V4 correspondence | Paired MN9_R vs MN9_L readouts across 4 cues × 4 seeds, plus partial-erase levels a ∈ {0.2, 0.4, 0.6} on GNG521 | Above/below-threshold classification agreement documented; Pearson r reported descriptively (no threshold on r alone; systematic sign/rank inversions = REJECTED) |
| V5 determinism | Identical-seed repeated probes at MN9_R | Bit-identical readouts |
| V6 threshold calibration (amended 2026-12-11: disjoint calibration/validation) | **Two disjoint observation sets from disjoint seeds.** CALIBRATION set: 4 calibration seeds across the 4 cues + GNG521 partial-erase levels {0.2, 0.4, 0.6}. HELD-OUT VALIDATION set: 4 further seeds never used for threshold choice, across the same cues and erase levels. **Rule:** on the CALIBRATION set only, find all threshold_R values giving zero above/below classification disagreements with MN9_L; if the zero-disagreement interval is nonempty, threshold_R = its midpoint; if empty, MN9_R is NON-CALIBRATABLE and the generalization study does not run. **The threshold is then FROZEN and recorded (with its calibration set) BEFORE any validation observation is examined.** | **Zero disagreements required on the untouched HELD-OUT VALIDATION set**; any disagreement = MN9_R REJECTED for generalization purposes. Threshold never adjusted after freezing, including during the later boundary study |

## 2. Execution design (validation study only)

- Cues GNG521, GNG491, GNG380, GNG557 (the boundary-generalization set); validated 20-trial + sugar-drive acquisition; **8 seeds total — 4 calibration + 4 held-out validation**, `random.Random(20261216)`, range 5_100_000–5_110_000, disjoint from ALL prior spaces and within-draw; asserted before any trial. The calibration seeds are drawn first, then the validation seeds; the split is recorded in the aggregate artifact.
- MN9_R and MN9_L readouts are collected in the same probes (readout measurement only; no change to acquisition, consolidation, or erase parameters).
- GNG521 partial-erase levels reuse the exact protected/decay procedures of the dose-response protocol (a ∈ {0.2, 0.4, 0.6}, protected condition only, n = 4 per split).
- V4 correspondence is evaluated on the HELD-OUT VALIDATION set; calibration-set correspondence is reported separately and never pooled with it.
- Per-run JSON records + aggregate `results/ica_arc/readout_validation_results.json`; artefacts force-added; wrong-cue, non-footprint, detach, and guard controls as in prior protocols; any incident suspends activation.
- Estimated scope: ~40 acquisition runs + probes across both splits (validation only, not the full boundary study).

## 3. Contingent readout-generalization study (GATED — does NOT run unless V1–V6 pass and is separately authorized)

If and only if validation passes and the calibrated threshold is recorded: repeat the boundary measurement at MN9_R on GNG521, GNG491, GNG380 (amounts {0.2, 0.4, 0.6}, protected + deprotected, n = 4 paired) with per-cue a\* and the same STABLE/SHIFTED verdicts against MN9_L. Any readout-generalization claim would then be bounded to two validated readouts on run-007; substrate generalization remains an open requirement. **This contingent study requires its own execution authorization after the validation results are adjudicated.**

## 4. Negative-result policy

A silent, uncorrelated, non-deterministic, or non-calibratable MN9_R is a REJECTED readout candidate, reported as such with the V-table filled in. That is a valid scientific outcome: it would mean MN9_L remains the only validated readout and readout generalization is currently untestable, not that the boundary results are wrong.

## 5. Authorization record

Prepared 2026-12-11 at the reviewer's requirement ("readout generalization, but only after an alternative readout has independently passed validation against the existing MN9_L measurement pathway"). **Execution of the validation study requires separate authorization naming this document and the protocol digest in `readout_validation_manifest.json`.** Homeostasis, full-regulator behaviour, and unrestricted production remain prohibited; restricted I2 activation unchanged.
