# ICARUS-ARC-03 — FANC Functional Qualification Preregistration (AMENDED 2026-12-11 — NOT EXECUTED)

Machine-readable twin: `results/ica_arc/arc03/fanc_functional_qualification_protocol.json`; digest in `results/ica_arc/arc03/manifest.json`. **Execution is NOT authorized.**

**Amendment (structural-input definition, resolved per final structural adjudication):** the qualified v1816 graph used the publisher's ≥3-synapse table, while **run-007's pristine graph includes 1-synapse connections** (measured: min weight 1.0; 93,182 single-synapse edges). For structural parity of connection-inclusion semantics, the FANC structural input is **extended to ≥1 synapse** by acquiring the publisher's full synapse-level table (45,055,925 records, 786 MB) and re-aggregating to directed pairs at ≥1 synapse. K is **recomputed once** from the extended table's median log1p synapse count at adapter requalification (same frozen rule, same run-007 median), recorded in the manifest, and frozen **before any functional result is observed**. The prior ≥3 graph and its K (1.2427) are preserved as artifacts for provenance; the extended graph supersedes them as the structural input. No functional execution is authorized by this amendment.

## 1. Frozen decisions (made BEFORE any functional result is observed)

### Normalization (requirement C — frozen now)

- **Rule:** `w_ij = log1p(num_synapses_ij) × K`, where `K` is a single global scale fixed at adapter (re)qualification time by `K = (median nonzero weight of run-007's pristine matrix) / (median log1p synapse count over FANC pairs)`, computed once from structural data, recorded in the manifest, and never adjusted. Rationale: log1p bounds the synapse-count range without discarding it; K aligns weight *scale* only — it encodes no outcome information.
- Any deviation is a protocol incident: normalization is never tuned against measured responses.

### Frozen FANC-specific choices (each a preregistered new choice, not an MN9_L transfer — requirement A)

- Trial/duration/stimulus-amplitude parameters: adopted from the substrate engine's neutral defaults (documented in the manifest), NOT from run-007's sugar-drive regime; drive for a VNC gustatory assay is defined as activation of the qualified gustatory cue population only.
- Innate baseline: measured on FANC (expected ~0 for a valid cue; any innate activity above the engine's noise floor disqualifies the cue population).
- Retrieval threshold: **re-derived on FANC** by the calibration procedure in §3 (requirement A); run-007's 41.5 Hz is NOT imported.

## 2. WS1 — Adapter qualification (executes first, before any functional measurement)

1. Ingestion: all 21,976 valid root ids load; directed weighted graph built; provenance pin (v1816 + file hashes) verified.
2. Identity preservation: node ids round-trip through save/load unchanged.
3. Determinism: identical-seed executions bit-identical (weights, rates, probe readouts), 3 seed pairs.
4. Isolation: run-007 pristine hash unchanged after all adapter work; `fly/api.py` untouched (git-diff check in artifacts).

## 3. WS3/WS4 — Cue and readout qualification (V1–V6 on FANC, disjoint calibration/validation)

**Cue candidates (WS3):** the 89 annotated gustatory neurons, partitioned by measured downstream connectivity (structural only — labels nominate candidates, structure ranks them). A cue population QUALIFIES if, with no acquisition: (i) its innate baseline is silent, and (ii) activating it drives a measurable above-baseline response in ≥1 downstream pathway — measured, not inferred (requirement B). Cross-activation between candidate cue sets is measured and must not contaminate wrong-cue controls.

**Readout candidates (WS4):** motor neurons receiving measured convergent input from qualifying cue pathways (structural nomination only). Each candidate passes V1–V6 with FANC-specific semantics:
- V1 trace: measured downstream paths from qualified cues.
- V2 silent innate baseline (both candidate and cue side).
- V3 acquisition response: paired probe measurements; a candidate silent where its reference (the acquisition-responding pathway) responds = REJECTED.
- V4 correspondence: evaluated on HELD-OUT observations only; calibration-set correspondence reported separately, never pooled.
- V5 determinism: identical-seed probes bit-identical.
- V6 calibration: on the CALIBRATION set only, the zero-disagreement threshold interval between the readout and its reference classification is computed; if nonempty, threshold = interval midpoint, FROZEN and recorded before any validation observation is examined; **zero disagreements required on the untouched held-out set**, any disagreement = REJECTED. If the readout/reference classification relationship is degenerate (e.g., reference all-zero), the readout is NON-CALIBRATABLE and rejected.

**Splits:** 4 calibration + 4 validation seeds per cue/readout candidate, `random.Random(20261217)`, range 5_200_000–5_210_000 (disjoint from all prior spaces), split recorded before execution, asserted pre-trial.

## 4. WS5 — Admission adjudication

Functional acceptance criteria (independently reviewed before execution): FANC is functionally QUALIFIED if ≥1 cue population and ≥1 readout pass all gates, adapter qualification (WS1) is green, and no incident occurred. Otherwise the outcome is a documented functional-qualification gap with the V-table filled in — a valid result, not a criteria relaxation.

## 5. Scope limits and prohibitions

- No consolidation (I2 or any mechanism) on FANC in this WP; no retrieval-persistence or erase measurements; no homeostasis; no run-007 modifications; frozen SiR-ICE evidence untouched.
- Success means FANC can acquire and express a measurable association under its own validated measurement pathway — nothing more. Consolidation replication requires a separate preregistration with the ARC-01 verdict definitions reused verbatim.
- Any incident suspends everything pending fresh adjudication. A changed digest requires fresh explicit authorization.
