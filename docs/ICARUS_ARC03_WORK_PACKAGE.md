# ICARUS-ARC-03 — FANC Functional Qualification (WORK PACKAGE — design + preregistration; NOT EXECUTED)

**Objective (per reviewer adjudication 2026-12-11):** establish whether FANC can support a scientifically interpretable acquisition, retrieval and consolidation experiment. **Functional qualification is the entire objective; consolidation replication is explicitly out of scope for this WP.**

## Authorization boundary (reviewer decision, recorded verbatim in intent)

- WP design + preregistration preparation: APPROVED.
- Adapter implementation: **awaiting reviewed scope** — the adapter scope below is the scope submitted for review; no adapter code is written until this WP is adjudicated.
- Functional qualification experiments on FANC: **NOT AUTHORIZED**.
- Consolidation experiments on FANC: NOT AUTHORIZED. Run-007 changes: NOT AUTHORIZED. Homeostasis: NOT AUTHORIZED. Restricted I2 activation on run-007 remains ACTIVE and unchanged.

## Workstreams

| WS | Objective | Deliverable |
|---|---|---|
| WS1 | Adapter qualification: FANC ingestion, identity preservation, deterministic execution | `ICARUS_ARC03_ADAPTER_SPEC.md` (this WP, §Adapter scope) + qualification results after authorization |
| WS2 | Synapse normalization established and FROZEN before functional results | Normalization rule in `ICARUS_ARC03_PREREG.md` §Normalization (frozen now) |
| WS3 | Cue qualification: functionally responsive gustatory input populations | Per-cue qualification records |
| WS4 | Readout qualification: motor/readout populations with demonstrated functional responses | V1–V6 records on FANC |
| WS5 | Admission adjudication under independently reviewed functional acceptance criteria | `ICARUS_ARC03_ADMISSION.md` |

## Three strict requirements (reviewer's A/B/C, adopted verbatim as binding)

- **A. No MN9_L transfer:** FANC gets its own functional readout, innate baseline, and threshold calibration. MN9_L's 41.5 Hz threshold, weight scale, drive paradigm, and trial structure do not transfer; every such constant is either re-derived on FANC by preregistered rule or explicitly listed as a preregistered new choice made before any functional result is observed.
- **B. Structural ≠ functional:** measured gustatory→motor structural paths only make a candidate worth testing. Information transmission and retrieval are demonstrated only by the functional criteria in the prereg.
- **C. Normalization before functional results:** the synapse-count→weight rule is frozen in the prereg (§Normalization) BEFORE any V1–V6 execution. Post-hoc normalization adjustment = protocol incident requiring fresh adjudication.

## Adapter scope (submitted for review; implementation only after adjudication)

- New file `fly/fanc.py` (additive, isolated): loads the preserved v1816 parquets (`results/ica_arc/arc02/candidates/fanc_v1816/`), builds a sparse CSR directed graph on CAVE root ids, exposes the same node-id/rates interface contract as `FlySubstrate` for reuse of the simulation engine. **No modification to run-007 data, `fly/api.py`, or any existing substrate file.**
- Substrate provenance pin: materialization v1816, file list + byte sizes already recorded; adapter refuses any other version.
- Proofread status recorded per used neuron in every artifact.
- Identical-seed execution determinism is an adapter qualification requirement (WS1), tested before any functional measurement.
