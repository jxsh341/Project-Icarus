# ICARUS-ARC-03B — FANC-Specific Stimulus Regime Preregistration (FROZEN — NOT EXECUTED)

**Supersedes nothing retroactively:** the ARC-03 functional failures under digest `6249c23c…b35a` are preserved as adjudicated (both readout candidates REJECTED; V2 failures and the stability-guard incident retained; no thresholds frozen; K unchanged). This document proposes a NEW experimental regime for a possible re-execution; it authorizes nothing. Governing predecessor: `ICARUS_ARC03_PREREG.md` (amended) + `ICARUS_ARC03_FUNCTIONAL_INCIDENT.md`.

Machine-readable twin: `results/ica_arc/arc03b/stimulus_regime_protocol.json`; digest in `results/ica_arc/arc03b/manifest.json`.

## 1. Two separately documented observations (per adjudication — not merged into one cause)

- **O1 — bistable cue-evoked baseline:** cue-only probes (no acquisition) drove readout motor neurons to 106–152 Hz in 2/4 seeds while 0 Hz in the others, with spontaneous activity 0 Hz everywhere. Established: spontaneous silence does NOT establish an acceptable functional baseline, and downstream responses cannot be read as acquired association without a baseline that is silent *under the cue*.
- **O2 — acquisition instability:** engine-default acquisition (73-member cue, 200 Hz) produced 1.05–1.30M spikes/trial vs the 150,000 guard in 4/4 calibration runs.

The new protocol must be capable of distinguishing O1 from O2 (they share plausibility, not established cause).

## 2. Why a regime change is scientifically legitimate — and its hazard

Structural normalization (K) aligns weight scale; it does not guarantee equivalent dynamical behaviour across substrates with 7.6× the edge density. A FANC-specific stimulus regime is therefore legitimate. The hazard, per adjudication: "lowering the stimulus until the guard stops firing" would manufacture a convenient experiment. The regime below is therefore **selected by a preregistered rule over a preregistered grid, on calibration seeds only, with the selection frozen before any validation-seed or post-acquisition observation** — and its acceptance requires a meaningful functional baseline, not merely guard silence.

## 3. Preregistered stimulus grid and selection rule (Stage S — screening, calibration seeds only)

- **Grid:** cue-population sizes {1, 5, 20} neurons × stimulus rates {25, 50, 100} Hz (9 combinations), drawn from GUSP1 members by a fixed deterministic rule (sorted by root id, first k). No other sizes/rates are admissible.
- **Screening measurements (calibration seeds only, no acquisition, learning disarmed):** per combination × 4 calibration seeds: spontaneous rate, cue-evoked readout rate at both prior readout candidates, total network spikes/trial, and 1-hop reference response.
- **Selection rule (explicit lexicographic order, applied mechanically):** among combinations satisfying ALL three conditions below, select by: **(1) maximize stimulus rate; (2) among combinations at that rate, maximize cue population size.** If several sizes tie at the winning rate, the largest size wins; no other tie-breaking or judgement enters.
- **Mechanically defined screening conditions (measurement and denominator made explicit):**
  - **(a) Recruitment margin:** total network spikes in one 1000 ms cue-probe trial — `Observation.n_spikes`, summed over all neurons — must be **< 75,000 on every one of the 4 calibration seeds**. Denominator: the frozen PlasticityGuard acquisition limit of 150,000 spikes/trial; the criterion is 50 % of that same denominator, measured here without plasticity (the guard itself cannot fire during screening; this criterion pre-screens the regime the guard will later face).
  - **(b) Baseline silence under cue (addresses O1):** cue-evoked readout spike count in the 1000 ms probe window must be **exactly 0** (`rates_hz == 0.0`, i.e. zero spikes from the readout neuron) at **both prior readout candidates, on every one of the 4 calibration seeds** — 8 readout×seed observations per combination, all required. Any single nonzero readout spike fails the combination.
  - **(c) Retained 1-hop transmission:** during the same cue probe, **at least one neuron in the selected cue subset's 1-hop target set fires ≥ 1 spike** (rate > 0.0) **on every one of the 4 calibration seeds** — 4 seed observations per combination, all required. The 1-hop target set is the union of direct graph successors of the selected k cue members in the frozen qualified graph.
- All three conditions are evaluated per combination over the full stated denominators; partial satisfaction fails. If no combination satisfies all three, the outcome is a documented regime-qualification gap and FANC functional qualification terminates without re-execution.
- The selected combination + all screening measurements are recorded in `stage_s_screening.json` and FROZEN before Stage F. The two prior readout candidates remain REJECTED unless the new regime's baseline gate (b) restores their eligibility — eligibility re-evaluation is part of this preregistration, not a post-hoc reprieve: under the selected regime, V2 is re-tested from scratch on calibration seeds and any candidate failing is rejected again.

## 4. Stage F — functional sequence under the selected regime (unchanged discipline)

- Acquisition: engine-default trial structure (20 trials, 1000 ms, learning armed) with the selected cue size/rate; **O2 gate:** guard must remain silent on all calibration acquisitions — any guard event stops execution as an incident (acquisition instability confirmed as regime-independent for that combination).
- Then V1–V6 exactly as in ARC-03: paired probes, reference = 1-hop population response, disjoint 4+4 seeds, threshold frozen from calibration (zero-disagreement interval midpoint) **before** validation observations are examined, zero held-out disagreements required, degenerate references rejected, wrong-cue = GUSP0 (15 structurally disconnected gustatory neurons) + cross-population checks.
- **O1/O2 discrimination requirement:** the report must state whether the selected regime eliminated O1 (baseline silent under cue on all seeds), O2 (guard silent through acquisition), both, or neither — as separate conclusions.

## 5. Integrity boundaries (unchanged)

K stays **2.8853900817779268** (frozen; never adjusted). No MN9_L transfer. No changes to run-007, HebbianRule, V_CLIP, I2 parameters, or the engine guard. Seed space: `Random(20261218)`, 5_300_000–5_310_000, disjoint from all prior spaces, asserted pre-trial. Incidents suspend everything. Failed gates are results, not obstacles. No consolidation, retrieval-persistence, or homeostasis experiments on FANC. Restricted I2 activation on run-007 remains ACTIVE and unchanged.

## 6. Authorization record

Prepared 2026-12-12 per adjudication ("Prepare a new preregistration if pursuing a FANC-specific stimulus regime"). **Execution requires separate authorization naming this document and the digest in `results/ica_arc/arc03b/manifest.json`.** The screening stage (Stage S) is itself functional measurement and requires that same authorization — nothing runs before it.
