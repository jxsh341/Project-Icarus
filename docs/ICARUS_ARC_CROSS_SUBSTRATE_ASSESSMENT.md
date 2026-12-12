# ICARUS-ARC — Cross-Substrate Research Assessment (design-only; no experiments authorized or proposed for execution)

**Question:** what do the FANC findings (ARC-02/03/03B) tell us about transferring ICARUS-ARC-01 mechanisms across connectomes? The transfer pipeline decomposes into five levels with distinct evidence requirements; FANC qualification stopped between levels 2 and 3.

## The five levels, with FANC's measured position

| Level | Requirement | FANC v1816 status | Evidence |
|---|---|---|---|
| **L1 Structural compatibility** | Independent specimen, complete cell-level graph, deterministic ingestion, frozen weight normalization | **ACHIEVED** | S1 PASS (provenance: female specimen, different lab/method/infrastructure); S2 PASS (0/21,976 id overlap measured); 1,721,933-edge ≥1-synapse graph 100 % mapped; K = 2.8853900817779268 frozen; determinism + round-trip verified; run-007 hash untouched throughout |
| **L2 Functional cue transmission** | Cue activation propagates measurable activity into the downstream circuit | **ACHIEVED** | 1-hop targets fire under the qualified regime (23–25/203) with 0 Hz spontaneous baseline; wrong-cue population (structurally disconnected) stays 0 Hz |
| **L3 Learning-rule engagement & synaptic modification** | The armed plasticity rule measurably modifies the association footprint | **NOT MEASURED** — the qualification stopped here | Acquisition ran 20 trials under the armed engine-default rule with zero incidents, but **no direct evidence of intended synaptic change was collected**: no footprint Δw measurement was part of the frozen ARC-03B gates. Learning in FANC is neither demonstrated nor excluded |
| **L4 Readout expression** | Learned modification propagates to a validated readout above a frozen threshold | **FAILED** | V3: post-acquisition readout 0.0 Hz in all 16 runs while the 1-hop reference fires; V6 non-calibratable (no positive zero-disagreement threshold); both readout candidates rejected |
| **L5 Memory persistence & interference resistance** | The ARC-01 consolidation mechanism (κ-attenuated decay protection) shows its retention/interference effects on the new substrate | **NOT REACHED** | Blocked by L3/L4; no consolidation experiment was ever authorized on FANC |

## Where exactly FANC stopped, and why the boundary is where it is

The stop is **between L2 and L4, with L3 unmeasured**. Two regimes were tried under one terminal protocol each:

- The engine-default regime (ARC-03, digest 6249c23c) failed at L2/L4 jointly: bistable cue-evoked baseline (0–152 Hz without acquisition) and acquisition guard overflow (1.05–1.30M spikes/trial). Both failures operationally resolved under the ARC-03B grid-selected regime (100 Hz × 20 neurons) — **operational resolution only; the underlying causes remain undetermined**.
- The qualified regime then exposed the true boundary: **transmission without measurable readout expression**. Cue activity reaches 1-hop targets; nothing measurable reaches 2-hop motor readouts after 20-trial engine-default acquisition.

Three candidate explanations exist for the L4 failure, and the ARC-03B evidence does not distinguish them: (i) **L3 failure** — η = 1e-4 × 20 trials produces Δw too small against FANC's K-normalized weight scale to matter; (ii) **path-strength failure** — the 1-hop→motor connections in the measured pathways are too few/weak to propagate; (iii) **readout-threshold failure** — propagation occurs but below any sensible readout criterion. Distinguishing (i) from (ii)/(iii) is the single most informative missing measurement, and it is a **weight-level (structural) measurement, not a readout gate**.

## What any future independent-substrate qualification would need (evidence checklist)

1. **L1 package** (from ARC-02/03, reusable as a template): specimen provenance table, measured id overlap, complete cell-level graph accounting (raw records → unique pairs → retained → excluded with reasons), frozen K from structural medians, determinism + round-trip proof, pristine-hash integrity of all pre-existing substrates.
2. **L2 package**: structurally nominated cue and readout candidates; measured spontaneous silence AND cue-evoked baseline silence on all calibration seeds (the O1 lesson: spontaneous silence alone is insufficient); measured 1-hop transmission (the O2 lesson: a preregistered stimulus grid with mechanical selection, not iterative reduction).
3. **L3 package (new requirement — FANC never produced one):** direct post-acquisition footprint measurement — Δw on the registered association's edges under the armed rule, per seed, with the weight-scale context (Δw relative to K-normalized edge weights), separating "rule engaged" from "rule engaged but sub-threshold for propagation."
4. **L4 package:** V1–V6 with disjoint calibration/validation, frozen thresholds, zero held-out disagreements (as adjudicated in ARC-03/03B).
5. **L5 package:** only after L3+L4 — the ARC-01 dose-response and erase-semantics designs, reused verbatim, with per-substrate threshold derivation.

**Terminal-protocol discipline:** ARC-03B is terminal; none of the above may be executed on FANC without a new preregistration and explicit authorization naming its digest.

## What the FANC episode already establishes about transfer (bounded)

- Structural compatibility is **transferable methodology** (provenance audit → overlap measurement → mechanical regime selection), not a guarantee of functional transfer.
- Spontaneous silence ≠ functional baseline silence (O1); structural paths ≠ transmission (MN9_R lesson, re-confirmed); transmission ≠ learning expression (ARC-03B). Each level's evidence is independent; none can be inferred from the level below.
- Regime adaptation across graph densities is necessary and can be done preregisterably (the grid method worked exactly as specified).
