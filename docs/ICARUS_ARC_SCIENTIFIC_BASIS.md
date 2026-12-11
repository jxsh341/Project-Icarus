# ICARUS-ARC-01 Phase 1 — Scientific Basis (Arc-Inspired Activity-Dependent Synaptic Regulation)

**Status:** research specification only. No implementation, no experiments, no production integration. Biological analogy is explicitly separated from computational operation throughout.

---

## 1. What Arc is in biology (and what we take from it)

Arc/Arg3.1 is an activity-regulated immediate-early gene product implicated in:

- **Activity-dependent induction:** Arc mRNA/protein rises after strong synaptic activity, not at rest.
- **AMPA-receptor trafficking:** Arc promotes AMPA-R endocytosis → synaptic weakening of *some* active synapses (a depotentiation-like action), i.e. Arc is not a simple "strengthen active synapses" signal.
- **Homeostatic synaptic scaling:** Arc participates in compensatory adjustment of synaptic strength to prolonged activity changes (both up- and down-scaling reported, context-dependent).
- **Consolidation / persistence of plasticity:** Arc is required for the persistence (not induction) of LTP/LTD in several preparations; actin-associated structural roles are reported.

**Fidelity boundary:** we abstract four *functional principles* — (i) activity-gated induction of a slow regulatory state, (ii) a synapse-local eligibility trace distinct from the weight change itself, (iii) consolidation = regulation of the *persistence* of a prior modification, (iv) homeostatic scaling of effective synaptic strength. We do **not** model amino-acid sequence, folding, molecular interactions, synthesis, or transport. The module is **Arc-inspired**, never "synthetic Arc protein".

## 2. Why this is a plausible missing layer in Icarus

From the Phase-0 inspection, the existing rule is:

- **Potentiative-only** (`V_CLIP`, no depression term) → weights only grow; reversal is a measured negative.
- **Instantaneous:** each Hebbian update is a function of that trial's rates only; there is no slow state that remembers "this synapse was recently important".
- **No persistence regulation:** retention is whatever the static weights give; interference between associations is measured (P4/P4b) but there is no mechanism that protects a previously learned modification other than not writing to its edges.
- **No homeostasis:** activity is bounded only by the hard guard (150k spikes/trial), which *fails the trial* rather than regulating it; there is no compensatory scaling.

So the four principles are genuinely absent. The research question — does adding them improve stability/retention/anti-interference *functionally*, not just cosmetically — is well-posed and falsifiable with the I0–I4 design.

## 3. Critical assessment of the work-package's candidate equations

The WP's equations are a starting hypothesis; three of them need amendment before implementation:

### 3.1 Induction (WP eq. 5.1) — acceptable with a boundedness amendment

`x_i` (filtered activity) and `A_i` (regulatory state) as given are fine **provided** `r_i(t)` is a bounded rate and `ρ_A < 1`. With `x ∈ [0, r_max]`, the steady-state bound is `A_max = α·max(0, r_max − θ_A)/(1 − ρ_A)`. We adopt a hard clamp `A_i ∈ [0, A_cap]` in addition, so stability does not depend on rate estimates.

**Open question answered here:** separate excitatory/inhibitory traces are **not** needed for induction (the trace is sign-agnostic), but homeostasis must be sign-class-aware (see 3.3).

### 3.2 Consolidation (WP eq. 5.2) — the candidate `C_ij` conflates four different quantities

The WP asks explicitly what `C_ij` should mean. Our answer, which the math spec implements:

- `E_ij` = **eligibility trace** (recent pre×post coincidence on a plasticity-eligible edge). Distinct from `Δw^H`.
- `C_ij` = **consolidation state**, a scalar in [0, 1] representing *how protected* the accumulated Hebbian modification on that edge is. It is **not** a second weight and **not** added to `w`.
- The thing being protected is a separate persistent record `M_ij` = the *consolidated Hebbian modification* (the signed Δw that has been consolidated), so that decay/interference can act on the unconsolidated part without erasing the consolidated part.
- Functional effect: effective protection `κ_ij = κ_max · σ(C_ij)` with `κ_max < 1` (e.g. 0.9) scales *down* subsequent interfering modification of that edge and *slows* its decay. Because `κ_max < 1`, **no synapse can become irreversibly frozen** (required question 5).

Required questions, answered:
1. **Original weight or separate memory?** Separate memory `M_ij` of the modification; the original weight remains the substrate of record.
2. **Competing modifications?** Opposite-signed coincidence on the same edge deconsolidates at rate `η_D` (C decreases before M can be overwritten).
3. **Contradictory activity on a consolidated synapse?** Deconsolidation path (2); protection is graded, not absolute.
4. **Protection vs slowing all learning?** Protection applies only to edges with `C > C_thresh`; unconsolidated edges learn at full rate — so a blanket slowdown is distinguishable (Experiment C must show B-acquisition intact).
5. **Frozen synapses?** Prevented by `κ_max < 1` and deconsolidation.
6. **Eligibility without induction?** If `A_i = 0` (below θ_A), `C` does not grow even when `E > 0`: consolidation is activity-gated, so incidental coincidences do not get protected. This is the key control for spurious consolidation.

### 3.3 Homeostasis (WP eq. 5.3) — scaling must be postsynaptic, positive-bounded, and sign-class-aware

The WP asks pre- vs postsynaptic. **Postsynaptic scaling of incoming weights** (`w_ij^eff = g_j · w_ij`, `g_j > 0`) is the defensible choice: it matches AMPA-R-trafficking intuition (the postsynaptic cell scales its own receptor complement) and leaves presynaptic semantics untouched. Constraints:

- `g_j ∈ [g_min, g_max]`, strictly positive → **sign of every weight preserved**; V_CLIP zero-crossing semantics untouched.
- Excitatory-incoming scaling and inhibitory-incoming scaling get **separate rate parameters** (`η_S^exc`, `η_S^inh`, the latter defaulting tighter), and scaling is applied **only where the sign class is known** (the validated gustatory/motor sign convention), not to unclassified edges.
- Update at **episode boundaries** (slow timescale), not per step — the fast/slow separation is the central hypothesis and must be testable.

## 4. What would count as evidence (and what would not)

| Claim | Required measurement | Not sufficient |
|---|---|---|
| Consolidation works | Retention of `M` + functional retrieval after delay, I2 > I0 | `C` growing |
| Homeostasis works | Sustained-activity run stays bounded AND retrieval survives, I3 > I0 | `g` changing |
| Anti-interference | Task-A retrieval after task-B, I1 > I0, **with B-acquisition intact** | A stable because B never learned |
| Flexibility preserved | Experiment E adaptation time not significantly worse than I0 | Retention alone |
| Worth integrating | All of the above at bounded compute/memory cost | Any single metric |

A changing Arc state is not memory; stable weights are not retrieval; retrieval is not task performance; one task is not general reasoning.

## 5. Known limitations of the abstraction

1. Per-trial rate scalars are the only activity signal available (Phase 0 §9.1); sub-trial dynamics of Arc are therefore out of scope unless a new recording interface is separately authorized.
2. Real Arc can *weaken* recently active synapses; our consolidation path is protective, not depotentiating. This is a deliberate simplification and a stated divergence from the biology.
3. No molecular timescale claims: `ρ` values are in units of trials/episodes, not seconds of protein kinetics.
4. Parameter values are chosen by stability analysis and controlled experiments, not asserted as biologically measured constants.

## 6. Unresolved scientific questions (carried into the math spec and Phase 4 design)

- Q1: Does protection `κ` on consolidated edges measurably reduce P4-class interference without reducing B-acquisition?
- Q2: Is there a `(θ_A, ρ_A)` region where induction responds to sustained but not incidental activity, on the real 40,290-neuron substrate?
- Q3: Does postsynaptic scaling at episode boundaries destabilize the already-acquired 25-edge GNG521 association (the known-good case)?
- Q4: What is the oscillation boundary of the coupled consolidation+homeostasis loop (both read `A`)?
- Q5: Does any benefit survive the strict numerical-equivalence requirement when the module is disabled?

These are stated as open; Phase 4 experiments A–E are designed to answer them without tuning to a positive result.
