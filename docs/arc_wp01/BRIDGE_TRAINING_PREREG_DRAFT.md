# Bridge-Training Probe — Protocol DRAFT for review

**Status: DRAFT — NOT FROZEN, NOT AUTHORIZED. No simulations have been run. Nothing launched.
B1 remains closed; the qualified D1 diagnosis is the operative scientific conclusion
(commit 2d30859). This draft exists solely to be reviewed as a separate proposal.**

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
  (160 trials/arm), stopping early if the arm's aloneB probe reaches the frozen criterion.
- The ONLY difference between T and C2 is the bridge's freedom to change; therefore a
  T-vs-C2 response difference is attributable to the bridge. The ONLY difference between
  T and C1 is plasticity itself.
- **Honest attribution note (recorded up front):** engine trials strengthen ALL co-firing
  synapses, not only the bridge. A positive T result with a negative C2 result attributes
  expression to the bridge's change; if T and C2 both express, the bridge is NOT necessary
  for expression under this training and the causal question moves elsewhere. Neither
  outcome is tuned away.

## 4. Measurements

1. **Bridge weight change:** w(919942→12364) recorded after every trial in T (and verified
   = 7.0 after every trial in C2 and C1).
2. **Readout response:** aloneB ×2 probes after each episode (T, C2, C1), scored as
   MN9_L firing rate exactly as in B1 (same probe machinery, same cue definition,
   CUE_B = 14094 alone, no sugar).
3. **Invariance checks (all arms, all reps):**
   - A1 footprint (25 rank_a edges) bit-identical to R1CK at start and end;
   - the set of edges modified by training is reported in full (engine diff vs base);
   - shuffled-presentation control branch (C1-style trials on a fresh engine state)
     bit-identity check as in B1;
   - guard events (spike-count breaches) logged as incidents.
4. **Provenance:** combined protocol digest + full component SHA-256s frozen BEFORE
   execution (same freeze procedure as B1: controlling JSON + Markdown + manifest with
   supersedes chain), exact-match preflight required at launch; execution gated by the
   SAME cryptographic grant mechanism (pinned approver key, ssh-keygen -Y over the
   canonical body).

## 5. Frozen decision criteria (no tuning, no post-hoc reinterpretation)

- **P1 (training happened):** in T, w(919942→12364) increases above 7.0 during training
  (recorded per trial; the value trajectory is reported whether or not P2 passes).
- **P2 (B expression):** T-arm aloneB reaches MN9_L ≥ **41.5 Hz** — the existing frozen
  readout criterion, unmodified — in ≥ 3/4 calibration reps and replicated in validation
  (≥ 3/4) without upgrade/downgrade.
- **P3 (invariance):** A1 footprint bit-identical in all arms/reps; zero guard incidents;
  shuffled control bit-identical.
- **P4 (causal attribution):** T response exceeds C2 response (bridge necessary) or does
  not (bridge not necessary under this training) — reported, not gated.
- Interpretation table: P2 pass + P4 bridge-necessary → the indirect route supports
  functional expression when trained; P2 pass + bridge-not-necessary → expression does
  not require the bridge; P2 fail → evidence against the bridge under the TESTED training
  conditions only (does NOT prove cue-incident scope is the only limitation). All outcomes
  terminal for this probe; no reruns beyond the per-rep L0 quarantine rule (incomplete rep
  quarantined and re-run ONCE within ceilings, as in B1).

## 6. Ceilings, isolation, incidents

- Trials ≤ 160/arm/repetition × 3 arms × 8 reps = **3,840 trials**; probes ≤ 160 total;
  erasure stages 0; single attempt per repetition beyond L0; dedicated output root
  `results/arc_wp01/bridge_probe/`; cumulative ledger with the same atomic, lock-protected
  accounting as B1; execution lock and grant gate reused unmodified.
- Review may adjust the episode cap and probe schedule; the 41.5 Hz criterion is NOT
  adjustable.

## 7. Explicit non-goals

No substrate modification, no mechanism changes, no production integration, no I2/run-007
modification, no FANC work. This probe does not reopen B1 and makes no causal claim beyond
its arms.
