# ICARUS-ARC-02 — Structural Compatibility Assessment: FANC v1816 (WS3, executed on acquired data)

Source tables acquired 2026-12-11 from `gs://lee-lab_female-adult-nerve-cord/CAVE/v1816/` (CC BY 4.0), preserved under `results/ica_arc/arc02/candidates/fanc_v1816/` with the audit JSON.

| Property | Measured finding | Compatibility |
|---|---|---|
| Neuron identity | 21,976 valid CAVE root ids, unique, stable per materialization; `valid` flags + superceded_id lineage recorded | PASS |
| Directed connectivity | 1,878,389 directed pre→post pairs (`pre_root_id`, `post_root_id`) | PASS |
| Synaptic weights | `num_synapses` per pair, range 3–870, median 4 (≥3-synapse threshold table); full unthresholded + per-neuropil tables available in the same bucket | PASS — weights directly available; mapping to the substrate's weight scale is an adapter-level normalization, preregistered before use |
| Neuron metadata | 79,639 annotation rows: primary class (15,645 central, 3,804 sensory, 532 motor, 1,969 glia, 28 efferent non-motor), motor subtypes (386 leg, 60 wing, 44 neck, 34 haltere, 4 spiracle), hemilineage, publications, proofread status | PASS — population classification supported |
| Network representation | Pair list converts directly to sparse CSR graph (same representation as run-007) | PASS |
| Simulation compatibility | Additive `FlySubstrate.from_fanc()`-style adapter can build the same matrix/node-id structure; LIF dynamics are substrate-engine properties, not data properties | FEASIBLE — adapter must be **additive and isolated; run-007 untouched** |
| Reproducibility | Source bucket, materialization version (v1816), file list with byte sizes, and licence recorded; raw parquets preserved | PASS |

## Constraints discovered (must shape any replication design)

- **VNC-only coverage:** no brain/SEZ. **No MN9/proboscis motor neurons exist in FANC annotations** (0 hits for proboscis/MN9/feeding labels) — the run-007 readout is NOT transferable even as a candidate.
- **89 gustatory sensory neurons** annotated — candidate cue populations exist for a leg/peripheral gustatory→motor assay.
- Proofreading is heterogeneous (13,665 unproofread cells in the VFB census): any replication must record proofread status per used neuron.
- Synapse-count→weight normalization must be preregistered (not tuned to reproduce run-007 outcomes).

**Verdict: STRUCTURALLY COMPATIBLE via an additive adapter, with the readout-transfer prohibition and normalization preregistration as binding constraints.**
