# ICARUS-ARC — Partial-Erase Dose-Response Results (EXECUTED vs digest bd5ca7c, prereg 706f615)

48 runs (6 amounts × 2 conditions × 4 paired runs), identical seeds per run index across cells, validated acquisition (R_post_acq 81–88 Hz, 25-edge footprints). **Zero incidents.** All controls pass: deprotected a = 1.0 = 0.0 Hz immediate + delayed (no blocking defect), wrong-cue 0.0 Hz everywhere, non-footprint hashes unchanged, detach flushed in all 48 runs, guard silent. Aggregate: `results/ica_arc/partial_erase_results.json`; all 48 per-run records committed.

## Boundary: a* = 0.6

**a\* = 0.6** — the smallest erase amount at which protected immediate readout < 41.5 Hz in ALL 4 runs. Protected residual at a\* ≈ **0.195** (~19.5 % of acquired footprint weight remains without measurable retrieval).

## Per-amount table (every run reported)

| a | Protected immediate (Hz) | Protected delayed (Hz) | Protected residual | Deprotected immediate (Hz) |
|---|---|---|---|---|
| 0.0 | 85, 82, 86, 83 | 86, 81, 86, 86 | 1.0 | 85, 82, 86, 83 |
| 0.2 | 72, 73, 72, 71 | 79, 72, 78, 75 | 0.580 | 0, 0, 0, 0 |
| 0.4 | 51, 72, 74, 72 | 75, 65, **44**, 77 | 0.336 | 0, 0, 0, 0 |
| 0.6 | 0, 0, 0, 0 | 0, 1, 0, 0 | **0.195** | 0, 0, 0, 0 |
| 0.8 | 0, 0, 0, 0 | 0, 0, 0, 0 | 0.113 | 0, 0, 0, 0 |
| 1.0 | 0, 0, 0, 0 | 0, 0, 0, 0 | 0.066 | 0, 0, 0, 0 |

Residual relation (pre-snap, as preregistered): protected residuals match `r_base_raw^(1−κ)` with the expected small per-edge-κ Jensen excess (e.g., a = 0.2 measured 0.580 vs mean-κ expectation ~0.577); no post-hoc correction applied.

## Findings (bounded)

1. **Retrieval-level persistence survives protected partial erase up to a = 0.4** (all runs ≥ 51 Hz immediate, ≥ 44 Hz delayed, with run-level variation preserved: one run at 51 Hz immediate / 44 Hz delayed sits near threshold) and **fails at a = 0.6 despite ~19.5 % residual weight**.
2. **The weight-protection/retrieval-persistence separation is quantified, not assumed:** functional retrieval under this MN9_L/41.5 Hz readout requires roughly ≥ 1/3 of acquired footprint weight (a = 0.4 works, a = 0.6 fails); ~6.6 % (a = 1.0) and ~19.5 % (a = 0.6) do not sustain retrieval.
3. **Deprotected erase abolishes retrieval at every nonzero amount** (0.0 Hz at a ≥ 0.2), consistent with the erase-semantics baseline; deprotection fully restores baseline erasure (C2 == C4 equivalence extended across the dose range).
4. **Interpretation limits (preregistered):** a\* = 0.6 is specific to this readout and decay protocol, not a universal erasure threshold; weight-level protection and retrieval-level persistence are reported separately throughout; the Gate-1 partial-regime result is consistent with and sharpened by this boundary.

## Status

Restricted I2 activation remains ACTIVE within its envelope. No incidents, no protocol deviations, no scope expansion. Homeostasis, full-regulator behaviour, and unrestricted production deployment remain unauthorized.
