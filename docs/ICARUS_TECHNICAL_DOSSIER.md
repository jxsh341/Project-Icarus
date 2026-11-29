# ICARUS_TECHNICAL_DOSSIER.md

**Project:** Project Icarus (`fly-cognition`) — SiR research programme  
**Baseline:** `main` @ `8a757c7` (clean; matches `origin/main`). Documentation-only review; no simulations executed, no code modified.  
**Companion documents:** `ICARUS_LIMITATIONS_AND_FUNDING_ROADMAP.md` (limitations, funding, roadmap), `SIR_RESEARCH_DOSSIER_ICARUS_EVIDENCE_REGISTER.md` (itemized claim register), `SIR_RESEARCH_DOSSIER_ICARUS.md` (prior WP2 dossier).

---

## 1. What Icarus is

Icarus is a **connectome-derived spiking neural substrate** with one experimentally demonstrated cognitive primitive: **bounded associative learning with located, certifiable retention and selective erasure**, exposed to the wider SiR system through a versioned subsystem API (`fly/api.py` v1.1.0). It is not a cognitive architecture and does not claim to be one.

- **Substrate:** frozen snapshot `run-007` of the *Drosophila melanogaster* MaleCNS connectome (`male-cns:v0.9`, via neuPrint): **40,290 traced neurons, 336,245 signed synaptic edges** (`w = sign × synapse count`; sign per presynaptic neurotransmitter, validated — zero mixed-sign neurons).
- **Simulation:** exact-integration LIF (Brian2 `method='linear'` semantics), CPU-only numpy/scipy.sparse. No torch/CUDA/GPU code path exists anywhere in `fly/` (verified by search).
- **Readout:** single motor neuron **MN9_L (body 10331)** → proboscis extension; frozen retrieval threshold `RETRIEVAL_HZ = 41.5 Hz`.
- **Learning:** frozen Hebbian rule, rate-form, cue→1-hop structural edges only; `V_CLIP` variant (potentiative-only, frozen at zero crossing); `eta = 1e-4`, `w_max = 766`.
- **API:** `FlySubstrate` / `InputEvent` / `Observation` / `LearningController` / checkpoint save-load (hash-verified) / COO state export-import / lifecycle state machine. `SCHEMA_VERSION = 1`, `API_VERSION = "1.1.0"`.

---

## 2. Biological and architectural foundations

### Biological inspiration

The starting point is **not a model of a connectome but a frozen, validated instance of one** (README; `docs/TECHNICAL_REPORT.md` §1). MaleCNS v0.9 via neuPrint provides traced neurons and signed connectivity for the male fly CNS; `run-007` is a closed subgraph centered on the SEZ gustatory/motor circuit.

### Neural population organisation

Populations are addressed by neuPrint body IDs, not anatomical modules. Key populations used experimentally:

| Population | Body IDs | Role |
|---|---|---|
| GNG521 | [15957, 16327] | Reference acquisition cue (L_A) |
| GNG491 | [14094] | Held-out cue / wrong-cue control (L_B) |
| GNG557 / GNG610 | [12595] / [128102] | Location-cue candidates (L_C, L_D) |
| GNG380 | (screened) | Confirmatory unlearning cue (P2) |
| GNG318 | [524428] | Unrelated cue with innate MN9 response (72–79 Hz) |
| sugar_R | 17 bodies | Sugar drive (`wp6c_grn_seeds.json`) |
| MN9_L | 10331 | Readout → proboscis |

Dopamine anatomy measured, not assumed: 1,449 consensusNt DA neurons with only 796 local out-edges onto 188 targets; 33% of DA weight on a single octopamine neuron; **broadcast dopamine refuted** for this closure (erratum 2026-11-04: earlier "1,444" figure did not reproduce; `predictedNt='dopamine'` = 2). Bitter drive fires PPL101/102/106 + PAM12 (130+ Hz); sugar drive fires zero DA neurons directly (octopamine relay). Appetitive/aversive populations disjoint.

### Neuron representation and dynamics

LIF, exact closed-form coupled update (`fly/dynamics/lif.py`, traced to Shiu et al. reference `data/raw/reference/shiu_model.py`):

```
dv/dt = (v0 - v + g)/t_mbr ; dg/dt = -g/tau   (unless refractory)
spike: v > v_th → v = v_rst, g = 0
synapse on_pre: g += w, delay t_dly
Poisson targets: kick w_syn*f_poi to v, refractory disabled
```

`v0 = v_rst = -52 mV`, `v_th = -45 mV`, `tau_mbr = 20 ms`, `tau_syn = 5 ms`, `t_ref = 2.2 ms`, `t_dly = 1.8 ms`, `w_syn = 0.275 mV`, `r_poi = 150 Hz`, `f_poi = 250`, `dt = 0.1 ms`.

### Input/output pathways

- **Input:** up to three independently stimulated drive channels in `simulate_lif` (`stimulated`, `stimulated2`, `stimulated3` — each with its own Poisson rate; plus `silenced`). Via the API these map to `StimulusPort` slots 1 (cue) and 2/3 (sugar/bitter drive).
- **Output:** per-trial spike-count dictionary + per-neuron rates (`LIFRun.spike_times`, `Observation.spike_counts`, `rates_hz`); MN9_L rate is the behavioural readout.

### Biological fidelity vs engineering abstraction

| Biologically grounded | Engineering approximation |
|---|---|
| Real traced neurons, signed edge weights, synapse counts | LIF point-neuron abstraction (no dendrites, no neuromodulation) |
| Validated sign convention (zero mixed-sign) | Sign scope-limited to validated gustatory/motor neurons |
| Refractory + Poisson semantics traced to reference | Membrane/RNG/time state per-call (stateless `simulate_lif`) |
| 121-condition innate behavior grid (sugar × bitter) | Trial-level dict output, not continuous recording |

**No biological equivalence is claimed** — the connectome supplies structure, not proof of function.

---

## 3. Neural computation and learning

### How learning changes substrate state

Acquisition (`LearningController.acquire(cue, drive_body_ids, n_trials, seed_base, duration_ms)`) runs port-stepped trials; while armed, the frozen Hebbian rule updates weights **only on cue→1-hop structural edges**:

```
dw = eta * x * y   (x = pre rate, y = post rate, per coincidence)
V_CLIP: |w| <- |w| + eta*x*y, sign preserved, frozen at zero crossing
```

The weight matrix hash (`fly/training.weight_matrix_hash`) is the change-detection primitive; every learning claim is backed by a hash change + spike-count-verified retrieval. Associations are registered by footprint sha256 (`assoc_<sha[:12]>`).

### Demonstrated vs theoretical

| Capability | Status |
|---|---|
| Bounded associative acquisition (GNG521-class, sugar drive) | **Demonstrated** — P2 PASS 8/8 |
| Cue-selective retrieval | **Demonstrated** — E1 83–87 Hz alone; wrong-cue 0.0 |
| Hash-level retention across blank trials | **Demonstrated** — n=1 ICA-M1-1; L6a oracle 44/44 |
| Selective erasure with zero collateral | **Demonstrated** — P4b PASS 4/4 |
| Graded unlearning | **Demonstrated** — P3 PASS 16/16 |
| Certified forgetting | **Demonstrated** — L6a PASS 11/11, LOO 1.000 |
| Closed-loop conditioning (E1) | **Demonstrated** — PASS 4/4, control bit-pristine |
| Location-cue separability | **Demonstrated** — pairwise cosine/Jaccard 0.0 (4 cues) |
| Location association acquisition/retrieval | **Demonstrated n=1** — 25 edges, 84.0 Hz vs 41.5 |
| Reversal learning | **Negative** — potentiative-only weights; total negative on GNG521 |
| Held-out learnability prediction | **Negative** — P1 NEGATIVE-ACQUISITION (4/6) |
| General reasoning / planning / episodic memory | **Not demonstrated** — no battery exists |
| Multi-experience learning, temporal learning beyond τ sweep | **Proposed only** |

### Activity levels — do not conflate

- **Single-neuron:** MN9_L rate (the only behavioural readout).
- **Population-level:** spike-count vectors per cue (Phase B separability measured at this level).
- **Network-level:** whole-matrix spike counts per trial (`n_spikes`), guard at 150,000 spikes/trial.
- Isolated neuron responses are **not** generalized to network capabilities anywhere in this dossier.

---

## 4. Existing capabilities and evidence

Full quantitative table with artefacts, seeds and commits is in `SIR_RESEARCH_DOSSIER_ICARUS_EVIDENCE_REGISTER.md` (27 claims, 6 classifications). Headline numbers:

- **Network:** 40,290 neurons / 336,245 signed edges; behavioral grid 121/121.
- **GNG521 acquisition:** 25-edge footprint `43313db60de5c3fa…`; cue-only retrieval 83–87 Hz (E1) / 84.0 Hz (ICA-M1-1); wrong cue 0.0 Hz; innate baseline 0.0 Hz; retention hash-stable across 5 blanks; guard silent.
- **State persistence:** hash-verified checkpoint save/load incl. cross-process load + tamper detection (10 API contract tests); trial-boundary restore supported; full mid-simulation restore not demonstrated.
- **Embodiment:** `fly/embodiment/` (commit `64c1aa3`, 159 tests): sensory drive gated on proboscis extension via the 3 rate ports; E1 PASS 4/4.
- **Test suite:** 206/206 at `f8cc504`; 181/181 at `02991f2`; doc audit 50 checks + 18 claims @ 0 failures.
- **n=8 replication:** corrected protocol frozen (hash `54e380d91bcd376a…`, 44/44 tests) on `recovery/wp4-g1`; a historical execution report claims PASS 8/8 but raw JSONs are unrecoverable and authorization is unresolved — **retained as historical, not confirmatory**.

---

## 5. Current maturity

Icarus is a **validated substrate with one bounded demonstrated primitive** plus a closed-loop demonstration and a stable API. Its maturity is honest: strong on reproducibility (hash-pinned everything, disjoint seed spaces, preregistrations), deliberately narrow on capability claims. It is ready to serve as the adaptive sensorimotor-association + selective memory-editing substrate inside a coordinator-owned loop (SiR M1 Stage 2, verdict B), and nothing more is claimed.

---

## 6. Relationship with SiR

- **Role:** spiking associative-learning and selective memory-editing subsystem. Coordinator (Hybrid) owns environment, task execution, persistence and integration.
- **Relationship with ALS:** separate codebases, coordinator-mediated exchange only (OD-3); interim ALS input route is a reserved node-feature column (OD-2); no shared-semantics assumption.
- **Integration status:** Hybrid Stage 2 verdict B — ALS live inspection journalled; Icarus location mapping carried explicitly (`src/m1/location_mapping.py` pinned to `8a757c7`); journal chain valid; end-to-end run completes. Not claimed: level-2 integration, general reasoning/episodic memory, replicated acquisition (n=8), unrestricted autonomy.
- **What would be needed to contribute more:** replicated acquisition evidence (authorized n=8), broader acquisition regime characterization (REQ-ICA-8), per-neuron drive (REQ-ICA-2), mid-simulation recovery testing — all preregistered research, not wiring.
