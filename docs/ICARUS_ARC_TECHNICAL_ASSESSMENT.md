# ICARUS-ARC-01 Phase 5 — Technical Assessment

**Verdict: PARTIALLY PROMISING** — consolidation demonstrates measurable retention and anti-interference benefits at zero flexibility cost on the tested synthetic scope; homeostasis regulates sustained activity but imposes a measurable adaptation-speed cost. Integration is NOT recommended yet.

## Answers to the WP's ten assessment questions

1. **Does the module function as mathematically specified?** Yes — 36/36 unit tests (+4 toggle tests, 45 total incl. earlier suites) verify the v1.1 equations, invariants I1–I4, attenuation semantics, and deterministic checkpointing; spec erratum v1.1.1 is preserved and its bound verified by 2000-trial execution.
2. **Does it regulate activity-dependent state?** Yes — induction/eligibility/consolidation states evolve, decay and are checkpointable; homeostatic scaling is bounded and sign-preserving.
3. **Synaptic stability?** No measurable difference (Experiment A: no clipping, bounded distributions in all conditions).
4. **Retention?** Yes — I2 +15.23 Hz after 30 blank trials vs baseline (Holm p = 4.1e-26); persistent consolidation state is the active ingredient (I4 without persistence collapses to I3).
5. **Interference resistance?** Yes — I1 +20.11 Hz, I2 +26.54 Hz on task-A readout after task-B acquisition, with task-B acquisition intact (binding control passed: I2 R_B = I0 R_B).
6. **Homeostatic stability?** Yes — sustained-activity proxy −44 % with retrieval survival 0.991 and E/I ratio inside the preregistered band.
7. **Ability to learn new contingencies?** Preserved for consolidation (I2 = baseline), **degraded for the full module and homeostasis-only arm** (+0.938 trials-to-adapt, Holm-significant). This is the main negative result and it is mechanistically attributed to homeostatic weight scaling, not consolidation.
8. **Improved task performance?** Only on the synthetic readout; no real-task or MN9_L claim.
9. **Computational overhead?** Negligible at testbed scale (6.0 s for 80 runs); induction over 40,290 neurons measured at 28.6 ms/trial in the earlier viability benchmark — not an end-to-end performance claim on the real substrate.
10. **Sufficient evidence to justify integration?** **No.** Benefits are demonstrated only on a declared synthetic testbed, and the homeostasis arm carries a flexibility cost that must be resolved first.

## Integration recommendation

**Do not integrate now.** Recommended next steps, each requiring its own preregistered scope and authorization:

1. A real-substrate replication (run-007) of the consolidation-only arm (I2) with the same preregistered criteria, using the existing acquisition/retrieval harnesses — the strongest candidate for a genuine Icarus capability gain.
2. A homeostasis-timescale study (larger N_episode and/or smaller η_S) to recover adaptation speed while keeping the activity-regulation benefit, with the E/I-ratio and retrieval-survival obligations unchanged.
3. If both succeed, a separate integration proposal naming exact files, interfaces, regression tests and a new experimental authorization.

## Boundaries

No production integration performed; no frozen evidence modified; v1.1.1 erratum preserved; all negative results reported (E cost, I4/I3 worse-than-baseline retention, A no-effect). This assessment is about a standalone module on a synthetic testbed — not about Icarus's existing validated results, which are unchanged.
