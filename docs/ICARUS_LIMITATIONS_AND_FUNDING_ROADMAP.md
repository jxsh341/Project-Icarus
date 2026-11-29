# ICARUS_LIMITATIONS_AND_FUNDING_ROADMAP.md

**Project:** Project Icarus (`fly-cognition`), baseline `main` @ `8a757c7`. Documentation-only; no simulations executed, no code or parameters modified.  
**Companion:** `ICARUS_TECHNICAL_DOSSIER.md` (architecture/evidence), `SIR_RESEARCH_DOSSIER_ICARUS_EVIDENCE_REGISTER.md` (claim register).

---

## A. Computational limitations (measured, not assumed)

| Limitation | Measurement / evidence | Consequence |
|---|---|---|
| CPU-only simulation | No torch/CUDA/GPU string anywhere in `fly/` (verified); numpy + scipy.sparse CSR | Whole-brain-scale simulation not feasible on this host |
| Per-trial wall time | ~90 s per 1000 ms trial on 40,290 neurons (Hybrid probe: 274.8 s for ~25 trials); n=8 reps 252–585 s under 4-way CPU contention | Experiments are hours-scale; n=8 ~21 min wall with 4 workers |
| Memory | Sparse matrix (336,245 edges) is small; per-call state (v, g, spike buffers) dominates | Fine at 40k neurons; scales poorly beyond ~10⁵ neurons per call on one core |
| Parallelism | Only process-level parallelism demonstrated (4 OS processes, BLAS pinned `OMP_NUM_THREADS=1`) | No in-process SIMD/GPU path; speedup is linear in cores, not better |
| Update cost | Plasticity touches only cue→1-hop edges (25 edges typical) | Cheap per trial; not a bottleneck |

**Key honest point:** the measured bottleneck is raw single-core LIF wall time, not synaptic-update cost. GPU acceleration would require a new simulator implementation (none exists) and would not by itself fix the architectural limits in §B.

## B. Neural architecture limitations (verified in current implementation)

| Limitation | Current status | Verification |
|---|---|---|
| Cross-step neural state | **Present.** `simulate_lif` is stateless per call (`lif.py:141`); membrane/RNG/time reset each trial | Code + WP2 audit; segmented-vs-continuous equivalence untested |
| Max three independently effective drive channels | **Present.** `simulate_lif(stimulated, stimulated2, stimulated3, …)` — three Poisson drive ports | `lif.py` signature |
| Overwrite-prone drive-channel behaviour | **Present at API level.** `StimulusPort` slots 1/2/3; assigning the same slot replaces the previous port | `fly/api.py` port handling |
| Trial-level dictionary output | **Present.** `Observation.spike_counts` is a per-trial dict; `rates_hz` per neuron per trial | `fly/api.py` Observation |
| Single readout channel | **Present.** Only MN9_L (10331) is behaviourally read; no population-coded output | `RETRIEVAL_HZ` usage |
| Temporal resolution | dt = 0.1 ms within a trial; but no state carries across trials, so cross-trial temporal processing restarts | `LIFParams.dt_ms` |
| Network extensibility | New cues = any body IDs (no code change); new *dynamics* = code change | ICA-M1-1 Phase A audit |

## C. Learning limitations

| Limitation | Status | Evidence |
|---|---|---|
| Potentiative-only rule (V_CLIP frozen at zero crossing) | Present | `fly/plasticity.py`; reversal negative (TECHNICAL_REPORT §3) |
| Reversal learning | **Negative result preserved** | GNG521 feed→withhold total negative; all 25-edge deltas positive |
| Narrow acquisition regime | Present | Only GNG521-class cue→sugar in characterized regime (P2 8/8); held-out predictor failed (P1, 4/6) |
| Interference between associations | Measured, partially mitigated | P4 MIXED; P4b selective erasure PASS 4/4 with zero collateral |
| Retention duration tested | Bounded — ~30 trials / 25 cycles | Phase 6/7 verdicts |
| Learning-state persistence | Weight+config+learning-state checkpoint hash-verified; full sim state absent | API tests (10 contract) |

## D. Experimental limitations

- **Instrumentation:** per-trial spike counts + rates only; no high-rate population traces; MN9_L is the sole behavioural channel.
- **Scale:** reps are n=1–16; n=8 replication exists only as a frozen protocol + unrecoverable historical report.
- **Reproducibility:** strong — hash-pinned weights, disjoint seed spaces, preregistrations frozen pre-run, programmatic claim audit (50 checks + 18 claims, 0 failures).
- **Validation methodology:** three-layer validation pre-learning (structural, dynamical, behavioral 121/121 grid).

---

## E. Funding-addressable opportunities

For each: limitation → why it matters → intervention → resources → expected improvement → success criteria → risk → predictable vs exploratory.

### E1. GPU-capable simulation infrastructure
- **Limitation:** CPU-only, ~90 s/trial (A).
- **Why:** 100–1000× faster trials would enable n=100+ replication and larger substrates.
- **Intervention:** implement GPU LIF (Brian2/CUDA) for run-007 and successors; validate bit-for-bit or tolerance-pinned against CPU reference.
- **Resources:** 1 GPU node (e.g. 1× high-memory GPU), 1 simulation engineer, cloud burst budget.
- **Expected improvement:** 10–100× wall-time reduction on 40k-neuron trials.
- **Success criteria:** GPU vs CPU spike-count agreement within preregistered tolerance across the 121-condition grid; n=8-class runs < 5 min.
- **Risk:** numerical divergence from exact-integration CPU semantics; GPU helps wall time, **not** the architectural limits in §B.
- **Predictable:** largely engineering (predictable), modulo numerics.

### E2. High-rate neural instrumentation
- **Limitation:** trial-level dicts only (D).
- **Why:** population-level temporal dynamics are invisible; separability was measured on aggregate counts.
- **Intervention:** per-timestep population rate recording + raster export; visualization tooling.
- **Resources:** instrumentation engineer, storage for rasters (40k neurons × 10k steps).
- **Success criteria:** reconstruct any published verdict from raw rasters; new population-level metrics reproducible.
- **Risk:** data volume; analysis complexity. **Predictable** engineering + exploratory science.

### E3. Larger experimental environments and sample sizes
- **Limitation:** n ≤ 16; n=8 evidence unrecoverable (D).
- **Why:** statistical confidence (CP lower bound 0.63 at 8/8) is weak for deployment claims.
- **Intervention:** authorized, preregistered n≥32 replication of the location-association protocol once E1 lands.
- **Resources:** compute (E1), 1 experimental scientist, preregistration review time.
- **Success criteria:** exact-binomial CI lower bound ≥ 0.8 at planned n, with raw artefacts committed.
- **Risk:** authorization/provenance discipline must be fixed first. **Exploratory** outcome; **predictable** process.

### E4. Research staff expansion
- **Limitation:** single-agent throughput.
- **Intervention:** computational neuroscience postdoc (plasticity beyond Hebbian — e.g. inhibitory plasticity to fix reversal), ML engineer (sim optimization), research scientist (independent validation).
- **Resources:** 3 FTE for 2 years.
- **Success criteria:** reversal-learning positive result under a preregistered rule change (new condition, never silently substituted); independent lab replication of one verdict.
- **Risk:** reversal may be structurally blocked (coincidence waste ~300 Hz boundary measured) — outcome **exploratory**.
- **Predictable:** staffing; **exploratory:** scientific outcomes.

### E5. Independent scientific validation
- **Limitation:** all evidence is self-reported by the owning agent with programmatic self-audit.
- **Intervention:** external lab reproduces one full pipeline (snapshot → acquisition → retrieval → erasure) from the frozen artefacts.
- **Resources:** external collaborator access, artefact bundle distribution.
- **Success criteria:** independent rerun reproduces hashes/verdicts from committed code.
- **Predictable** process; outcome depends on artefact completeness (n=8 JSON gap is exactly this risk).

### Non-fundable (open research questions — do not promise)
- General reasoning, planning, episodic memory, multi-experience learning: **not demonstrated, not purchasable**; require new science, not more compute.
- Full mid-simulation-state recovery: requires architecture change + equivalence testing (OD-1), not hardware.

---

## F. Future development roadmap

### Short-term (existing implementation, no architecture change)
| Item | Prerequisites | Verification |
|---|---|---|
| Fix drive-channel overwrite ergonomics at API level (explicit slot collision errors) | None | Unit tests |
| Document/verify 3-channel limit; add API guard when >3 ports requested | None | Contract test |
| Richer checkpoint metadata (trial index, RNG state) for trial-boundary resume | None | Hash-verified restore tests |
| Faster CPU paths (sparse op ordering) | Profiling | Bit-identical outputs vs baseline |

### Medium-term (bounded extensions)
| Item | Prerequisites | Architectural change | Verification |
|---|---|---|---|
| Per-neuron drive (REQ-ICA-2) | E1 or accepted CPU cost | New input path | E2-class experiment preregistered |
| Population-coded readouts beyond MN9_L | Instrumentation (E2) | Readout layer | Separability at output level |
| Larger cue sets / multi-location associations | n≥32 evidence (E3) | None (API accepts any bodies) | Held-out retrieval accuracy |
| Better integration interfaces (Hybrid Stage 3) | User authorization of Stage-3 matrix | None in Icarus | Stage-3 verdict |

### Long-term (research, exploratory)
| Item | Prerequisites | Verification |
|---|---|---|
| Reversal learning | New plasticity rule (preregistered new condition) | Reversal protocol PASS |
| Multi-experience / temporal learning beyond τ sweep | Cross-trial state research (OD-1) | Preregistered battery |
| Sophisticated associative memory (multi-hop) | Readout + plasticity extensions | Located-footprint evidence |
| Integration with ALS direct channel (OD-3) | E4 results | Hybrid E4 verdict |

**Rule:** no roadmap item is represented as an existing capability.

---

## G. Evidence register

See `SIR_RESEARCH_DOSSIER_ICARUS_EVIDENCE_REGISTER.md` — 27 claims with source file, artefact, commit hash, validation and classification (1 demonstrated / 2 implemented-not-demonstrated / 3 partial / 4 proposed / 5 not demonstrated / 6 negative). Summary: 16 demonstrated, 3 implemented-scope-limited, 1 proposed (n=8 historical), 3 not demonstrated, 3 negative/recorded.
