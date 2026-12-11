# ICARUS-ARC-03 — Functional Execution INCIDENT REPORT (execution stopped per stop conditions)

Executed under authorization of amended digest `6249c23c40ada55055646a1c46a78a5ed8b6231df1224430b11b22dfb446b35a` (governing commit `01ec2c4`). 16 runs launched (2 readout candidates × 4 calibration + 4 validation seeds). **Execution is STOPPED after the stability guard fired during acquisition in all 4 calibration runs.** No protocol, threshold, or parameter changes were made after observation.

## Incident: stability guard fired during acquisition (4/4 calibration runs, both readout candidates)

| Run | Readout | Guard event |
|---|---|---|
| calibration 0–3 | 648518346459825924 | max_spikes_per_trial 1,299,486 / 1,272,453 / 1,249,943 / 1,050,235 — limit 150,000 |
| calibration 0–3 | 648518346459956996 | identical values (same underlying dynamics) |

During the 20-trial engine-default acquisition (cue population GUSP1 = 73 gustatory neurons at the engine-neutral 200 Hz rate, learning armed), network recruitment exploded past the frozen plasticity guard within the first acquisition trial(s). Post-acquisition probes never ran; no calibration threshold could be computed; V6 never reached.

**Characterization (measured, not speculative):** the dense extended FANC graph (1,721,933 edges — 7.6× run-007's density) under the engine-neutral acquisition regime turns the 73-member cue into a network-wide ignition source. This is a genuine dynamical property of the candidate configuration, not an arithmetic error: the same graph is silent without stimulation (0 spikes) and transmits cue signals (see below).

## Associated V2 finding: cue-evoked baseline is NOT silent (seed-dependent ignition)

Pre-acquisition cue-only probes (learning never armed at that point) at both readout candidates:

| Seed | spontaneous | cue-evoked pre-acquisition readout |
|---|---|---|
| 0 | 0.0 Hz | 0.0 Hz |
| 1 | 0.0 Hz | 0.0 / 12.0 Hz |
| 2 | 0.0 Hz | **152.0 Hz** |
| 3 | 0.0 Hz | **106.0 / 108.0 Hz** |

Spontaneous baseline is perfectly silent (0.0 Hz, all runs). But single-trial cue stimulation of the 73-member population is **bistable**: in 2 of 4 validation seeds it directly drives the readout motor neurons to 106–152 Hz **without any acquisition** — violating V2 (silent innate baseline under cue) for both candidates. Same root cause: network ignition on the dense graph.

## Self-caught execution defect (disclosed, not silently patched)

My execution script performed the acquisition **only in the calibration split** — validation runs lack the acquisition phase entirely (visible as `post: None` in validation records). The validation-side V3/V6 evidence is therefore incomplete BY SCRIPTING ERROR, independent of the guard incident. The script was not modified after observation; this report is the disclosure. Any re-execution requires fresh authorization and a corrected script.

## Gates status as executed (preserved, not reinterpreted)

| Gate | Result |
|---|---|
| V1 trace | PASS (nomination: 73/88 gustatory with measured 2-hop motor reach) |
| V2 silent innate baseline | **FAIL** — spontaneous 0 Hz everywhere, but cue-evoked baseline 0–152 Hz, seed-dependent |
| V3 acquisition response | **NOT REACHED** — guard fired in all calibration acquisitions |
| V4 correspondence | NOT REACHED |
| V5 determinism | NOT REACHED (acquisition crashed before repeats) |
| V6 calibration | NOT REACHED — no threshold frozen, correctly so |

## Inventory and seed accounting

- 16 runs: 2 readouts × {4 calibration, 4 validation}; seeds from `Random(20261217)` in 5.2M–5.21M, disjoint from all prior spaces (recorded per run).
- Run-007 pristine hash re-verified unchanged; FANC provenance pin verified per run.
- No excluded experiments were performed beyond the 16 authorized runs; no thresholds frozen; no consolidation, retrieval-persistence, or homeostasis experiments touched.

## Proposed interpretations for adjudication (NOT decisions)

1. The guard firing and the bistable ignition are the same phenomenon: the engine-neutral point-stimulus regime does not transfer to a 7.6× denser graph. Candidate responses: (a) preregister a FANC-specific stimulus regime (smaller cue population / lower rate) as a **prereg amendment before any re-execution** — this is a frozen-parameter change requiring fresh authorization; or (b) accept that FANC cannot support the engine-default acquisition regime — a documented functional-qualification gap.
2. Both readout candidates currently FAIL V2 regardless: their cue-evoked baseline is not silent. Under the prereg they are REJECTED as-is; any re-nomination would follow the same structural nomination rules on a corrected regime.

Execution remains STOPPED. Awaiting adjudication. Restricted I2 activation on run-007 remains ACTIVE and unchanged.
