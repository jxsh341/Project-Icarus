# ICARUS-ARC — Boundary-Generalization Results (EXECUTED vs digest a4641b2, prereg 266dfbf)

72 runs (3 cues × 3 amounts × 2 conditions × 4 paired runs), identical seeds per run index across cells. **Zero incidents.** All controls pass: deprotected retrieval lost at every nonzero amount, wrong-cue (other study cues + GNG521) < 41.5 Hz everywhere, non-footprint hashes unchanged, detach flushed in all 72 runs, guard silent. Aggregate: `results/ica_arc/boundary_gen_results.json`; all 72 per-run records committed. GNG521 (a\* = 0.6) is the reference and was not re-run.

## Headline: the protected-retrieval boundary is CUE-DEPENDENT, not a mechanism constant

| Cue | Post-acq (Hz) | a\* | Verdict (preregistered definitions, unaltered) |
|---|---|---|---|
| GNG521 (reference) | 81–88 | 0.6 | — |
| GNG491 | 73–77 | **0.4** | SHIFTED (earlier boundary) |
| GNG380 | 81–85 | **>0.6** | SHIFTED (protected retrieval preserved at every tested amount) |
| GNG557 | **6–8** | 0.2 (mechanical) | SHIFTED **but qualified**: no above-threshold baseline retrieval exists, so this is cue-level acquisition weakness, NOT a functional-persistence boundary of the GNG521/GNG491 kind |

## Per-cue run-level tables (protected immediate Hz / residual)

**GNG491** (37–38-edge footprints, κ ≈ 0.89): a = 0.2: 74, 73, 62, 63 / 0.580; a = 0.4: 0, 0, 0, 25 / 0.336; a = 0.6: 0, 0, 0, 0 / 0.195.
**GNG380** (κ ≈ 0.89): a = 0.2: 88, 61, 89, 82 / 0.578–0.580; a = 0.4: 89, 89, 85, 90 / 0.335–0.336; a = 0.6: 86, 84, 84, 83 / 0.194–0.195 — **protected retrieval preserved at all tested amounts; no extrapolation beyond 0.6 made**.
**GNG557** (8-edge footprints): post-acq 6–8 Hz; protected immediate 0–1 Hz at every amount; residuals match the same pre-snap relation (0.580/0.336/0.195).

Residual relation holds per cue (pre-snap `r_base_raw^(1−κ)`, Jensen effects reported, never corrected): identical residuals at matched amounts across cues, while readout outcomes diverge — the weight-level mechanism is uniform; the retrieval-level boundary is not.

## Findings (bounded)

1. **Weight-level protection is cue-uniform; retrieval-level persistence is cue-dependent.** The same residual fractions co-occur with a\* = 0.4 (GNG491), a\* = 0.6 (GNG521), and a\* > 0.6 (GNG380). The boundary is therefore a property of the cue's footprint/readout pathway, not a constant of the consolidation mechanism.
2. **Baseline retrieval strength matters more than residual fraction alone.** GNG380 (post-acq 81–85 Hz) retains retrieval at residuals where GNG491 (73–77 Hz) and GNG521 (81–88 Hz) do not; footprint size and pathway geometry differ per cue, so no single residual threshold describes all cues.
3. **GNG557 is reported with its qualification intact**, not pooled as an early boundary: it never reaches the retrieval criterion after acquisition, so the functional-persistence question does not apply to it in this regime.
4. **Scope:** cue-independence claims are limited to run-007 + MN9_L + this decay protocol. Readout and substrate generalization remain separate open requirements, exactly as preregistered.

## Status

Restricted I2 activation remains ACTIVE. No incidents, no protocol deviations, no scope expansion. Homeostasis, full-regulator behaviour, and unrestricted production deployment remain unauthorized.
