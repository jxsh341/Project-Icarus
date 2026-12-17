# ARC-WP01 / Workstream C — Replay-Based Consolidation: Architecture Proposal

**Claim category:** Proposed architecture; the interleaving diagnosis below is *newly analysed from existing records* (Phase 7 P4 verdict).

## 1. The honest starting point: in this substrate, replay ≈ stored re-presentation

ARC's consolidation currency is **re-coincidence** — the same cue-driven episode that built an association re-opened under the erase/consolidation protocol. A "replay" in this substrate is therefore not a new compute primitive: **an acquisition episode is fully specified by its compact trace** — (cue member list, stimulus rate, duration, per-trial seeds) — and the harness has proven across ARC-01/P1/P3 that re-executing the same frozen inputs reproduces runs bit-identically. So replay here = **offline re-presentation from the stored episode trace**, which is simultaneously (a) the biological sharp-wave-ripple story compressed to its computational content (offline reactivation of a prior episode) and (b) an ML replay buffer whose stored samples are episode seeds rather than raw data. Saying this plainly is a feature: it makes the mechanism's cost and risk exact.

## 2. What replay would actually add: the P4 interleaving diagnosis

The existing evidence already locates the gap replay could fill. Phase 7 P4 (dual-memory, MIXED): rank-decay erasure of GNG521 was **exact with zero collateral** (GNG491's disjoint edges bit-unchanged), but the **8-trial combined acquisition** left GNG491 above the 41.5 Hz bar in only **1–2/4 reps**. Combined acquisition is the fragile step — not erasure, not protection. **Replay's primary testable value: replace combined acquisition with interleaved single-association episodes** (GNG521 episode, GNG491 episode, repeated) and measure whether each association reaches its acquisition bar without the interference that combined trials produce. This is a sharp, falsifiable, existing-baseline-anchored question — sharper than "does replay help?"

## 3. Design

**Trace format (compact, already sufficient):** `{association_id, cue_members, rate, duration_ms, per-trial seeds, footprint_sha256}` — ~200 bytes/association; the registry already holds the identity fields.

**Replay-selection policies (candidates):**
- **R1 registry-guided:** replay only episodes whose association is registry-tagged (Workstream B2's bookkeeping) — no reinforcement of unregistered material.
- **R2 footprint-weighted:** sample episodes ∝ footprint size — biases consolidation capacity toward larger associations; risk: starves small associations (P4's GNG491 is the small one — R2 would under-serve exactly the fragile case).
- **R3 deficit-triggered (recommended):** interleave episodes in proportion to measured acquisition deficit (reps below the 41.5 Hz bar get the next slot) — directly targets the P4 failure mode.
- **R4 uniform round-robin:** baseline for comparison.

**Dosage:** P3's dose-sweep design reused — episodes per association ∈ {2, 4, 8} × 4 reps; success criterion per association = cue-alone response in the acquired band (Phase 7 P2's criterion), worst-case across reps.

**Interaction with existing behaviour (the risks that matter):**
1. **Reinforcing incorrect associations:** R1's registry gate prevents it by construction; an episode that failed its acquisition criterion must not be replayed as-if-successful — trace carries the outcome.
2. **Interference with protection:** replay IS re-coincidence — the currency the erase protocol consumes. A replay-consolidated association must remain fully erasable: **erase-after-replay must still floor 8/8-style with membership-oracle certification unchanged.** This is the binding compatibility test.
3. **Capacity:** P4 showed erasure of one memory leaves the other bit-intact — replay interleaving must not change that (bit-identity of the non-replayed association's edges is the check).

**Cost:** each replayed episode = 20 acquisition trials ≈ 80 s CPU (measured P3-style fast harness: 8 sims/rep bit-identical to per-cycle). A 3-episode × 4-rep interleaved study ≈ 30–45 min CPU. No GPU. Memory: checkpointed per-trial as everywhere.

**Success criteria (preregistration-shaped):** interleaved-replay multi-memory acquisition ≥ 3/4 reps per association at bar (vs 1–2/4 combined — the P4 baseline); erasure post-replay floors 8/8; non-replayed associations bit-identical; guard silent throughout; zero unregistered experiments.

## 4. Comparison against the ARC baseline

| | Baseline (combined acquisition) | Replay interleaving (R3) |
|---|---|---|
| Multi-memory acquisition | 1–2/4 (P4) | **target ≥ 3/4** |
| Erasure compatibility | exact, zero collateral | must remain exact (binding test) |
| New machinery | none | trace storage + scheduler (thin) |
| Biological analog | — | SWR-style offline reactivation |
| ML analog | — | replay buffer with outcome-gated sampling |

**Recommendation:** R3 + R1 combined (deficit-triggered, registry-gated) as the single candidate to preregister; R2 recorded as the rejected alternative (starves the fragile case).
