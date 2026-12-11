# ICARUS-ARC-01 — Phase 3 Verification Report (standalone prototype)

**Branch:** `feature/ica-arc-01`. **Scope:** standalone `icarus_arc/` prototype + unit/integration tests only. No scientific experiments (I0–I4) executed; no production integration; `fly/` and `tests/` untouched (`git diff main..HEAD -- fly/ tests/` = 0 lines).

## 1. Executed test results (actually run, not reasoned)

Command: `env -u PYTHONPATH uv run pytest icarus_arc/tests/ -q` → **36 passed in 0.35–0.52 s**, 0 failed.

| File | Tests | Covers |
|---|---|---|
| test_induction.py | 5 | trace math exact values, threshold gating, cap+decay, negative-rate rejection, config validation |
| test_eligibility.py | 3 | sparse E exactly matches the L1 eligible set (silent targets excluded, leg-2 absent), decay+cap, zero-rate exclusion |
| test_consolidation.py | 7 | C growth, no consolidation without induction, contradiction deconsolidation, interference vs reinforcement attenuation, reconcile I1–I4, threshold-gated M, M never in w_eff |
| test_homeostasis.py | 5 | g bounds, sign preservation, shared-target fixed point, unknown class untouched, exc/inh rates differ, E/I mass+ratio metrics |
| test_signed_weights.py | 4 | V_CLIP zero-crossing freeze, dead-zero stays dead, attenuation through the stock HebbianRule path, w_max cap |
| test_checkpoint.py | 3 | exact round-trip (float64), deterministic bytes, continued-evolution match, wrong-format rejection |
| test_determinism.py | 3 | identical inputs → identical state_dict; disabled Arc inert; disabled Arc bit-identical Hebbian baseline |
| test_numerical_stability.py | 6 | 2000-trial max-activity no-freeze bound, cessation decay, contradiction reopening, zero-activity, alternating activity, reset |

## 2. Review acceptance requirements → evidence

| Requirement | Status |
|---|---|
| Disabled Arc = baseline-identical | PASS (`test_disabled_arc_bit_identical_hebbian_baseline`, `test_disabled_arc_is_inert`) |
| Invariants I1–I4 across update sequences | PASS (`test_reconcile_invariants`, `test_record_applied_only_above_threshold`) |
| Interference attenuated as specified | PASS (`test_attenuation_interference_vs_reinforcement`, `test_attenuation_scales_delta_through_stock_rule`) |
| Reinforcement retains baseline behaviour | PASS (same tests; factor exactly 1.0) |
| All writes through existing V_CLIP | PASS (`test_signed_weights.py` drives `fly.plasticity.HebbianRule` itself; no reimplementation) |
| Sparse eligibility = L1 eligible set exactly | PASS (`test_sparse_matches_l1_eligible_set_exactly`) |
| No permanent protection / frozen synapses | PASS (`test_prolonged_max_activity_respects_no_freeze_bound`, `test_cessation_decays_protection_to_zero`, `test_contradiction_reopens_learning_route`) |
| Positive scaling, sign preservation, bounds | PASS (`test_bounds_and_sign`) |
| E/I mass and ratio measurements | PASS (`test_ei_mass_and_ratio`) |
| Determinism | PASS (`test_identical_inputs_identical_state`) |
| Independent Arc checkpoint deterministic | PASS (`test_checkpoint.py`) |
| No NaN/Inf/unbounded state | PASS (`ArcState.assert_invariants` every driven trial; `test_zero_activity_from_start_no_nans`) |

## 3. Viability on the real network size (measured micro-benchmark)

On this host, uv venv (Python 3.11.9, numpy 1.26.4, scipy 1.17.1):

- Induction over **40,290 neurons**: **28.6 ms/trial** (20-trial mean).
- Eligibility + consolidation over a 25-edge eligible set: **0.029 ms/trial**.
- Sparse E/C/M state: 25/25/0 entries; dense x/A: 40,290 entries each → checkpoint JSON ≈ **1.7 MB**.
- Per-trial overhead is negligible against the ~90 s/trial LIF wall time (< 0.04 %). This is a micro-benchmark, not an end-to-end performance claim (per WP §10, no end-to-end improvement is claimed).

## 4. Self-caught issues (documented, not hidden)

1. **Spec erratum v1.1.1:** the v1.1 no-freeze proof's transient sentence ("C ≤ 1 only in the limit, never attained") was mathematically wrong for large `G = η_C·A·E`: the update can overshoot to the clamp value 1.0 transiently. The guarantee is unaffected (attenuation ≥ 0.1 at every state, equilibrium `C* = 0.9901` with attenuation ≈ 0.1089). The spec now carries the erratum inline in §7(ii).
2. **Implementation bug caught by test:** `consolidation_step` initially used the post-decay value in the `(1−c)` saturation term, pinning C at 1.0. Fixed to the spec form `C' = ρ_C·C + G·(1−C)` with the previous C; the 2000-trial test now verifies convergence to `C* = 100/101` to 1e-6.
3. **Environment note:** the Hermes terminal exports `PYTHONPATH` pointing at a different interpreter's site-packages (numpy 2.5.4/cp314), which breaks this repo's frozen venv (numpy 1.26.4). All verification commands use `env -u PYTHONPATH uv run …`. A stale `.venv` numpy was also repaired with `uv pip install --reinstall numpy==1.26.4` (environment only, no source change).

## 5. Boundaries

No I0–I4 experiments were run (separate scope + authorization required). No production integration (separate decision). Frozen SiR-ICE / R1–R4 evidence untouched. The prototype establishes correctness, compatibility and viability only — not scientific benefit.
