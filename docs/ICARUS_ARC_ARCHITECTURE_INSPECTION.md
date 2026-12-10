# ICARUS-ARC-01 Phase 0 — Existing Architecture Inspection

**Scope:** actual Icarus implementation as inspected on disk. No production code modified. This document describes what exists, not what is assumed.

**Inspected at:** `main` @ `135a8d6` (frozen reference). Note: branch `feature/ica-g2-g3-remediation` additionally carries the REGISTERED leg-2 acquisition-window arm (`WINDOW_HOPS_LEG2`); that arm is a separate mechanism experiment and is **not** the Arc baseline. The Arc baseline is the frozen L1 semantics.

---

## 1. Hebbian update mechanism

**File:** `fly/plasticity.py`.

- `Semantics` enum: `V_MAG` (default, |w| grows, sign preserved), `V_SIGNED` (zero-crossing allowed), `V_CLIP` (frozen at zero crossing). Frozen production rule = `V_CLIP`.
- `eligible_pairs(matrix, node_ids, idx_of, cue_body_ids, rates, window_hops)` yields `(pre_idx, post_idx, x_hz, y_hz)` only for the cue's own 1-hop targets (`WINDOW_HOPS_LEG1 = 1`), and only where both pre and post rates > 0. Unrecognised window values are refused (`ValueError`), not silently downgraded.
- `PlasticityConfig` is a **frozen dataclass** with required fields `eta`, `semantics`, `w_max`; no read-side defaults; `__post_init__` validates on construction. Content hash (`config_hash` / `FROZEN_PLASTICITY.content_hash()`) pins the rule instance into checkpoints.
- Update: `dw = eta * x_hz * y_hz` per eligible pair, applied to the signed weight per the semantics above. `eta = 1e-4`, `w_max = 766`.
- **Potentiative-only:** there is no depression term in the production rule; reversal learning is a preserved negative result (GNG521 feed→withhold, all 25-edge deltas positive).
- Guard: `PlasticityGuard(StabilityThresholds(150_000, 5.0, 0.20))` — max spikes/trial 150,000; spontaneous-rate and inhibitory-drift thresholds; guard violations raise `LifecycleError`.

## 2. Weight storage and representation

- `scipy.sparse.csr_matrix`, signed; `connectivity[i, j]` = synapse count from `node_ids[i]` to `node_ids[j]`; per-edge voltage kick = `count * w_syn`.
- Pristine reference hash `384406e9278ae0c0` (`fly/training.weight_matrix_hash`).
- Checkpoint weights: `sparse.save_npz(path / "weights.npz", self.matrix)`; nodes `np.save(path / "nodes.npy", ...)`.

## 3. Neuronal activity interfaces

- `simulate_lif(connectivity, node_ids, params, duration_ms, stimulated=None, silenced=None, stimulated2=None, r_poisson2_Hz=None, stim2_start_ms=None, stimulated3=None, r_poisson3_Hz=None, init_v_mV=None, seed=0) -> LIFRun`.
- `LIFRun`: `node_ids`, `spike_times: dict[int, list[float]]` (sorted ms), `v_final_mV: np.ndarray`, `n_spikes: int`, `duration_ms`.
- API-level: `Observation` carries `spike_counts` (per-trial dict), `rates_hz` (per neuron), `n_spikes`, `weight_hash`. Rates are per-trial scalars, not time series.
- Three independent Poisson drive channels (`stimulated`, `stimulated2`, `stimulated3`); refractory disabled for Poisson targets; `init_v_mV` accepts scalar or array (additive WP3 path for `StatefulStepper`).

## 4. Synaptic connectivity representation

- Frozen snapshot `run-007` of MaleCNS `male-cns:v0.9` (via neuPrint): 40,290 traced neurons, 336,245 signed edges (`w = sign × synapse count`; sign per presynaptic neurotransmitter; zero mixed-sign neurons validated).
- Stored as per-batch JSON adjacency files + `connectivity_matrix_signed.npz` + `connectivity_nodes.npy` + `metadata.json` under `data/processed/neuprint_snapshots/run-007/`.

## 5. Checkpoint implementation

**File:** `fly/api.py`, `FlySubstrate.save_checkpoint(path)` / `load_checkpoint(path)` (lines ~543–600).

- Saves weights.npz + nodes.npy + manifest with `schema_version` and `api_version`; **both are validated on load** (`SchemaError` on mismatch).
- Manifest includes the **plasticity config hash**: a restored substrate must keep the mechanism it was acquired under ("a restore that changes the mechanism is not the same experiment"). The in-process restore path is part of preregistered R1 evidence.
- Cross-process load and tamper detection covered by API tests (10 contract tests at v1.0.0, more at v1.1.0).
- **Not saved:** membrane potentials, refractory timers, RNG state, wall time — `simulate_lif` is stateless per call by design. Trial-boundary restoration only.

## 6. Existing reset mechanisms

- `FlySubstrate.reset()` (API) — lifecycle reset to pristine-initialized state; `initialize()` / `pause()` / `resume()` / `shutdown()` phase machine (`Phase` enum).
- `simulate_lif` has no persistent state to reset: each call re-seeds RNG from `seed` and starts from `init_v_mV` (default resting).
- `StatefulStepper` (WP3, additive): carries `init_v_mV` array across steps for the stateful-stepping arm; measured **not spike-equivalent** to one continuous call (per-call RNG restart) — trial/episode boundary is the supported equivalence boundary.

## 7. Simulation update ordering

Per API `step(event)` → `_run(event)` → `simulate_lif(...)` → `_observe(...)`:
1. Build `StimulusPort`s (slot 1 cue; slots 2/3 sugar/bitter).
2. Run one LIF trial of `duration_ms` with the event's `seed`.
3. Observe spike counts, rates, weight hash.
4. If learning armed, apply `eligible_pairs` + Hebbian update to the matrix, then guard check (150k spikes/trial).
Acquisition (`acquire`) repeats `run_trial` for `n_trials` with seeds `seed_base + t`, drive on slot 2, cue on slot 1. `present_cue` probes with plasticity never armed.

## 8. Existing tests

- `tests/test_lif.py` — dynamics, refractory, Poisson semantics.
- `tests/test_api.py`, `tests/test_api_m1.py` — contracts, checkpoint hash verification, acquire/present_cue/erase, StatefulStepper.
- `tests/test_ica_m1_n8_protocol.py` (recovery branch) — 44 protocol tests.
- `tests/test_ica_g2_g3_protocol.py` (G2/G3 branch) — leg-2 window + measurement-isolation tests.
- Suite state at baseline: 206/206 (`f8cc504`), 181/181 (`02991f2`); doc audit 50 checks + 18 claims @ 0 failures.

## 9. Implications for the Arc module (input to Phase 1)

1. **Activity input available per trial is a rate scalar per neuron** — Arc induction must consume per-trial rates (or spike counts), not sub-trial time series, unless a new recording interface is added (that would be an architectural change requiring its own authorization).
2. **Eligibility storage can be sparse by construction** — the only edges that ever change are cue→1-hop pairs yielded by `eligible_pairs`; eligibility/consolidation state can be restricted to that set without approximation.
3. **The rule is potentiative-only** — consolidation cannot be implemented as "more strengthening" without duplicating the existing failure mode; it must modulate persistence/protection.
4. **Signed weights + V_CLIP zero-crossing freeze** — homeostatic scaling must be strictly multiplicative-positive so sign and the zero-crossing freeze are preserved.
5. **Checkpoint schema validates api_version + plasticity hash** — any Arc state must live in a *separate* checkpoint document, or the existing checkpoint must remain bit-identical when Arc is disabled (the disabled-module-must-not-alter-results requirement).
6. **Determinism:** all existing dynamics are deterministic per (matrix, seed); the Arc module should be deterministic by construction (no internal RNG) so paired I0/I1 comparisons share seeds exactly.
