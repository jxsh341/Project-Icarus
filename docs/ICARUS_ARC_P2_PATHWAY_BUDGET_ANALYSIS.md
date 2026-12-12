# ICARUS-ARC P2 — Pathway-Weight-Budget Analysis (STRICTLY COMPUTATIONAL — frozen artifacts only; no simulation, no new measurements)

**Question:** are the measured cue-to-readout routes capable of delivering enough effective activity to the FANC readouts, given their topology, path weights, and the measured post-acquisition state? Method: pure graph computation on the frozen FANC qualified graph + P1's measured engagement records, calibrated against run-007's MN9_L — the only expression that ever worked (79–83 Hz). **Output is a ranked set of mechanistic hypotheses, not a proven cause.**

## Measured budgets

| Quantity | run-007 MN9_L (expression worked) | FANC readout 648…825924 | FANC readout 648…956996 |
|---|---|---|---|
| Cue 1-hop targets | 10 | 203 | 203 |
| Readout in-degree (total) | 13 | 315 | 246 |
| Readout total in-weight budget | 218.0 | 1,460.7 | 1,028.5 |
| **1-hop ∩ readout-inputs (2-hop routes)** | **1** | **3** | **1** |
| **Σ w(j→R) over those routes** | **96.0** | **14.57** | **2.00** |
| Max single w(j→R) | 96.0 | 10.57 | 2.00 |
| **Cue-pathway share of readout's input budget** | **44.0 %** | **1.0 %** | **0.2 %** |
| Route intermediates engaged in P1 (any cal run) | — (upstream, w=96 did the work) | **all 3** (Δw = 12.77, 20.15, 0.01) | 1 (Δw = 0.01) |

Per-edge detail, readout 648…825924's best route: cue 648…472369161 → j 648…496387157 (w_ij pre 7.40, **P1 Δw +12.77**) → R with **w_jR = 10.57**. Second route: Δw +20.15 onto w_jR = 2.0. (Full per-edge records: `results/ica_arc/arc03/p2_pathway_budgets.json`.)

## Three structural facts

1. **The potentiation landed on the expression routes** — for readout 648…825924, all three 1-hop→readout intermediates were engaged by P1, two of them massively (Δw ≈ +12.8, +20.2 on the cue→j edges). Engagement-on-route is NOT the failure.
2. **The downstream delivery weights are the ceiling.** The rule only modifies cue→1-hop edges; w(j→R) is frozen. Run-007's expression was carried by a **single w = 96.0** edge from a firing cue-1-hop target — 9× FANC's best (10.57) and 48× its second route (2.0). FANC's cue-activated pathway commands **1.0 % / 0.2 %** of its readouts' total input weight vs **44 %** on run-007.
3. **Readout 648…956996 is structurally near-unreachable:** one route, w = 2.0, and its intermediate received Δw ≈ 0.01 (negligible potentiation).

## Ranked mechanistic hypotheses (ranked by computable support; NOT proven cause)

- **H1 — 1-hop→readout weight deficit (dominant candidate).** The frozen j→R weights are 9–48× below the calibrated expression budget, and the cue pathway's share of readout input budget is 1–2 % vs 44 %. No amount of cue→1-hop potentiation can compensate, because learning never touches w(j→R). Under this hypothesis the ARC-03B V3 failure was **structurally predetermined** for the measured routes.
- **H2 — firing-subset overlap (unmeasured, resolves with one bounded measurement).** Whether the specific high-w_jR intermediates (especially j 648…496387157, w = 10.57) were among the ~24–25 *firing* 1-hop targets is unknown — ARC-03B recorded counts, not per-neuron rates. If the best-weight intermediate did not fire, effective drive ≈ 0 regardless of weight. **Single most informative missing measurement:** per-neuron firing rates of the route intermediates under the frozen regime (requires a bounded new preregistration).
- **H3 — rate-response saturation (plausible amplifier).** LIF rate responses to input drive can saturate; Δw = +20 on w_ij may produce a modest Δrate(j), multiplying an already-tiny w_jR. Bounded by the same per-neuron-rate measurement as H2.
- **H4 — downstream integration competition (weak; noted for completeness).** The readouts' remaining 98–99.8 % input budget comes from non-cue sources, but with non-negative weights and no inhibition in this engine, non-firing sources contribute zero drive — H4 reduces to H1/H2 rather than standing alone.

## Conclusion (bounded)

The budget analysis supports a specific propagation bottleneck — **frozen 1-hop→readout weight deficit (H1), possibly compounded by firing overlap (H2)** — as the leading explanation for transmission-without-expression on FANC. It does **not** prove the cause: H2 remains open pending per-neuron rate evidence, and no causal claim is made. Readout 648…956996 is structurally near-unreachable under any learning schedule that preserves the frozen rule scope (cue→1-hop only).

Pure-computation deliverable; no experiments performed, none authorized, none proposed for execution. Any follow-up (e.g., per-neuron rate telemetry under the frozen regime) requires its own preregistration, review, and separate execution authorization. Run-007 restricted I2 activation remains ACTIVE and unchanged.
