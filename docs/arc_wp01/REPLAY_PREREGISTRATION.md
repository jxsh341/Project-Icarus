# ICARUS-ARC 2.0 / WP01-C — Interleaved Deficit-Triggered Replay Preregistration (REVISED v2 — FROZEN — NOT EXECUTED, PROTOCOL DEVELOPMENT ONLY)

**Research question:** does replaying a stored acquisition trace acquire the second association (A2 = GNG491) reliably — **while preserving certified erasure** of the first (A1 = GNG521) — where Phase 7 P4's combined 8-trial acquisition succeeded in only 1–2/4 reps?

Machine-readable twin: `results/arc_wp01/replay_protocol.json`. **Dual binding (Correction 4):** this Markdown and the JSON are hashed separately; the manifest records both hashes plus a combined binding digest. The JSON is the controlling representation; if the two disagree, the protocol is INVALID and must be re-frozen — no execution under either representation.

**Protocol development only — execution requires separate authorization naming the binding digest.**

## 1. Design clarification (correction to v1): A1 is loaded, not replayed

- **A1 = GNG521**, loaded from the frozen checkpoint `results/phase2/taskB_r1/ckpt_l1_gng521_feed_0` (exactly as P4 did — A1 is already acquired; its 25-edge footprint is sha-pinned in the Phase 6/P4 records). A1 has **no acquisition episodes** in this study. Its roles: present from start (Axis C bit-identity), and the erasure target (Axis B).
- **A2 = GNG491**, acquired **via replay episodes of its own stored trace** — the only replayed material.
- Therefore the scheduler (Correction 1) operates on **a single acquiring association**: deficit-triggered selection reduces to *repeat the episode until the bar is met or the budget is exhausted*. The general two-association rule is documented for completeness (largest current deficit wins; round-robin only breaks ties) but in this study only A2's deficit exists.

## 2. Frozen A2 trace identity (Correction 2 — bound NOW, from `scripts/phase7b_harness.py` @ `0b912b6`, sha256 below)

| Field | Value |
|---|---|
| Association | GNG491 (held-out circuit, acquired in Phase 7b P1) |
| Cue membership | `cue_body_ids = (14094,)` |
| Co-present drive | sugar (`drive_body_ids` per the harness's sugar assignment), `r_drive_hz = 200.0` |
| Cue rate | `r_cue_hz = 200.0` |
| Trials per episode | 20 |
| Duration | 1000 ms per trial (`TrialSpec.duration_ms`) |
| Per-trial seeds | `TRAIN_SEED_BASE + t = 0, 1, …, 19` (formula + values frozen) |
| Start state | pristine substrate (as in phase7b); in this study re-executed **on the A1-loaded substrate** |
| Original outcome | acquired (P1 verdict: `cue_alone_t20 = [72, 77]` Hz); footprint 37 edges, sha256 `d27905a1…` (pinned in the verdict) |
| Source evidence | `scripts/phase7b_harness.py` (sha256 in manifest), `results/phase7b/P1_VERDICT.json` |

**Study rep seed lists (generated and frozen NOW, Correction 2):** `random.Random(20261222)`, range 5,500,000–5,510,000, pairwise distance > 200: the actual 8 values are frozen in `results/arc_wp01/replay_manifest.json` (`rep_seeds`: first 4 = calibration, last 4 = validation). Episode-internal trial seeds are the trace's own frozen 0–19 (NOT re-derived per rep), so every episode is the identical stored trace.

## 3. Scheduler (Correction 1 — one frozen algorithm)

Before each episode: measure A2's deficit = max(0, 41.5 − latest cue-alone response). **Selection: the association with the largest current deficit receives the next episode; round-robin only resolves ties; the deficit and the selection decision are logged before every episode.** With a single acquiring association this reduces to: *re-run the episode while A2's deficit > 0 and the episode budget remains; stop scheduling once the bar is met.* Both the rule and its degenerate single-association form are stated so the executed scheduler is unambiguous. No alternation constraint exists.

## 4. Episode budget (Correction 5 — exact maximum workload)

- 1 episode = one complete re-execution of the A2 trace = **20 trials** (1000 ms each) + 1 probe pair (2 probe steps, the P4 probe pattern).
- **≤ 8 episodes per repetition** (A2 only; A1 has none); **8 repetitions** (4 calibration + 4 validation).
- **Maximum workload: 8 × 8 = 64 episodes = 1,280 acquisition trials + ≤ 128 probe steps + 8 erasure stages** (each ≤ 25 erasure cycles per the L6b protocol). Nothing beyond this budget is executable under this protocol.

## 5. Replay-equivalence gate (Correction 3 — reference state and transition defined exactly)

1. **Pre-replay checkpoint:** the study substrate loaded from R1CK, verified at the run-007 pristine hash `384406e9` plus R1CK's recorded state identity, **before episode 1 of every repetition**.
2. **Expected state transition:** the episode applies Hebbian updates (η = 1e-4, V_CLIP) **only within A2's cue→1-hop eligible set** — i.e., relative to the R1CK state, the post-episode modified-edge set must equal A2's recorded 37-edge footprint **identity** (sha256 over the sorted edge list = `d27905a1…`).
3. **Comparator:** (a) modified-edge-set hash == recorded footprint hash (exact); (b) post-episode cue-alone response **≥ 41.5 Hz** (acquisition). The response *value* is reported descriptively (A1's presence may legitimately shift it; the original 72–77 Hz was measured on a pristine substrate) — it is not a pass/fail band.
4. **The check does not change state:** footprint hash and probes are read-only (P3 non-interference recipe: Observation-only rates, state-hash guards before/after, no RNG consumption). A failed check quarantines the episode set; one re-episode permitted under a new label with the failed attempt permanently logged; persistent mismatch → E7 suspend + adjudicate. This gate **distinguishes legitimate consolidation (expected footprint match) from replay-equivalence failure (unexpected edge set)** — they cannot be confused because the comparator is the recorded edge identity, not a vague state similarity.

## 6. Endpoints (three independent axes — worst-case 4-seed calibration, validation replicates without upgrade/downgrade)

- **Axis A — acquisition:** A2 acquired (≥ 41.5 Hz) in ≥ 3/4 calibration reps. A1's response reported descriptively (it is loaded, not acquired). Per-association reporting; never pooled.
- **Axis B — erasure-after-replay (binding):** after acquisition, rank-targeted decay (τ = 1, L6b parameters, A1's sha-pinned 25-edge footprint): f_floor ≥ 0.973, A1's cue-alone response at its innate/zeroed criterion, **A2's 37 edges bit-unchanged** (weight-hash), guard silent. **Erasure failure = terminal scientific NEGATIVE result (preserved), not an incident.**
- **Axis C — bit-identity:** A1's footprint edges hash-identical between every episode; any drift = E4 suspend.

## 7. Incident classes and execution accounting (unchanged from v1, restated)

L0 (pre-build launch failure; re-run missing runs only, identical frozen inputs, failed attempt logged — an incomplete attempt is not a completed measurement); E1 (integrity → suspend); E3 (guard → suspend); E4 (bit-identity drift → suspend); E7 (replay-equivalence → quarantine + one labeled re-episode; persistent → suspend/adjudicate); inventory-completion clause explicit; deviation rule (any deviation = incident, suspend, adjudicate, no silent corrections).

## 8. Stopping rules, analysis, and the causal-comparison boundary

- Calibration determines the verdict; validation replicates (no upgrade/downgrade); MIXED stays MIXED (non-aggregating); stop on E1/E3/E4, persistent E7, budget exhaustion, or completion.
- **Causal-comparison boundary (reviewer addition):** P4's 1–2/4 is a **historical baseline, not a concurrently executed control**. This study can establish whether the replay approach meets its own preregistered acquisition and erasure criteria; **any superiority claim over P4's approach is descriptive, not causal** — stated in every report.
- Report contents: every rep's episode schedule as executed (deficits + selections logged), all responses, floors, bit-identity hashes, and the two-layer evidence framing (replayed-episode findings are direct; comparisons to historical runs are descriptive).

## 9. What this could and could not establish

**Could:** whether replay of a stored successful trace acquires A2 ≥ 3/4 in A1's presence; whether certified erasure survives replay-consolidated weights; whether A1 remains bit-intact under replay scheduling. **Could not:** prove causal superiority over P4's method (descriptive comparison only); anything about FANC (closed); B1 claims (design-stage); production activation; run-007 changes. **The erasure axis is binding:** a system that learns more but loses selective forgetting is not an acceptable ARC improvement.
