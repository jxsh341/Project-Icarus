# ICARUS-ARC Gate 3 — Integration Acceptance Report (AUTHORIZED vs b7b3ad3, dedicated branch only)

**Branch:** `feature/ica-arc-integration`. **Scope executed:** consolidation-only integration; no homeostasis, no new decay/interruption policy, no frozen-evidence changes, no merge, no production use.

## Mandatory acceptance gates

| Gate | Result |
|---|---|
| All existing Arc tests | PASS (within 255/255 full suite) |
| Full existing test suite | **PASS 255/255** (incl. 4 new integration tests) |
| Disabled mode bit-identical | PASS — enabled/disabled/never-attached weight hashes identical over 3 trials |
| Acquisition unchanged under identical seeds | PASS — integrated I0 matches Gate-1 I0 bit-exactly in all 8 reps; enabled acquisition identical (attenuation 1 on positive deltas) |
| Enabled/disabled checkpoint compatibility | PASS — round-trip, missing sidecar → pristine state, stale/incompatible → `SchemaError` |
| No hidden state on disable | PASS — `detach_consolidation()` flushes arc + bookkeeping; post-detach trial bit-identical to never-attached |
| Sidecar rollback/restoration | PASS — mutated state restored to saved snapshot exactly |
| Gate-1 B/C rerun, identical seeds | **REPRODUCED — 0 divergences** (8 reps × 2 conditions × 7 metrics, `results/ica_arc/gate3_acceptance.json`) |

## The one divergence and its resolution (stop-condition protocol followed)

The first integrated rerun produced 24 divergences, all in I2, all in the direction of *more* protection (e.g., rep0 R_after_blanks 80 vs 78). Root cause was identified and independently verified against κ values (gate3 κ≈0.890 vs gate1 κ≈0.791): **the acceptance script — not the integrated hook — omitted Arc state decay during the 30 blank steps.** The hook acts only on `run_trial` by design; blank-step Arc decay belongs to the validation procedure, exactly as Gate 1 implemented it. The script was corrected (documented inline), I2 was rerun with identical seeds (I0 unaffected and already bit-exact), and the comparator then reported **0 divergences**. No acceptance criterion was weakened; no Gate-1 result was modified.

## Implementation notes

- `fly/api.py`: opt-in `attach_consolidation` / `detach_consolidation` / `save_arc_checkpoint` / `load_arc_checkpoint`; attenuation applied as a pre-rate factor into the stock `HebbianRule`/`V_CLIP` path; homeostasis configs rejected (`ValueError`); `w_eff = w` throughout.
- Two defects in the pre-existing uncommitted hook were fixed before testing: nonexistent `ArcCheckpoint` class (replaced with the module's `save_checkpoint`/`load_checkpoint`) and `rule.cfg` → `rule.config`.
- The Gate-1 R_B binding-control deviation (2/8 reps) reproduces identically under integration and remains attached to the evidence record; it is not resolved or waived by integration.

## Authorization status

Dedicated-branch implementation complete with all mandatory gates green. **Merge into main and production/operational use remain unauthorized and require separate decisions.**
