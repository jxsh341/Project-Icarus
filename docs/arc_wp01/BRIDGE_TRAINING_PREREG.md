# Bridge-Training Probe — Frozen Preregistration

**Status: FROZEN v6 (AMENDED) — NOT EXECUTED; execution requires a separate explicit
authorization naming THIS combined binding digest. v6 (this freeze) implements the
reviewer's window ruling: `TrialSpec.window_hops = 2` is EXPLICITLY PINNED for ALL
THREE arms, with the dry-run window finding recorded as the rationale. It SUPERSEDES
the v5 combined digest `630ddfe7…ef6fcd` (which superseded v4 `940c04fa…e424`). No
simulations, launches, or substrate changes are authorized by the freeze. The
controlling representation is `results/arc_wp01/bridge_probe_protocol.json` (JSON
controls on any disagreement; disagreement = protocol INVALID, re-freeze required, no
execution under either representation). B1 remains closed; the qualified D1 diagnosis
(2d30859) is the accepted scientific conclusion this probe builds on.**

---

## 1. Central question (adopted verbatim from the adjudication)

> Can engine-style training strengthen the existing 919942 → 12364 bridge
> (current weight 7.0) enough for B presentation to produce a measurable
> MN9_L response?

## 2. Background (one paragraph)

The qualified D1 diagnosis established that B's cue neuron (14094) has no direct synapse
onto MN9_L's strong drivers (12364→10331 at 96.0, 10673→10331 at 92.0), that the frozen
tag-and-capture mechanism cannot directly strengthen B's connection to a strong driver,
and that B's remaining indirect route (14094 → 919942 → 12364 → 10331, bridge w = 7.0)
was insufficient under B1's tested conditions. The open bottleneck — bridge strength,
intermediate recruitment under dynamics, or downstream response — is what this probe
addresses. Substrate: run-007 structure + R1CK base state (A1-trained), identical to B1's
frozen starting point. The engine's certified Hebbian machinery (eta = 1e-4, V_CLIP,
w_max = 766, guard 150k spikes/trial) is used UNMODIFIED — no mechanism, seed, or
substrate changes; tag-and-capture is NOT involved in this experiment.

## 3. Design

**The independent unit is the repetition** (8 reps: 4 calibration + 4 validation, fresh
disjoint seed space, same discipline as B1). Each repetition starts from frozen R1CK and
runs three matched arms with identical B-presentation schedules and seeds:

| Arm | Plasticity | 919942→12364 | Purpose |
|---|---|---|---|
| **T (trained)** | engine ENABLED | free to change | does engine training carry B to the readout? |
| **C2 (bridge-pinned)** | engine ENABLED | **clamped to 7.0 after every trial** | causal isolation: identical training except the bridge |
| **C1 (sham)** | engine DISABLED | unchanged | does training matter at all? |

- B presentation: episodes of 20 trials (engine-standard), up to 8 episodes per arm
  (160 trials/arm).
- **Matched-exposure stopping rule (single rule, no arm-level stopping):** all three arms
  of a repetition ALWAYS run the identical episode schedule — no arm ever stops while
  another continues. The only stopping is REPETITION-LEVEL at the episode-4 decision
  point: if all three arms have reached criterion there (see probe statistic below), the
  whole repetition stops after episode 4; otherwise it runs to episode 8. Exposure
  histories never diverge within a repetition.
- **Probe schedule and statistic (reconciled with the probe ceiling):** probe pairs
  (aloneB ×2) occur ONLY at the episode-4 decision point and at the final episode —
  2 probes × 3 arms × 2 points = 12 probes per repetition, **96 total** (worst case,
  all 8 reps running to episode 8), inside the hard 160-probe ceiling.  **Probe-pair
  statistic = the MINIMUM of the two probes** (the preregistered statistic, chosen as
  the conservative one: a pair only counts as reaching criterion if BOTH of its probes
  did). "Criterion reached at a decision point" iff the pair minimum ≥ 41.5 Hz. Both
  individual probe values are reported wherever the statistic is used.
- The ONLY difference between T and C2 is the bridge's freedom to change; therefore a
  T-vs-C2 response difference is attributable to the bridge. The ONLY difference between
  T and C1 is plasticity itself. **Arm construction (v5):** T and C2 are constructed with
  the frozen plasticity rule (η = 1e-4, V_CLIP, w_max = 766); C1 is constructed with
  plasticity = None. C2's clamp to 7.0 is applied after EVERY C2 trial and verified; C1's
  unchanged weight is checked separately (a deviation is an incident, never silently
  clamped).
- **Observation window (v6, pinned):** `TrialSpec.window_hops = 2` for **all three
  arms** — identical observation window everywhere; matched exposure unaffected.
  Mechanism: leg-1 (cue-incident) observations exactly as at window 1, PLUS the
  certified engine's registered **cue-gated leg-2** eligibility — edges (m → n) where
  m is a cue 1-hop target and n is a 1-hop target of m, potentiated at the CUE's firing
  rate (not open-ended 2-hop eligibility). Rationale (dry-run finding, reviewer ruling
  2026-12-19): the central hypothesis requires strengthening the EXISTING bridge
  919942 → 12364; that edge is leg 2 from the cue (D1 route 14094 → 919942 → 12364 →
  10331), and at window_hops = 1 (engine default, previously unpinned) the bridge is
  NOT eligible — P1 would be impossible by mechanism (synthetic demonstration:
  window-1 bridge unchanged, window-2 bridge 7.0 → 7.666 in one trial). Engine
  machinery otherwise unmodified; the 41.5 Hz criterion remains untuned.
- **Shuffled-presentation control (v5, P3):** ONE 20-trial episode per repetition
  (8 total, 160 trials) on a THROWAWAY copy of the base matrix — never merged into any
  arm — with plasticity ENABLED and the cue replaced by a deterministic shuffled
  selection (random.Random(rep_seed + 777)) that excludes the protected structures
  (CUE_B 14094, bridge pre/post 919942/12364, readout 10331, and every endpoint of the
  25 A1 edges). Verification is MEASURED, never hardcoded: after the control episode the
  harness requires (a) w(919942→12364) bit-identical to baseline, (b) all 25 A1 edges
  bit-identical to baseline, and records (c) the FULL engine diff vs baseline (every
  changed/added/removed edge with both weights) in the verdict for review. Any (a)/(b)
  deviation is an incident (suspend, no silent continuation). The control's trials count
  toward the 4,000-trial ceiling.
- **Honest attribution note (recorded up front):** engine trials strengthen ALL co-firing
  synapses, not only the bridge. A positive T result with a negative C2 result attributes
  expression to the bridge's change; if T and C2 both express, the bridge is NOT necessary
  for expression under this training and the causal question moves elsewhere. Neither
  outcome is tuned away.

## 4. Measurements

1. **Bridge weight change:** w(919942→12364) recorded after every trial in T (and verified
   = 7.0 after every trial in C2 and C1).
2. **Readout response:** aloneB ×2 probe pairs at the episode-4 decision point and the
   final episode only (T, C2, C1), scored as MN9_L firing rate exactly as in B1 (same
   probe machinery, same cue definition, CUE_B = 14094 alone, no sugar). Pair statistic
   = minimum of the two probes (both values always reported).
3. **Invariance checks (all arms, all reps):**
   - A1 footprint (25 rank_a edges) bit-identical to R1CK at start and end;
   - the set of edges modified by training is reported in full (engine diff vs base);
   - shuffled-presentation control (v5): one 20-trial shuffled-cue episode per repetition
     on a throwaway copy; MEASURED verification — bridge edge bit-identical, all 25 A1
     edges bit-identical, full engine diff vs baseline recorded;
   - guard events (spike-count breaches) logged as incidents.
4. **Provenance:** combined protocol digest + full component SHA-256s frozen BEFORE
   execution (same freeze procedure as B1: controlling JSON + Markdown + manifest with
   supersedes chain), exact-match preflight required at launch; execution gated by the
   SAME cryptographic grant mechanism (pinned approver key, ssh-keygen -Y over the
   canonical body).

## 5. Frozen decision criteria (no tuning, no post-hoc reinterpretation)

- **P1 (training happened):** in T, w(919942→12364) increases above 7.0 during training
  (recorded per trial; the value trajectory is reported whether or not P2 passes).
- **P2 (B expression):** T-arm probe-pair statistic (minimum of the pair) reaches
  MN9_L ≥ **41.5 Hz** — the existing frozen readout criterion, unmodified — at the
  FINAL probe point in ≥ 3/4 calibration reps and replicated in validation (≥ 3/4)
  without upgrade/downgrade.
- **P3 (invariance):** A1 footprint bit-identical in all arms/reps; zero guard incidents;
  shuffled control bit-identical.
- **P4 (causal attribution — DESCRIPTIVE ONLY, operational definition, not a success
  criterion and not adjustable):**
  - *Response statistic compared:* the FINAL probe-point pair minimum, per arm per
    repetition (the same statistic P2 uses).
  - *Pairing:* per-repetition paired difference **Δ_r = stat_T,r − stat_C2,r**;
    calibration (4) and validation (4) are reported SEPARATELY and NEVER pooled —
    no pooled threshold exists at any point.
  - *Reported per group (all individual values, no aggregation beyond these):*
    all four calibration paired differences; all four validation paired differences;
    the positive-difference count in each group; the median difference in each group.
  - *Direction consistency:* described qualitatively across the two groups (e.g.
    "the effect direction is consistent in both groups" or "consistent in calibration
    only"). This is a description, not a decision threshold.
  - *No necessity claim from small differences:* a small or inconsistent difference is
    reported AS a small inconsistent difference — it is never interpreted as proof that
    the bridge is necessary, and P4 contains no pooled decision standard by design.
  - *Crossing pattern:* reported descriptively alongside (e.g. "T crosses 41.5 Hz while
    C2 does not, k/8 repetitions") without converting it into a second threshold.
  - C1 is reported descriptively in the same terms; no criterion attaches to it.
- **Bounded interpretation table (descriptions, not necessity claims):**
  - P2 passes → B expression is demonstrated under the tested training conditions.
  - T responses consistently exceed C2 → the observed pattern is CONSISTENT WITH a
    contribution from bridge strengthening; it does not establish that the bridge is
    necessary.
  - T and C2 both express → bridge strengthening was NOT necessary for expression
    under these tested conditions.
  - P2 fails → evidence against this bridge under the tested training conditions only.
  Calibration and validation are kept separate in all reporting under this table. All
  outcomes terminal for this probe; no reruns beyond the per-rep L0 quarantine rule
  (incomplete rep quarantined and re-run ONCE within ceilings, as in B1).

## 6. Ceilings, isolation, incidents

- Trials ≤ 160/arm/repetition × 3 arms × 8 reps = **3,840 trials** (unchanged from v4)
  **+ 8 × 20 = 160 shuffled-control trials (v5 amendment) = 4,000 trials total**; probes:
  schedule is 12 per repetition (2 decision points × 3 arms × 2 probes) = **96 worst-case
  total**, against a hard ceiling of **160** that the ledger enforces — the schedule can
  never exceed it; erasure stages 0; single attempt per repetition beyond L0; dedicated
  output root `results/arc_wp01/bridge_probe/`; cumulative ledger with the same atomic,
  lock-protected accounting as B1; execution lock and grant gate reused unmodified.
- Review may adjust the episode cap and probe schedule; the 41.5 Hz criterion is NOT
  adjustable.

## 7. Explicit non-goals

No substrate modification, no mechanism changes, no production integration, no I2/run-007
modification, no FANC work. This probe does not reopen B1 and makes no causal claim beyond
its arms.
