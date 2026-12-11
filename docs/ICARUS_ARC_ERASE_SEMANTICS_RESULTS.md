# ICARUS-ARC — Erase-Semantics Results (EXECUTED vs protocol digest 28f288f, prereg 3761672)

4 conditions × 4 paired runs (16 runs), fresh disjoint seeds, validated 20-trial + sugar-drive acquisition (R_post_acq 80–86 Hz, 25-edge footprints). **Zero incidents.** All controls pass: wrong-cue 0.0 Hz everywhere, non-footprint hashes unchanged, detach flushed in all 16 runs, guard silent. Aggregate: `results/ica_arc/erase_semantics_results.json`; per-run records in `results/ica_arc/erase_semantics/`.

## Expected vs observed

| Condition | Preregistered expectation | Observed | Verdict |
|---|---|---|---|
| C1: E1 only (protection active) | Residual r_prot = r_base^(1−κ) > r_base; readout MAY remain ≥41.5 Hz | Residual **0.0656–0.0657** (raw expected 0.0619–0.0652; small excess = Jensen effect of per-edge κ on the convex exponential, evaluated pre-snap as preregistered). Readout **0.0 Hz** in all 4 runs | Protection confirmed at the weight level; **"report as unexpected" clause triggered for readout** (see below) |
| C2: E2 → E1 (deprotected erase) | Readout <41.5 Hz, non-recovery | **0.0 Hz immediate and delayed** in all 4 runs | PASS — non-recovery verified (E4) |
| C3: E3 sidecar clear | Association intact ≥41.5 Hz; subsequent E1 behaves as C2 | Readout after sidecar clear **77–89 Hz** (intact); subsequent erase **0.0 Hz** (= C2) | PASS — sidecar removal ≠ association erasure |
| C4: detached baseline | Matches C2; mismatch = blocking defect | **0.0 Hz immediate and delayed**, exactly matching C2 in every paired run | PASS — no blocking defect |

## The one preregistered "report as unexpected" outcome (C1 readout)

C1 retained ~6.6 % of footprint weight (protection working as specified) yet post-erase readout was 0.0 Hz in all four runs. The preregistration required this to be reported if readout fell below threshold despite residual > r_base. Mechanistic explanation: above-threshold MN9_L retrieval requires substantially more than ~6.6 % of the acquired footprint weight (nonlinear spiking readout), so **weight-level protection does not imply retrieval-level persistence at erase amount 1.0**. This is a scope-limiting finding, not an incident: C1's readout expectation was permissive, and the weight-residual relation held as preregistered. Operational consequence: at full erase amount, consolidation protection alone does not keep an association retrievable; partial-erase protection levels (the Gate-1 regime) are the domain where retrieval-relevant protection was demonstrated.

## Conclusions (bounded)

1. **The four operations are genuinely separate and behave as preregistered:** protected erase (weight-level residual), deprotection (C/M clearing) enabling full erasure with verified non-recovery, sidecar removal leaving the association intact but unprotected, and non-recovery verification (immediate + delayed, wrong-cue, non-footprint integrity).
2. **C2 == C4 exactly** — deprotected consolidated erase is indistinguishable from baseline erase; no hidden consolidation state interferes with erasure after deprotection.
3. **No unexpected persistence after deprotected erase**; no incidents; activation remains ACTIVE within the restricted scope.
4. Bounded limitation: retrieval-level persistence under protected full-amount erase is not supported (C1 readout finding), and this is now documented as an operational expectation rather than left implicit.
