# ARC-WP01 Technical Report — Readout Discovery and Selective Consolidation Architecture

**Programme:** SiR / Icarus · **Technology:** ARC (Adaptive Retention and Consolidation)
**Work mode:** independent research, analysis and design. **No operational ARC changes; no new substrate/FANC experiments; run-007 restricted I2 activation ACTIVE and unchanged.**
**Worked on branch `arc-wp01-readout-consolidation` (worktree `C:/Users/user/arc-wp01-worktree`), branched from main @ `0b912b6`. Not merged to production.**

## 1. Executive summary

1. **Workstream A (readout discovery): feasible, with a measured positive signal.** Post-hoc linear decoding of the validated readout's (MN9_L) trial-level output from the **non-readout** population of a frozen benchmark record reaches r = 0.986 (MAE 1.55 Hz, beats the shuffled control, with a small-n caveat), and the information is **strongly distributed** — the population-size curve rises monotonically (0.41 → 0.99) and univariate top-25 selection *underperforms* random larger subsets. The single-readout limitation is therefore **partly a choice-of-readout problem, not an absence of information elsewhere**. Boundary: this establishes information presence in recorded activity, not biological recruitment (L4 untouched).
2. **Workstream B (tag-and-capture): one genuinely new mechanism identified.** B1 (per-synapse eligibility trace + pathway-scoped consolidation resource C(t)) decouples consolidation timing from cue re-presentation — the capability the current re-coincidence protocol lacks — with erase-semantics compatibility as a hard, testable requirement. B2 (registry bookkeeping) is honest only as a hygiene layer, not tag-and-capture.
3. **Workstream C (replay): the sharpest near-term experiment.** In this substrate replay = offline re-presentation from the stored episode trace (bit-identical re-execution is proven). Its real target is **Phase 7 P4's measured failure**: combined dual-memory acquisition succeeded in only 1–2/4 reps. Interleaved, deficit-triggered, registry-gated replay targets ≥ 3/4, with erasure-after-replay as the binding compatibility test.
4. **Workstream D (capacity regulation): collapse into B1/C.** D1a (protected-class homeostasis) is the only admissible homeostasis variant against the measured Gate-2 ceiling (7 % regulation, zero flexibility cost); D2's defensible form is plasticity-eligibility scheduling (existing arm/disarm lever) — a broadcast modulator is anatomically refuted (Phase 3), and transmission-gain is a stimulus-regime change (the ARC-03B lesson), not a memory change.
5. **Workstream E (commercial):** the defensible core is a **deterministic, erasable, certifiable memory layer** — bit-exact retention, synapse-level erasure with membership-oracle certification, measured dose-response boundaries, located-failure discipline. The minimum investor demonstration: two memories, one certified erasure, the other bit-intact, then re-learn — closing the two known hypothesis gaps (multi-memory acquisition; capacity after cycles).
6. **ARC 2.0 roadmap (ordered):** (i) P4-interleaved replay study [cheapest, targets the known gap]; (ii) readout-discovery panel on new preregistered acquired-state recordings [uses A's methodology]; (iii) B1 tag-and-capture preregistration → experiment; (iv) investor demo package (two-memories demo); (v) D1a/B1-integrated capacity regulation — last, lowest expected benefit.

## 2. Workstream A — key numbers (see READOUT_DISCOVERY_FEASIBILITY.md)

| Metric | Value |
|---|---|
| Full non-readout population probe (408 neurons) | test r = 0.986, MAE 1.55 Hz |
| Shuffled-target control | r median 0.139, p95 0.921 (small-n caveat recorded) |
| Population-size curve (median r) | 5: 0.41 → 25: 0.79 → 100: 0.91 → 408: 0.99 |
| Distribution breadth | 4 neurons r > 0.5; 80 neurons r > 0.3 |
| Feature-selection sensitivity | top-25-by-corr r = 0.469 ≪ random-200 = 0.944 |

## 3. Workstreams B–D — verdicts

| Mechanism | Verdict | Why |
|---|---|---|
| B1 eligibility-tag + capture | **pursue** | decouples consolidation from re-presentation; erase-compatibility testable |
| B2 registry bookkeeping | hygiene layer only | formalizes existing state; not a new capability |
| C replay (R3 deficit-triggered, R1 registry-gated) | **pursue first** | targets P4's measured 1–2/4 combined-acquisition failure; erasure-after-replay binding test |
| D1a protected-class homeostasis | deprioritize | bounded by measured 7 % ceiling; regression risk vs innate band |
| D1b activity-quantile scaling | reject | re-creates the measured trade-off |
| D2 broadcast modulator | reject | anatomically refuted (Phase 3) |
| D2 transmission-gain | out of scope | stimulus-regime change (ARC-03B lesson), not memory regulation |

## 4. Claim-category ledger (per WP §9)

- **Demonstrated by existing evidence:** retention bit-exactness; erasure floors + membership-oracle; dose-response boundaries; closed-loop E1; P4 protection/erasure; Gate-2 7 % ceiling; Phase-3 anatomical refutations; P3 recruitment bottleneck (reproduced conditions).
- **Newly analysed from existing records:** Workstream A probe results (this WP); P4 interleaving diagnosis.
- **Source-level implementation finding:** consolidation is protocol-gated re-coincidence; compact episode trace already sufficient for replay; arm/disarm is the natural eligibility lever.
- **Proposed architecture:** B1 tag-and-capture; C replay scheduler; D1a; readout-panel protocol; investor demo.
- **Untested hypothesis:** multi-memory acquisition ≥ 3/4 via interleaving; capacity after repeated acquire/erase cycles; cross-substrate transfer beyond run-007; commercial scaling.
- **Independently reproduced:** — (no external replication exists; nothing labelled as such).

## 5. Governance compliance

No changes to: I2 implementation, production activation/rollback, Icarus source or run-007 data, ALS, NEXT-1, or the terminal FANC/P3 record. No new substrate or FANC experiments; the only executed analysis is a numpy-only post-hoc probe of frozen benchmark records (≈ 2 min CPU). Work confined to branch `arc-wp01-readout-consolidation` in a separate worktree; production main untouched. See `EVIDENCE_PROVENANCE_REGISTER.md`.

## 6. Resource and risk assessment

- **Compute used:** probe ≈ 2 min CPU (single-SVD ridge); projected replay study ≈ 30–45 min CPU; readout-panel recordings ≈ 8 substrate runs ≈ 1 h; no GPU anywhere.
- **Top risks:** (R1) no frozen acquired-state population records exist — Workstream A's full panel needs a new recording preregistration (reported, not substituted); (R2) replay experiments touch the consolidation currency — erasure compatibility is the binding test and must gate any "success"; (R3) B1 adds persistent state to a hash-verified substrate — checkpoint-compatibility must be designed before any implementation; (R4) commercial claims outrunning certificates — mitigated by the claim-category ledger; (R5) small-n (4–8 reps) throughout the historical record — partner demos should widen reps before external exposure.
