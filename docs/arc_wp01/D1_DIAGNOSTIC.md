# D1 Diagnostic — why captured, structurally-qualified edges give 0 Hz at the readout

**Status:** analytical, non-invasive investigation complete. No simulations run, no reruns,
no substrate modification. B1 remains closed; the terminal D1 negative stands unchanged.
**Method:** graph and signed-weight analysis of the frozen substrate (run-007 structure,
R1CK A1-trained base state) plus ALGEBRAIC reconstruction of the capture update
(`dw = eta_c * c_max * tag = 4.0 * 20.0 * 1.0 = +80.0` per captured edge, V_CLIP composed).
`simulate_lif` was never called. Machine-readable evidence: `results/arc_wp01/d1_diagnostic.json`.

---

## Diagnosis (established by committed evidence + arithmetic)

**D1 failed for a structural-connectivity reason, not a weight-magnitude reason.**

1. **The readout has exactly two strong excitatory drivers** in run-007: `12364 → 10331`
   (w = 96.0) and `10673 → 10331` (w = 92.0). Everything else into MN9_L is ≤ 7 or inhibitory.
2. **The A1 pathway works because its learned footprint lands on the strong driver.**
   A1's training strengthened the cue-incident edge `16327 → 12364` from 3.0 → **36.0**
   (16327 is the second member of the CUE_A pair). Route: A fires → 12364 (w = 36) →
   fires → MN9_L (w = 96) → 65–82 Hz. The last hop (96) is pristine; the LEARNED hop is the
   cue→driver synapse.
3. **The B cue neuron has no synapse onto any strong readout driver.** `14094 → 12364` and
   `14094 → 10673` do not exist in the structural matrix (w = 0.0, pristine). Tag-and-capture
   can only modify EXISTING cue-incident edges (`14094 → j`), so no tag phase and no capture
   signal can ever create the missing synapse. This is true for every repetition and every seed.
4. **What B's capture actually did:** +80 onto 38 existing `14094 → j` edges (all positive,
   final magnitudes 81–111 — LARGER than A1's learned magnitudes, which top out at 53).
   The magnitude delivered is not the problem.
5. **Where those edges land:** none of the captured targets is a strong MN9 driver.
   The captured edges touch MN9's in-neighbourhood only through weak-output neurons
   (`10313` w = −3, `10557` w = 2, `12230` w = 5, `12808` w = 5, `567143` w = 1, `12807` w = 1),
   and reach the strong driver 12364 only over weak bridges
   (`14094 → 919942` [81] `→ 12364` [**7.0**]; `567143 → 12364` [3.0]).
   Statically these routes exist, but the effective drive into 12364 (bridge weights 3–7,
   against its ±130–156 native input scale and recurrent inhibition) never lifts MN9's
   input above threshold. Result: 0.0 Hz, uniformly, 8/8.
6. **Ruling out the alternatives:**
   - *Magnitude:* ruled out — captured magnitudes (81–111) exceed the working A1
     magnitudes (up to 53) and the top B path gain (≈54,432) exceeds the functional A
     path gain (≈3,479).
   - *Sign:* ruled out — all 38 captured weights positive; no zero-crossing clamps fired.
   - *Capture mechanics:* ruled out — capture applied to all predicted edges, 8/8;
     shuffled-C control bit-identical; D2/D3/D4 all pass.
   - *Pathway/connectivity:* **confirmed as the cause** — the express synapse is absent.

## Why the asymmetry with A1 is structural, not tuning

A1 was built by the engine's repeated Hebbian trials, which strengthened a cue-incident
synapse (`16327 → 12364`) that HAPPENS to sit on the readout's strongest driver.
B1's one-shot, cue-incident, SINGLE-mode capture could only strengthen `14094`'s own
synapses — and 14094 simply is not wired to the strong drivers. Under the frozen
mechanism (binary tags, cue-incident scope, existing-synapses-only), **B→MN9_L
functional expression is not achievable in run-007 by any amount of capture strength.**

## What the evidence supports vs what remains untested

Established: the structural absence (2), the delivered magnitudes (4), the landing
pattern (5), the uniform 0 Hz under the frozen protocol.
Untested (would require simulation or a new experiment, NOT done here):
- whether a repeatedly trained 919942→12364 bridge (engine-style plasticity on the
  EXISTING 7.0 synapse) could carry B to the readout;
- the firing dynamics of 919942/12364 under an 81-weight cue input with inhibition;
- whether any alternative readout or pathway definition changes the conclusion.

## Proposed next experiment (for separate review and preregistration — NOT authorized)

**Bridge-training probe:** a minimal, tightly scoped simulation experiment testing
whether the existing `919942 → 12364` synapse (w = 7.0), strengthened by engine-style
Hebbian trials during B presentation, is sufficient to express B at MN9_L.
Rationale: it is the only existing structural route from the B cue to the strong
driver; it separates "the bridge is too weak" from "tag-and-capture's cue-incident
scope is the binding limitation". Fallback hypothesis if it fails: the cue-incident
scope of the mechanism is the binding constraint, and B-expression in run-007 requires
either a different readout definition or a substrate with different cue wiring —
both of which are design decisions, not tuning.
