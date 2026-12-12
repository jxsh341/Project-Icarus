# ICARUS-ARC-01 — Programme Status (2026-12-11, all adjudications accepted)

## Defensible claim

**ICARUS-ARC-01 demonstrates consolidation-dependent weight protection and cue-dependent retrieval persistence on the run-007 substrate, measured through the validated MN9_L readout (10331, 41.5 Hz criterion).**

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

## Evidence ledger (accepted, main branch)

| Stage | Result | Commit |
|---|---|---|
| Implementation + Gate 3 + merge | Consolidation-only I2 on main, opt-in, detached-by-default | `5b1aa51`, `00fa260` |
| Production activation | Corrected activation ACTIVE; rollback drill 8/8; incident preserved and adjudicated | `ea10281` |
| Operational evidence | 3/3 nominal runs, retrieval 83–85 Hz, κ ≈ 0.89, baseline-equivalent | operational series |
| Erase semantics | 16/16 runs: protected erase leaves ~6.6 % residual WITHOUT retrieval persistence; deprotected erase 0 Hz; sidecar clear distinct; detach restores baseline | `a267b47` |
| Partial-erase dose-response | 48 runs, zero incidents. **a\* = 0.6** on GNG521; protected retrieval persists at a ≤ 0.4 (one run 51/44 Hz near threshold), fails at 0.6 despite ~19.5 % residual | `cb1ae24` |
| Boundary generalization (cues) | 72 runs, zero incidents. **Boundary is CUE-DEPENDENT:** GNG491 a\* = 0.4, GNG380 a\* > 0.6, GNG557 qualified (6–8 Hz baseline, no functional boundary). Weight-level residuals cue-uniform (0.580/0.336/0.195) | `d59fea4` |
| Alternative readout validation | 48 runs, zero incidents. **MN9_R (16949) REJECTED at V3:** 0 Hz in every probe despite 2-hop structural paths; V6-amended disjoint calibration/validation split honoured; MN9_L remains sole validated readout | `3afa4d4`, `af561be` |
| Substrate-generalization readiness | **run-006 REJECTED as second substrate:** same male-cns:v0.9 specimen, 58.6 % node overlap measured; S1–S5 acceptance gates preregistered; no independent substrate exists locally | `2baf9f1` |
| ARC-02: independent substrate acquisition | **FANC v1816 acquired + CONDITIONALLY ADMITTED at infrastructure level:** provenance-based independence, measured 0/21,976 id overlap, structural audit executed; same-specimen candidates rejected | `777db60` |
| ARC-03: adapter + structural qualification | **PASS:** additive `fly/fanc.py`, ≥1-synapse graph 1,721,933 edges 100 % mapped (connectivity denominator reconciled), K frozen 2.8853900817779268 | `777e732`, `cb59a91` |
| ARC-03 functional | **TERMINATED — INCIDENT:** stability guard 4/4 calibration acquisitions; V2 bistable baseline (0–152 Hz without acquisition); both readouts rejected; execution stopped per stop conditions | `f9024c8` |
| ARC-03B: stimulus-regime qualification | **Terminal:** grid-selected regime (100 Hz × 20) operationally resolved O1 + O2 (baseline silent, guard silent, all 16 runs) but **V3 FAIL — transmission without measurable readout expression** (1-hop spiking = transmission only; learning NOT demonstrated in FANC); V6 non-calibratable; both readouts rejected; functional-qualification gap documented | `d8733cd`, `e9a19cc` |

## Evidence position by dimension

| Dimension | Status |
|---|---|
| Consolidation-dependent weight protection | Demonstrated (residual relation pre-snap, Jensen effects reported) |
| Retrieval persistence after partial erasure | Demonstrated, **cue-dependent** |
| Deprotected erasure | Retrieval abolished across all tested nonzero amounts |
| Cue generalization | Demonstrated with qualifications (GNG557 separately qualified) |
| Readout generalization | **Not established** (MN9_R rejected; no second candidate) |
| Substrate generalization | **Not tested** — FANC structurally qualified, functionally qualification-terminated (transmission without expression; learning not demonstrated); see ARC-02/03/03B ledger rows and `ICARUS_ARC_CROSS_SUBSTRATE_ASSESSMENT.md` |
| General cognitive capability | Not demonstrated |

## Operational status

- Restricted I2 activation: **ACTIVE** within validated envelope (20-trial + sugar-drive research workloads).
- MN9_L: sole validated readout. Run-007: sole validated substrate.
- Homeostasis: EXCLUDED. Full regulator: NOT AUTHORIZED. Unrestricted production: NOT AUTHORIZED.
- Gate-1 R_B deviation (2/8 binding-control repetitions) remains permanently attached to the scientific claim.
- First-activation incident remains in `incidents.jsonl`; diagnostic resolution recorded separately.
- `results/ica_arc/production_readiness/operational_evidence.jsonl` — independent authorized runs; any anomaly suspends activation.

## Open research dependencies (not parameter-tuning problems)

1. **FANC functional qualification: TERMINATED — gap LOCATED** (ARC-03B `d8733cd`, adjudicated `e9a19cc`; P1 `605caa3`). The grid-selected regime (100 Hz × 20) operationally resolved both ARC-03 failure conditions, but V3 FAILED — transmission without measurable readout expression; V6 non-calibratable; both readouts rejected. **P1 (digest 46066715; 8/8 runs; **WITH A RECORDED EXECUTION-INTEGRITY DEVIATION — TWO CALIBRATION RUNS RE-EXECUTED AFTER THE INTERRUPTED ATTEMPTS PRODUCED NO OUTPUT, WHICH THE PROTOCOL'S UNQUALIFIED "ONE PASS; NO RE-RUNS" RULE DID NOT PERMIT AND WHICH NO ADJUDICATION COVERED; NO COMPLETED MEASUREMENT WAS REDONE, THE MEASUREMENTS ARE NOT IMPAIRED, BUT THE RE-EXECUTED RUNS ARE THE RUNS THAT DETERMINED BAND (c) — SEE `docs/ICARUS_ARC_P1_EXECUTION_INTEGRITY_DETERMINATION.md`**) then measured the complete eligible edge set (373 cue→1-hop candidates) and returned band (c) ENGAGEMENT on all 4 calibration seeds (worst-case rule), confirmed by validation replication: the armed rule modifies ~27–30 % of eligible edges from trial 1 at 458–683 equivalent synapses (median Δs_equiv, fractional K-units) — learning-rule engagement (L3) is RULED OUT as the bottleneck. The FANC gap lives in propagation/readout (L4)**. **P2 (`460cda0`, computational) ranked the L4 bottleneck; P3 (digest decea6d4, `9220846`, one pass, 8/8 runs, all replay comparators passed) then MEASURED it and is CLOSED as a completed evidence layer (adjudicated 2026-12-12): under the reproduced ARC-03B conditions the strongest downstream intermediate j\* was never recruited — H2 CONFIRMED (all 4 calibration runs, validation replication 8/8), DELIVERY-ZERO (no J intermediate fired at any probe), H1 INDETERMINATE (no drive to compare). The cue-activated 1-hop population and the readout-feeding intermediates are DISJOINT: recruitment overlap (H2) is the operative, experimentally supported bottleneck; H1 (structural downstream weight deficit) remains structurally documented but functionally indeterminate — it is neither disproven nor irrelevant; H3 untested (intermediates never recruited). The P1/P3 seed-space separation stands: potentiation occurred (P1, reaching the route intermediates in its own seed space) but potentiation did not guarantee recruitment of the downstream pathway (P3, frozen ARC-03B seeds); the P1 execution-integrity deviation remains attached to P1's formal calibration classification and P3's clean execution does not retrospectively remove it. Standing boundary for all subsequent reports: exact-equality comparators support, but do not prove, identical internal trajectories — the strongest defensible statement is "under reproduced ARC-03B conditions, readout-feeding intermediates were not recruited; this supports, but does not prove, the same recruitment failure in the original historical executions."**

**Adjudicated programme position (2026-12-12):** L1 structural qualification ✓ → L2 learning-rule engagement ✓ (P1, with integrity caveat) → L3 pathway-weight analysis ✓ (P2) → L4 recruitment **BLOCKED** (P3 confirmed the recruitment-overlap bottleneck) → L5 readout expression not reached (no downstream drive delivered). FANC is still not functionally qualified; ARC-03B's terminal rejection remains intact; P3 is terminal and authorizes no follow-on intervention. Any recruitment-focused experiment requires a separately reviewed protocol and explicit authorization.
2. **Functionally grounded alternative readout on run-007** — MN9_R rejected at V3; no further candidate search without functional grounding.
3. **Activity-gated homeostasis** — separate research proposal only, motivated by the Gate-2 trade-off (H4: zero flexibility cost but only 7 % regulation); Gate 2 remains negative.

Each requires its own preregistration and explicit execution authorization. No experiment may be manufactured from non-independent data to fill these gaps.
