# ICARUS-ARC 2.0 / WP01-C — Interleaved Deficit-Triggered Replay Preregistration (FROZEN — NOT EXECUTED, PROTOCOL DEVELOPMENT ONLY)

**Research question:** does interleaved, deficit-triggered, registry-gated replay of stored acquisition traces achieve reliable multi-memory acquisition — **while preserving certified erasure** — where Phase 7 P4's combined 8-trial acquisition succeeded in only 1–2/4 reps?

Machine-readable twin: `results/arc_wp01/replay_protocol.json`; digest in `results/arc_wp01/replay_manifest.json`. Protocol development only — **execution requires separate authorization naming the digest.**

## 0. What replay is here (no new learning machinery)

A replay episode = **offline re-execution of a stored acquisition trace**: `{association_id, cue_members, rate, duration_ms, per-trial seeds}`. The engine, learning rule (η = 1e-4, V_CLIP, w_max = 766), guard (150,000 spikes/trial), and erase machinery are unchanged. Bit-identical re-execution of frozen inputs is the substrate's proven property — and it is **tested, not assumed**: the first replayed episode per association must pass a replay-equivalence gate before any further episode (§5).

## 1. Associations and traces

- **A1 = GNG521** (25-edge footprint, sha-pinned in the Phase 6/P4 records; acquired band per its criterion).
- **A2 = GNG491** (37-edge footprint, sha `d27905a1…` recorded in `results/phase7b/P1_VERDICT.json`; acquired band: cue-alone ≥ 41.5 Hz).
- Traces = the frozen per-association acquisition episodes (cue members, rate, duration, seeds) as recorded in the phase7b/P1 and P4 evidence — exact identities recorded in the run manifest at execution.

## 2. Conditions

- **Baseline (historical, not re-run):** P4's frozen verdict — combined 8-trial dual acquisition, 1–2/4 reps at bar; used as the comparator.
- **Treatment (this protocol):** interleaved episodes — one association's trace per episode, alternating, scheduled by **deficit-triggered selection (R3)**: after each episode pair, per-association deficit = (bar − measured cue-alone response, floored at 0); the association with the larger deficit receives the next episode; ties round-robin. **Registry gate (R1):** only registry-tagged associations are eligible; an episode whose recorded outcome failed its acquisition criterion is never replayed as-if-successful (trace carries the outcome).
- **Dosage:** ≤ 8 episodes per association (P4's total budget), interleaved; 4 calibration + 4 validation reps (fresh seed space `Random(20261222)`, disjoint, recorded at execution).

## 3. Endpoints (three independent axes — worst-case 4-seed aggregation per the programme discipline)

- **Axis A — acquisition:** per association, per rep: cue-alone response within its acquired band after the episode schedule. **Calibration verdict:** A1 ≥ 3/4 **and** A2 ≥ 3/4 (each independently); per-association results reported separately, never pooled. A1 succeeding while A2 fails is a per-association result, not a blended verdict.
- **Axis B — erasure-after-replay (binding compatibility):** after acquisition, rank-targeted decay (τ = 1, L6b/P2 parameters, sha-pinned footprints) applied to **A1 only**: floors (f_floor ≥ 0.973 per association precedent), A1's cue-alone → zero/innate-floor behaviour, **A2's edges bit-unchanged** (weight-hash), membership-oracle forgetting rate unchanged. Erasure failing = **scientific NEGATIVE result (terminal, preserved)** — replay has not solved ARC's problem; not an incident.
- **Axis C — non-replayed bit-identity:** between episodes, the non-active association's footprint edges hash-checked bit-identical; any drift = incident (E4 below).
- Guard silent throughout (E3 otherwise). Readout: MN9_L only, unchanged.

## 4. Incident classes and execution accounting (defined BEFORE execution, per the binding P1-lesson rules)

- **L0 launch failure:** process dies before substrate build completes → infrastructure incident; re-launch **only the missing runs** with identical frozen inputs; failed attempt logged, never deleted. An incomplete attempt is not a completed measurement; re-executing it is not "re-running a completed measurement" — this distinction is written here, not improvised later.
- **E1 integrity:** substrate/footprint/hash mismatch → suspend everything.
- **E3 guard / LifecycleError** during any episode or probe → suspend.
- **E4 bit-identity drift** (Axis C) → suspend; not a hypothesis outcome.
- **E7 replay-equivalence failure:** the first replayed episode per association must reproduce its recorded trace within the frozen comparators (post-episode footprint hash + readout response band from the original records). Mismatch → that episode set quarantined, **one re-episode permitted under a new label with the failed attempt permanently logged**; persistent mismatch → suspend, adjudicate.
- **E5-style anomaly:** replay-consolidated weights that the standard erasure cannot floor → NOT an incident but the Axis-B NEGATIVE outcome (terminal, preserved).
- **Inventory-completion clause:** analysis proceeds only with a complete run inventory; missing runs are re-executed under L0 with full disclosure; no completed measurement is ever redone.
- **Deviation rule:** any deviation = incident, suspend, adjudicate; no silent corrections, no post-hoc reclassification.

## 5. Stopping rules and analysis

- Calibration reps determine the verdict; **validation replicates and cannot upgrade or downgrade it**; splits never pooled.
- Stop conditions: any E1/E3/E4, persistent E7, or completion of the preregistered episode budget. MIXED outcomes stay MIXED (non-aggregating).
- Analysis reports every rep's per-association responses, episode schedules as actually executed, erasure floors, oracle FRs, and bit-identity hashes.

## 6. What this protocol could and could not establish

**Could:** whether interleaved deficit-triggered replay achieves per-association acquisition ≥ 3/4 where combined acquisition achieved 1–2/4; whether erasure certification survives replay-consolidated weights; whether non-active memories remain bit-intact under replay scheduling.
**Could not:** establish anything about FANC (closed), readout-panel claims (separate workstream), consolidation without re-presentation (that is B1, design-stage), memory/retrieval/adaptation/cognition beyond the measured criteria, or any production activation. No operational ARC changes; run-007 restricted I2 activation ACTIVE and unchanged.
