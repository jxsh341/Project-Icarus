
# Mutation ledger -- G2/G3 package

Every mutation below was applied to a scratch COPY of the tree and the full
protocol test file was run against it. A mutant that SURVIVES would mean the
suite cannot detect the defect it is meant to prevent.

| # | Mutant | Reverts | Caught by | Result |
|---|---|---|---|---|
| 1 | `v1_absolute_count` | V1's absolute-count criterion -> the pre-redesign form | `test_g3_predictive_verdict`, `test_g3_perfect_transfer_is_not_criterion_too_weak`, `test_g3_coin_flip_is_not_predictive`, `test_g3_significance_alone_does_not_establish_usefulness`, `test_g3_criterion_too_weak_does_not_fire_at_the_frozen_n`, `test_g3_untestable_band_boundaries` (6 failed, 106 passed) | **CAUGHT** |
| 2 | `v5_dev_baseline` | V5's population-consistent baseline -> DEV's 0.5 | `test_g3_v5_uses_the_screen_baseline_not_the_dev_rate` (1 failed, 111 passed) | **CAUGHT** |
| 3 | `aggregate_readmitted` | the 94-body aggregate removed from the package | `test_package_split_is_byte_identical_on_regeneration` (1 failed, 111 passed) | **CAUGHT** |
| 4 | `harness_not_executable` | the harness's VAL-executability | `test_harness_can_execute_every_package_val_candidate` (1 failed, 111 passed) | **CAUGHT** |
| 5 | `drop_criterion_too_weak` | the semantic CRITERION-TOO-WEAK trigger removed | `test_g3_criterion_too_weak_is_reachable_and_not_vacuous`, `test_g3_untestable_band_boundaries` (2 failed, 110 passed) | **CAUGHT** |
| 6 | `v5_old_margin` | V5's margin -> the carried-over 0.25 | `test_g3_v5_baseline_is_the_screen_parent_population`, `test_package_split_is_byte_identical_on_regeneration` (2 failed, 110 passed) | **CAUGHT** |
| 7 | `measurement_isolation_disarmed` | the measured substrate is left ARMED during its own measurement probes | `test_the_MEASURED_substrate_is_disarmed_before_any_probe` (2 failed, 113 passed) | **CAUGHT** |
| 8 | `measurement_isolation_check_dropped` | the within-rep weight-hash fingerprint is no longer enforced | `test_a_rep_whose_STATE_CHANGED_during_measurement_is_INVALID` (2 failed, 113 passed) | **CAUGHT** |
| 3 | `aggregate_readmitted` **(re-run 2026-11-20)** | the unnamed aggregate is readmitted as a pseudo-type | `test_package_split_is_byte_identical_on_regeneration` (1 failed, 114 passed) on a FAITHFUL tree; the control on the same tree passes 115/115 | **CAUGHT — confirmed** |
| — | *control: no mutation* | *the scratch copy itself* | `test_package_split_is_byte_identical_on_regeneration` (1 failed, 114 passed) on a NON-faithful copy | **ARTEFACT — see correction 3** |

**8 of 8 caught. 0 survived.**

> **CORRECTION (2026-11-20, later the same day).** Mutants 7 and 8 were
> added with a remediation that was, at the time, described as fixing a
> *contamination defect*: that the measurement probe could change the
> state it measured. **That description was wrong and is withdrawn.** The
> probe cannot change the matrix -- `step()` applies no plasticity
> (`fly/api.py:399`, "Pure simulation step (no plasticity, regardless of
> learning state)"), and a direct experiment on the real substrate shows
> the weight hash is bit-identical across armed probes with 0 pending
> rule updates. The G2 path was CLEAN on measurement isolation.
>
> The two changes (disarm after the acquisition; enforce within-rep trail
> constancy) are kept as **HARDENING**: they make the isolation explicit
> rather than dependent on `step()` staying plasticity-free, and they make
> a future regression DETECTED rather than silent. The mutants still
> test what the tests claim to test -- each is caught by the test that
> pins the property -- so the ledger's evidence stands; only the
> justification for the change was wrong. Mutants 7 and 8 were added with the measurement-isolation remediation (Amendment A2, 2026-11-20).

## Two methodological corrections found while assembling this ledger

1. **The first four runs were CONTAMINATED and have been re-run.** The scratch
   builder did not copy `fly/`, so the mutant tree raised
   `ModuleNotFoundError: No module named 'fly'` in six places. Those failures
   were *copy artefacts, not signal*: a mutant could have been reported CAUGHT
   when the real assertion never ran. The builder now copies `fly/`, and all
   four were re-run clean. The difference is visible in the result: `v5_dev_baseline`
   originally failed **6** tests (six import errors plus noise) and fails **1**
   precise test clean -- `test_g3_v5_uses_the_screen_baseline_not_the_dev_rate`,
   which is the test that actually pins the defect.

2. **A mutation must be caught by the test that PINS THE DEFECT, not merely by
   any failing test.** Mutants 2, 3 and 4 each fail exactly one test, and each
   of those tests names the property at issue. That is the evidence that the
   suite is sensitive to the specific defect rather than incidentally noisy.

3. **A control run is now part of the method, and it corrects one earlier
   attribution — which, re-run properly, turns out to have been RIGHT.** The scratch copy is not a faithful tree: the package build
   scans `results/` recursively for MEASUREMENT artefacts, and the scratch
   copy carries only `results/ica_g2_g3`, so the regenerated split differs
   from the stored one and `test_package_split_is_byte_identical_on_regeneration`
   **fails in every scratch copy, with or without a mutation**. A control run
   (no mutation) was therefore added to the method: it fails exactly that one
   test (1 failed, 114 passed). Every mutant's signal is the DIFFERENCE from
   the control. This means mutant 6's second listed catcher,
   `test_package_split_is_byte_identical_on_regeneration`, was the artefact and
   not evidence -- its genuine catcher is
   `test_g3_v5_baseline_is_the_screen_parent_population`. Mutant 3's listed
   catcher is the same test, so it was re-run against a faithful tree.
   **It was CAUGHT:** with the scratch tree's `results/` and `data/`
   JUNCTIONED to the originals (so the package build regenerates
   exactly the split that is on disk, with no 3 GB copy), the control
   passes **115/115** and mutant 3 fails exactly
   `test_package_split_is_byte_identical_on_regeneration` (1 failed,
   114 passed). The attribution was correct; the METHOD was what could
   not distinguish it from the artefact. The method is now: a faithful
   tree (junctions, not copies) **and** a control run, and every
   mutant's evidence is the difference from the control. Mutants 7 and 8 each fail their own
   defect-pinning test in addition to the artefact, which is what makes them
   signal.

Mutants 5 and 6 cover the two defects the independent review found in the
remediation itself -- the unreachable CRITERION-TOO-WEAK class and the
carried-over V5 margin. Mutant 5's failure is an exact-verdict assertion
(`AssertionError: [..., 'the best trivial predictor leaves less than the
prespecified minimum attainable improvement, so the criterion cannot be
evaluated on this outcome balance']`), not a disjunction that could pass on
either branch.

## Reproduction

```
cd <scratch>
uv run python build_mutant.py <mutant-name>
cd mutant && uv run pytest tests/test_ica_g2_g3_protocol.py -q --tb=line
```

The builder copies `scripts`, `tests`, `fly`, the needed `data/processed`
subtrees and `results/ica_g2_g3`, then applies the named mutation. It
deliberately does not copy `results/phase4` or `results/phase6` (Windows
MAX_PATH limits on the deep `ckpt_r0/weights_trial_*.npz` trees); the G2/G3
suite does not read them.
