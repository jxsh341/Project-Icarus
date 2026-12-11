# ICARUS-ARC-02 — Functional Readout Qualification Plan (WS4 — PLANNING ONLY, no experiments executed)

**Binding principle:** FANC does not inherit MN9_L's validation, and MN9_L does not exist in FANC (VNC-only, 0 proboscis/MN9 labels measured). Readout qualification must therefore discover and independently validate a NEW readout on FANC.

## Candidate discovery findings (from acquired annotations)

- Sensory cue candidates: **89 annotated gustatory neurons** (VNC sensory class 3,804).
- Motor readout candidates: 532 motor neurons by subtype — leg (386), wing (60), neck (44), haltere (34), spiracle (4). A leg-gustatory → leg-motor pathway is the natural FANC analog of the run-007 GRN→MN9 assay, but this is a hypothesis to test, not an established pathway.

## Qualification protocol (to be preregistered separately before ANY execution)

1. **Candidate selection must be functionally grounded:** nominate a small set of motor-neuron candidates whose upstream gustatory→motor connectivity is demonstrated in the FANC connectivity table (measured, not inferred from class labels). The MN9_R lesson applies verbatim: structural paths alone are insufficient — they only qualify a candidate for testing.
2. **V1–V6 gates, unchanged in substance** (any adaptation requires separately reviewed specification):
   - V1 identity/trace on FANC (measured downstream paths from the chosen gustatory cue set).
   - V2 silent innate baseline (0 Hz without acquisition across cue sets and seeds).
   - V3 acquisition response in paired probes — silent-where-reference-responds = rejection.
   - V4 correspondence evaluated on held-out observations only.
   - V5 determinism (identical-seed probes bit-identical).
   - V6 threshold calibration with **disjoint calibration/validation splits**, threshold frozen before validation, zero-disagreement criterion on the untouched held-out set, any disagreement = rejection.
3. **FANC-specific additions (to be frozen in the protocol):** synapse-count→weight normalization rule preregistered before any dynamics run; proofread status recorded per used neuron; drive paradigm for a VNC gustatory assay defined independently of run-007's sugar-drive parameters (no parameter inheritance by convenience).
4. **Rejection policy:** a candidate failing any gate is rejected and recorded; if no candidate passes, the outcome is a documented readout-qualification gap, NOT a relaxation of criteria.

## Authorization status

This document is the authorized **planning** deliverable. Executing any of V1–V6 on FANC requires the additive adapter, a frozen FANC-specific protocol with its own digest, and explicit execution authorization — none of which is granted by ICARUS-ARC-02.
