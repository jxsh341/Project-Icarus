# ICARUS-ARC — Next Research Proposal (design-only comparison; no execution authorized)

**Input state:** run-007 mechanism fully validated (a\* = 0.6 cue-dependent boundary, dose-response + cue generalization); MN9_R rejected; FANC structurally qualified with a terminal functional-qualification gap whose location is between transmission (achieved) and readout expression (failed), with learning-rule engagement **unmeasured**.

## Candidate directions compared

| # | Direction | Scientific value | Dependencies | Risks | Verdict |
|---|---|---|---|---|---|
| **P1** | **Learning-engagement measurement on FANC** (new prereg): under the frozen ARC-03B regime, measure post-acquisition Δw on the registered association's edges per seed (weight-level, not a readout gate); report Δw relative to the K-normalized weight scale | **Highest diagnostic value:** decomposes the FANC L4 failure into learning-engagement vs propagation/threshold failure — determines whether ANY FANC functional attempt can succeed before more readout work | Additive footprint-recording only; reuses the frozen regime; no new regime search; cheap (~8 runs) | Low: a null result (Δw ≈ 0) is itself decisive (rule does not engage meaningfully on FANC at engine defaults); cannot overclaim — weight change ≠ expression | **RECOMMENDED PRIMARY** |
| **P2** | **Boundary robustness on run-007** (new prereg): does the a\* = 0.6 boundary shift with acquisition schedule (e.g., 40 vs 20 trials) on the validated substrate/readout? | Tests the robustness of the programme's central quantitative result on the only functionally qualified substrate; directly extends the accepted dose-response design | None — validated substrate, readout, regime; pure extension of an accepted design | Low-moderate: result is descriptive either way (boundary shift = schedule-dependence documented, not mechanism failure) | **RECOMMENDED SECONDARY** (parallel track) |
| **P3** | **FANC functional re-attempt with modified acquisition schedule** (longer/stronger learning before readout gates) | Would only matter if L3 engagement is established first | **Blocked pending P1** — without the Δw measurement, a schedule change is blind parameter search, exactly what the adjudications prohibit | High: repeats the terminal-outcome risk on an unmeasured prerequisite | **DEFERRED behind P1** |
| **P4** | **Memory persistence / interference on FANC** (ARC-01 mechanism transfer) | The programme's original cross-substrate question | **Blocked pending P1 + L4 readout qualification** | High: cannot test consolidation transfer on a substrate with no validated readout | **DEFERRED** |
| **P5** | **Homeostasis redesign** | Separate standing proposal | Gate 2 negative; H4 trade-off unresolved | Moderate | UNCHANGED — proposal only |

## Recommended next research question

**P1: "Does the armed engine-default plasticity rule measurably modify association-footprint weights on FANC under the qualified regime — and at what magnitude relative to the frozen weight scale?"**

Rationale: every blocked direction (P3, P4) funnels through L3. P1 is the cheapest experiment that converts the FANC gap from "expression failed" into a located cause, and its outcome governs all cross-substrate planning: Δw substantial → the failure is propagation/threshold (P3 becomes rational with a measured target); Δw ≈ 0 → engine-default learning does not engage on FANC-scale graphs, and cross-substrate work shifts to regime redesign or alternative substrates (BANC remains registered).

**Proposed scope (for preregistration, NOT authorized):**
- Frozen ARC-03B regime (100 Hz × 20, K = 2.8853900817779268) unchanged; 4+4 disjoint seeds (`Random(20261219)`, new space); acquisition identical to ARC-03B Stage F.
- Measurement: per-seed footprint Δw (edge-level, registered association edges = cue 1-hop targets modified by the armed rule), Δw distribution vs K-scale, fraction of edges moved vs w_max headroom; paired pre/post hashes; no readout gates, no threshold calibration, no consolidation.
- Interpretation bounds: Δw > 0 establishes engagement, NOT expression or learning quality; Δw ≈ 0 establishes non-engagement at engine defaults, NOT impossibility. Both outcomes are valid; the protocol terminates after one pass.
- Explicit exclusions: no consolidation, no homeostasis, no run-007 changes, no readout claims, no additional parameter search.

**Unresolved questions this proposal deliberately leaves open:** whether 1-hop→motor pathway strengths suffice for propagation (measurable later from the frozen graph without new experiments); whether a different readout class would express (deferred); whether BANC should replace FANC as the second-substrate candidate (deferred pending P1's diagnosis).

Every direction above requires its own preregistration, review, and separate execution authorization naming its digest. No experiment is authorized by this document.
