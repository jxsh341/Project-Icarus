# ICARUS-ARC — Partial-Erase Dose-Response Preregistration (FROZEN — NOT EXECUTED)

**Objective:** quantify the boundary between weight-level protection and retrieval-level persistence, following the erase-semantics finding (C1: ~6.6 % residual but 0.0 Hz readout at full-amount erase). Execution is NOT authorized by this document; restricted I2 activation remains ACTIVE and unchanged.

Machine-readable twin: `results/ica_arc/partial_erase_protocol.json`; digest in `partial_erase_manifest.json`.

## 1. Design

- Validated 20-trial + sugar-drive acquisition of GNG521 [15957,16327] under I2 (consolidation-only, homeostasis prohibited, parameters unchanged).
- **Erase amounts a ∈ {0.0, 0.2, 0.4, 0.6, 0.8, 1.0}** (cycles = 25·a, W_EPS snap, validated P3/P5 decay semantics unchanged).
- **Two conditions per amount (paired by seed):** PROTECTED (decay scaled by 1−κ per edge, as validated) and DEPROTECTED (explicit C/M clearing before erase, = baseline; a=1.0 detached-baseline equivalence already established and re-checked here).
- **n = 4 paired runs per amount × 2 conditions = 48 runs.** Seeds `random.Random(20261214)`, range 4_900_000–4_910_000, disjoint from ALL prior spaces (≤3.53M, 4.0M–4.01M, 4.1M–4.11M, 4.2M–4.21M, 4.4M–4.7M, 4.8M–4.81M) and within-draw; asserted before any trial.

## 2. Measurements (per run)

Immediate post-erase `present_cue` readout; delayed readout after 10 further authorized (blank) trials; wrong-cue (GNG557 [12595]) control; footprint residual weight fraction (post-snap); non-footprint weight hash; detach flush; guard events. No changes to erase implementation, thresholds, or sample counts.

## 3. Preregistered analysis

1. **Per-amount table (primary):** protected vs deprotected readout (immediate and delayed) and residual, all 4 runs reported per cell — no aggregation that hides run-level outcomes.
2. **Retrieval-persistence boundary:** the smallest erase amount a* at which protected immediate readout < 41.5 Hz in ALL 4 runs. Report a* and the protected residual at a*. If protected readout stays ≥41.5 Hz in any run at a = 1.0, a* = none (reported as such).
3. **Weight-level relation check:** per-run protected residual vs `r_base_raw^(1−κ)` evaluated pre-snap (exact exponential relation; per-edge κ Jensen effects reported, not corrected post-hoc).
4. **Controls:** deprotected a = 1.0 must give 0.0 Hz immediate and delayed (matches established baseline, else blocking defect); wrong-cue <41.5 Hz everywhere; non-footprint hash unchanged everywhere; detach flushed everywhere; guard silent else GUARD_FAILURE + aggregate cap; any incident suspends activation.
5. No inferential statistics are required (deterministic mechanistic expectations); exact per-run values constitute the evidence. No post-hoc adjustment of the boundary definition, amounts, or relation.

## 4. Preregistered interpretation limits

- a* localizes where protected residual stops being functionally retrievable under THIS readout (MN9_L, 41.5 Hz) and decay protocol; it does not generalize to other readouts or decay policies.
- Weight-level protection and retrieval-level persistence are reported separately throughout; neither is used as a proxy for the other.
- Negative or boundary-free outcomes are reported as such; they do not weaken the Gate-1 partial-regime result or the erase-semantics findings.

## 5. Authorization record

Prepared 2026-12-11 at the reviewer's recommendation following the accepted erase-semantics adjudication. **Execution requires separate authorization naming this document and the protocol digest in `partial_erase_manifest.json`.** Homeostasis, full-regulator behaviour, operational decay/interruption policy changes, and any expansion of the restricted activation envelope remain prohibited.
