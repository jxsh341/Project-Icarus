# G2/G3 Package Remediation Report

**Scope:** implementation and technical validation only, limited to the five findings of the Gate 2 independent review of package `38c930c`.
**Authorization:** owner directive of 2026-11-17, with two approved decisions (V5 baseline = E1 parent population; VAL population = 97 candidates) and one statistical condition on V1 (the minimum accuracy improvement must be quantified and justified before implementation, and significance alone must not establish usefulness).

**Boundaries honoured:** no experimental execution, no seed consumption, no freeze, no execution authorization, no changes to `main`, `fly/`, or closed historical evidence.

## Verdict

**READY FOR INDEPENDENT REVIEW.** All five findings are remediated and verified. The package has been regenerated with new hashes; the previous hashes are not carried forward.

**Independent review of `7231c28` (2026-11-18): READY SUBJECT TO SPECIFIED CONDITIONS.** The reviewer confirmed all five findings genuinely fixed and the package sound, and identified two conditions in the verdict-reporting logic. Both are now discharged — see §12.

The central scientific question is unchanged: **does a threshold derived from DEV predict acquisition outcomes in an unseen Icarus candidate population?** The remediation makes that question answerable — it does not presume the answer.

---

## 1. F-1 — V1 statistical redesign (MATERIAL)

### The defect

`V1_MIN_CORRECT = 3` was an **absolute count**, written for a 4-cue validation set. At the frozen VAL n = 97 the null predictor satisfied that count regardless of the predictor's behaviour, so `g3_verdict` returned `CRITERION-TOO-WEAK` for **every** possible outcome. Verified by direct execution against the real frozen split before any change:

| Scenario at n=98 | null correct | verdict |
|---|---|---|
| P-6 transfers **perfectly** | 66 | `CRITERION-TOO-WEAK` |
| P-6 is a **coin flip** (49/98) | 49 | `CRITERION-TOO-WEAK` |

The primary endpoint was unreachable. The non-vacuity analysis showed the criterion was non-vacuous only at n ≤ 6.

### The remediation

`V1_MIN_CORRECT` is **removed** (not merely unused — a test asserts its absence). V1 is now a **pairwise comparison against the best trivial predictor**, requiring both an effect size and exact error control:

- **Minimum accuracy improvement** over the best trivial predictor: `V1_MIN_ACCURACY_GAIN = 0.10`
- **Exact one-sided McNemar test** on paired per-cue correctness: `V1_ALPHA = 0.05`
- **Both** must hold. Significance alone does **not** establish usefulness.

The baseline is the **stronger** of the null predictor (always-ACQUIRED) and the anti-predictor (always-NOT-ACQUIRED), recomputed on the same observed data, so the comparison is paired and a predictor cannot win by beating only one trivial rule. The null-predictor result is retained as a reported control.

### Quantification and justification of the 0.10 minimum

Fixed **before** any VAL outcome existed — the experiment has never been executed, so no VAL outcome can have informed the number. Three independent anchors, recorded in the source beside the constant:

1. **DEV anchor.** On DEV, P-6 classifies 4/4 cues correctly while the null predictor classifies 2/4. The DEV-observed improvement over the trivial rule is therefore **0.50**. The held-out floor of 0.10 demands that P-6 retain at least one fifth of its DEV-set advantage on genuinely unseen candidates — a deliberately low bar, because DEV is 4 cues and imperfect transfer is the expected finding.
2. **Detectability.** At n = 97 the exact one-sided McNemar test can certify a net advantage of 5 cues (p = 0.031) and no smaller. A floor of 0.10 is about 10 cues — roughly twice the smallest effect the test resolves at α = 0.05 — so **the effect-size requirement binds independently of the significance requirement**. An improvement that is statistically significant but smaller than 0.10 does not pass.
3. **Decision utility.** The downstream use of the predictor is cue exclusion. A 0.10 improvement reclassifies about 10 of 97 cues relative to the trivial rule — large enough to change which cues a screening programme would drop.

Measured McNemar behaviour at n = 97 (exact, one-sided): b=5,c=0 → p=0.03125; b=8,c=2 → p=0.05469; b=9,c=1 → p=0.01074.

### All five verdict classes remain distinguishable

| Verdict | Condition |
|---|---|
| `PREDICTIVE` | V1a–V5 all pass for some candidate |
| `NOT-PREDICTIVE (BOUNDED)` | VAL has both classes; no candidate satisfies V1–V5 |
| `PREDICTIVE-INCONCLUSIVE` | VAL lacks an expected-fail, expected-succeed, or **observed** outcome class |
| `CRITERION-TOO-WEAK` | the best trivial predictor leaves less than `V1_MIN_ACCURACY_GAIN` of attainable improvement, so the criterion cannot be evaluated (at n=97: observed-acquired ∈ [0, 9] ∪ [88, 97]) |
| `BOUNDED-BY-SCREEN` | the VAL screen's exclusion rate exceeds the screen's rate on its parent population by more than the margin |

See §12 for the independent review that found `CRITERION-TOO-WEAK` and `BOUNDED-BY-SCREEN` had become unreachable, and how both were restored.

### New statistics helpers

`mcnemar_exact_p(b, c)` (exact one-sided binomial on discordant pairs; 1.0 when there are no discordant pairs — an exact test never fabricates evidence from an empty comparison) and `paired_discordance(predictions, outcomes, baseline_class)`.

---

## 2. F-2 — VAL candidate executability (MATERIAL)

### The defect

`ica_g2_harness.cue_bodies()` resolved only `spec.CUES`, which holds L_A–L_D. The 97 VAL candidates existed **only** in the package JSON, so `cue_bodies("GNG...", ...)` raised `ScopeError` for every one of them. The frozen harness and the frozen candidate list were disjoint: the package could not be executed as frozen without a code change, which would itself have voided the freeze.

### The remediation

The harness now has a second, explicit cue namespace:

- **VAL candidates** are addressed by type name with the definition `"candidate"`. Their bodies are read from the package's own candidate table (`results/ica_g2_g3/G2_G3_SPLIT.json`), so the harness drives **exactly** the population the package declares.
- The table is loaded lazily and cached; an absent or unreadable package is an **error**, never an empty table that silently passes every check.
- A candidate absent from the table is **refused** — no silent default, no fallback body set.
- `build_val_cell_list()` builds the complete VAL matrix: `(candidate_type, "candidate", 20, "incumbent", rep)`, 97 candidates × 4 reps = 388 cells.
- The four DEV location cues and their `single`/`group` definitions are **untouched**.

Verified: every one of the 97 frozen candidates resolves to exactly its declared body set, and the cell list covers the whole population.

---

## 3. F-3 — V5 population-consistent baseline (MATERIAL)

### The defect

V5 measured the screen's exclusion rate on a pool that had **already** been filtered by the same screen (rule E2), so the rate was 0.0 by construction and the criterion could never fire. It also compared that population rate against the DEV four-cue rate — two different sampling regimes.

### The remediation

- The leg-2 screen is now **recorded on every eligible candidate, not used to remove one**. The screen-failing candidates stay in the eligible population as the **measured exclusion population**.
- The baseline is the screen's exclusion rate **on the population it selects from** — the E1 parent population — as approved: **0.860406 (678/788 screen-failing)**.
- The VAL rate is measured on the screen-inclusive eligible pool: **0.873037 (667/764 screen-failing)**.
- Difference **0.0126**, within the existing 0.25 margin → V5 is **bounded**.
- The DEV four-cue rate is still computed and **reported**, but is no longer the bound.

V5 now measures the screen's exclusion behaviour on a population that genuinely contains screen-failing candidates, and compares it against the same screening process measured on its parent population. The distinction the owner asked to preserve is intact: **V5 evaluates the screen's exclusion behaviour; V1 evaluates P-6's predictive performance.**

### Split-document change

The `screen` block now carries: `criterion`, `population_size` (764), `excluded_count` (667), `surviving_count` (97), `exclusion_rate`, `baseline_exclusion_rate`, `difference_from_baseline`, `margin`, `bounded`, and a prose note on why the four-cue DEV rate is not the baseline. The 667 screen-failing candidates are carried in `val.excluded_by_screen` so the measurement is auditable.

---

## 4. F-4 — V2 specification correction (MODERATE)

### The defect

The expected-FAIL class is **defined by P-6 itself**, so "0 of the expected-fail cues predicted as acquirable" was a tautology. The *implementation* was already sound — it counted observed false positives — but the specification text and the field name (`V2_false_negatives_on_expected_fail`) described a circular check.

### The remediation

- V2 is now **stated and evaluated over observed outcomes only**: zero cues that actually failed to acquire may be predicted acquirable. It no longer depends on the expected-class labelling being correct.
- The field is renamed `V2_observed_false_positives`; the old name is gone and a test asserts its absence.
- The expected-class partition itself remains what it always was — **P-6's own prediction**, not an independent establishment of acquisition outcomes. The split records this explicitly (`expected_class_rule`: "P-6 >= 56 (DEV-fitted, transferred unchanged)").

---

## 5. F-5 — the 94-body unnamed aggregate (MODERATE)

### The defect

One of the 98 VAL candidates had an **empty type name** and 94 bodies. It is the pooling artefact of every cholinergic body carrying no type annotation — not a neuron type, with no type identity, no homogeneous structure, and no defined candidate definition. Its in-degree was 2574 (a pool-wide sum, not a type-level quantity), making it the extreme P-6 outlier, and it was classified SUCCEED. Driving 94 bodies as one cue is a different stimulus configuration from every characterised cue (max legitimate body count: 7).

### The remediation

The unnamed aggregate is **removed from the candidate population** and **classified separately** in the split's new `excluded_population.unnamed_aggregate` block, with its 94 body IDs, the classification `POOLING ARTEFACT -- NOT A NEURON TYPE`, and the scientific reason. The exclusion is auditable, not silent. Consequence: the maximum cue body count falls from 94 to 7.

---

## 6. Revised package

Regenerated from the frozen snapshot. **The previous hashes are not carried forward.**

| Item | Value |
|---|---|
| VAL candidates (executed) | **97** |
| Expected SUCCEED / FAIL (P-6 ≥ 56) | **65 / 32** |
| VAL seed slots | **388** (97 × 4) |
| DEV seed slots | 32 (8 cells × 4) |
| Maximum cue body count | **7** (was 94) |
| E1 named population | 788 |
| Eligible population (pre-screen) | 764 |
| Screen-excluded (measured population) | 667 |
| Screen exclusion rate (VAL) | 0.873037 |
| Screen baseline (E1 parent) | 0.860406 |
| V5 bounded | **True** |
| Seed collisions | **0** (whole expanded space) |
| Fitting predictor | **P-6**, threshold 56 — unchanged |
| Unfittable on DEV | P-1…P-5, P-7, P-8 (7, as before) |

### Hashes

| Artefact | LF-normalised sha256 |
|---|---|
| `G2_G3_SPLIT.json` | `d5324894d3c0eac812ad9b91fe4d9ffab05653353cc7969edab553aa802e5aa9` |
| `G2_G3_SEED_MANIFEST.json` | `1d3c1e7c10811eb0baa9c294abc17ee670b9eaa2c626f43a68e6b61494b90609` |

(These are the hashes the generator prints. `core.autocrlf=true` means the committed git blobs are LF, so the printed hash is the committed hash. The on-disk working-copy bytes are CRLF; the byte-identical-regeneration test normalises line endings. This is pre-existing behaviour, unchanged by the remediation.)

---

## 7. Changed files

| File | Change |
|---|---|
| `scripts/ica_g2_g3_spec.py` | V1 redesign (constants, `mcnemar_exact_p`, `paired_discordance`, `g3_verdict` rewrite), V2 field rename, V5 baseline parameter |
| `scripts/ica_g2_g3_analysis.py` | paired predictions + trivial-baseline scores passed to the verdict; V5 baseline parameter; V1 criterion summary in the output |
| `scripts/ica_g2_g3_package.py` | unnamed aggregate separated out; screen recorded not applied; eligible-before-screen population; screen baseline computed; executed set defined; split document extended |
| `scripts/ica_g2_harness.py` | VAL candidate namespace, candidate table loader, `build_val_cell_list()` |
| `tests/test_ica_g2_g3_protocol.py` | 109 tests (was 96): V1/V2/V5 rewrites, executability tests, package-population tests, mutation-resistant assertions |
| `results/ica_g2_g3/G2_G3_SPLIT.json` | regenerated |
| `results/ica_g2_g3/G2_G3_SEED_MANIFEST.json` | regenerated |

**Branch:** `feature/ica-g2-g3-remediation` (unchanged from the review). **Commit:** `7231c28` (the commit carrying these changes).

---

## 8. Test results

**109 passed, 0 failed** (`uv run pytest tests/test_ica_g2_g3_protocol.py -q`).
**315 passed, 0 failed** across the whole Icarus repository (`uv run pytest -q`).

### Mutation testing — the regression tests are proven non-vacuous

Each fix was reverted in a scratch copy and the suite re-run. A test that passes on the mutant does not pin the fix.

| Mutation | Result |
|---|---|
| **M1** — revert V1 to the absolute count of 3 + restore the unconditional `CRITERION-TOO-WEAK` branch | **CAUGHT** — 5 G3 tests fail, including `test_g3_perfect_transfer_is_not_criterion_too_weak` (the exact Gate 2 defect) |
| **M2** — revert the V5 baseline to the DEV four-cue rate | **CAUGHT** — `test_g3_v5_uses_the_screen_baseline_not_the_dev_rate` fails. The test was **written after** the first M2 attempt showed it was not caught: the existing V5 tests did not distinguish the two baselines, because the frozen package's rates (0.8730 against either 0.8604 or 0.5) only separate the two bounds at the margin. The added test pins the contrast explicitly. |
| **M3** — readmit the unnamed aggregate into the candidate population, then regenerate the split | **CAUGHT** — 5 tests fail: `test_package_val_candidate_count_matches_the_approved_population`, `test_package_omits_the_unnamed_aggregate_and_records_it_separately`, `test_package_screen_exclusion_is_measured_not_zero_by_construction`, `test_harness_can_execute_every_package_val_candidate`, `test_package_seed_manifest_val_slots_match_the_executed_population` |
| **M4** — make the harness refuse to resolve VAL candidates again | **CAUGHT** — `test_harness_can_execute_every_package_val_candidate` fails (plus the byte-identical-regeneration test) |

**Every fix is pinned by at least one test that fails when the fix is reverted.** A test that passes on the mutant does not pin the fix.

### 8.1 Full-suite regression check

`uv run pytest -q` over the whole Icarus repository: **315 passed, 0 failed** (1 pre-existing scipy `SparseEfficiencyWarning` in `tests/test_lif.py`, unrelated to this work).

### 8.2 A note on the M2 first attempt

The first M2 run reported "not caught" — and that was correct and worth acting on. The existing V5 tests asserted the *presence* of the baseline parameter and that the DEV rate is reported, but none of them exercised a case where the two baselines give **different** verdicts. The test was added specifically for that contrast and now fails on the mutant. A mutation run that passes is a finding about the test suite, not a pass.

### 8.3 Mutation-run artefact

Early mutation runs also failed six adapter tests with `ModuleNotFoundError: No module named 'fly'`. That was a **copy artefact** — the scratch mutant tree did not include the `fly/` package — not a signal about the mutation. The copy now includes `fly/`; the adapter tests pass and the mutation signal is clean. `results/phase4` and `results/phase6` are deliberately not copied (the G2/G3 suite does not read them, and their deep checkpoint trees exceed the Windows path limit).

---

## 9. Preserved state

- **Scientific expectation:** unchanged. Correctly calculated leg-2 accessibility is still not expected to be a reliable learnability predictor, and P-6's non-transfer remains a legitimate outcome.
- **One predictor, honestly reported:** P-6 (in_degree ≥ 56) is the only fitted predictor. The other seven are *unfittable on DEV* — not "tested and unsuccessful" — and the split records this in `dev.separability`.
- **Outcome isolation:** the generator never reads an outcome; candidate selection is a pure function of the frozen snapshot and the historical record.
- **Seed independence:** 420 unique bases (32 DEV + 388 VAL), index × stride formula, zero expanded-space overlaps, zero overlaps with prior seed spaces, all harness offsets ≤ +999. Re-verified on the regenerated manifest.
- **Protected repositories and evidence:** `main`, `fly/`, and closed historical evidence are untouched. The only modified paths are the seven listed in §7.
- **No execution, no seeds consumed, no freeze, no authorization.**

## 10. Remaining limitations and open items

1. **RL-5 (raw-artefact cross-check) and RL-6 (limits-of-predictability characterisation)** remain open, as agreed. Their closure requirements are precise and independently verifiable, and they must close before a final experimental verdict is accepted as complete.
2. **V2 is now strict at n = 97.** Zero observed false positives across 97 cues is a demanding requirement. It is retained as specified — the owner's constraint on false positives is preregistered and deliberate — but the reviewer should note that it makes `PREDICTIVE` harder to reach than V1 alone.
3. **The minimum effect size is a design judgement**, not a derived constant. It is justified from three independent anchors and fixed pre-outcome, but a reviewer may wish to scrutinise the 0.10 figure specifically.
4. **Line endings.** The working-copy bytes are CRLF, the committed blobs LF. Pre-existing; noted so a hash check is performed against the right representation.

## 11. What was not done

No seeds consumed, no cells executed, no package frozen, no authorization record created, no changes to `main`, `fly/`, or closed historical evidence. The package has been regenerated and is presented for the new independent review — it is not frozen.

## 12. Independent review conditions (discharged 2026-11-18)

An independent read-only review of `7231c28` returned **READY SUBJECT TO SPECIFIED CONDITIONS**: all five findings verified fixed, the package artefacts sound, no material defect. Two conditions were raised, both in the verdict-reporting logic. Both are now discharged.

### CONDITION-1 — `CRITERION-TOO-WEAK` was unreachable (a regression this remediation introduced)

The reviewer found that the F-1 rewrite removed every assignment of `CRITERION-TOO-WEAK`: under the new V1 the null predictor's improvement over itself is exactly 0, so the literal trigger ("the null predictor satisfies V1") is arithmetically dead. The report's claim that the class remained "reachable where genuinely applicable" was false, and the test asserting it was a **vacuous disjunction** that could not fail on the property its name claimed.

**Discharged.** The class is restored with its semantic trigger — the criterion is **untestable** when the best trivial predictor is so strong that no predictor could reach `V1_MIN_ACCURACY_GAIN`:

```
max_attainable_gain = 1 - max(observed_acquired, observed_not_acquired) / n
criterion_untestable = max_attainable_gain < V1_MIN_ACCURACY_GAIN
```

At n=97 the untestable band is observed-acquired ∈ [0, 9] ∪ [88, 97]. Inside it the protocol now reports `CRITERION-TOO-WEAK` ("the criterion could not be evaluated") instead of `NOT-PREDICTIVE (BOUNDED)` — which would have published a first-class scientific negative, obliging a full limits-of-predictability characterisation, for a criterion that was never testable.

The test was rewritten to assert the class is **actually emittable** (not a disjunction), plus the band boundaries (9 acquired → untestable; 10 acquired → testable). Mutation-tested: reverting the branch is caught by 2 tests.

The verdict precedence keeps the frozen order (analysis plan §3.4): class-coverage gates first, then `CRITERION-TOO-WEAK`, then the rest. `CRITERION-TOO-WEAK` sits **before** the observed-class gate because it is the more precise diagnosis.

### CONDITION-2 — the V5 margin was carried over unre-derived

The reviewer found that the 0.25 margin was frozen against the OLD baseline (the DEV four-cue rate, 0.50, bound 0.75). Carried onto the population-consistent baseline (0.860406) it produced a bound of **1.110406 — above 1.0** — so V5 was satisfied by every possible rate and `BOUNDED-BY-SCREEN` was dead code. The reviewer confirmed the baseline change itself was correct; the margin was the defect.

**Discharged.** The margin is re-derived to **0.10**, the largest round multiple of 0.01 that keeps the bound below 1.0 (0.860406 + 0.10 = 0.960406 < 1.0). The widest tolerance that still leaves the check live also minimises false `BOUNDED-BY-SCREEN` verdicts. The observed difference on the frozen package is 0.012631 — roughly eight times inside the margin — so the criterion is bounded by a wide, not a narrow, margin. A test now asserts the bound is below 1.0. Mutation-tested: restoring 0.25 is caught by 2 tests.

The split records the margin, so the package was **regenerated**: the split's hash changed (`d5324894…` → `614d978a…`); the seed manifest is **byte-identical** (`1d3c1e7c…`), because the margin does not enter it.

### Also adopted from the review's advisory findings

- **The observed-class gate** (`V1_MIN_OBSERVED_PER_CLASS = 2`) was dead code: the class-presence gate still used P-6's predicted partition, so an all-ACQUIRED outcome could be reported as a covered expected-fail class. It is now wired: the gate fires on the **observed** balance, independent of the predictor under test.
- The report's stale "424 unique bases" figure is corrected to **420** (32 DEV + 388 VAL).
- The report's verdict table now lists all **five** verdict classes and names `BOUNDED-BY-SCREEN` explicitly, so an unreachable class cannot escape notice again.

### Not adopted (recorded, not silently changed)

The reviewer's advisory finding that the split enumerates only 15 of the 24 E3/E4 exclusions was **not** actioned: it changes the package artefact and would require a fresh package review for a non-material bookkeeping improvement. It is recorded here as a known limitation.

### Revised hashes

| Artefact | LF-normalised sha256 |
|---|---|
| `G2_G3_SPLIT.json` | `614d978a045d91249691ae676fc657d280d0e016dd6b4e46bcee7bcc0fb0acd3` |
| `G2_G3_SEED_MANIFEST.json` | `1d3c1e7c10811eb0baa9c294abc17ee670b9eaa2c626f43a68e6b61494b90609` (unchanged) |
