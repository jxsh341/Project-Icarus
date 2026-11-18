# G2/G3 — Formal Discharge Record for the Gate 2 Review Conditions

- **Package reviewed:** `7231c28` ("G2/G3 package remediation: the five Gate 2 findings")
- **Review verdict:** **READY SUBJECT TO SPECIFIED CONDITIONS** — all five findings verified fixed, the package artefacts sound, no material defect.
- **Conditions raised:** 2, both in the verdict-reporting logic.
- **Discharged in:** `638a6e7` ("G2/G3: discharge the two independent-review conditions")
- **Package at discharge:** `638a6e7`; unchanged by the discharge except for the artefacts named below.
- **Method of this record:** every claim below was verified by executing the frozen code against the frozen artefacts, not by reading prose. The mutation ledger (`docs/SIR_G2_G3_MUTATION_LEDGER.md`) records that each discharge is caught by a test that pins the specific defect.

## Why this record exists

The discharge was originally recorded in §12 of `docs/SIR_G2_G3_PACKAGE_REMEDIATION_REPORT.md` and in the `638a6e7` commit message. That is sufficient for a reader of the report, but it is **not a standalone artefact**: a reviewer asked to confirm that the Gate 2 conditions have been discharged has no single document that states the conditions, the discharge, and the evidence together. This record is that document.

**It records a discharge, not an authorization.** See §4.

## 1. The two conditions and their discharge

### CONDITION-1 — `CRITERION-TOO-WEAK` was unreachable

**The condition.** The F-1 rewrite removed every assignment of the `CRITERION-TOO-WEAK` class. Under the redesigned V1 the null predictor's improvement over itself is exactly 0, so the literal trigger ("the null predictor satisfies V1") is arithmetically dead. The remediation report's claim that the class remained "reachable where genuinely applicable" was **false**, and the test asserting it was a **vacuous disjunction** — it could not fail on the property its name claimed.

**Why it mattered.** A verdict class that cannot be emitted is worse than a missing one: the report asserts it can distinguish "the criterion could not be evaluated" from "the criterion was evaluated and the predictor failed", but the package could only ever produce the latter. Inside the untestable band that would have published a first-class scientific negative — `NOT-PREDICTIVE (BOUNDED)` — for a criterion that was never testable, obliging a limits-of-predictability characterisation for a criterion that had no power.

**The discharge.** The class is restored with its **semantic** trigger: the criterion is untestable when the best trivial predictor is so strong that no predictor could reach `V1_MIN_ACCURACY_GAIN`.

```
max_attainable_gain = 1 - max(observed_acquired, observed_not_acquired) / n
criterion_untestable = max_attainable_gain < V1_MIN_ACCURACY_GAIN
```

At n=97 the untestable band is observed-acquired ∈ [0, 9] ∪ [88, 97]. Inside it the protocol reports `CRITERION-TOO-WEAK`; outside it, the criterion is evaluated normally. The verdict precedence keeps the frozen order (analysis plan §3.4): class-coverage gates first, then `CRITERION-TOO-WEAK`, then the rest — `CRITERION-TOO-WEAK` sits **before** the observed-class gate because it is the more precise diagnosis.

**The evidence.**

| Check | Result |
|---|---|
| The class is emittable | asserted directly, not as a disjunction |
| Band boundary, low side | 9 acquired → untestable; 10 acquired → testable |
| Band boundary, high side | 88 acquired → untestable; 87 acquired → testable |
| Mutation: revert the branch | **caught** by `test_g3_criterion_too_weak_is_reachable_and_not_vacuous` and `test_g3_untestable_band_boundaries` (2 failed, 110 passed) |

### CONDITION-2 — the V5 margin was carried over unre-derived

**The condition.** The V5 margin of 0.25 was frozen against the **old** DEV baseline (the four-cue rate, 0.50; bound 0.75). Carried onto the population-consistent baseline (0.860406) it produced a bound of **1.110406 — above 1.0** — so V5 was satisfied by every possible rate and `BOUNDED-BY-SCREEN` was dead code. The reviewer confirmed the baseline change itself was correct; the **margin** was the defect.

**Why it mattered.** V5 exists to catch "the predictor works only because hard cases were filtered out". With a bound above 1.0 it could never fire, so the check measured nothing.

**The discharge.** The margin is re-derived to **0.10** — the largest round multiple of 0.01 that keeps the bound below 1.0 (0.860406 + 0.10 = 0.960406 < 1.0). The widest tolerance that still leaves the check live also minimises false `BOUNDED-BY-SCREEN` verdicts. The observed difference on the frozen package is 0.012631 — roughly **eight times inside** the margin — so the criterion is bounded by a wide, not a narrow, margin.

**The evidence.**

| Check | Result |
|---|---|
| The bound is below 1.0 | asserted by `test_g3_v5_baseline_is_the_screen_parent_population` |
| Mutation: restore the old margin | **caught** by `test_g3_v5_baseline_is_the_screen_parent_population` and `test_package_split_is_byte_identical_on_regeneration` (2 failed, 110 passed) |

## 2. Advisory findings

**Adopted.**

- `V1_MIN_OBSERVED_PER_CLASS = 2` was dead code: the class-presence gate still used P-6's *predicted* partition, so an all-ACQUIRED outcome could be reported as a covered expected-fail class. It is now wired to fire on the **observed** balance, independent of the predictor under test.
- The report's stale "424 unique bases" figure is corrected to **420** (32 DEV + 388 VAL).
- The report's verdict table now lists all **five** verdict classes and names `BOUNDED-BY-SCREEN` explicitly, so an unreachable class cannot escape notice again.

**Not adopted, and recorded rather than silently changed.** The advisory that the split enumerates only 15 of the 24 E3/E4 exclusions was **not** actioned: it changes the package artefact and would require a fresh package review for a non-material bookkeeping improvement. It is a known limitation of the current package.

## 3. Package state at discharge

| Artefact | LF-normalised sha256 |
|---|---|
| `G2_G3_SPLIT.json` | `614d978a045d91249691ae676fc657d280d0e016dd6b4e46bcee7bcc0fb0acd3` |
| `G2_G3_SEED_MANIFEST.json` | `1d3c1e7c10811eb0baa9c294abc17ee670b9eaa2c626f43a68e6b61494b90609` |

The split changed because it records the V5 margin. The seed manifest is **byte-identical** to the pre-discharge value, because the margin does not enter it.

**Line endings.** The working-copy bytes are CRLF; the committed blobs are LF. Pre-existing. A hash check must be performed against the right representation — the hashes above are the LF-normalised committed blobs.

**Tests at discharge:** 112 passed in the G2/G3 protocol suite. The mutation ledger records **6 of 6 mutants caught, 0 survived**.

## 4. What this record does NOT do

**Readiness is not authorization.** This record establishes that the two conditions raised in the Gate 2 review of `7231c28` have been discharged. It does **not** authorize the experiment, freeze the package, or create an execution authorization record.

Still outstanding before a final experimental verdict can be accepted:

- **RL-5** — raw-artefact cross-check. Open.
- **RL-6** — limits-of-predictability characterisation. Open.
- **A fresh independent package review.** The discharge verification above is *not* automatically equivalent to a fresh independent review of the discharged package. Whether a further review is required before execution authorization is a decision for the owner, and is not taken here.
- **Execution authorization.** No seeds consumed, no cells executed, no package frozen.

**Preserved state.** `main`, `fly/`, and closed historical evidence are untouched. No experimental seed was consumed.

## 5. Reproducing the discharge verification

```
cd fly-cognition
git checkout 638a6e7
uv run pytest tests/test_ica_g2_g3_protocol.py -q
```

For the mutation evidence, see `docs/SIR_G2_G3_MUTATION_LEDGER.md` for the builder and the per-mutant verdicts.
