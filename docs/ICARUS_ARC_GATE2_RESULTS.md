# ICARUS-ARC-01 Gate 2 — Homeostasis-Timescale Study Results (EXECUTED)

**Package:** `gate2_protocol.json` sha `ed303492…`. **Execution:** user "continue" 2026-12-10 against that digest. **Isolation:** consolidation disabled in every arm — the adjudicated Gate-1 I2 result is untouched. Frozen Phase-4 testbed, experiments D and E only, n=16 paired reps, 80 arm-runs, runtime 6.9 s. Artifacts: `results/ica_arc/gate2/rep_XX.json` + `gate2_results.json`.

## Verdict: NEGATIVE — no arm passes the predeclared co-primary decision rule

| Arm | Regulation (reduction vs H0) | ≥30 % (CI) | Flexibility (trials vs H0) | Equivalent ±0.25 (CI) | Survival | Verdict |
|---|---|---|---|---|---|---|
| H1 (N=5, full η) | 44.2 % [0.441, 0.444] | yes | +1.000 [0.938, 1.0] | no | 0.991 | FAIL |
| H2 (N=20, full η) | 25.3 % [0.252, 0.254] | no | +0.500 [0.375, 0.562] | no | 0.975 | FAIL |
| H3 (N=5, quarter η) | 29.9 % [0.298, 0.300] | no | +0.625 [0.312, 0.812] | no | 0.969 | FAIL |
| H4 (N=20, quarter η) | 7.1 % [0.071, 0.071] | no | 0.000 [0.0, 0.0] | **yes** | 0.995 | FAIL |

Retrieval-survival (≥0.8) and E/I-ratio obligations were met by every arm; Holm–Bonferroni was applied across the 8 arm×endpoint tests.

## Interpretation (bounded)

1. **The regulation/flexibility trade-off is monotone along the tested axis.** Strong homeostasis (H1) gives the full 44 % regulation benefit with the full ~1-trial adaptation cost; the weakest arm (H4) eliminates the cost entirely but retains only 7 % regulation. No tested timescale/strength combination reaches ≥30 % regulation with adaptation equivalence.
2. **H4 is informative:** the flexibility cost is not intrinsic to having homeostasis — it scales with effective scaling strength. But the benefit scales away too, so timescale/η tuning alone does not resolve the trade-off.
3. Per the frozen negative-result policy, this motivates **redesign, not further silent parameter search** — e.g., activity-gated scaling (apply homeostasis only when activity exceeds the target by a margin, leaving ordinary adaptation untouched), which would be a new, separately preregistered study.

## Consequences for the programme

- **Homeostasis as currently specified is not an integration candidate.** The Phase-4 cost was not an artifact of one parameter choice.
- **Consolidation-only I2 remains the sole validated arm** (Gate 1: positive with binding-control deviation, adjudicated).
- Gate 3 integration, if proposed, should concern the consolidation-only arm only and should explicitly exclude homeostasis pending a successful redesign study.

## What this does not claim

No claim about homeostasis on the real substrate (this study was synthetic-testbed only), no claim that activity-gated scaling would work (untested hypothesis), no modification of the Gate-1 result, and no rescoring of frozen Phase-4 results.
