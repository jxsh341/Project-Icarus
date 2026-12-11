# ICARUS-ARC — Controlled Activation Record (package ea10281; implementation 5b1aa51; merge doc 00fa260)

**Authorization:** user decision 2026-12-11 — controlled activation of consolidation-only I2 within the exact scope of `ea10281`. Restrictions in force: no homeostasis, no full regulator, no operational decay/interruption policy, no novel workload classes, no parameter changes, no frozen-evidence modification. R_B deviation (2/8) permanently attached.

## First activation run — status: SUSPENDED (incident recorded, per stop conditions)

`scripts/ica_arc_first_activation.py` executed the authorized workload (cue acquisition + probe + sidecar + detach) with full telemetry (`results/ica_arc/production_readiness/first_activation_telemetry.json`; incident record `incidents.jsonl` opened).

**Incident:** probe readout 0.0 Hz after 3 acquisition trials → recorded as `unexpected_retrieval_failure`; run status SUSPENDED as the operating restrictions require. No silent repair or continuation.

**Diagnostic control (evidence, not reinterpretation):** the identical 3-trial regime with consolidation DETACHED also gives **0.0 Hz**. The zero readout is short-acquisition behaviour, not a consolidation effect. Root cause: the activation script used 3 trials, far below the validated 20-trial + sugar-drive regime in which retrieval is above threshold (Gate-1: 82–85 Hz). The probe expectation in the script was miscalibrated for the regime it used — an activation-script design defect, not a mechanism failure. Consolidation state itself was nominal (footprint 8 edges, κ = 0.892, sidecar written, detach flushed cleanly).

**Adjudication requested:** (a) accept the diagnostic finding that the incident was a script-regime defect; and if accepted, (b) authorize a corrected activation run at the validated 20-trial + drive regime with the probe criterion applied there. Activation remains SUSPENDED until that adjudication; no further activation runs have been or will be executed without it.

## Adjudication (2026-12-11) — diagnostic ACCEPTED, incident classified ACTIVATION_HARNESS_REGIME_DEFECT

The reviewer accepted the diagnostic: the original incident was a harness-regime defect, not a consolidation defect. **The original `unexpected_retrieval_failure` incident remains in `incidents.jsonl`, unerased and undowngraded**; this adjudication is its separate diagnostic resolution. **One corrected controlled activation run is AUTHORIZED** at the validated 20-trial + sugar-drive regime, I2 only, parameters unchanged, established retrieval criterion applied, detached baseline comparator on the identical corrected workload. A successful probe does NOT retroactively validate the original three-trial workload. Broader production activation remains suspended pending the corrected run.

**Record-integrity note:** an earlier write to this file was refused by the file-mutation verifier because the file already existed (written during an interrupted turn). The existing file was inspected, its contents verified to match the reported incident and diagnostic, and this adjudication was appended by targeted edit rather than overwrite. Incident log and telemetry remain intact.

## Corrected activation run — SUCCESS, activation ACTIVE (restricted I2 scope)

Executed after record commit `dbe40c8`, per the conditional authorization. Validated regime: 20 acquisition trials + sugar drive, I2 only, parameters unchanged. Results (`results/ica_arc/production_readiness/corrected_activation_telemetry.json`):

- Probe readout **81.0 Hz ≥ 41.5 Hz criterion — retrieved = true**.
- Consolidation summary: 25-edge footprint (validated size), mean κ = 0.891, |C| = |M| = 25.
- Sidecar checkpoint written (`activation_corrected_sidecar.json`); detach flushed completely.
- Detached baseline comparator on the IDENTICAL corrected workload: **81.0 Hz, weight hash matches** (acquisition bit-identical under I2).
- **Zero new incidents**; original incident remains in `incidents.jsonl` with its separate adjudication above. A successful probe does not retroactively validate the original three-trial workload.

**Status: ACTIVE — controlled consolidation-only I2 activation within `ea10281`.** Broader/unrestricted production deployment remains unauthorized; all operating restrictions and stop conditions remain in force.
