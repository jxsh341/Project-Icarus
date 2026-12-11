# ICARUS-ARC-03 — Adapter Implementation & Structural Qualification Report

Executed under authorization of digest `2e449bd9f3fc8ade364a275b5c947e940bd0366faa5227ec4686888559eef63d` (prereg commit `1b5e8c8`): **adapter implementation + static/unit testing + deterministic structural qualification only.** **No functional experiments were executed** — no innate-baseline runs, no cue presentation, no readout V1–V6 execution, no consolidation, no retrieval-persistence measurements. The adapter exposes no simulation/cue surface at all (enforced by `test_no_simulation_surface`).

## 1. Implementation commit and tree

Implementation commit `7a11ea0` (adapter + tests + artifacts); working tree clean at submission. Files added: `fly/fanc.py`, `tests/test_fanc.py`, `results/ica_arc/arc03/` artifacts. **No existing file in `fly/` was modified** (additive-only; `fly/api.py`, `HebbianRule`, `V_CLIP`, I2 parameters untouched).

## 2. FANC v1816 source identity and provenance

Pin enforced in code (`verify_provenance`): all 5 source parquets present with recorded byte sizes; SHA-256 of each recorded in `results/ica_arc/arc03/fanc_v1816_provenance.json`; materialization v1816 (CAVE, Lee lab public bucket, CC BY 4.0). The adapter refuses any other version or size drift.

## 3. Structural identity and connectivity preservation

- **21,976 valid CAVE root ids** loaded (unique, 18-digit namespace — disjoint from run-007 bodyIds by construction and by measured 0-overlap in ARC-02).
- **598,890 of 598,890 source connection pairs mapped** into the valid subgraph (100 %; every pair's endpoints are valid ids — the ≥3-synapse threshold table contains no dangling references).
- Directed weighted CSR graph, sorted indices; per-neuron class annotations (>20,000 classified) and proofread status recorded.

## 4. Frozen K value and derivation

**K = 1.2426698691192237**, computed once from structural medians:
- run-007 pristine matrix median nonzero weight: **2.0**
- FANC v1816 median log1p synapse count: **1.6094575** (median count 4)
- Rule (frozen in prereg before any functional result): `w = log1p(num_synapses) × K`; recorded in `results/ica_arc/arc03/normalization_K.json`; result-driven adjustment is a protocol incident. Median normalized FANC edge weight: 2.227 (scale alignment only).

## 5. Determinism and reproducibility

- Two independent ingestions: identical node-id order, matrix nnz-equal, identical weight-matrix hash, identical K — **deterministic** (`test_determinism`).
- Identity round-trip through save/load: matrix bit-identical, hash equal (`test_identity_roundtrip`).
- Normalization invertibility: every edge weight inverts to an integer synapse count in [3, 870] (`test_frozen_normalization`).

## 6. Run-007 hash integrity

`weight_matrix_hash(run-007 pristine) == 384406e9278ae0c0` verified before and after all adapter work (`test_run007_hash_integrity`). Frozen SiR-ICE evidence untouched.

## 7. Test results

- FANC adapter suite: **8/8 passed** (provenance pin, ingestion scale, identity preservation, frozen normalization, determinism, round-trip, run-007 integrity, no-simulation-surface).
- Full repository suite: **218 passed, 0 failed** (includes all pre-existing tests — no regressions).

## 8. Functional-experiments confirmation

**Confirmed: zero functional experiments executed.** No simulation was run on the FANC graph; the adapter class has no `present_cue`/`run_trial`/`step`/`attach_consolidation` surface. Innate-baseline, cue-qualification, and readout V1–V6 remain gated pending a separate execution authorization.

## Status

Restricted I2 activation on run-007 remains ACTIVE and unchanged. Homeostasis, full-regulator activation, and unrestricted production remain unauthorized. Awaiting adjudication of this report; functional qualification requires a separate decision naming the prereg digest.
