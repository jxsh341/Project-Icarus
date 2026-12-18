# ICARUS-ARC 2.0 / Replay C/R3 — Deficit-Triggered Replayed Acquisition (FROZEN — NOT EXECUTED, PROTOCOL DEVELOPMENT ONLY)

**Research question (unchanged from the accepted v4.1 design):** does repeated instantiation of A2's (GNG491) acquisition protocol — same frozen stimulus schedule, a fresh stochastic realisation per repetition — acquire A2 reliably (**≥ 3/4 of independent repetitions** reaching ≥ 41.5 Hz within the episode budget) in A1's (GNG521, loaded from frozen R1CK) presence, **while preserving certified erasure** of A1 (P4's historical combined-acquisition result: 1–2/4)?

**R3's purpose:** a protocol-conformant execution of the accepted design, with every defect identified in the WP01-C v4.1 run corrected in one pass. The WP01-C observations (8/8 positive, uncertified) are **prior evidence only** — they inform expectations and are preserved, but R3 is judged solely on its own preregistered criteria. R3 uses a **fresh repetition-seed space**, so its repetitions are independent of the v4.1 run's trajectories (a same-seed re-run would be a deterministic reproducibility check, not replication).

Machine-readable twin: `results/arc_wp01/replay_r3_protocol.json`. **Dual binding:** this Markdown and the JSON are hashed separately; the manifest records both hashes plus the combined binding digest — **the sole current R3 identity** (the v4.1 digest `887e843f…` and predecessors are superseded history). The JSON is the controlling representation; disagreement = protocol INVALID, re-freeze required, no execution under either representation.

**Protocol development only — execution requires a FRESH authorization naming the R3 combined binding digest. The suspended WP01-C grant authorizes nothing.**

## 1. Inherited frozen design (identical to accepted v4.1 — unchanged)

- **A1 = GNG521**, loaded from `results/phase2/taskB_r1/ckpt_l1_gng521_feed_0` — **bound: R1CK directory digest `f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd`** (sha256 over `relative_path:file_sha256` for all 30 files, sorted), verified before episode 1 of every repetition. A1's 25-edge footprint: `43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589`. A1 has no acquisition episodes; it is the erasure target (Axis B) and the bit-identity subject (Axis C).
- **A2 = GNG491**, cue `[14094]`, acquired via replayed-acquisition episodes. **Stimulus schedule (from the P1 trace, provenance only):** 20 trials per episode, r_cue 200 Hz + sugar drive 200 Hz, 1000 ms per trial; sugar = **17 bodyIds [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440, 101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]** from `wp6c_grn_seeds.json` (sha256 `1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620`, key `sugar_R`). The P1 original seed sequence (2401584–2401603) is **not executed**.
- **The independent unit is the repetition.** Each repetition begins independently from the frozen R1CK checkpoint with its own training-seed sequence; episodes within a repetition are fresh-seed, sequential cumulative attempts on an evolving substrate (no rollback) — **not themselves independent instantiations**.
- **Scheduler (frozen):** before each episode, deficit = max(0, 41.5 − latest aloneB response); the largest-deficit association receives the next episode (round-robin only breaks ties); deficit + selection logged before every episode; with a single acquiring association this reduces to *repeat the episode until the bar is met or the budget is exhausted*. Episode 1 always runs (no prior measurement ⇒ deficit = 41.5).
- **Episode probes:** aloneB × 2 seeds per episode (`REP_SEED + 100·e + s`), which also serve the acquisition and trajectory-equivalence measurements — no extra probes.
- **Per-repetition success:** A2 reaches ≥ 41.5 Hz (worst-case: **both** probe seeds) within the ≤ 8-episode budget; calibration rate = successful repetitions / 4; **validation uses the same per-repetition success definition, separate from calibration**, replicating without upgrade/downgrade; never pooled; MIXED stays MIXED.

## 2. R3 correction 1 — eligibility gate defined precisely (the WP01-C defect, fixed)

**Verified orientation (from the implementation, `fly/dynamics/lif.py` kick delivery + `fly/training.py` leg-1):** matrix entry `(i, j)` = presynaptic i → postsynaptic j; all edge endpoints are **indices into `node_ids`**, not bodyIds — every bodyId-derived set is mapped through `idx_of` before comparison.

**Frozen L1 semantics:** `window_hops = 1` (the frozen definition) means legitimate plastic updates are **cue-incident edges** — `(idx(cue), j)` where j is one of the cue's row targets that co-fired. The A2 cue's row in the pristine matrix has **47 one-hop postsynaptic targets**.

**ENFORCED structural eligibility gate (conditions 1–3 only, per episode, read-only):**
1. every modified edge (vs R1CK) is **A2-cue-incident**: `i == idx_of[14094]`;
2. every modified edge's postsynaptic target `j` ∈ the A2 cue's one-hop postsynaptic target set (47 cells, index space);
3. the modified-edge set is **disjoint from A1's 25-edge footprint** (overlap = 0).

**Acquisition outcome — explicitly NOT a gate:** the post-episode aloneB response (worst-case of the 2 probe seeds) belongs **exclusively** to Axis A's per-repetition success definition. A response below 41.5 Hz with clean structure (conditions 1–3 all pass) is **not** a violation and triggers nothing: the deficit stays positive and the scheduler launches the next episode, subject to the eight-episode budget. **E7 is triggered by structural violations of conditions 1–3 only — never by an unsuccessful acquisition episode.**

**E7 (unchanged):** violation of 1–3 → quarantine the episode set + ONE re-episode under a new label (failed attempt permanently logged); persistent → suspend + adjudicate. Legitimate consolidation and equivalence failure cannot be confused: the comparator is structural (cue-incident + confined + disjoint), and each episode's edge-identity hash is additionally **reported descriptively** against the recorded families (P4b: 37-edge `d27905a1…` 3/4, 38-edge `f86003df…` 1/4; WP01-C: same two identities in 8/8) — match or mismatch is reported, neither suspends.

**Pre-launch gate validation (new, binding):** before any launch, the gate code must be run against recorded precedent artifacts and must PASS: (i) the P4b recorded episode states (`results/phase7p4b/rep_r{0..3}/combined.npz` vs R1CK), and (ii) the WP01-C recorded episode states (`results/arc_wp01/replay_exec/*/ckpt_e1` finals vs R1CK). A validation failure → **no launch**; the defect goes to adjudication. (The WP01-C attempt-1 suspension happened because this check was not required.)

## 3. R3 correction 2 — cumulative workload accounting (the WP01-C defect, fixed)

**Cumulative accounting spans attempts:** every launched attempt's episodes, trials, probes and erasure stages count toward the ceiling, whether completed or quarantined; `ceiling-exceeded` is judged on the **cumulative total**; per-attempt counters are reported alongside. The harness reads prior attempts' counters from the output tree at startup and refuses to launch if the cumulative total would exceed the ceiling.

**Exact maximum workload (unchanged from v4.1):** ≤ 8 episodes/rep × 8 reps = **64 episodes = 1,280 acquisition trials** (20 each) + **128 episode probes** + **192 erasure-stage probes** (P4b pattern bound exactly: cycles {5, 15, 25} × ptypes {aloneA, aloneB, cosA, cosB} × 2 seeds = 24/stage, seeds `REP_SEED + 100,000 + 100·c + 10·p + s`) + **8 analytic erasure stages** (τ = 1, 25 cycles, sim-independent — no trials consumed). **Total: 1,280 trials + 320 probe steps + 8 erasure stages across ALL attempts.**

## 4. R3 repetition-seed space (fresh — independent replication)

`random.Random(20261223)`, range **20,000,000–24,000,000**, pairwise distance > 200,000 (collision-free with all formulas below; the range is disjoint from every prior programme space — P7B ~2.4–2.6 M, phase2 80–85 k, P1 5.4 M, WP01-C 5–9 M). The eight frozen values: **calibration [R3 values in the manifest], validation [R3 values in the manifest]** — frozen in `results/arc_wp01/replay_r3_protocol.json` key `rep_seeds_frozen`. Usage (identical to v4.1): rep seed = probe-seed base only; episode training seeds = `REP_SEED + 10,000·e + t` (max offset 80,020 < 200,000 spacing).

## 5. Axes (unchanged from v4.1)

- **Axis A — acquisition:** per-repetition success as defined in §1; ≥ 3/4 calibration criterion; validation replicates.
- **Axis B — erasure-after-replay (binding):** rank-targeted decay (τ = 1, L6b parameters) on A1's sha-pinned 25-edge footprint: `f_meas25 ≥ 0.973`, **aloneA25 all exactly 0 Hz** (P4b c1 recipe), **A2's modified edges bit-unchanged** through the decay (exact weight equality), guard silent. **Erasure failure = terminal scientific NEGATIVE result (preserved), not an incident.** P4b's innate cosugar band (75–95 Hz) recorded descriptively.
- **Axis C — bit-identity:** A1's 25 edges bit-identical to their R1CK values between every episode; drift = E4 suspend.

## 6. Incident classes, stopping, and analysis (unchanged from v4.1)

L0 (pre-build launch failure; re-run missing runs only, identical frozen inputs, failed attempt logged — an incomplete attempt is not a completed measurement; **cumulative accounting per §3**); E1 (integrity/hash mismatch → suspend); E3 (guard → suspend); E4 (bit-identity drift → suspend); E7 (trajectory-gate violation → quarantine + one labeled re-episode; persistent → suspend/adjudicate); inventory-completion clause; deviation rule (**any deviation = incident, suspend, adjudicate — disclosure is not authorization; no mid-run gate or protocol changes**). Stop on E1/E3/E4, persistent E7, cumulative budget exhaustion, or completion. Report every repetition's schedule as executed (deficits + selections logged), all responses, edge-identity hashes vs the recorded families, floors, bit-identity hashes.

**Causal-comparison boundary (unchanged):** P4's 1–2/4 and the WP01-C observations are historical/prior results, not concurrent controls; all superiority claims are descriptive, never causal.

## 7. What R3 could and could not establish

**Could:** a protocol-conformant, certified answer to the three substantive questions — acquisition (does replayed acquisition reach ≥ 3/4?), interference (does strengthening A2 leave A1 bit-intact?), erasure compatibility (does A1's certified erasure leave A2 bit-intact?). **Could not:** prove causal superiority over P4; anything about FANC (closed); B1 claims (design-stage until this evidence exists); production activation; run-007 changes. **The erasure axis is binding:** a system that learns two memories but cannot selectively erase one has not demonstrated the target architecture.
