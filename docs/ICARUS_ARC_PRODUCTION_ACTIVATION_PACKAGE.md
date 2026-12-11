# ICARUS-ARC — Production Activation and Rollback Package (FOR REVIEW — ACTIVATION NOT AUTHORIZED)

**Scope:** narrowly scoped operational activation of the merged consolidation-only implementation (`main` merge commit `5b1aa51`, record `00fa260`). Opt-in remains the default. No reopening of Gate 1/Gate 2 — this package is operational safety only. Production deployment and operational use remain UNAUTHORIZED pending separate review and explicit authorization.

## 1. Activation boundary and permitted workloads

- Activation = calling `attach_consolidation(ArcRegulator(ArcConfig(enable_consolidation=True, enable_homeostasis=False, persistent_C=True)))` on a `FlySubstrate` in an authorized run. Everything else (detached default, all existing call sites) is unchanged and bit-identical.
- **Permitted initial workloads:** research acquisition/probe workloads of the validated form — cue-driven acquisition with drive (`run_trial`, `acquire`), retrieval probes (`present_cue`), association erase via existing validated procedures, and sidecar checkpoint save/load.
- **Not permitted by this package:** enabling consolidation for unreviewed workload classes (novel stimulus regimes, reversal learning as an operational feature, long-horizon unattended runs without monitoring), homeostasis in any configuration, and any operational decay/interruption policy (those remain validation procedures requiring their own authorization).

## 2. Reversibility without substrate loss or corruption

Demonstrated by the executed rollback drill on merged main (`results/ica_arc/production_readiness/rollback_drill.json`, all 8 checks pass): enabling does not change acquisition (identical weight hash to baseline under identical seeds); `detach_consolidation()` flushes all consolidation state and post-disable execution is bit-identical to a never-attached baseline; substrate weight hash matches baseline after the enable/disable cycle. Consolidation state is additive and sidecar-only — the substrate checkpoint format is untouched, so no existing substrate state can be corrupted by activation or rollback.

## 3. Runtime monitoring requirements

Operators enabling consolidation MUST log, per run: (a) Arc config (consolidation-only, homeostasis off) and attach/detach events with trial indices; (b) per-checkpoint sidecar writes with path and format version (`icarus-arc-state/1.1`); (c) consolidation-state summaries at acquisition end — footprint size, mean κ, |C|, |M|; (d) attenuation events where factor < 1 (unexpected during ordinary potentiative acquisition and therefore an incident if frequent); (e) unexpected persistence: retrieval readout remaining above threshold after an authorized erase — investigated against the association's κ and the R_B-deviation context; (f) checkpoint failures: any `SchemaError`/IO error on sidecar load/save is a stop-and-report event, never a silent fallback.

## 4. Rollback procedure (tested on merged main)

1. `save_arc_checkpoint(path)` before any risky transition (sidecar, versioned).
2. `detach_consolidation()` — complete flush; execution continues bit-identical to baseline (drill-verified).
3. To restore: `attach_consolidation(fresh I2 regulator)` + `load_arc_checkpoint(path)`; restored state equals saved snapshot exactly (drill-verified).
4. Missing sidecar → pristine consolidation state (no hidden state). Stale/incompatible sidecar → `SchemaError`, never silent reuse. Substrate checkpoints are independent and always loadable without Arc.

## 5. Operational evidence and incident record

- Evidence: this package, the drill JSON, the Gate-3 acceptance report + `gate3_acceptance.json`, the merge record, and the permanent R_B-deviation disclosure (2/8, reproduced under integration).
- Incident record: `results/ica_arc/production_readiness/incidents.jsonl` to be opened at activation; every guard firing, `SchemaError`, unexpected attenuation pattern, unexpected persistence, or divergence from validated behaviour is appended with trial index, config, and hashes. Any incident suspends the activation pending review — a failed check is a finding, not a reason to weaken criteria.

## 6. Explicit exclusion limits

- `attach_consolidation` raises `ValueError` for any homeostasis-enabled config (code-enforced).
- No operational decay/interruption policy is introduced by activation; analytic decay/interference remains a validation-only procedure.
- The full-regulator configuration is not activatable under this package; activity-gated homeostasis is a separate research proposal.

## 7. Authorization record

Package prepared on merged main, 2026-12-11, at the reviewer's request. **Activation, production deployment, and operational use are NOT authorized by this package.** Authorization must name this document and the merged state (`5b1aa51` + `00fa260`). The mechanism stays opt-in and detached until then.
