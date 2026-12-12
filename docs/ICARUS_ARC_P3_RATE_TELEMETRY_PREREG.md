# ICARUS-ARC P3 — Per-Neuron-Rate Telemetry Preregistration (REVISED — FROZEN — NOT EXECUTED, PREPARATION ONLY)

**Research question (H2):** was the strongest FANC downstream intermediate j\* = 648518346496387157 (w(j\*→R) = 10.57, readout 648…825924's best route) firing during the V3-failing probe conditions — and does the same telemetry separate H1 (delivered-drive weight deficit) from H2 (firing-subset overlap) with evidence on H3 (rate saturation)?

Machine-readable twin: `results/ica_arc/arc03b/p3_rate_telemetry_protocol.json`; digest in `p3_manifest.json`. Preparation and review only — execution requires separate authorization naming the digest.

## 0. Historical versus replay evidence (binding distinction)

The original ARC-03B Stage F executions **did not record per-neuron rates**. P3 measures neuronal firing **during a new replay** of those conditions. Comparator matching (§6) establishes **aggregate-level equivalence only**; it does **not** establish internal trajectory identity (per-neuron spike timing, kick-level state). Therefore:

- P3's direct evidence is: **firing behavior under reproduced ARC-03B conditions** (layer i).
- Any statement about what happened **in the original executions** is a **conditional inference-to-history** (layer ii), valid only insofar as replay equivalence is independently sufficient to support it — an assumption this protocol explicitly flags as untested at the trajectory level. Every P3 report must carry both layers, labeled, and must never state historical firing as fact.

This preserves, and extends to P3, the discipline recorded in the P1 execution-integrity determination (observed measurements vs determinations that depend on replay-equivalence assumptions).

## 1. Smallest sufficient measurement

Passive-telemetry replay of the frozen ARC-03B Stage F configuration for readout 648…825924 only (the sole readout with structurally plausible routes per P2): 8 runs, the frozen `Random(20261218)` seeds and 4+4 split assignment. Identical build, regime (100 Hz × 20), 20-trial armed acquisition, probes, and stage order as the frozen Stage F runs; the only addition is passive per-neuron rate observation at the existing probe stages. Readout 956996's configuration is not replayed (one w = 2.0 route, near-unreachable per P2 — noted, not measured). No new seed space, no new conditions, no run-007 execution.

## 2. Exact measurements, stages, endpoints

- **Watched set W** = 203 one-hop targets ∪ both readouts ∪ J = {648…496387157 (w_jR 10.57), 648…491789423 (2.0), 648…494558834 (2.0)}; J weights joined from frozen `p2_pathway_budgets.json`.
- **Stages (exactly the five frozen Stage F stages, same order):** S spontaneous 1000 ms; P1 pre-acquisition cue probe; P2 post-acquisition cue probe (**H2-critical**); W GUSP0 wrong-cue probe; R determinism-repeat probe. See §8 for R's status.
- **Primary endpoint:** per-seed firing state of j\* at P2: FIRED (r_post(j\*) > 0) or SILENT (r_post(j\*) = 0), for each of the 8 runs.
- **Secondary endpoints:** r_pre/r_post for all j ∈ W (P1/P2 stages only); delivered drive **D̂_R = Σ_{j ∈ J, r_post(j) > 0} w_jR(j) · r_post(j)** per run (weight-units × Hz); **Δr(j) = r_post(j) − r_pre(j)** for replayed-engaged intermediates; replayed-acquisition engagement Δw per eligible edge (free byproduct under the ARC-03B seeds).
- **Non-endpoint records:** per-neuron rates at W and R stages are recorded as context and enter **no** decision rule.
- **Association with frozen records:** every telemetry record carries `(split, run, seed)` joining it to the frozen ARC-03B Stage F JSON, the P2 route table (w_ij pre/post, w_jR), and — engagement context only, different seed space (20261219), never pooled — the P1 records.

## 3. H2 decision criteria (per-seed and across-seed — the seed is the experimental unit)

An informal "fired anywhere in eight runs" rule is explicitly rejected: it treats runs as exchangeable fragments, lets one strong seed conceal divergence in others, and conflates the disjoint splits. The frozen rule:

- **Per-seed classification (calibration runs 0–3):** each run is H2-REFUTED-class (j\* FIRED at P2), H2-CONFIRMED-class (j\* SILENT at P2), with drive state recorded (D̂_R > 0 vs = 0).
- **H2 REFUTED** requires **all 4 calibration runs** classify H2-REFUTED-class **and** D̂_R > 0 in all 4 (drive was actually delivered while the readout stayed 0 Hz).
- **H2 CONFIRMED** requires **all 4 calibration runs** classify j\* SILENT **and** D̂_R = 0 via j\* in all 4 (the strongest intermediate never delivered drive).
- **H2 MIXED/UNRESOLVED** = everything else — including 3+1 or 2+2 splits. Heterogeneity is itself a finding: firing overlap is seed-dependent; per-seed classifications are reported in full, never pooled, and no H1-vs-H2 adjudication is claimed.
- **Validation's role:** independent replication under the frozen discipline — it **cannot upgrade or downgrade** the calibration determination; per-seed validation classifications are reported and any disagreement is disclosed as such. Splits are never pooled.
- This mirrors the worst-case four-seed aggregation fixed by the P1 adjudication as programme discipline.

## 4. H1 quantitative criterion — drive-to-activation, fully specified and frozen BEFORE telemetry

**Frozen engine constants** (`fly/dynamics/lif.py`, LIFParams — unchanged, pinned by repository tests): w_syn = 0.275 mV per weight-unit; v₀ = v_reset = −52.0 mV; v_thresh = −45.0 mV (threshold excursion u_th = 7.0 mV above rest); τ_mbr = 20.0 ms; τ_syn = 5.0 ms; t_delay = 1.8 ms; t_refractory = 2.2 ms; dt = 0.1 ms. A presynaptic spike of neuron j injects g_R += w_jR(j) × w_syn (delayed 1.8 ms); g decays at τ_syn; u (= v − v₀) is driven by g through the exact coupled linear solution with c_gain = τ_syn/(τ_mbr − τ_syn) = 1/3; a single isolated kick of amplitude a produces peak excursion ≈ 0.157·a at t ≈ 9.24 ms; sustained conductance g gives steady-state u ≈ g.

**Derived analytic bounds (frozen now):**
- **Single-kick bound:** activation via isolated kicks requires a > u_th/0.157 = 44.6 mV ⟹ w_jR > 162. No measured FANC route approaches this (max w_jR = 10.57 ⟹ peak 0.157 × 10.57 × 0.275 = 0.457 mV ≪ 7 mV).
- **Mean-field bound:** sustained activation requires mean delivered drive **D̂_R = Σ w_jR(j)·r_j > Λ = u_th/(w_syn · τ_s) = 7.0/(0.275 mV × 0.005 s) = 5,090.9 weight·Hz.**
- **Run-007 sanity check:** expression was carried by w = 96.0 × r(12364); D̂ > Λ ⟹ r(12364) > 53 Hz — consistent with the observed 79–83 Hz MN9_L expression. The bound is physically coherent on the only calibrated case.

**Frozen determination of the exact activation threshold D_act:** the two analytic bounds bracket the true threshold (sparse-kick vs dense-drive regimes). D_act is computed at implementation time **by direct deterministic computation on the frozen `simulate_lif` function** — a single synthetic target neuron driven by noiseless regular presynaptic spike trains at total kick rate ρ and per-kick amplitude a = w̄·w_syn, scanning the (ρ, a) plane on a frozen grid to find the minimum delivered drive Σ w·r producing ≥ 1 spike in 1000 ms. This is code-level calibration of the frozen activation function: no substrate, no experimental seeds, no graph access, executed and recorded in the run manifest **before any telemetry observation is examined**. The manifest also records the two analytic bounds as consistency checks.

**H1 decision rule (frozen):** H1 SUPPORTED (quantitatively) iff H2 REFUTED per §3 **and** D̂_R < D_act in all 4 calibration runs (drive delivered but below the frozen activation requirement). If D̂_R ≥ D_act while the readout remains 0 Hz in any admissible calibration run → **E5 activation-semantics anomaly**: suspend everything, adjudicate; no interpretation is offered.

## 5. H3 discrimination — frozen Δr bands

Scale reference: the frozen run-007 activation scale RETRIEVAL_HZ = 41.5 Hz. **Negligible Δr(j): |Δr| < 1.0 Hz** (2.4 % of scale — the engine is deterministic, so any nonzero Δr is real signal; "negligible" is a magnitude judgment against this scale). **Substantial Δr(j): Δr ≥ 5.0 Hz** (12 % of scale). **Intermediate: otherwise** (reported as such, never silently merged into either band). Δr is computed against the **replayed-acquisition** engagement (ARC-03B seeds; the P1 engagement record is a different seed space and is never pooled — P1's role is contextual only).

Frozen H3 rule: saturation SUPPORTED iff **every** replayed-engaged intermediate (Δw > 0 in that run) shows negligible Δr in **all 4 calibration runs**; saturation REFUTED iff **at least one** replayed-engaged intermediate shows substantial Δr in **all 4 calibration runs**; otherwise MIXED (reported, not adjudicated). Worst-case discipline, symmetric.

## 6. Replay equivalence — exact comparators, comparison rules, mismatch handling

- **Comparators per run** (from the frozen ARC-03B Stage F record for the same (split, run), readout 825924): spontaneous_hz == 0.0; pre_acq_readout_hz == 0.0; post_acq_readout_hz == 0.0; wrong_cue_hz == 0.0; repeat_hz == post_acq_readout_hz; post_acq_ref_firing == frozen integer (exact); ref_set_size == 203; guard silent (no LifecycleError); determinism exact. **Comparison rule: exact equality** — the engine is deterministic given (seed, call sequence); bit-identical reproduction is expected, and near-misses are mismatches, not tolerance events.
- **On mismatch:** the affected run's telemetry is **QUARANTINED** — marked non-associable, excluded from every endpoint and decision rule. One re-run is permitted **under a new run label with the failed attempt permanently logged**; the re-run enters analysis only if it passes ALL comparators. A re-run never silently replaces a failed attempt — both records persist. Persistent mismatch → E2 incident: execution suspended, adjudication required before any continuation.
- **Determination under quarantine:** determinations use only non-quarantined runs; if any calibration run remains quarantined at analysis time, the across-seed rules of §3 apply to the admissible calibration runs **with the gap explicitly stated** (e.g. "3/4 admissible") and the determination is labeled conditional.

## 7. Telemetry non-interference — implementation-level argument

The instrumentation is passive by construction, and each element is checkable:

1. **Data source:** per-neuron rates come exclusively from the `Observation` object `step()` already returns (`rates_hz`, `spike_counts` — computed values per `fly/api.py`). Nothing is written to engine state, matrix, RNG, or scheduler.
2. **No RNG consumption:** all randomness lives inside `simulate_lif`'s loop (`rng = default_rng(seed)`); telemetry executes strictly **between** simulate calls and draws nothing. InputEvent seeds are fixed by the frozen plan; no additional seeds are consumed, so the stochastic stream the original runs saw is reproduced exactly.
3. **No scheduling or lifecycle change:** no additional `step()` calls, no pause/resume, no lifecycle transitions beyond the frozen Stage F sequence; the delayed-kick ring buffer and the frozen threshold→synapses→resets slot order are untouched because telemetry never enters simulation internals.
4. **Read-only matrix access:** eligible-submatrix snapshots use `getrow()` (constructs a fresh row; no mutation of data/indices/indptr) — the same accessor pattern P1/P2 used on frozen matrices. The implementation adds a **state-hash guard**: `weight_matrix_hash(engine.matrix)` recorded immediately before and after every snapshot; any difference = E1-class incident.
5. **Empirical per-run proof:** determinism of the engine means any interference — extra RNG draws, state mutation, scheduling change — necessarily surfaces as a replay-comparator mismatch (§6). Comparator match is the per-run empirical certificate of non-interference, not merely an assumption.
6. **Static constraint:** the telemetry module imports nothing from `fly.dynamics`/`fly.plasticity` and performs no engine mutation; implementation review verifies this before execution.

## 8. Stage definitions — R and W are frozen stages, not new measurements

The five stages S/P1/P2/W/R are **exactly** the frozen Stage F stage set: the original ARC-03B runs executed all five (repeat_hz and wrong_cue_hz are recorded observables in the frozen per-run records). R is the determinism check whose comparator (`repeat_hz == post_acq_readout_hz`) is already frozen in those records. The replay introduces **zero new stages and zero new measurement classes**; per-neuron rates at W and R are recorded as context and enter no decision rule (§2). Any stage, probe, or endpoint not enumerated in §2 is out of scope by definition.

## 9. Evidence interpretation (frozen phrasing)

P3 **can** establish: firing behavior of the watched set **under reproduced ARC-03B conditions**; delivered drive D̂_R versus the frozen activation requirement; an H1-vs-H2 separation for the measured routes under the §3/§4 rules; H3 evidence under the §5 bands. P3 **cannot**: retroactively establish unrecorded historical firing except as a **conditional inference-to-history** flagged per §0; establish *why* any neuron fired as it did; establish readout expression, memory, retrieval, adaptation, or cognitive capability; prove the L4 cause (hypothesis support only, per the P2 discipline); or reopen FANC qualification — ARC-03B's terminal result and all historical failures remain immutable. The P1 discipline stands: observed learning-rule engagement is distinct from the four-seed calibration determination, which depended on an unverified replay-equivalence assumption; P3's replay equivalence is **tested per run** (§6), and that difference is part of the record.

## 10. Frozen invariants and boundaries

Graph (pristine hash verified per run, plus pre/post-snapshot state-hash guards), K = 2.8853900817779268, learning rule, V_CLIP, guard, ARC parameters, stimulus regime, seed plan — unchanged. Run-007: no execution, hash check only, restricted I2 activation ACTIVE and unchanged. Substrate not modified; telemetry read-only (§7). Incident classes: **L0** launch failure (pre-build; re-launch affected runs only, failed attempt logged — P1 determination precedent, permanently recorded); **E1** integrity/state-hash mismatch → suspend; **E2** replay-equivalence failure → quarantine + one labeled re-run + persistent = stop; **E3** guard/LifecycleError → suspend; **E4** unexpected zeroing/clipping → preserve, report; **E5** drive ≥ D_act with silent readout → suspend, adjudicate; **inventory rule** all 8 runs complete with telemetry before analysis, missing = re-launch missing only with full disclosure, no completed measurement ever redone; **deviation rule** any deviation = incident, suspend, adjudicate, no silent corrections, no post-hoc reclassification. No FANC qualification attempt is made or implied.
