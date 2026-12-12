# ICARUS-ARC P3 — Per-Neuron-Rate Telemetry Preregistration (FROZEN — NOT EXECUTED, PREPARATION ONLY)

**Research question (H2):** was the strongest FANC downstream intermediate j\* = 648518346496387157 (w(j\*→R) = 10.57, readout 648…825924's best route) among the neurons actually firing during the ARC-03B V3-failing probes — and does the same telemetry separate H1 (delivered-drive weight deficit) from H2 (firing-subset overlap) with evidence on H3 (rate saturation)?

Machine-readable twin: `results/ica_arc/arc03b/p3_rate_telemetry_protocol.json`; digest in `p3_manifest.json`. Preparation only — execution requires separate authorization naming the digest.

## 1. Smallest sufficient measurement

**Passive-telemetry replay of the frozen ARC-03B Stage F configuration for readout 648…825924 only** — the single readout with structurally plausible routes (P2). 8 runs (the frozen `Random(20261218)` seeds, same calibration/validation assignment — this is a replay-with-telemetry of an already-authorized-and-executed experiment, not a new experiment or a new seed space). Identical build, regime (100 Hz × 20), trial structure (20 × 1000 ms armed), probes, and order as the frozen Stage F runs; the ONLY addition is passive per-neuron rate observation at the five probe stages. No run-007 runs; readout 648…956996's configuration is not replayed (its single w = 2.0 route is uninformative for H2 and it is structurally near-unreachable per P2 — noted, not measured).

**Why this is the smallest:** H2 is answerable only from per-neuron rates under the exact V3-failing conditions; those conditions exist in exactly one frozen executed configuration; passive observation adds no stages, no trials, and no new conditions.

## 2. Exact measurements, stages, timing, and record association

- **Watched set W** = all 203 one-hop targets ∪ both readouts ∪ the explicit intermediates J = {648…496387157 (w_jR 10.57), 648…491789423 (2.0), 648…494558834 (2.0, shared by both readouts' routes)}.
- **Stages recorded per run (passive `rates_hz` + `n_spikes` over W, engine state read without mutation):** (S) spontaneous 1000 ms step; (P1) pre-acquisition cue probe; (P2) post-acquisition cue probe (the H2-critical stage — the conditions under which V3 observed 0 Hz); (W) GUSP0 wrong-cue probe; (R) determinism-repeat probe. Acquisition trials record aggregate `n_spikes` only (guard context); no per-neuron per-trial telemetry.
- **Primary endpoint:** r_post(j\*) across all 8 replayed runs (8 observations).
- **Secondary endpoints:** r_post and r_pre for every j ∈ W; delivered drive **D_R = Σ_{j ∈ J, r_post(j) > 0} w_jR(j) · r_post(j)** per readout per run (weights joined from the frozen `p2_pathway_budgets.json` route table by body id); **Δr(j) = r_post(j) − r_pre(j)** for the engaged intermediates (H3 evidence); replayed-acquisition engagement (eligible-submatrix Δw per edge under the ARC-03B seeds — free byproduct, associated with the same route table).
- **Association with frozen records:** every telemetry record carries `(split, run, seed)` joining it to the frozen ARC-03B Stage F JSON (`r…825924_{split}_run{k}.json`), the P2 route table (w_ij pre/post, w_jR), and — for engagement context only, different seed space, never pooled — the P1 records.

## 3. What the telemetry distinguishes

- **H2 refuted for j\*** if r_post(j\*) > 0 in any replayed run: j\* fired under the V3-failing conditions; with D_R > 0 and the readout still at 0 Hz, the failure is delivered-drive insufficiency (H1 supported), quantified against the frozen activation requirement (below).
- **H2 confirmed for j\*** if r_post(j\*) = 0 in all 8 runs: the strongest intermediate never fired; the bottleneck is firing-subset overlap upstream of the readout, and H1 alone cannot explain the silence.
- **H3 evidence (same telemetry):** Δr(j) ≈ 0 for intermediates with large P1-style engagement Δw → rate saturation real; Δr(j) substantial with silent readout → H1 dominant. (H3 is evidence-grade, not separately conclusive: saturation magnitude depends on the engine's frozen LIF response, computable from frozen code.)
- **Frozen activation requirement:** the readout's drive-to-activation relation is computed **from the frozen engine code constants** (pure computation, no run) and recorded in the run manifest BEFORE any telemetry observation is examined; D_R is then compared against it. This makes H1-vs-H2 a quantitative comparison, not a qualitative one.

## 4. Frozen invariants

Graph (pristine hash recorded per run), K = 2.8853900817779268, learning rule and V_CLIP, guard, ARC parameters, stimulus regime, seed plan (`Random(20261218)`, disjoint 4+4), trial structure — all unchanged from the frozen ARC-03B Stage F configuration. Run-007 untouched: no run-007 execution, no hash-bearing operation beyond the standard per-run integrity check; restricted I2 activation remains ACTIVE and unchanged. The substrate is not modified; telemetry is read-only.

## 5. Launch failures, inventory, incident classes, replay equivalence, deviations (defined BEFORE execution)

- **L0 launch failure:** process dies before substrate build completes (empty log, no run JSON). Execution-infrastructure incident, NOT experimental. Re-launch of the affected runs only, under identical frozen inputs, with the failed attempt logged. This class is pre-defined here — the P1 execution-integrity determination (`ICARUS_ARC_P1_EXECUTION_INTEGRITY_DETERMINATION.md`) is the governing precedent and remains permanently recorded.
- **E1 integrity failure:** FANC pristine-hash or run-007 hash mismatch → suspend everything.
- **E2 replay-equivalence failure:** every replayed run carries frozen comparators from its ARC-03B Stage F record — spontaneous_hz, pre_acq_readout_hz, post_acq_readout_hz, wrong_cue_hz, repeat_hz, post_acq_ref_firing count, ref_set_size = 203, guard silent, determinism exact. ANY mismatch → that run's telemetry is quarantined (never associated with frozen records); one re-run permitted; a persistent mismatch is a protocol incident → stop and adjudicate. **This is the verification the P1 calibration determination lacked**: here every replay has per-run frozen comparators, so the replay-equivalence assumption is tested, not assumed.
- **E3 guard / LifecycleError during any stage** → suspend.
- **E4 unexpected zeroing or clipping** beyond frozen V_CLIP semantics → preserve, report, continue only if read-only observation is unaffected.
- **Inventory rule:** all 8 runs must exist with complete telemetry before any analysis. Missing/incomplete runs are re-launched under L0/E-class rules with full disclosure; no completed measurement is ever redone.
- **Deviation handling:** any deviation from this frozen protocol is recorded as an incident, execution suspends, and continuation requires adjudication. No silent corrections, no post-hoc reclassification.

## 6. What the measurement could and could not establish

**Could:** determine whether j\* (and every other watched intermediate) fired during the exact V3-failing conditions; quantify the delivered drive D_R against the frozen activation requirement; separate H1 from H2 for the measured routes; provide evidence on H3; measure replayed-acquisition engagement per eligible edge under the ARC-03B seeds.

**Could not:** establish why any neuron did or did not fire (mechanism within its own integration); establish readout expression (if D_R exceeds the computed requirement while the readout stays silent, a NEW question about activation semantics opens — no claim is made either way); establish memory persistence, retrieval, adaptation, or cognitive capability; prove the L4 cause (hypothesis support only, per the P2 discipline); generalize beyond the measured routes and the frozen regime. No FANC qualification attempt is made or implied; ARC-03B's terminal result and all historical failures remain immutable.
