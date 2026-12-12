# ICARUS-ARC-03B — Functional Qualification Report (EXECUTED vs amended digest a73122cf, commit 487146a)

Executed under authorization of amended digest `a73122cffa9c4ea5f45a41bd5d1514b2c80589913afe3fb4396d5812d6232b63`. Stage S screening (9 combinations × 4 calibration seeds) + Stage F (2 readout candidates × 4 calibration + 4 validation seeds). **Zero incidents; guard silent in all 16 acquisitions; run-007 pristine hash unchanged; K = 2.8853900817779268 untouched.** All per-run records preserved (`results/ica_arc/arc03/functional_03b/`; paths note: run JSONs land under arc03/functional_03b via the shared ARC03 constant, screening + logs mirrored under arc03b/).

## Stage S — regime selection (mechanical, frozen before Stage F)

All 9 grid combinations qualified the three conditions (recruitment 88–2,036 spikes/trial ≪ 75,000; both readouts exactly 0.0 Hz under cue on all seeds; 1-hop transmission present on all seeds). **Lexicographic selection: rate 100 Hz, cue size 20** — frozen in `stage_s_screening.json` before any Stage F observation.

## O1 / O2 discrimination (separately, as required)

| Observation | ARC-03 (old regime) | ARC-03B (selected regime) | Verdict |
|---|---|---|---|
| **O1** bistable cue-evoked baseline | 0–152 Hz, seed-dependent | **0.0 Hz on all 16 runs, both readouts** | **RESOLVED** by the regime |
| **O2** acquisition instability | 1.05–1.30M spikes/trial, guard fired 4/4 | **guard silent, all 16 acquisitions** | **RESOLVED** by the regime |

The regime eliminated both prior failure modes **operationally**: O1 was eliminated under the new regime and O2 did not recur under it. This demonstrates that the new regime avoids both observed failure conditions; it does **not** independently prove that the original failures were exclusively stimulus-regime artifacts. The underlying causal mechanism remains undetermined — the two observations stay separately documented.

## Gate results (V1–V6)

| Gate | Result | Evidence |
|---|---|---|
| V1 trace | PASS | Structural nomination (73/88 gustatory with motor reach; ref sets 203 1-hop targets) |
| V2 baseline | **PASS** | Spontaneous 0.0 Hz AND cue-evoked 0.0 Hz on all 16 runs, both candidates |
| V3 acquisition response | **FAIL → REJECTED** | Post-acquisition readout **0.0 Hz in all 16 runs** while the 1-hop reference fires (24–25/203) — silent where the reference responds |
| V4 correspondence | MOOT | No readout response exists to correlate |
| V5 determinism | **PASS** | Bit-identical repeated probes, all 16 runs |
| V6 calibration | **NON-CALIBRATABLE** | Reference classification always "responding"; readout always 0.0 → the zero-disagreement interval contains no positive threshold (only t ≤ 0, which is meaningless above a 0 Hz baseline). Frozen decision made from CALIBRATION seeds alone before validation was examined |

Wrong-cue control: GUSP0 (15 structurally disconnected gustatory neurons) → 0.0 Hz everywhere. **Both readout candidates REJECTED. Per the prereg, failure is terminal: FANC functional qualification terminates under this protocol without another regime search.**

## What this establishes (bounded)

1. **The regime fix worked on its own terms** — stable acquisition, silent baselines, deterministic execution under the preregistered grid + mechanical selection. The methodology is validated as the way to adapt regimes across substrates of different density; the causal status of the original failures remains open (see O1/O2 discrimination above).
2. **Signal transmission is not learning, and learning was not demonstrated.** The qualified regime transmits cue activity to 1-hop targets (24–25 firing). The acquisition ran under the armed engine-default rule (η = 1e-4, 20 trials, V_CLIP), but these results provide **no direct evidence** that the rule produced the intended synaptic changes — 1-hop spiking demonstrates transmission only. No measurable activity reached the 2-hop motor readouts, and no claim of learning in FANC is made from these results. Whether a different acquisition schedule could produce measurable expression is a question for a NEW preregistration — this protocol is terminal and no further search is performed under it.
3. **FANC functional qualification: NOT ACHIEVED.** FANC remains structurally qualified (independent specimen, complete cell-level graph, frozen normalization) with a documented functional-qualification gap — a valid scientific outcome per the prereg's negative-result policy.
4. **ARC-01 results are unaffected:** consolidation-dependent weight protection and cue-dependent retrieval persistence remain demonstrated on run-007 through MN9_L. Restricted I2 activation remains ACTIVE and unchanged. Homeostasis, full-regulator activation, and unrestricted production remain unauthorized.

## Incidents/deviations

None. No protocol, threshold, or parameter changes after observation; the threshold decision was made from calibration seeds alone. Historical ARC-03 record immutable.
