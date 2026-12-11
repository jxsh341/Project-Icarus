# ICARUS-ARC-01 Phase 4 Experimental Package (FROZEN PROTOCOL — NOT EXECUTED)

**Scope authorized:** package preparation only. Execution of I0–I4, production integration, and any modification of frozen evidence are NOT authorized. Implementation commit for the module under test: `ca57eea` on `feature/ica-arc-01` (spec v1.1 + **erratum v1.1.1 preserved** — transient attenuation floor 0.1 vs equilibrium bound ≈ 0.109 are distinct guarantees and are reported separately).

Machine-readable twin: `results/ica_arc/phase4_protocol.json` (digest in `phase4_manifest.json`).

## 1. Testbed and scope boundary

Module-level controlled comparison on a **synthetic test network** (16 neurons, scripted per-trial rate sequences), driven through the stock `HebbianRule`/`V_CLIP` path with the `icarus_arc` regulator attached per condition. The full 40,290-neuron substrate is **out of scope** for this package (its use would require a separately scoped authorization).

**Synthetic readout (declared, not MN9_L):** one designated readout neuron R receives the cue→1-hop association edges. Functional retrieval response:
```
R = R_max · W_eff/(W_eff + σ_R),  R_max = 100 Hz, σ_R = 5.0 (frozen)
retrieved := R ≥ 41.5 Hz (the frozen Icarus threshold, reused for comparability)
W_eff = Σ_j g_R-weighted effective incoming weights on the cue path
```
A changing Arc state is not memory; stable weights are not retrieval; retrieval is not task performance (§7).

## 2. Conditions (identical topology, initial weights, input sequences, seeds within paired comparisons)

| Cond | Hebbian | Arc consolidation | Arc homeostasis | Persistent C |
|---|---|---|---|---|
| I0 | yes (baseline, Arc disabled) | — | — | — |
| I1 | yes | yes | yes | yes |
| I2 | yes | yes | no | yes |
| I3 | yes | no | yes | n/a |
| I4 | yes | yes | yes | **no** (`persistent_C=False`: C recomputed each trial, M not accumulated) |

Condition toggles are a declared package prerequisite: `ArcConfig` gains `enable_consolidation`, `enable_homeostasis`, `persistent_C` (all defaulting to the current behaviour), with unit tests added **before** execution; the module commit at execution time is recorded in the manifest. I0 uses `ArcRegulator(enabled=False)` — bit-identical to baseline (verified at `ca57eea`).

Arc parameters: spec v1.1 §8 defaults, frozen in the protocol JSON. Attenuation floor 0.1 vs equilibrium ≈ 0.109 both reported where relevant.

## 3. Experiments and predeclared outcomes (operational definitions)

### A — Synaptic stability
Sequence: 40 trials cue+drive (rates 200/50 Hz), all conditions.
Measures: weight magnitude distributions (pre/post), clipping frequency, fraction of edges modified, network activity stability (spike proxy variance), per-condition state bounds.
Predeclared outcome: I1/I3 show no higher clipping frequency than I0 AND no unbounded state; a higher clipping frequency is a NEGATIVE result, not a pass.

### B — Consolidation and retention
Sequence: 20 acquisition trials → measure learned state → 30 blank trials (zero activity) → retrieval probe.
Primary endpoint: **functional retention** = R after blanks (Hz), paired I2−I0 contrast.
Secondary: weight retention (|Δw| preserved fraction), R immediately post-acquisition.
Note: with ρ_C = 0.99 and no consolidation baseline, C-driven protection decays by design; the experiment tests whether M-mediated protection measurably slows functional loss relative to I0, not whether C persists forever.

### C — Interference resistance
Sequence: acquire task A (cue A) → measure R_A → acquire task B (cue B, disjoint cue population, shared 1-hop target edges) → re-measure R_A and R_B.
Primary endpoint: R_A after task B, paired I1−I0 contrast.
**Binding control:** R_B acquisition must be ≥ I0's R_B − 5 Hz (otherwise "retention" is just refusal to learn; reported as such).
Secondary: B-acquisition rate, weight changes on both footprints, recovery after 10 blank trials.

### D — Homeostatic stability
Sequence: 30 trials sustained excessive activity (400 Hz all neurons) → 20 recovery trials → retrieval probe.
Primary endpoint: population activity at end of sustained phase, paired I3−I0.
Binding measurements (spec §5 obligation): exc/inh effective-weight mass and E/I ratio per episode; retrieval survival R_post/R_pre ≥ 0.8 for a homeostasis PASS; ratio must stay in preregistered band [0.25, 4.0] relative to I0.

### E — Changed contingencies
Sequence: acquire A → 10 blank trials → contingency change (cue A now paired with different drive) → measure adaptation.
Primary endpoint: trials-to-adapt (first trial with R_new ≥ 41.5 Hz), paired I1−I0 contrast; slower-by-more-than-2× = flexibility failure.
Secondary: retention of A, interference, final R.

## 4. Analysis plan

- n = **16 paired repetitions** per condition; seeds paired across conditions (same seed → same input sequence in every condition). Power note: n=16 paired detects d_z ≈ 0.73 at 80 % power (two-sided α=0.05); smaller effects are reported as inconclusive, not null.
- Primary contrasts (5, one per experiment B–E + C's R_A): **paired mean difference I1−I0** (I2 for B, I3 for D as designated) with 95 % CI from **paired bootstrap (BCa, 10,000 resamples, seed pinned)**; effect size Cohen's d_z reported alongside.
- **Multiple comparisons:** Holm–Bonferroni across the 5 primary endpoints, family α = 0.05. Secondary endpoints are reported unadjusted and labelled exploratory.
- Verdicts are **non-aggregating** per experiment: POSITIVE / NEGATIVE / INCONCLUSIVE (CI spanning zero with |d_z| < 0.3 → inconclusive).
- No post-hoc threshold changes, no selective seed exclusion, no aggregation that hides contradictory outcomes.

## 5. Execution design

- **Seeds:** `random.Random(20261210)`, range 4_000_000–4_010_000, asserted disjoint from ALL prior Icarus seed spaces (≤ 3.53M incl. WP4-G1) and within-draw; assertion failure stops the package before any trial. 16 rep seeds + per-phase probe seeds recorded per rep in `results/ica_arc/phase4_seeds.json` at execution time.
- **Randomization:** condition order per rep randomized with a separate recorded seed; pairing is by rep seed.
- **Controls:** I0 baseline (not the modified implementation as its own baseline); wrong-cue control in B/C; acquisition-disabled control = I0 probes with plasticity disarmed.
- **Exclusions/stop conditions:** any NaN/Inf, invariant violation (I1–I4), or state-bound breach aborts the package (no silent rerun); an aborted rep is quarantined (never deleted) and reported as INCONCLUSIVE with its cause; replacements follow the frozen replacement rule (new rep id, same seed slot, original preserved).
- **Reproducibility:** per-rep JSON records + config hash + module commit + protocol digest; determinism test re-run at execution commit before any trial.

## 6. Computational cost plan

Per-condition and total runtime, memory, checkpoint sizes measured and reported with the results (spec §10); sparse-vs-dense state storage reported; no approximation introduced for speed without a numerical-consequence test.

## 7. Evidence separation (frozen)

Retention ≠ task performance; task performance ≠ general cognition; a benefit in one experiment does not aggregate over a negative in another; I0/I1 differences must survive the binding controls (B-acquisition intact in C; retrieval survival in D; adaptation-time bound in E).

## 8. Authorization record

Package prepared by Icarus agent, 2026-12-10. **Execution is NOT authorized by this package.** Execution requires independent review of this document + `phase4_protocol.json` + `phase4_manifest.json` (which records the protocol SHA-256 and scope), followed by an explicit execution authorization naming the package digest. v1.1.1 erratum is preserved as a versioned correction inside spec v1.1 (not silently rewritten).
