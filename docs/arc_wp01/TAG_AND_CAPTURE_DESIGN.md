# ARC-WP01 / Workstream B — Synaptic Tagging & Capture: Design Specification

**Claim category:** Proposed architecture (both formulations). Nothing implemented in the operational ARC pathway; no operational changes authorized.

## 1. What ARC actually does today (grounding — source-level implementation finding)

Consolidation in ARC is **protocol-gated re-coincidence**: an association is protected by re-opening the coincidences that built it (sugar-recruited eligibility + aversive sign from the pathway-specific PPL trio; broadcast dopamine was refuted by measurement in Phase 3 and the "gate-DA" population is silent under every tested drive). Weights live under `FROZEN_PLASTICITY` (η = 1e-4, V_CLIP, w_max = 766), the PlasticityGuard (150,000 spikes/trial) bounds recruitment, and erasure is rank-targeted drive-independent decay on sha256-pinned footprints. The associations registry already records per-association cue/footprint identity. **The temporal structure is rigid: protection requires physically re-presenting the pairing episode.** Tag-and-capture's entire value proposition is *decoupling that timing*.

## 2. Formulation B1 — eligibility trace + consolidation-signal capture (the genuinely new mechanism)

**State variables (per synapse e, all additive to the substrate):**
- `tag_e ∈ [0,1]`: local eligibility trace, set to 1 by a detected local coincidence (pre-post pairing of the kind the HebbianRule already detects), decaying exponentially: `tag_e ← tag_e·exp(−dt/τ_tag)` with **τ_tag the mechanism's central free parameter** (candidate values 10²–10⁴ trials).
- `C(t) ∈ [0, C_max]`: consolidation-resource signal — global or pathway-scoped, produced by a designated consolidation episode (the analog of the aversive/sign input ARC already uses).
- Update: `Δw_e = η_c · C(t) · tag_e` applied only where `tag_e > θ_tag`, within V_CLIP and under the existing guard.

**Answers to the eight questions:**
1. **Tag establishment:** a local coincidence above the same detector the HebbianRule uses — no new detector, a new *memory* of it.
2. **Tag persistence:** `τ_tag`, measured by a tag-decay sweep (the P3 dose-sweep design pattern: τ ∈ {0.5, 1, 2, 4} analog, 16/16 style).
3. **Capture resource:** `C(t)` emitted by the consolidation episode (sugar-recruited eligibility analog); **critical design decision:** pathway-scoped `C` (PPL-analog) rather than broadcast — Phase 3 refuted broadcast dopamine in this anatomy.
4. **Preventing irrelevant capture:** tags exist only where coincidences occurred; `C` alone moves nothing (`Δw ∝ tag_e`).
5. **Constraining indiscriminate potentiation:** θ_tag threshold + V_CLIP + guard + the dose-response boundary discipline (a\* measured per association, per ARC-01).
6. **Interaction with existing consolidation:** B1 *replaces the re-presentation requirement with tag persistence* — an association consolidated if `C` arrives within `τ_tag` of acquisition, without re-presenting the cue. This is the capability the current mechanism lacks.
7. **Erase-semantics compatibility (hard requirement):** erasure clears `tag_e` on erased edges — **tags must never protect a weight from rank-targeted decay**; the erase pathway runs first and zeroes tags on its footprint. Verified by the existing floor + membership-oracle certification suite.
8. **Controls vs gain amplification:** (a) *specificity* — co-active non-tagged synapses must show Δw = 0; (b) *erase-after-capture* — captured weights must still erase to floor 8/8-style; (c) *C-dose response* — capture strength must be monotone in C with a measured boundary; (d) *τ_tag sweep* — capture must decay with tag age as predicted; (e) *shuffled-C control* — C applied at random epochs must capture nothing.

**Risks:** new persistent state (`tag_e`) = new guard surface and new checkpoint-compatibility burden; `C` scheduling on the LIF substrate needs an input channel (stim3 exists — a frozen-code constraint, not a blocker); capture could re-weight edges whose targets were never re-verified functionally — mitigated by the erase-after-capture control.

## 3. Formulation B2 — association-registry tag bookkeeping (the incremental formulation)

Formalize what the associations registry already implies: per-association tag strength = counted coincidences at acquisition, decayed per episode; consolidation episodes (including replay episodes, Workstream C) strengthen only registry-tagged weights via the existing re-coincidence protocol. **Honest assessment:** B2 is the current mechanism + bookkeeping — it adds auditability and multi-association hygiene (directly relevant to the Phase 7 P4 combined-acquisition fragility) but does **not** decouple timing. Its benefit is operational (multi-association registry hygiene), its cost near zero; it is not a new consolidation capability. **Recommendation: B2 as an engineering hygiene layer; B1 as the research mechanism.** Do not build B2 alone and call it tag-and-capture.

## 4. Comparison

| | B1 tag+capture | B2 registry bookkeeping |
|---|---|---|
| New capability | Temporal decoupling of consolidation from re-presentation | Multi-association hygiene |
| New state | per-synapse tag + C channel | registry counters |
| Risk | tag/state management; capture specificity | low |
| Expected benefit | high (enables consolidation without re-presentation) | moderate |
| Verdict | **primary research design** | hygiene layer, fold into C |

## 5. Preregistration outline (for the future B1 experiment; requires separate authorization)

- Endpoints: capture specificity (Δw on tagged vs co-active-untagged), capture dose-response, erase-compatibility (floors + oracle FR unchanged), τ_tag sweep.
- **Incident classes defined up front** (launch failures, inventory completion, guard events, tag-state corruption) — per the binding P1-lesson rules; inventory-completion clause explicit; replay/telemetry rules explicit.
- Decision axes independent: capture occurred (yes/no per seed) × specificity (untagged unchanged) × erase compatibility — worst-case 4-seed aggregation, reachability pass over the joint table.
- All under V_CLIP/guard unchanged; run-007 hash checked; no operational activation.
