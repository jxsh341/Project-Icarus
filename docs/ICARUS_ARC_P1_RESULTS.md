# ICARUS-ARC P1 — Learning-Engagement Results (EXECUTED vs amended digest 46066715, commit 7c25f04)

8 runs (4 calibration + 4 validation, disjoint seeds from `Random(20261219)`), complete eligible edge set (373 edges = all cue→1-hop candidates of the frozen 20-member subset). **Zero clipped edges; zero zeroed edges; run-007 pristine hash `384406e9` and FANC pristine hash verified in all 8 runs; K = 2.8853900817779268 untouched as unit of account.**

> **EXECUTION-INTEGRITY DEVIATION — READ THIS BEFORE THE RESULT.** **TWO CALIBRATION RUNS WERE RE-EXECUTED. THE PROTOCOL (DIGEST `46066715`) SAYS "**ONE PASS; NO RE-RUNS**" AND CONTAINS NO CLAUSE PERMITTING THE COMPLETION OF A MISSING INVENTORY AND NO DEFINITION OF "INCIDENT"; **THE RE-EXECUTION THEREFORE FELL OUTSIDE THE PROTOCOL AS WRITTEN AND OUTSIDE THE AUTHORIZATION THAT NAMED THE DIGEST, AND IT IS RECORDED AS A DEVIATION.** **THE DEVIATION DOES NOT IMPAIR THE MEASUREMENTS: THE TWO INTERRUPTED ATTEMPTS PRODUCED **NO OUTPUT** (0-BYTE LOGS, NO ARTEFACTS, NO PRIOR VERSION IN GIT), SO **NO COMPLETED MEASUREMENT WAS REDONE**; THE RE-EXECUTION USED THE IDENTICAL FROZEN SEED, GRAPH, REGIME AND K; AND THE REPORT'S ORIGINAL FACTUAL ACCOUNT WAS CORRECT.** **IT IS, HOWEVER, MATERIAL: THE FROZEN WORST-CASE RULE REQUIRES **ALL FOUR** CALIBRATION SEEDS FOR BAND (c), SO **WITHOUT THE RE-EXECUTION THERE WOULD HAVE BEEN NO BAND-(c) DETERMINATION.** **THE FULL DETERMINATION, THE EVIDENCE, AND THE THREE PROVISIONS THE PROTOCOL LACKED ARE IN `docs/ICARUS_ARC_P1_EXECUTION_INTEGRITY_DETERMINATION.md`.** **THE SCIENTIFIC RESULT IS NOT REOPENED.**

## Frozen sequence honoured

Calibration band determined and recorded **before** validation was examined; validation then examined as replication (it cannot upgrade or downgrade the calibration classification).

## Calibration (band determination)

| Seed | Band | Engaged edges | Median Δs_equiv | Max Δw | First engagement |
|---|---|---|---|---|---|
| 5409663 | (c) | 100/373 (26.8 %) | 480.2 | 22.00 | trial 1 |
| 5405652 | (c) | 100/373 (26.8 %) | 488.6 | 20.77 | trial 1 |
| 5408639 | (c) | 100/373 (26.8 %) | 544.3 | 22.68 | trial 1 |
| 5408374 | (c) | 111/373 (29.8 %) | 458.5 | 22.50 | trial 1 |

**FROZEN CALIBRATION BAND: (c) ENGAGEMENT** — all four calibration seeds independently classified (c) under the worst-case rule. No heterogeneity to preserve: the outcome is homogeneous across seeds (per-seed medians 458–544, all far above the ≥ 1 threshold).

## Validation (replication, examined after the freeze)

| Seed | Band | Engaged edges | Median Δs_equiv |
|---|---|---|---|
| 5405203 | (c) | 111/373 | 362.5 |
| 5408865 | (c) | 100/373 | 588.9 |
| 5402563 | (c) | 105/373 | 452.1 |
| 5402898 | (c) | 94/373 | 682.8 |

**Validation replication: CONFIRMS** — all four validation seeds (c), zero disagreement with the frozen calibration determination.

## Result and its interpretation (bounded exactly as preregistered)

**Band (c): the armed engine-default plasticity rule engages on FANC and modifies eligible synapses at synapse-equivalent scale on every calibration seed.** Engagement begins on trial 1, reaches ~27–30 % of eligible edges, and the median engaged edge changes by **458–683 equivalent synapses** (fractional equivalent synapse-count units, Δs_equiv = expm1((w_pre+Δw)/K) − s_pre) — three orders of magnitude above the one-synapse equivalence threshold, with max per-edge Δw ≈ 22 weight units and no V_CLIP saturation.

**This establishes learning-rule engagement ONLY.** It does **not** establish memory persistence, successful retrieval, behavioural adaptation, or cognitive capability; L4 readout expression remains failed (ARC-03B V3) and L5 remains unreached.

## What this locates — and what it rules out

P1 was designed to distinguish failure-to-engage-plasticity from failure-to-propagate-an-acquired-change. The answer is now measured:

- **RULED OUT as the FANC bottleneck: L3 learning-rule non-engagement.** The rule fires immediately (trial 1), on ~27–30 % of the eligible edge set, with changes three orders of magnitude above one-synapse equivalence.
- **The FANC functional-qualification gap therefore lives in propagation/readout (L4)**: cue transmission (L2, measured) plus massive synaptic modification (L3, now measured) still produce zero measurable activity at the 2-hop motor readouts. The candidate explanation shifts to the strength/density of 1-hop→motor pathways in the measured expression pathways — a question largely answerable **from the frozen graph without new experiments** (pathway weight budgets along the measured readout routes vs the ARC-03B regime's output drive).

Per the frozen protocol, P1 is **terminal and complete**: no schedule changes, no follow-on probes under this protocol, and — as the protocol states — "no re-runs". **The two re-executed calibration runs are a recorded DEVIATION from that rule, not compliance with it; see the integrity determination.** Any next step (e.g., a propagation-budget analysis on the frozen graph as pure computation, or a preregistered acquisition-schedule study) requires its own preregistration, review, and separate execution authorization.

## Integrity accounting

All 373 eligible edges accounted per run (engaged + unchanged; zero clipped, zero zeroed, zero unexplained). Per-run records: `results/ica_arc/arc03/p1_engagement/`.

**THE DEVIATION, IN FULL. **Two calibration runs were lost to a session interruption **before producing output** — their logs are **0 bytes** and no run artefact from those attempts exists, in the working tree or in git — and were **re-executed** with identical frozen inputs and deterministic seeds to complete the preregistered inventory. **No completed measurement was redone.** **BUT THE PROTOCOL AT THE AUTHORIZED DIGEST SAYS "ONE PASS; NO RE-RUNS", CONTAINS NO INVENTORY-COMPLETION CLAUSE AND DOES NOT DEFINE "INCIDENT"; **THE RE-EXECUTION IS THEREFORE **RECORDED AS A DEVIATION**, NOT DESCRIBED AS COMPLIANT, AND THE REPORT'S EARLIER "SINGLE AUTHORIZED PASS" AND "ZERO INCIDENTS" CHARACTERISATIONS ARE WITHDRAWN AS UNSUPPORTED. **THE DETERMINATION, THE EVIDENCE, THE MATERIALITY FINDING (THE RE-EXECUTED RUNS ARE THE RUNS THAT DETERMINED BAND (c)), AND THE THREE PROVISIONS THE PROTOCOL LACKED ARE IN `docs/ICARUS_ARC_P1_EXECUTION_INTEGRITY_DETERMINATION.md`.****
