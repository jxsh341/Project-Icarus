# ICARUS-ARC-03 — Extended Structural Input Requalification (prereg amendment, NOT functionally executed)

Resolves the structural-input decision left open by the final structural adjudication: sub-threshold connection inclusion. **Adapter + normalization changes are structural, preregistered, and outcome-blind; no functional experiment of any kind was executed.**

## Decision and measured basis

- Measured fact: run-007's pristine graph **includes 1-synapse connections** (min weight 1.0; 93,182 single-synapse edges). The publisher's ≥3-threshold table was therefore NOT structural parity.
- Preregistered amendment: FANC structural input **extended to ≥1 synapse** via the publisher's full synapse-level table (45,055,925 records, 786 MB, acquired with exact size match to the provenance pin).
- **New structural input: 31,481,536 aggregated directed pairs (≥1 synapse) → 1,721,933 retained with both endpoints among the 21,976 valid cells — 100 % mapped, zero loss** (endpoints outside the valid set are the same non-cell roots already accounted for in the ARC-03 reconciliation).

## Frozen normalization (requirement C maintained)

- **New frozen K = 2.8853900817779268** = 2.0 (run-007 median nonzero weight, unchanged) / 0.6931… (extended-table median log1p synapse count; median pair = exactly 1 synapse, as expected at ≥1 aggregation).
- Same frozen rule `w = log1p(num_synapses) × K`; computed once from structural medians; recorded in `results/ica_arc/arc03/normalization_K.json` with the superseded K = 1.2426698691192237 (≥3 graph) preserved for provenance; **frozen before any functional result is observed**; no result-driven adjustment possible — no functional results exist.

## Structural qualification results (extended graph)

- Ingestion determinism: two independent loads — identical node order, matrix, weight hash, K. **PASS**
- Identity round-trip save/load: bit-identical. **PASS**
- Normalization invertibility: every edge weight inverts to an integer synapse count in [1, 870]. **PASS**
- Run-007 hash integrity: pristine `384406e9` unchanged before and after all work. **PASS**
- Provenance pin: all 6 pinned files verified (sizes + SHA-256). **PASS**
- Tests: FANC suite 8/8; full repository suite **218 passed, 0 failed** (7 m 15 s) on the extended adapter — no regressions.

## Authorization status

Structural input definition is now **resolved and frozen within the protocol** as required by the adjudication. Functional execution (innate baseline, cue qualification, readout V1–V6) remains **NOT AUTHORIZED** — it requires a separate decision naming the amended protocol digest:

`6249c23c40ada55055646a1c46a78a5ed8b6231df1224430b11b22dfb446b35a`

Restricted I2 activation on run-007 remains ACTIVE and unchanged. Homeostasis, full-regulator activation, and unrestricted production remain unauthorized.
