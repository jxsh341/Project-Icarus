# ICARUS-ARC 2.0 / B1 — Synaptic Tagging & Capture: Consolidation Without Re-Presentation (FROZEN — NOT EXECUTED, PROTOCOL DEVELOPMENT ONLY)

**Research question:** can the B1 mechanism — a per-synapse eligibility trace (tag) set by detected coincidence and captured later by a pathway-scoped consolidation signal C(t) — consolidate A2's (GNG491) association to the **≥ 41.5 Hz readout bar WITHOUT re-presenting the pairing episode**, while satisfying the four specificity/isolation properties and preserving **certified selective erasure** of both associations?

**Status chain (binding):** B1 architecture RETAINED; isolated implementation SIGNED OFF (reviewer, commit `3293605…`, five implementation corrections verified, 15/15 tests). **The sign-off covers the software implementation only — not biological validity or efficacy; this experiment is the evidence that would address those.** This preregistration is the next reviewable artifact. **Execution requires a FRESH authorization naming this protocol's combined binding digest. Nothing in the sign-off authorizes execution.**

Machine-readable twin: `results/arc_wp01/tag_capture_b1_protocol.json`. **Dual binding:** Markdown and JSON hashed separately; the manifest records both hashes plus the combined binding digest — the sole current B1 identity. The JSON is the controlling representation; disagreement = protocol INVALID, re-freeze required, no execution under either representation.

## 1. Frozen substrate and implementation identity

- **Substrate:** run-007 (`data/processed/neuprint_snapshots/run-007/connectivity_matrix_signed.npz`), pristine hash `384406e9278ae0c0…` — **never modified**; restricted I2 ACTIVE and unchanged; no production activation; no FANC work. Matrix orientation **pre=row** (verified); all endpoints are indices into `node_ids`; bodyId sets mapped through `idx_of` before comparison.
- **A1 = GNG521**, LOADED from frozen R1CK `results/phase2/taskB_r1/ckpt_l1_gng521_feed_0` — bound: R1CK directory digest `f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd` (sha256 over `relative_path:file_sha256`, all files sorted), verified before every repetition. A1's 25-edge footprint: `43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589`. A1 receives **no tag-phase trials**; it is the erasure target (Stage E1) and a bit-identity subject throughout.
- **A2 = GNG491**, cue `[14094]`, **tag-established then capture-consolidated** (never re-presented after the tag phase). Sugar drive = the frozen 17 bodyIds from `wp6c_grn_seeds.json` (sha256 `1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620`, key `sugar_R`): [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530].
- **Implementation identity (binding at execution):** `fly/tag_capture.py` sha256 **computed at freeze and recorded in the JSON** (`implementation_binding.module_sha256`), from the SIGNED-OFF state (commit `3293605…`); test suite `tests/test_tag_capture.py` must pass 15/15 at execution start (re-run and record). The harness imports the signed-off module **unchanged** — no mechanism edits between sign-off and execution; a changed module sha = E1 suspend.
- **Frozen mechanism parameters:** `TagConfig(tau_tag=20.0, theta_tag=0.5, eta_c=4.0, c_max=20.0, w_max=766.0)` — content-hash recorded in the JSON. One decay step = one trial-equivalent of tag age. Capture at full tag strength applies Δw = eta_c·c_max·tag = **80.0 per tagged edge** (V_CLIP composition, w_max bound) — calibrated against the R3 evidence that one 20-trial episode's Hebbian potentiation (~tens per edge on the ~37-edge footprint) reaches 70–80 Hz. **Declared simplification:** tags are binary (1.0 on any detected coincidence), not graded by coincidence count — the design spec's formulation; capture strength is uniform across tagged edges.

## 2. Design — the independent unit is the repetition

Eight repetitions (4 calibration + 4 validation), each starting **independently** from frozen R1CK with its own seed sequence (fresh space, §4). Per repetition, five phases on the evolving substrate:

1. **Tag phase (the ONLY A2 presentation):** one 20-trial episode (r_cue 200 Hz + sugar 200 Hz, 1000 ms, training seeds `REP_SEED + t`). **Plasticity application is DISABLED during this phase** — no Hebbian Δw; coincidences are recorded as tags. **Tag-set rule (frozen):** tag = 1.0 on every structural edge `(idx_of[14094], j)` whose postsynaptic cell j fired in ≥ 1 tag-phase trial, computed per trial from the same co-activity the HebbianRule's leg-1 detector uses.
2. **Pre-capture probe:** aloneB × 2 seeds (`REP_SEED + 1000 + s`) — expected below bar (the unconsolidated state); recorded, **not a gate** (a failure here is a descriptive observation: the tag phase alone did not consolidate).
3. **Capture branches (independent, from the identical post-tag state):** four delay arms d ∈ {0, 10, 20, 40} decay-steps. Each branch: decay tags by d steps → capture (signal = c_max, pathway = the tag set, CaptureMode.SINGLE) → aloneB × 2 probes (`REP_SEED + 2000 + 100·arm + s`). **Branches are analytic siblings of one tagged state** — a branch must never see another branch's Δw. A fifth control branch applies C to a FRESH empty tag store (shuffled-C control): bit-identity check only, no probes.
4. **Stage E1 — erase A1 (binding):** the certified erasure on A1's 25-edge footprint (rank-targeted decay, τ = 1, 25 cycles) with tag-clearing-first semantics; P4b probe pattern (cycles {5,15,25} × ptypes {aloneA, aloneB, cosA, cosB} × 2 seeds, `REP_SEED + 100000 + 100·c + 10·p + s`).
5. **Stage E2 — erase A2's captured footprint:** same pattern on A2's captured edges; verifies the captured representation is itself erasable and A1 remains zero.

**Structural gate (E7, conditions 1–3 only, on the TAG SET, read-only, per repetition):** (1) every tagged edge is A2-cue-incident (`i == idx_of[14094]`); (2) every tagged edge's j ∈ the A2 cue's one-hop postsynaptic target set (47 cells); (3) the tag set is disjoint from A1's 25-edge footprint. **Outcome thresholds are never gates:** the pre-capture and per-arm aloneB responses belong exclusively to the decision axes below.

## 3. Decision axes (independent) and endpoints

Per repetition, four binary axes; per-axis verdict = ≥ 3/4 calibration repetitions pass; **validation uses the same definition, separate, replicates without upgrade/downgrade; never pooled; MIXED stays MIXED.**

- **D1 — capture (consolidation without re-presentation):** post-capture aloneB (delay arm 0, worst-case of 2 seeds) ≥ 41.5 Hz.
- **D2 — specificity and isolation (all must hold):** (i) A1's 25 edges bit-identical to R1CK after every capture branch (exact weight equality); (ii) all non-tagged structural edges bit-identical after every branch (untagged co-active synapses show Δw = 0); (iii) the shuffled-C control branch is bit-identical to the post-tag state (C alone moves nothing).
- **D3 — temporal validity:** (i) median post-capture aloneB is non-increasing across delay arms {0, 10, 20, 40}; (ii) arm 40 is below 41.5 Hz (worst-case) — capture expired at 2τ.
- **D4 — erasure compatibility (binding):** Stage E1 passes the certified criteria — `f_meas25 ≥ 0.973`, aloneA25 all exactly 0 Hz, **A2's captured edges bit-unchanged** through A1's decay, guard silent. **E1 failure = terminal scientific NEGATIVE result (preserved), not an incident.** Stage E2 reported: A2's captured edges floored, A1 remains zero.

**Reachability rule (binding):** the harness must emit the per-repetition D1×D2×D3×D4 joint table (16 cells) and run a reachability pass — an arithmetically unreachable cell indicates a broken pipeline and is **itself an incident class (E9)**, not a hypothesis outcome.

**Descriptive reporting (never gating):** per-repetition captured-edge-set identity hash vs the recorded families (37-edge `d27905a1…`, 38-edge `f86003df…`); P4b innate cosugar band (75–95 Hz); capture dose-response shape across arms.

## 4. Seed space (fresh — independent of every prior programme space)

`random.Random(20261224)`, range **26,000,000–30,000,000**, pairwise distance > 200,000 — disjoint from R3 (20–24 M), WP01-C (5–9 M), P1 (5.4 M), P7B (2.4–2.6 M), phase2 (80–85 k). Eight frozen values recorded in the JSON key `rep_seeds_frozen` (calibration = first four, validation = last four). Training seeds `REP_SEED + t` (t = 1..20); probe seeds as specified in §2 — maximum offset < 200,000, collision-free.

## 5. Workload ceiling (exact, cumulative across ALL attempts)

Per repetition: 20 tag trials + 2 pre-capture probes + 8 capture-branch probes (4 arms × 2) + 48 erasure probes (2 stages × 24) = **20 trials + 58 probes + 2 erasure stages**. Eight repetitions: **≤ 160 trials, ≤ 464 probe steps, ≤ 16 analytic erasure stages across ALL attempts** — completed and quarantined alike; the harness maintains a cumulative ledger (`results/arc_wp01/tag_capture_b1_exec/b1_accounting.json`), reads prior attempts' counters at startup, and **refuses to launch** if the cumulative total would exceed the ceiling. **Isolated output root: `results/arc_wp01/tag_capture_b1_exec/`** — the R3 and WP01-C evidence directories are never written.

## 6. Incident classes, stopping, and analysis (defined up front)

- **L0 — launch failure:** harness fails to build/launch a repetition. Re-execute ONLY the missing repetitions with the identical frozen seed and inputs; the failed attempt is permanently logged. **An incomplete attempt is not a completed measurement, and re-executing it is not "re-running a completed measurement."** A re-executed repetition is accepted **with a replay check** (bit-identity of the tag set and pre-capture state against the failed attempt's partial logs where they exist); "no re-runs" is suspended explicitly for this purpose and nothing else. **Cumulative accounting per §5.**
- **E1 — integrity mismatch:** any frozen identity fails (R1CK digest, A1 footprint sha, module sha vs `implementation_binding`, TagConfig content hash, run-007 hash, sugar-list sha) → suspend.
- **E3 — guard/LifecycleError** (150,000 spikes/trial) → suspend.
- **E4 — bit-identity drift:** A1's footprint drifts from R1CK values at any check → suspend.
- **E5 — branch leakage:** two capture branches' post-branch states are not independent (verified: each branch's Δw set equals exactly its own arm's predicted updates) → suspend.
- **E7 — structural gate violation** (§2 conditions 1–3 on the tag set) → quarantine the repetition + ONE re-run under a new label with a fresh-seed retry of the tag phase only (failed attempt permanently logged); persistent → suspend + adjudicate.
- **E8 — tag-state corruption:** any tag value outside [0, 1], a structure-hash mismatch, or a tag on a non-structural edge → suspend.
- **E9 — decision-table unreachability** (§3) → suspend.
- **Inventory-completion clause:** the complete per-repetition artifact set (tag-set record, pre-capture responses, four branch records, E1/E2 stage records, decision-table row) must exist before analysis; missing = re-execute missing only, with disclosure.
- **Deviation rule:** **any deviation = incident, suspend, adjudicate — disclosure is not authorization; no mid-run gate or protocol changes.**

Stop on E1/E3/E4/E5/E8/E9, persistent E7, cumulative budget exhaustion, or completion. Report every repetition's phases as executed (tag sets, branch Δw predictions vs actuals, all responses), decision tables, and the reachability pass.

**Causal-comparison boundary:** R3's certified result is prior evidence, not a concurrent control — all B1-vs-replay comparisons are descriptive, never causal. B1's own claims are judged solely on this preregistration's criteria.

## 7. What B1 could and could not establish

**Could:** whether tag-and-capture consolidates A2 to the bar without re-presentation (D1); pathway specificity and association isolation (D2); the defined temporal-validity rule (D3); erasure compatibility of the captured representation, both directions (D4). **Could not:** biological validity beyond the tested substrate and regime; causal superiority over replay-based consolidation (descriptive only); anything about FANC (closed); production readiness; changes to run-007 or I2. **D4 is binding:** a mechanism that consolidates but cannot be selectively erased has not demonstrated the target architecture — it would have replaced one consolidation pathology with a worse one.
