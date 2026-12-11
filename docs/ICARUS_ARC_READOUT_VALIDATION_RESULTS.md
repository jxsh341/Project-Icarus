# ICARUS-ARC — Readout-Validation Results (EXECUTED vs amended digest a09c1a6, commit 3afa4d4)

48 runs (4 cues × 8 seeds for acquisition probes + GNG521 partial-erase levels), paired MN9_L/MN9_R readouts from the SAME probe observations, 4 calibration + 4 held-out validation seeds (disjoint split preserved). **Zero incidents.** Aggregate: `results/ica_arc/readout_validation_results.json`; all 48 per-run records + `v1_paths.json` committed.

## Verdict: MN9_R REJECTED as an alternative readout — V3 FAIL

| Gate | Result | Evidence |
|---|---|---|
| V1 identity/trace | **PASS** | MN9_R = 16949 present in run-007; 2-hop downstream paths from every study cue (same depth as MN9_L) |
| V2 silent innate baseline | **PASS** | 0.0 Hz at both readouts without acquisition, all cues × 8 seeds |
| V3 acquisition response | **FAIL → REJECTED** | **MN9_R = 0.0 Hz in EVERY probe of all 48 runs** (all cues, all seeds, all erase levels) while MN9_L responds up to 89 Hz in the same probes. Silent where MN9_L retrieves |
| V4 correspondence | MOOT | No MN9_R response exists to correlate |
| V5 determinism | **PASS** | Identical-seed repeated probes bit-identical in all 48 runs |
| V6 threshold calibration | NON-CALIBRATABLE | No acquisition response; the contingent generalization study does not run |

## What this establishes

1. **MN9_L (10331, 41.5 Hz) remains the sole validated readout.** Readout generalization is currently untestable with the MN9_R candidate, and the contingent boundary-generalization study is not run (per the preregistered gate).
2. **Structural connectivity does not imply a functional readout.** MN9_R has 2-hop paths from every study cue yet is functionally silent under validated acquisition — the exact measurement-vs-mechanism confusion the preregistration was designed to prevent. A boundary measured on MN9_R would have been a measurement artifact, not mechanism behaviour.
3. **Existing results are unaffected:** a\* = 0.6 on GNG521 and the cue-dependence findings stand on the validated MN9_L pathway.
4. **Negative result preserved as a valid outcome** per the protocol's rejection policy: the V-table is complete, the split was honoured, and no threshold was fitted or adjusted to rescue the candidate.

## Future options (research proposals only, no authorization implied)

- Screen other motor-neuron instances (208 MN labels exist in run-007) for functional acquisition sensitivity using the same V1–V6 gates; each candidate requires its own preregistered validation.
- Alternatively, accept MN9_L as the programme's single validated readout and treat readout generalization as an open requirement pending new measurement development.

## Status

Restricted I2 activation remains ACTIVE within its envelope. No incidents, no scope expansion. Homeostasis, full-regulator behaviour, and unrestricted production deployment remain unauthorized.
