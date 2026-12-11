# ICARUS-ARC-01 — Programme Status (milestone: CONTROLLED ACTIVATION ACTIVE)

**As of 2026-12-11, main @ merge `5b1aa51` + records.** Reviewer verdict: "ICARUS-ARC consolidation-only I2: CONTROLLED ACTIVATION SUCCESSFUL — ACTIVE WITH RESTRICTIONS" — a distinct SiR programme milestone.

## Established chain

1. Arc-inspired mechanism mathematically specified (v1.1 + v1.1.1 erratum preserved).
2. Standalone implementation verified (45 Arc tests).
3. Synthetic testbed: consolidation I2 improves retention (+15.2 Hz) and interference resistance (+26.5 Hz) with zero flexibility cost.
4. Real-substrate replication (Gate 1, n=8 paired): retention +73.25 Hz (Holm 1.0e-06), interference resistance +70.25 Hz (Holm 3.1e-08), acquisition identical — **qualified by the R_B binding-control deviation (2/8), permanently attached**.
5. Homeostasis independently tested (Gate 2): NEGATIVE — regulation/flexibility trade-off unresolved; excluded from integration.
6. Consolidation-only integration (Gate 3): software acceptance + integrated Gate-1 replication, 0 final divergences; 24-divergence incident root-caused to the validation script and preserved.
7. Merge into main at exactly `8c4ba08` (`--no-ff`), 255/255 suite green on merged main.
8. Controlled activation: first-run incident (`ACTIVATION_HARNESS_REGIME_DEFECT`) preserved and adjudicated; corrected validated-regime run ACTIVE — 81.0 Hz retrieval, baseline-identical acquisition, zero new incidents.

**What is NOT established:** general memory, reasoning, cognition, improved task performance. Homeostasis excluded; full regulator prohibited; operational decay/interruption policies prohibited; unrestricted production deployment not authorized.

## Current priority: operational evidence, not scope expansion

- `results/ica_arc/production_readiness/operational_evidence.jsonl` — independent authorized runs (validated 20-trial + sugar-drive workload, I2, probe criterion, sidecar, detach, identical detached baseline comparator).
- `incidents.jsonl` remains open; any anomaly suspends activation. Original incident retained with separate adjudication.

## Flagged for future definition (not blocking current scope)

- **Erase under consolidation:** operational persistence expectations are undefined — protection (κ ≈ 0.89) mechanistically resists decay-based erasure, so the validated P3/P5 erase expectations do not directly apply to consolidated associations. Before erase is used operationally on consolidated associations, a small preregistered expectation note (what post-erase readout is expected at given κ and erase amount) is required. The operational evidence series therefore excludes erase.
- **Activity-gated homeostasis:** separate research proposal only, motivated by the Gate-2 trade-off (H4: zero flexibility cost but only 7 % regulation).
