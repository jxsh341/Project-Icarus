# D1 Diagnostic — why captured, structurally-qualified edges give 0 Hz at the readout

**Status:** analytical, non-invasive investigation complete. No simulations run, no reruns,
no substrate modification. B1 remains closed; the terminal D1 negative stands unchanged.
**Method:** graph and signed-weight analysis of the frozen substrate (run-007 structure,
R1CK A1-trained base state) plus ALGEBRAIC reconstruction of the capture update
(`dw = eta_c * c_max * tag = 4.0 * 20.0 * 1.0 = +80.0` per captured edge, V_CLIP composed).
`simulate_lif` was never called. Machine-readable evidence: `results/arc_wp01/d1_diagnostic.json`.

---

## Diagnosis (established by committed evidence + arithmetic; qualified per review)

**Qualified headline (reviewer wording, accepted):** *the frozen capture mechanism cannot
directly strengthen B's connection to a strong readout driver; B's remaining indirect route
appears insufficient under the tested conditions.*

Scope discipline: the evidence establishes a missing **direct** connection — NOT the absence
of a functional structural route. B has an indirect route (`14094 → 919942 → 12364 → 10331`,
bridge weight 7.0). What remains open is whether the bottleneck is the bridge's strength, its
ability to recruit the intermediate neuron under actual dynamics, or the downstream network
response. The path-gain figures below are static products of weights — useful for identifying
candidate routes, NOT equivalent to effective neural drive: they do not establish firing,
account fully for inhibition, or prove a route can recruit the readout.

Underlying findings:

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
   against its ±130–156 native input scale and recurrent inhibition) never lifted MN9's
   input above threshold **under the tested conditions**. Result: 0.0 Hz, uniformly, 8/8.
   Whether the bottleneck is bridge strength, intermediate recruitment under dynamics, or
   downstream response is NOT resolved by this analysis — that is the bridge-training
   probe's question.
6. **Ruling out the alternatives (within the tested conditions):**
   - *Magnitude:* ruled out — captured magnitudes (81–111) exceed the working A1
     magnitudes (up to 53) and the top B path gain (≈54,432) exceeds the functional A
     path gain (≈3,479).
   - *Sign:* ruled out — all 38 captured weights positive; no zero-crossing clamps fired.
   - *Capture mechanics:* ruled out — capture applied to all predicted edges, 8/8;
     shuffled-C control bit-identical; D2/D3/D4 all pass.
   - *Missing direct connection:* **confirmed** — but this establishes the absence of a
     direct cue→driver synapse, not the absence of any functional structural route.

## Why the asymmetry with A1 is structural, not tuning

A1 was built by the engine's repeated Hebbian trials, which strengthened a cue-incident
synapse (`16327 → 12364`) that HAPPENS to sit on the readout's strongest driver.
B1's one-shot, cue-incident, SINGLE-mode capture could only strengthen `14094`'s own
synapses — and 14094 is not directly wired to the strong drivers. The frozen mechanism
(binary tags, cue-incident scope, existing-synapses-only) therefore cannot DIRECTLY
strengthen B's connection to a strong readout driver, by any amount of capture strength.
Whether an indirect route can be made functional is the open question below.

## What the evidence supports vs what remains untested

Established: the missing direct connection, the delivered magnitudes, the landing
pattern, the uniform 0 Hz under the frozen protocol, and the insufficiency of the
indirect route under the tested conditions.
Untested (would require simulation or a new experiment, NOT done here):
- whether a repeatedly trained 919942→12364 bridge (engine-style plasticity on the
  EXISTING 7.0 synapse) could carry B to the readout;
- the firing dynamics of 919942/12364 under an 81-weight cue input with inhibition;
- whether the bottleneck is bridge strength, intermediate recruitment, or downstream
  network response;
- whether any alternative readout or pathway definition changes the conclusion.
A failure of the bridge-training probe would be evidence against THAT bridge under the
TESTED training conditions — it would not, by itself, prove that cue-incident scope is
the only possible limitation.

## Proposed next experiment (for separate review and preregistration — NOT authorized)

**Bridge-training probe:** a minimal, tightly scoped simulation experiment testing
whether the existing `919942 → 12364` synapse (w = 7.0), strengthened by engine-style
Hebbian trials during B presentation, is sufficient to express B at MN9_L.
Central question (reviewer wording): *can engine-style training strengthen the existing
919942 → 12364 bridge enough for B presentation to produce a measurable MN9_L response?*
Design requirements before preregistration (reviewer): make the causal comparison
explicit — preserve an untrained-bridge control, measure the bridge's weight change,
verify other relevant pathways remain unchanged, and use the existing frozen readout
criterion (41.5 Hz) without tuning it.
