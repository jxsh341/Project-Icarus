# ICARUS-ARC — Boundary-Generalization Preregistration (FROZEN — NOT EXECUTED)

**Objective:** test whether the protected-retrieval boundary (a\* = 0.6 on GNG521/MN9_L) is stable across different acquisition cues, separating properties of the consolidation mechanism from properties of one cue/readout pairing. Execution is NOT authorized by this document; restricted I2 activation remains ACTIVE and unchanged.

Machine-readable twin: `results/ica_arc/boundary_generalization_protocol.json`; digest in `boundary_generalization_manifest.json`.

## 1. Declared scope limits (what this study cannot test)

- **Readout generalization is NOT tested.** MN9_L is the only validated readout; alternative readouts require their own validation study first. This study varies the cue, holding the readout fixed, and its conclusions are bounded accordingly.
- **Substrate generalization is NOT tested.** Only run-007 exists as a validated substrate snapshot; there is no second independent substrate to test. Declared as an open requirement, not silently dropped.

## 2. Design

- Cues: **GNG491 [14094], GNG557 [12595], GNG380 [50843, 53901, 103327, 129624, 556072, 559464]** (held-out pairs from the Phase-7 census, all previously characterized with silent innate baselines at MN9_L; GNG521 result a\* = 0.6 serves as the reference, not re-run).
- Erase amounts: **{0.2, 0.4, 0.6}** (reference + the two amounts bracketing the GNG521 boundary); cycles = 25·a, W_EPS snap, validated decay semantics unchanged.
- Conditions per cell: PROTECTED (decay scaled by 1−κ) and DEPROTECTED (explicit C/M clearing), paired by seed.
- **n = 4 paired runs per cell → 3 cues × 3 amounts × 2 conditions × 4 = 72 runs.** Validated 20-trial + sugar-drive acquisition per cue; wrong-cue for each run = the two other study cues plus GNG521 (all must be < 41.5 Hz).
- Seeds `random.Random(20261215)`, range 5_000_000–5_010_000, disjoint from ALL prior spaces (≤3.53M, 4.0M–4.01M, 4.1M–4.11M, 4.2M–4.21M, 4.4M–4.7M, 4.8M–4.81M, 4.9M–4.91M) and within-draw; asserted before any trial. Same seed per run index across all cells (paired design).

## 3. Measurements and controls (as in the dose-response protocol)

Immediate and delayed (10 blank trials) post-erase readout; footprint residual (post-snap); wrong-cue controls; non-footprint weight hash; detach flush; guard events. Deprotected runs must lose retrieval at every nonzero amount (else blocking defect); any incident suspends activation. No changes to consolidation or erase implementation, thresholds, or sample counts.

## 4. Preregistered analysis

1. **Per-cue boundary:** a\*_cue = smallest tested amount with protected immediate readout < 41.5 Hz in ALL 4 runs; if no tested amount qualifies, a\*_cue > 0.6 (reported as such; no extrapolation beyond the tested amounts).
2. **Stability verdict (per cue, non-aggregating):** STABLE if a\*_cue = 0.6 with protected retrieval preserved at a = 0.2 and 0.4 in all runs; SHIFTED if a\*_cue differs or any a = 0.2/0.4 protected run falls below threshold; report exact per-run values either way.
3. **Residual relation:** protected residual vs `r_base_raw^(1−κ)` pre-snap per run; Jensen effects reported, never corrected.
4. No inferential statistics required (deterministic mechanistic expectations); exact per-run values are the evidence. No post-hoc adjustment of boundary definitions, amounts, or cues.

## 5. Interpretation limits

- STABLE across these three cues supports cue-independence of the boundary within one substrate and one readout; it does not establish readout- or substrate-independence.
- SHIFTED results localize cue-dependence and are reported as such, not as mechanism failure; the GNG521 a\* = 0.6 and the ~1/3-residual reference remain empirical references, never universal constants.
- Any claim about other readouts or substrates requires the separate validation studies declared in §1.

## 6. Authorization record

Prepared 2026-12-11 at the reviewer's recommended next question after the accepted dose-response adjudication. **Execution requires separate authorization naming this document and the protocol digest in `boundary_generalization_manifest.json`.** Homeostasis, full-regulator behaviour, operational decay/interruption policy changes, and any expansion of the restricted activation envelope remain prohibited.
