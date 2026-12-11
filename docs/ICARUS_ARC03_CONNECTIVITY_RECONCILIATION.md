# ICARUS-ARC-03 — Connectivity-Denominator Reconciliation (structural evidence; adapter UNCHANGED)

Resolves the outstanding discrepancy between the ARC-02 figure (1,878,389 directed pairs) and the adapter report (598,890 pairs mapped). All numbers below are measured from the preserved source tables (`connectivity_reconciliation.json`); **no adapter code or normalization change was made** — the frozen K and adapter implementation are untouched.

## 1–4. The four counts

| Quantity | Value | Source |
|---|---|---|
| 1. Raw source records in the acquired connectivity table | **1,878,389** | `…connectioncounts_countthresh3.parquet` rows |
| 2. Unique directed neuron pairs before filtering | **1,878,389** — **0 duplicate (pre, post) pairs**; the table is already pair-aggregated by the publisher | duplicate check on the table |
| 3. Pairs retained after valid-root filtering | **598,890** (both endpoints among the 21,976 valid cell root ids) | executed filter |
| 4. Pairs excluded | **1,279,499** — ≥1 endpoint not a valid cell root id | executed filter |

**Synapse-level context:** the full raw synapse table (786 MB, in the source bucket, not locally acquired) contains **45,055,925 synapse records**; the acquired pair table aggregates **11,803,885** of them into ≥3-synapse pairs. The difference is pairs below the publisher's 3-synapse threshold, which are outside the table by design — not records we dropped.

## 5. Aggregation fidelity and the nature of the exclusions

- **No aggregation was performed by us.** The publisher's table is pre-aggregated per directed pair (0 duplicates); our transform (`w = log1p(num_synapses) × K`) is 1:1 per pair — no loss, no duplication.
- **Excluded-pair categorization (executed, not assumed):** every excluded endpoint — 593,376 presynaptic, 1,032,825 postsynaptic — is **absent from `cell_ids_v2` entirely** (0 of either appear anywhere in the file), and **0 have superseded-id chains leading into the valid set**. The excluded pairs therefore connect to/from roots that are not cells in the published v1816 cell-identity set (fragment-level or non-cell segmentation roots included in the full-segmentation graph), **not renamed or reclassified valid cells**.
- **Consequently the valid-root filter lost zero recoverable cell-level connections:** the 598,890 retained pairs are the complete cell-level directed graph at the publisher's ≥3-synapse threshold for the 21,976 published cells. "598,890 of 598,890" in the adapter report was preservation of the filtered subset; this reconciliation establishes that the subset is the *entire intended cell-level source graph* under the table's threshold semantics, with the 1.28M exclusions fully accounted for as non-cell endpoints.

## Residual scope note (for the functional protocol, not a change now)

Connections with 1–2 synapses are excluded by the publisher's threshold semantics and are therefore absent from the structural graph. Whether to include them (acquiring the full 786 MB synapse table) is a preregisterable choice for the separately gated functional protocol — it must not be made post hoc, and K/normalization remain frozen either way.

## Status

Restricted I2 activation on run-007 unchanged; frozen normalization and adapter implementation unchanged; no functional experiments executed. Submitted for final structural-qualification adjudication under prereg digest `2e449bd9f3fc8ade364a275b5c947e940bd0366faa5227ec4686888559eef63d`.
