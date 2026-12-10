# ICARUS-ARC-01 Gate 3 — Consolidation-Only Integration Proposal (FOR REVIEW — NOT AN INTEGRATION)

**Status:** proposal for independent review. **No production modification or merge is authorized or performed.** Homeostatic weight scaling is **excluded** (Gate 2 NEGATIVE). The full Arc regulator is NOT proposed for integration. The Gate-1 binding-control deviation (R_B band failed 2/8 reps; adjudicated positive-with-deviation) remains attached to this proposal's evidence and is not waived.

## 1. Evidence basis and its limits

| Evidence | Status |
|---|---|
| Synthetic testbed (Phase 4) | I2 retention +15.2 Hz, anti-interference +26.5 Hz, zero flexibility cost |
| Real substrate (Gate 1, n=8 paired) | B +73.25 Hz (Holm 1.0e-06), C +70.25 Hz (Holm 3.1e-08), acquisition identical 83.25 Hz, guard silent 16/16 |
| Qualification | R_B binding-control deviation in 2/8 reps — adjudicated positive-with-deviation, NOT a clean control pass |
| Homeostasis | Gate 2 NEGATIVE — excluded from this proposal |

The proposal covers persistence regulation of an existing association only. No task-performance, general-memory, or cognition claim is made or implied.

## 2. Proposed scope (exactly what would be integrated)

The validated **I2 consolidation mechanism only**: per-synapse modification memory M (bookkeeping), consolidation state C with growth/decay/deconsolidation, eligibility E restricted to existing eligible pairs, and the attenuation/protection rules — operating through the **existing** `HebbianRule` / `V_CLIP` write path. `w_eff = w` (g ≡ 1 everywhere; no homeostatic scaling code path in the integrated configuration).

Explicitly out of scope: homeostasis and all `g`-scaling, the full-regulator configuration, any new learning rule, any change to LIF dynamics, guard, acquisition seeds, or frozen evidence.

## 3. Files and interfaces (proposed, not applied)

- `icarus_arc/` (existing module on `feature/ica-arc-01`): `arc_config.py`, `integration_interface.py`, `eligibility.py`, `consolidation.py`, `induction.py`, `checkpoint.py` — used as-is; `ArcConfig(enable_consolidation=True, enable_homeostasis=False, persistent_C=True)` is the only integrated configuration.
- `fly/api.py` — **additive, opt-in only**: a consolidation hook invoked from `run_trial` after `_observe`, fed by `LearningContext` (`cue`/`pre`/`reward`/`write_trace`); default OFF. When off, the hook is never called and behaviour is bit-identical to today (Phase-2 acceptance criterion carries over).
- `fly/training.py` — no change to `HebbianRule`, `V_CLIP`, or weight-hash conventions; Arc attenuation scales the pre-rate input to the stock rule, exactly as validated.
- Arc-state persistence: `ArcCheckpoint` written alongside (never inside) the existing substrate checkpoint format; versioned independently; substrate checkpoint readers that ignore Arc remain valid.

## 4. Compatibility and rollback requirements

1. **Disabled = bit-identical:** with consolidation off, weight hashes, observations, and acquisition metrics are identical to the current main-branch path (existing Phase-2 tests enforce this).
2. **No signature changes** to existing public API methods; the hook is optional and defaults off.
3. **Rollback = disable + delete Arc sidecar state.** No migration of frozen evidence; existing checkpoints load unchanged without Arc state.
4. **Guard and determinism invariants unchanged:** guard 150,000 spikes/trial, per-trial seeding, numpy 1.26.4/scipy 1.17.1 pins, `env -u PYTHONPATH`.

## 5. Required tests before any merge decision

- All 45 existing `icarus_arc` tests + full existing repo test-suite green on the integration branch.
- Acquisition-unchanged test on the real substrate: same seed plan → identical 25-edge footprint and R_post_acq as Gate-1 baseline.
- Checkpoint round-trip with Arc sidecar; substrate-only load path unaffected.
- Retention/interference validation **on the integrated implementation** (re-run of the Gate-1 B/C protocol against the integrated hook, same seeds) — the integrated result must reproduce Gate-1 numbers; any divergence is a blocking defect, not a new finding.
- R_B binding-control deviation remains reported in the integrated validation; the 2/8 deviation is not treated as resolved by integration.
- **Cross-configuration checkpoint compatibility (added by adjudication):** tests must cover enabled↔disabled transitions with missing, stale, and incompatible Arc sidecars; disabling the feature must leave NO hidden consolidation state influencing subsequent execution (state flushed on disable; load with absent sidecar = pristine consolidation state; stale/incompatible sidecar = explicit error, never silent reuse). Sidecar rollback must be demonstrated by restoration tests.

## 6. Explicit exclusions and open items

- Homeostasis and full-regulator configurations are excluded; activity-gated homeostasis is a separate research proposal, not part of this integration.
- Open item for reviewers: whether integration should also include an operational decay/interruption mechanism (Gate 1 used analytic pressure per the P3 convention) or only the consolidation state + attenuation machinery. This proposal recommends the latter; operational decay policy is a separate decision.

**ADJUDICATED (2026-12-10):** consolidation state + attenuation machinery ONLY. Decay policy (when protection weakens, persistence duration, deconsolidation events) and interruption policy (learning suspension/interruption events) are explicitly excluded from this integration; no new operational rules for either. Experimental decay/interference protocols remain validation procedures, not production policies.

## 7. Authorization record

Proposal prepared by Icarus agent, 2026-12-10, under the Gate-2 adjudication ("Gate 3 integration proposal preparation approved; production integration remains unauthorized"). Implementation on a dedicated branch, merge, and any production use each require separate explicit authorization. The Gate-1 binding-control deviation is part of this proposal's permanent evidence record.

**Adjudication history:** 2026-12-10 — proposal direction ACCEPTED with consolidation-only scope; decay/interruption policy excluded (see §6); cross-configuration checkpoint compatibility added as a mandatory test (see §5); mandatory requirements confirmed: disabled-mode bit-identical, acquisition unchanged, Gate-1 B/C replication on integrated implementation, R_B deviation retained, homeostasis excluded. **Dedicated-branch implementation NOT yet authorized; merge/production use NOT authorized.** Reviewer noted the adjudication reviewed the proposal summary, not an independent inspection of the committed document or implementation.
