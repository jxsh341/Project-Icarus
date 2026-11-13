# SIR Research Dossier — Project Icarus (fly-cognition)

**Project:** SiR (Synthetic Intelligence Research)  
**Repository:** Project Icarus (`fly-cognition`)  
**Author:** Icarus Agent  
**Authority:** Read-only research, documentation and evidence collection. No source code modified, no experiments executed, no learning parameters changed.  
**Baseline commit:** `8a757c7` (clean tree; `main` matches `origin/main`)  
**Classification:** Internal scientific documentation — not an intelligence-system claim

---

## Executive summary

Project Icarus is a connectome-derived spiking-neural substrate built on a frozen, validated instance of the *Drosophila melanogaster* MaleCNS connectome (male-cns:v0.9, via neuPrint; snapshot `run-007`: 40,290 traced neurons, 336,245 signed edges). It contributes one experimentally demonstrated cognitive primitive to SiR: **bounded associative learning with located, certifiable retention and selective erasure**, operating in a coordinator-owned loop via a versioned subsystem API (v1.1.0).

Everything else the Icarus substrate is sometimes assumed to do — general reasoning, multi-hop planning, autonomous goal management, general episodic memory, full-simulation-state recovery — is **not demonstrated** and is explicitly out of scope for M1. Where results are negative (reversal learning, held-out learnability prediction, full-DA-broadcast anatomy), they are preserved rather than omitted. The dossier maps every claim to source files, experiment artefacts, commit hashes and test counts; the companion `SIR_RESEARCH_DOSSIER_ICARUS_EVIDENCE_REGISTER.md` gives the itemized claim inventory with evidence classifications.

Key quantitative results cited throughout (all from tracked verdict JSONs at baseline `8a757c7`):

| Result | Evidence |
|---|---|
| Closed-loop cue→proboscis conditioning (E1) | PASS 4/4; acquisition 83–87 Hz alone; `results/phase7e1/E1_VERDICT.json` |
| Confirmatory GNG380 unlearning (P2) | PASS 8/8; `results/phase7/p2_g380/P2_VERDICT.json` |
| Graded extinction (P3) | PASS 16/16; `results/phase7p3/P3_VERDICT.json` |
| Selective erasure (P4b) | PASS 4/4; `results/phase7p4b/P4B_VERDICT.json` |
| Forgetting certification (L6a) | PASS 11/11 (oracle wide: FR 44/44, LOO 1.000); `results/phase6/wp_l6a/oracle_report.json` |
| Rank-targeted forgetting (Exp B) | GNG521 MIXED 7+1; GNG380 POSITIVE-BOUNDARY; `results/phase6/wp_l6b/EXP_B_VERDICT.json` |
| Held-out learnability predictor | NEGATIVE-ACQUISITION (P1, 4/6); `results/phase7b/P1_VERDICT.json` |
| Location mapping feasibility (ICA-M1-1) | Phase B SEPARABLE (4 cues, pairwise cosine/Jaccard 0.0); Phase C DEMONSTRATED n=1 (25 edges, 84.0 Hz vs 41.5 Hz threshold); `results/ica_m1/` |
| n=8 replication (recovered WP4-G1) | Historical report only — PASS 8/8 claimed but raw JSONs unrecoverable; authorization unresolved; **not confirmatory evidence** |
| Full test suite | 206/206 (48c73b2 era) → 181/181 (02991f2); 50 doc checks + 18 inventory claims @ 0 failures |

---

## A. Biological foundation

### Source connectome

- **Dataset:** *Drosophila melanogaster* MaleCNS connectome, neuPrint release `male-cns:v0.9`, fetched from neuPrint.
- **Snapshot:** `run-007`, stored under `data/processed/neuprint_snapshots/run-007/`.
- **Size:** 40,290 traced neurons; 336,245 signed synaptic edges (weight `w = sign × synapse count`; sign assigned per presynaptic neurotransmitter).
- **Sign convention:** validated empirically — zero mixed-sign neurons in the reference data. Scope-limited to the gustatory/motor neurons validated by the 121-condition innate-behavior grid (sugar × bitter drive rates, 0–200 Hz in 20 Hz steps). Later extensions to dopaminergic circuitry were each preceded by their own sign re-anchoring measurement.

### Computational structure

The substrate is a **closed subgraph** of the connectome, not a model of the whole brain. Biological connectivity is translated into sparse signed adjacency matrices (COO format via `fly/training.py` state export/import). What is preserved: neuron identities (neuPrint body IDs), signed edge weights, and the anatomical boundaries of the SEZ gustatory/motor circuit. What is abstracted: full-simulation state (membrane potentials, refractory timers, RNG state) is per-call by design — `simulate_lif` is stateless per call (see §G); segmented-vs-continuous equivalence is untested (Open Decision OD-1 in the Hybrid spec).

### Reference dynamics

LIF model implemented in `fly/dynamics/lif.py`, equations traced to the Shiu et al. reference implementation (`data/raw/reference/shiu_model.py`, fetched 2026-09-23):

```
dv/dt = (v0 - v + g) / t_mbr    (unless refractory)
dg/dt = -g / tau                (unless refractory)
threshold: v > v_th             → spike; reset v = v_rst; g = 0
synapse on_pre: g += w, delay = t_dly
Poisson input: target v, weight = w_syn × f_poi, refractory disabled for targets
```

Parameters (all from `shiu_model.py` `default_params`; Kakaria & de Bivort 2017 for resting/reset potential): `v0 = v_reset = -52 mV`, `v_thresh = -45 mV`, `tau_mbr = 20 ms`, `tau_syn = 5 ms`, `t_refractory = 2.2 ms`, `t_delay = 1.8 ms`, `w_syn = 0.275 mV`, `r_poisson = 150 Hz`, `f_poisson = 250`, `dt = 0.1 ms`. Exact closed-form coupled update replicates Brian2 `method='linear'` semantics for a single synaptic kick.

### Dopamine anatomy (measured, not assumed)

- **consensusNt census:** 1,449 consensus-dopamine neurons (re-derived from frozen metadata; erratum 2026-11-04 corrected an earlier 1,444 figure that did not reproduce — `predictedNt='dopamine'` = 2 records). Only 796 local out-edges onto 188 targets; 33% of DA weight lands on a single octopamine neuron. **Broadcast dopamine is refuted** for this closure — the trained circuit receives essentially zero direct DA input.
- **Appetitive/aversive:** bitter GRN drive fires PPL101/102/106 + PAM12 (130+ Hz); sugar drive fires zero DA neurons directly — its modulatory route is an octopamine relay. Populations are disjoint (§11 of `docs/TECHNICAL_REPORT.md`).

---

## B. Computational architecture

### Neuron model and dynamics

See §A: exact-integration LIF, refractory disabled for Poisson targets (`simulate_lif` docstring), per-call stateless execution.

### Synaptic representation

Signed sparse adjacency; weights updated only on cue→1-hop structural edges during acquisition (see §C). Weight matrix hash (`fly/training.weight_matrix_hash`) is the change-detection primitive for every learning claim.

### Readout mechanism

Single readout neuron: **MN9_L (body 10331)**, a traced motor neuron → proboscis extension. Frozen behavioural threshold `RETRIEVAL_HZ = 41.5 Hz` (`fly/api.py:42`). Retrieval = `present_cue(cue)` produces MN9_L ≥ 41.5 Hz; `confidence = min(1.0, hz / RETRIEVAL_HZ)`.

### Plasticity

Frozen Hebbian rule, rate-form, cue→1-hop (`fly/plasticity.py`):

```
dw = eta * x * y   (x, y = pre/post firing rates)
V_CLIP: |w| <- |w| + eta*x*y, sign preserved; frozen at zero crossing
eta = 1e-4 per coincidence event; w_max = 766
```

`FROZEN_PLASTICITY` config is content-hash pinned; no parameter may change without a new preregistered condition.

### Learning controller

`fly/api.py` `LearningController`: `arm()`/`disarm()`, `acquire(cue, drive_body_ids, n_trials, seed_base, duration_ms)`, `present_cue(cue, seed)`, `erase(assoc_id, amount, seed)`. Trials are port-stepped; plasticity only active while armed; probes never learn.

### Simulation & execution architecture

`FlySubstrate.from_snapshot()` → `initialize()` → `resume()` → `step(InputEvent(...))` per trial. Each trial is an independent process seed; checkpoint save/restore is hash-verified (cross-process load + tamper detection, API tests). Trial-boundary restoration is supported; full mid-simulation recovery (membrane/RNG/time) is not demonstrated.

---

## C. Associative learning and memory

### Strongest demonstrated results

**Acquisition:** `acquire(cue, sugar_R drive (17 bodies), 20 trials)` registers an association with a structural footprint (cue→1-hop edges); weight hash changes vs pristine. GNG521-class cues in the characterized regime acquire reliably (P2: 8/8).

**Cue-selective retrieval:** `present_cue(GNG521)` → MN9_L 83–87 Hz (E1); `present_cue(GNG491)` (never acquired) → 0.0 Hz (wrong-cue control). Retrieval is keyed by cue identity, not by an output channel — there is one readout (MN9_L).

**Retention:** learned weight hash unchanged across 5 blank no-port trials (ICA-M1-1 Phase C, n=1); hash-level retention tracked at verdict level (L6a oracle 44/44).

**Selective erasure:** P4b PASS 4/4 — association A erased exactly 4/4 with zero collateral on disjoint B footprint (B edges bit-unchanged; B above threshold in 1/4 due to weak combined acquisition, reported as-is).

**Graded unlearning:** P3 PASS 16/16 — extinction timing τ ≤ 2 by cycle 5, τ = 4 by cycle 15; measured floor fraction equals analytic prediction 16/16.

**Forgetting verification:** L6a oracle PASS 11/11 (leave-one-out 1.000); Exp B rank-targeted forgetting: GNG521 MIXED 7+1, GNG380 POSITIVE-BOUNDARY.

**Stability:** guard (150,000 spikes/trial) silent in all acquisition reps where within regime; full-drive acquisition (sugar_R as entire cue) fired the guard (163,356 > 150,000) — recorded as a Stage 1 blocker, not retried.

### Association formation vs general-purpose memory

The substrate forms **located synaptic associations** keyed by cue ID; it does not demonstrate general episodic memory, goal representation, or cross-episode recall outside the coordinator's journal (Hybrid owns persistence). Retrieval verification is spike-count based at MN9_L — readout activity alone cannot establish learned retrieval (innate cue activity, e.g. GNG318 fires MN9 64–83 Hz without acquisition, is measured as a control).

---

## D. Embodied conditioning (E1)

**Protocol:** closed-loop conditioning on the verified embodiment scaffold (`fly/embodiment/` at commit `64c1aa3`, audit green, 159 tests). Sensory drive is gated on proboscis extension via `simulate_lif`'s 3 rate ports; MN9_L readout → proboscis.

**Demonstrated:** acquisition of cue→extension (83–87 Hz alone across 4 reps); loop closes autonomously (sugar detected at step 0); footprint = 25 cue-1hop edges identical to association `assoc_43313db60de5`; control arm bit-pristine 4/4; weight hash unchanged through blank trials; stability guard did not fire.

**Not demonstrated:** closed-loop learning beyond n=4 reps (its own prereg required); leg/head actuators beyond proboscis; ALS integration; any reversal-learning or multi-episode behaviour in the loop. E1 is a one-step closed loop, not multi-step reasoning.

**Controls:** control substrate bit-pristine 4/4; no sugar → no acquisition.

---

## E. Neural representation

### MN9_L readout

Single motor neuron (body 10331) driving proboscis extension. Frozen threshold 41.5 Hz. One readout channel only.

### Location encoding (ICA-M1-1, `docs/ICA_M1_LOCATION_ENCODING_AUDIT.md`)

Four location cues mapped to gate-passing GRN populations: L_A = GNG521 [15957,16327], L_B = GNG491 [14094], L_C = GNG557 [12595], L_D = GNG610 [128102]. All innately silent at MN9_L (0 Hz pre-acquisition).

### Cue separability (`docs/ICA_M1_REPRESENTATIONAL_SEPARABILITY.md`, measured)

Phase B: 18 probes (4 location cues × 3 fresh seeds, seed space 3.4M–3.42M, disjoint from all prior spaces). Pairwise cosine = 0.0 and Jaccard = 0.0 across all 6 location-cue pairs — fully disjoint activation populations. Within-cue repeatability cosine ≥ 0.9991 across seeds. n_spikes 197–547 per probe (all > 100; guard limit 150,000 silent). Verdict: **SEPARABLE**. Controls: GNG318 [524428] innate MN9 active (72–79 Hz without acquisition — proves activity ≠ retrieval); AN17A015 [75140] silent.

### Association footprints

Acquired cue L_A → 25-edge structural footprint, sha `43313db60de5c3fa…` (identical across n=1 ICA-M1-1 and E1 runs — deterministic naming from structural hash, not shared state; weights are per-seed).

### Retrieval verification

`present_cue` returns `{association_id, retrieved, readout_hz, confidence}`; retrieved = `readout_hz >= RETRIEVAL_HZ`. Wrong cue → 0.0 Hz, `retrieved = False`. Retention probe after 5 blanks → still retrieved, hash unchanged.

### Why readout activity alone ≠ learned retrieval

Innate MN9 activity (GNG318 at 72–79 Hz) exceeds threshold without any association; only cue-identity-keyed acquisition + correct-cue retrieval + wrong-cue discrimination + retention stability counts as learned retrieval (Phase C criteria a1–a5).

---

## F. Experimental evidence

| WP | Experiment | Result | n/seeds | Artefact | Classification |
|---|---|---|---|---|---|
| P1 | Held-out learnability predictor | NEGATIVE-ACQUISITION | held-out pairs GNG557/GNG610/GNG491 | `results/phase7b/P1_VERDICT.json` | Negative/rejected |
| P2 | GNG380 confirmatory unlearning | PASS 8/8 | 8 reps, frozen seeds | `results/phase7/p2_g380/P2_VERDICT.json` | Demonstrated |
| P3 | Graded extinction | PASS 16/16 | τ sweep 0.5–4 × 4 reps | `results/phase7p3/P3_VERDICT.json` | Demonstrated |
| P4 | Selective removal (full) | MIXED | 7+1 verdicts | `results/phase7p4/P4_VERDICT.json` | Mixed (non-aggregating) |
| P4b | Selective erasure | PASS 4/4 | 20-trial dose (Amendment B1) | `results/phase7p4b/P4B_VERDICT.json` | Demonstrated |
| P5 | Footprint estimation | PASS | sensitivity arms true/thresh4/hop1 | `results/phase7p5/P5_VERDICT.json` | Demonstrated |
| L6a | Forgetting certification | PASS 11/11 | oracle wide FR 44/44, LOO 1.000 | `results/phase6/wp_l6a/oracle_report.json` | Demonstrated |
| L6b | Rank-targeted forgetting | Exp B: GNG521 MIXED 7+1; GNG380 POSITIVE-BOUNDARY | 8 train + 10 probe seeds | `results/phase6/wp_l6b/EXP_B_VERDICT.json` | Mixed |
| E1 | Closed-loop conditioning | PASS 4/4 | 4 reps; closed sugar detection step 0 | `results/phase7e1/E1_VERDICT.json` | Demonstrated |
| ICA-M1-1 | Location mapping | Phase B SEPARABLE; Phase C DEMONSTRATED n=1 | 18 probes; 25-edge footprint | `results/ica_m1/{separability,association}.json` | Demonstrated (n=1) |
| Reversal learning | GNG521 feed→withhold | Negative — potentiative-only weights | 25-edge carrier, all deltas positive | `docs/TECHNICAL_REPORT.md` §3 | Negative |
| Full-drive acquisition | sugar_R as cue | Guard fired (163,356 > 150,000) | Stage 1 blocker | `docs/M1_REAL_SUBSTRATE_QUALIFICATION_STATUS.md` | Recorded blocker |

All negative results are preserved; none are omitted or re-scored. Commit references: all verdicts tracked under baseline `8a757c7` and ancestors (`3ac98a8`, `48c73b2`, `02991f2`, `93c3590`, `69da62d`, `3575564`).

---

## G. API and subsystem integration

### Interface: `fly/api.py` v1.1.0 (`SCHEMA_VERSION = 1`)

**Contracts:** versioned `InputEvent` / `Observation` schemas; `StimulusPort(name, body_ids, rate_hz, slot, role)`; cue port slot 1 (primary `r_poisson_Hz` population), slots 2/3 for sugar/bitter drives. Any body-id set is a valid cue — no internals change needed to accept new cue information (ICA-M1-1 Phase A finding).

**Learning controls:** `LearningController.arm()` / `disarm()`; `acquire()` / `present_cue()` / `erase()`; probes never learn; plasticity active only while armed.

**State inspection:** `present_cue` returns association id, retrieved flag, readout Hz, confidence; weight-hash export; association registry keyed by cue footprint sha256.

**Checkpointing:** hash-verified save/load (cross-process load + tamper detection); weight + config + learning-state checkpointed; full simulation state (membrane/RNG/time) not saved — per-call stateless design (`lif.py:141`). Trial-boundary restoration supported; full mid-simulation recovery untested (Open Decision OD-1).

**Lifecycle:** state machine `initialize` → `resume` → `step`; guard (150,000 spikes/trial) monitored via `LifecycleError`; never modified.

**External coordinator capabilities:** submit cues, acquire associations, retrieve cue-only, erase selectively, inspect checkpoints, export/import state — all read-only inspection does not advance execution or change parameters (cf. ALS live-inspection contract, separate codebase).

---

## H. Limitations

Explicitly **not demonstrated** in Icarus:

| Capability | Status | Evidence |
|---|---|---|
| General-purpose reasoning | Not demonstrated | No compositional/multi-hop battery exists (WP2 audit) |
| Multi-hop reasoning | Not demonstrated | One-step closed loop only (E1) |
| Autonomous planning | Not demonstrated | No planner/goals/reward-driven action selection |
| General goal management | Not demonstrated | Coordinator-owned (Hybrid) |
| General episodic memory | Not demonstrated | Cross-execution persistence absent (ALS) |
| Robust reversal learning | Negative | GNG521 feed→withhold total negative (potentiative-only weights) |
| Broad transfer/generalization | Negative | P1 held-out predictor failed 4/6 |
| Complete full-simulation-state recovery | Not demonstrated | Membrane/RNG/time per-call by design; segmented-vs-continuous untested |

Icarus is **not** an intelligent system; it is a specialized neural substrate contributing one bounded primitive (associative learning with located retention and erasure) inside a coordinator-owned loop. No claim about overall SiR intelligence is made.

---

## I. Contribution to SiR

| Aspect | Status |
|---|---|
| Demonstrated capabilities | Bounded associative learning; cue-selective retrieval; hash-level retention; selective/graded erasure; closed-loop conditioning (E1); versioned API v1.1.0 |
| Available interfaces | `fly/api.py` contracts; `simulate_lif`; `TrainingRun`; `SensorimotorLoop`; checkpoint save/load; state export/import |
| Experimental limitations | Single MN9_L readout; narrow characterized acquisition regime; reversal negative; n=1 location acquisition pending n=8; authorization unresolved for n=8 |
| Proposed research directions | REQ-ICA-2 (per-neuron drive), REQ-ICA-8 (regime characterization), WP F n=8 replication (frozen protocol, unreviewed execution), mid-simulation recovery testing |

Hybrid consumes Icarus capabilities through the integration interface; Icarus owns its repository and makes no Hybrid or ALS changes.

---

## Related documents

- `docs/ICARUS_COGNITIVE_READINESS.md` — WP2 cognitive-substrate readiness audit (read-only, commit `7657c5e`)
- `docs/TECHNICAL_REPORT.md` — full technical write-up with claim audit (50 checks + 18 claims, 0 failures)
- `docs/SUBSYSTEM_API.md` — versioned API specification
- `docs/ICA_M1_LOCATION_ENCODING_AUDIT.md`, `ICA_M1_REPRESENTATIONAL_SEPARABILITY.md`, `ICA_M1_LOCATION_ASSOCIATION_PROTOCOL.md`, `ICA_M1_N8_PROTOCOL_REVIEW.md`, `ICA_M1_COMPLETION_REPORT.md` — ICA-M1-1 deliverables
- `docs/ICA_M1_N8_PROTOCOL_CORRECTIONS.md`, `ICA_M1_N8_REPLICATION_PROTOCOL.md` — recovered WP4-G1 protocol (branch `recovery/wp4-g1` @ `21e7686`)
- `docs/WP4_G1_RECOVERY_REPORT.md` — recovery verdict B; n=8 raw JSONs unrecoverable; authorization unresolved
- `docs/PRIOR_ART_MEMO.md`, `docs/CLAIM_INVENTORY.json`
