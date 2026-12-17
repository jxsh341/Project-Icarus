# ARC-WP01 / Workstream D — Adaptive Capacity Regulation: Comparative Assessment

**Claim category:** Newly analysed from existing records (the Gate-2 and Phase-3 evidence) + Proposed architecture. Nothing operational changes.

## 1. The measured constraint both proposals must respect

- **Gate 2 (H4):** activity-gated homeostasis achieved **zero flexibility cost but only 7 % regulation** — the measured retention/flexibility trade-off is not a free parameter; it was located, not assumed.
- **MN9_L's innate band (41.5–83 Hz)** is behaviorally calibrated: any global scaling risks the innate sugar/bitter decision that the whole substrate is validated against (every erasure close-out verified innate-pathway integrity; c0 taste-sanity in E1).
- **Phase 3:** broadcast neuromodulation is anatomically refuted in this closure (broadcast DA doesn't match measured anatomy; gate-DA population silent under every tested drive); the real modulatory substrate is **pathway-specific** (bitter→PPL trio, sugar→OA relay).

## 2. D1 — Activity-gated synaptic homeostasis (proportional downscaling)

**Assessment:** the H4 result already bounds naive proportional scaling: regulating only 7 % means either (a) the gated activity census was too narrow, or (b) proportional scaling mathematically cannot move more without touching protected/innate weights. The redesign candidates:
- **D1a — protected-class downscaling:** scale only consolidation-protected weights (the known footprints), never the innate pathway. Preserves the innate band by construction; regulation magnitude then bounded by the protected class's share of total activity (small — likely reproduces the 7 % ceiling with a different explanation).
- **D1b — top-activity quantile scaling:** scale the most-active X % of synapses outside the innate set, X measured per epoch. Risk: collides with cue-recruited carriers (the learning substrate IS the active set) — **expected to reproduce the retention/flexibility trade-off it was meant to solve.**
- **The pre-registered warning (per the WP's own instruction):** do **not** assume proportional scaling preserves retrieval — H4's 7 % is the measured prior, and retrieval preservation must be re-verified per design (innate band + acquired-response band + erase compatibility).

**Verdict D1:** low upside at high regression risk against a measured 7 % ceiling; pursue only as D1a with the innate-band guard as a hard gate.

## 3. D2 — Neuromodulatory gating

**Assessment:** distinguish the two things the WP asks to distinguish:
- **Plasticity-eligibility gating:** what is modulated = *whether Δw applies* (the `LearningController` arm/disarm boundary, extended to per-association arm scope). This is scheduling of existing machinery — the same lever the erase protocol already uses (sugar-phase eligibility opening). Low novelty, low risk, directly composable with Workstream B1's `C(t)` signal (B1's capture resource IS a plasticity-eligibility gate with a tag filter).
- **Transmission-gain gating:** what is modulated = *input drive* (stimulus rate scaling). The ARC-03B lesson is binding here: transmission changes are regime changes — they are legitimate only via the preregistered grid+mechanical-selection method, because they change what the network does, not what it remembers. A "route gain" knob is a stimulus-regime knob in disguise.
- **Anatomical honesty:** a broadcast epoch-level modulator has no substrate in this closure (Phase 3 refuted it). The defensible D2 is **pathway-scoped scheduling of the PPL-trio/OA-relay signals** the erase protocol already engages — i.e., D2 collapses into B1's `C(t)` plus better episode scheduling (Workstream C's R3).

## 4. Comparative verdict

| Proposal | Expected benefit | Risk | Relation to existing ARC |
|---|---|---|---|
| D1a protected-class homeostasis | low (bounded by measured 7 %) | innate-band regression if mis-scoped | alternative to existing protection — likely redundant |
| D1b activity-quantile scaling | negative expected (re-creates measured trade-off) | high | conflicts with carriers |
| D2 plasticity-eligibility scheduling | moderate (composes with B1/C) | low | **extension of existing arm/disarm** |
| D2 transmission-gain | regime change, not memory change | high (ARC-03B lesson) | out of scope for memory regulation |

**Recommendation:** fold D2-eligibility into B1's `C(t)` (one signal, one mechanism — complexity budget respected); record D1a as the only admissible homeostasis variant and deprioritize it behind B1/C; treat transmission-gain as a stimulus-regime question, not a consolidation question.
