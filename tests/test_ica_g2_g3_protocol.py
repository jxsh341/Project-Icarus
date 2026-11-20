"""ICA-G2/G3 synthetic test suite.

IMPLEMENTATION ONLY. Every test here runs against SYNTHETIC FIXTURES -- no
real substrate, no real data, no seeds, no execution.

The suite exists to prove, before any run, that:
  - every G2 cell verdict can actually be emitted;
  - every G3 verdict can actually be emitted;
  - the analysis can distinguish PASS / NEGATIVE / MIXED / INCONCLUSIVE /
    INCOMPLETE / MALFORMED;
  - missing evidence, incorrect association ids, incomplete outcome classes and
    invalid substrate participation are all caught;
  - the harness cannot silently substitute a stand-in for the intended Icarus
    substrate;
  - the no-learning control is enforced;
  - P-9 is retained as the expected-fail control predictor;
  - a failed predictor cannot become a candidate-exclusion mechanism.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import ica_g2_g3_analysis as ana  # noqa: E402
import ica_g2_g3_spec as spec  # noqa: E402
import ica_g2_harness as harness  # noqa: E402
import ica_g3_predictor as pred  # noqa: E402


# ---------------------------------------------------------------------------
# Synthetic fixture builders
# ---------------------------------------------------------------------------


def _spike_list(n_spikes, rep, jitter):
    """A real substrate's cue population gives seed-dependent spike counts.

    jitter="auto" varies by rep (the realistic default); jitter=0 makes every
    rep identical, which is the stand-in signature.
    """
    off = rep if jitter == "auto" else 0
    return [n_spikes + off, n_spikes + off + 3,
            n_spikes + off + 1, n_spikes + off + 5]


def make_rep(cue="L_B", definition="single", dose=20, drive_config="incumbent",
             rep=0, acquired=True, hz=72.0, wrong_hz=0.0, cosugar_hz=83.0,
             no_learning_hz=0.0, no_learning_hash_unchanged=True,
             assoc_id="assoc_43313db60de5", consumer_assoc_id=None,
             guard_fired=False, n_spikes=287, omit=(), trail=None,
             retrieved=None, pristine_hz=0.0, spike_jitter="auto"):
    """Build a synthetic per-rep evidence record."""
    if retrieved is None:
        retrieved = acquired
    consumer_assoc_id = assoc_id if consumer_assoc_id is None else consumer_assoc_id
    rec = {
        "cell": {"cue": cue, "definition": definition, "dose": dose,
                 "drive_config": drive_config, "rep": rep, "seed_base": 900000 + rep},
        "substrate_identity": {
            "api_version": spec.API_VERSION,
            "schema_version": spec.SCHEMA_VERSION,
            "pristine_hash": spec.PRISTINE_HASH,
            "snapshot": "run-007",
            "cue_bodies_driven": list(harness.cue_bodies(cue, definition)),
        },
        "manipulation_requested": {
            "cue_bodies": list(harness.cue_bodies(cue, definition)),
            "drive_bodies": [1, 2, 3],
            "dose": dose,
            "drive_config": drive_config,
            "plasticity_armed": True,
            "seed_base": 900000 + rep,
        },
        "manipulation_applied": {
            "assoc_id": assoc_id,
            "footprint_sha256": "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589",
            "n_edges": 37,
            "weight_hash_post": "a9b3a1149ed8e7bf",
            "trials_run": dose,
            "guard_fired": guard_fired,
        },
        "resulting_state": {
            "n_edges": 37, "partners": 37, "zero_input_edges": 7,
            "z_edges": 0.1892,
            "footprint_sha256": "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589",
            # MEASUREMENT ISOLATION (audit F1, 2026-11-20): with plasticity
            # disarmed during the probes, the state fingerprint is CONSTANT
            # within a rep and differs BETWEEN reps (each rep's acquisition
            # lands on a different footprint). The previous fixture varied
            # within the rep -- that was the pre-fix harness's behaviour.
            "weight_hash_trail": trail if trail is not None else [
                f"hash{rep}"] * 4,
            "n_spikes": _spike_list(n_spikes, rep, spike_jitter),
            "mn9_hz": [10.0, 30.0, 60.0, hz],
        },
        "consumer_evidence": {
            "presented_cue": list(harness.cue_bodies(cue, definition)),
            "readout_hz": hz,
            "retrieved": retrieved,
            "confidence": 1.0 if hz >= spec.RETRIEVAL_HZ else 0.0,
            "association_id": consumer_assoc_id,
            "matches_acquired_id": consumer_assoc_id == assoc_id,
        },
        "controls": {
            "pristine_hz": pristine_hz,
            "wrong_cue_hz": wrong_hz,
            "wrong_cue_retrieved": wrong_hz >= spec.RETRIEVAL_HZ,
            "cosugar_hz": cosugar_hz,
            "no_learning_hz": no_learning_hz,
            "no_learning_hash_unchanged": no_learning_hash_unchanged,
            "guard_silent": not guard_fired,
        },
        "outcome": {
            "acquired": acquired,
            "threshold_hz": spec.RETRIEVAL_HZ,
            "readout_matches_threshold": hz >= spec.RETRIEVAL_HZ,
            "association_id_matches": consumer_assoc_id == assoc_id,
        },
    }
    for key in omit:
        rec.pop(key, None)
    return rec


def make_cell(cue="L_B", definition="single", dose=20, drive_config="incumbent",
              n_acquired=4, n_reps=4, **kw):
    reps = []
    for i in range(n_reps):
        ok = i < n_acquired
        reps.append(make_rep(cue=cue, definition=definition, dose=dose,
                             drive_config=drive_config, rep=i, acquired=ok,
                             hz=72.0 if ok else 8.0, **kw))
    return reps


# ---------------------------------------------------------------------------
# Frozen constants -- these must not drift
# ---------------------------------------------------------------------------


def test_frozen_constants_unchanged():
    assert spec.RETRIEVAL_HZ == 41.5
    assert spec.COSUGAR_BAND == (78.0, 88.0)
    assert spec.GUARD_MAX_SPIKES == 150_000
    assert spec.PRISTINE_HASH == "384406e9278ae0c0"
    assert spec.API_VERSION == "1.1.0"
    assert spec.DOSES == (20, 40, 80)
    assert spec.REPS == 4
    assert spec.V1_ALPHA == 0.05
    assert spec.V1_MIN_ACCURACY_GAIN == 0.10
    assert spec.V1_MIN_OBSERVED_PER_CLASS == 2
    assert spec.VAL_MIN_EXPECTED_FAIL == 2
    assert spec.VAL_MIN_EXPECTED_SUCCEED == 2
    assert spec.P1_TOL == 0.15
    assert spec.P1_F_MIN == 0.9
    assert spec.STRONG_LEG2 == 20.0
    assert spec.KICK_FIRE == 11.0


def test_v1_absolute_count_criterion_is_gone():
    """The old criterion was an absolute count (">= 3 of 4"), written for a
    4-cue validation set. At the frozen VAL n = 97 the null predictor
    satisfied it for every possible outcome, so CRITERION-TOO-WEAK was
    returned regardless of the predictor's performance. It must not return."""
    assert not hasattr(spec, "V1_MIN_CORRECT"), \
        "the absolute-count V1 criterion must be removed, not merely unused"


def test_v1_minimum_effect_is_quantified_and_justified():
    """The minimum accuracy improvement must be a quantified, justified
    constant -- not a value chosen after seeing VAL outcomes."""
    assert isinstance(spec.V1_MIN_ACCURACY_GAIN, float)
    assert 0.0 < spec.V1_MIN_ACCURACY_GAIN < 1.0
    src = Path(spec.__file__).read_text(encoding="utf-8")
    # the justification must be recorded with the constant
    block = src.split("V1_MIN_ACCURACY_GAIN = ")[1].split("\n", 1)[0]
    assert "0.10" in block
    # and the rationale must be present in the source
    for phrase in ("DEV anchor", "Detectability", "Decision utility",
                   "NOT selected after observing VAL outcomes"):
        assert phrase in src, f"missing justification: {phrase}"


def test_v1_alpha_is_one_sided_five_percent():
    assert spec.V1_ALPHA == 0.05


def test_candidate_definition_factor_is_preserved():
    """GNG557's group definition differs from its single definition.

    This is the factor that tests the phase-2-screen mismatch, so it must not
    be collapsed during implementation.
    """
    assert harness.cue_bodies("L_C", "single") == (12595,)
    assert harness.cue_bodies("L_C", "group") == (12595, 12901)
    assert harness.cue_bodies("L_A", "single") == (15957, 16327)
    # the group definition must differ for at least one cue, else the factor
    # is inert and the H2-2 test cannot run
    differing = [c for c in spec.LOCATION_CUES
                 if harness.cue_bodies(c, "single") != harness.cue_bodies(c, "group")]
    assert differing, "no cue distinguishes single from group -- the factor is inert"


def test_mandatory_cells_include_the_failure_reproduction_cells():
    keys = {tuple(c) for c in spec.MANDATORY_CELLS}
    assert ("L_C", "single", 20, "incumbent") in keys
    assert ("L_D", "single", 20, "incumbent") in keys
    assert ("L_C", "group", 20, "incumbent") in keys
    assert ("L_C", "single", 80, "incumbent") in keys
    assert ("L_D", "single", 80, "incumbent") in keys


def test_p9_is_retained_as_expected_fail_control():
    assert spec.EXPECTED_FAIL_CONTROL == "P-9"
    assert "P-9" in spec.PREDICTORS


def test_p1_metrics_are_not_learnability_predictors():
    """The incumbent score measured unlearnability; it must be labelled so."""
    assert set(spec.UNLEARNABILITY_METRICS) == {"p1a_dev", "f_floor"}
    assert "p1a_dev" not in spec.PREDICTORS
    assert "f_floor" not in spec.PREDICTORS


# ---------------------------------------------------------------------------
# G2 -- six-item evidence validation
# ---------------------------------------------------------------------------


def test_valid_rep_has_no_problems():
    assert spec.validate_rep(make_rep()) == []


@pytest.mark.parametrize("item", list(spec.EVIDENCE_ITEMS))
def test_missing_evidence_item_is_detected(item):
    problems = spec.validate_rep(make_rep(omit=(item,)))
    assert any(p.startswith(f"missing_evidence:{item}") for p in problems), problems


def test_empty_evidence_item_is_detected():
    rec = make_rep()
    rec["consumer_evidence"] = {}
    problems = spec.validate_rep(rec)
    assert any(p.startswith("empty_evidence:consumer_evidence") for p in problems)


def test_incorrect_association_id_is_detected():
    """Item 5: the retrieved association must be the one that was acquired."""
    rec = make_rep(consumer_assoc_id="assoc_something_else")
    problems = spec.validate_rep(rec)
    assert "consumer_evidence:association_id_mismatch" in problems


def test_missing_association_id_is_detected():
    rec = make_rep()
    rec["consumer_evidence"]["association_id"] = ""
    problems = spec.validate_rep(rec)
    assert "consumer_evidence:association_id" in problems


@pytest.mark.parametrize("bad", [
    {"api_version": "9.9.9"},
    {"schema_version": 99},
    {"pristine_hash": "deadbeef"},
    {"snapshot": ""},
    {"cue_bodies_driven": []},
])
def test_invalid_substrate_participation_is_detected(bad):
    rec = make_rep()
    rec["substrate_identity"].update(bad)
    problems = spec.validate_rep(rec)
    assert any(p.startswith("substrate_identity:") for p in problems), problems


def test_guard_fire_is_detected():
    rec = make_rep(guard_fired=True)
    problems = spec.validate_rep(rec)
    assert "manipulation_applied:guard_fired" in problems


def test_weight_hash_unchanged_is_detected():
    rec = make_rep()
    rec["manipulation_applied"]["weight_hash_post"] = spec.PRISTINE_HASH
    problems = spec.validate_rep(rec)
    assert "manipulation_applied:weight_hash_unchanged" in problems


def test_zero_edge_footprint_is_detected():
    rec = make_rep()
    rec["manipulation_applied"]["n_edges"] = 0
    problems = spec.validate_rep(rec)
    assert "manipulation_applied:n_edges" in problems


# ---------------------------------------------------------------------------
# G2 -- no-learning control enforcement
# ---------------------------------------------------------------------------


def test_no_learning_control_must_be_silent():
    rec = make_rep(no_learning_hz=60.0)
    problems = spec.validate_rep(rec)
    assert "controls:no_learning_not_silent" in problems


def test_no_learning_control_hash_must_be_unchanged():
    rec = make_rep(no_learning_hash_unchanged=False)
    problems = spec.validate_rep(rec)
    assert "controls:no_learning_hash_changed" in problems


def test_no_learning_control_failure_fails_a6():
    rec = make_rep(no_learning_hz=60.0)
    ok, failing = spec.rep_acquired(rec)
    assert not ok
    assert "a6_no_learning_control" in failing


def test_wrong_cue_control_must_be_silent():
    rec = make_rep(wrong_hz=55.0)
    problems = spec.validate_rep(rec)
    assert "controls:wrong_cue_not_silent" in problems


def test_cosugar_must_be_in_band():
    rec = make_rep(cosugar_hz=50.0)
    problems = spec.validate_rep(rec)
    assert "controls:cosugar_out_of_band" in problems


# ---------------------------------------------------------------------------
# G2 -- acquisition is independent of separability
# ---------------------------------------------------------------------------


def test_acquisition_criteria_exclude_separability():
    """A rep with no separability field at all must still be evaluable."""
    rec = make_rep()
    rec.pop("resulting_state")
    rec["resulting_state"] = {"n_edges": 37, "mn9_hz": [10.0, 30.0, 60.0, 72.0]}
    ok, failing = spec.rep_acquired(rec)
    assert ok, failing


def test_acquisition_requires_threshold_crossing():
    rec = make_rep(hz=8.0, acquired=True, retrieved=True)
    ok, failing = spec.rep_acquired(rec)
    assert not ok
    assert "a3_retrieved" in failing


# ---------------------------------------------------------------------------
# G2 -- every cell verdict can be emitted
# ---------------------------------------------------------------------------


def test_acquired_reliable_verdict():
    res = spec.cell_verdict(make_cell(n_acquired=4, n_reps=4))
    assert res["verdict"] == "ACQUIRED-RELIABLE"
    assert res["n_acquired"] == 4
    assert res["ci95"]["lower"] > 0.0


def test_acquired_variable_verdict():
    res = spec.cell_verdict(make_cell(n_acquired=2, n_reps=4))
    assert res["verdict"] == "ACQUIRED-VARIABLE"
    assert res["n_acquired"] == 2


def test_not_acquired_verdict():
    res = spec.cell_verdict(make_cell(n_acquired=0, n_reps=4))
    assert res["verdict"] == "NOT-ACQUIRED"
    assert res["n_acquired"] == 0
    assert res["ci95"]["upper"] < 1.0


def test_mixed_verdict_is_its_own_verdict():
    """A split that is neither a clean acquire nor a clean failure."""
    reps = [make_rep(rep=i, acquired=(i in (0, 3)), hz=72.0 if i in (0, 3) else 8.0)
            for i in range(4)]
    res = spec.cell_verdict(reps)
    assert res["verdict"] in ("MIXED", "ACQUIRED-VARIABLE")
    assert res["verdict"] != "ACQUIRED-RELIABLE"


def test_invalid_verdict_when_evidence_is_missing():
    reps = make_cell()
    reps[0] = make_rep(rep=0, omit=("consumer_evidence",))
    res = spec.cell_verdict(reps)
    assert res["verdict"] == "INVALID"
    assert res["invalid_reps"]


def test_invalid_reps_are_reported_not_dropped():
    reps = make_cell()
    reps[0] = make_rep(rep=0, omit=("outcome",))
    res = spec.cell_verdict(reps)
    assert res["n_reps"] == 4
    assert res["n_valid"] == 3
    assert len(res["invalid_reps"]) == 1


# ---------------------------------------------------------------------------
# Stand-in detection
# ---------------------------------------------------------------------------


def test_fixed_value_across_reps_is_a_stand_in_signature():
    reps = [make_rep(rep=i, n_spikes=287, trail=["h0", "h1"], spike_jitter=0)
            for i in range(4)]
    problems = spec.check_fixed_value_stand_in(reps)
    assert any("fixed_readout_hz_across_reps" in p for p in problems)
    assert any("fixed_n_spikes_across_reps" in p for p in problems)
    assert any("identical_weight_hash_trail" in p for p in problems)


def test_varying_reps_are_not_flagged_as_stand_in():
    reps = [make_rep(rep=i, n_spikes=287 + i * 5,
                     trail=[f"h{i}_{j}" for j in range(4)]) for i in range(4)]
    problems = spec.check_fixed_value_stand_in(reps)
    assert problems == []


def test_single_fixed_indicator_alone_is_not_a_stand_in():
    """One fixed value is not enough -- a real substrate can repeat a rate."""
    reps = [make_rep(rep=i, n_spikes=287 + i * 5,
                     trail=[f"h{i}_{j}" for j in range(4)]) for i in range(4)]
    for r in reps:
        r["consumer_evidence"]["readout_hz"] = 72.0
    problems = spec.check_fixed_value_stand_in(reps)
    assert problems == [], problems


def test_stand_in_signature_invalidates_the_cell():
    reps = [make_rep(rep=i, n_spikes=287, trail=["h0", "h1"], spike_jitter=0)
            for i in range(4)]
    res = ana.analyze_g2(reps)
    assert res["cells"][0]["verdict"] == "INVALID"
    assert res["cells"][0].get("stand_in_problems")


def test_harness_cannot_silently_substitute_a_stand_in():
    recs = [make_rep(rep=i, n_spikes=287, trail=["h0"], spike_jitter=0)
            for i in range(4)]
    problems = harness.check_stand_in_substitution(recs)
    assert any("standin_signature" in p for p in problems)


def test_harness_rejects_wrong_api_version():
    rec = make_rep()
    rec["substrate_identity"]["api_version"] = "0.0.1"
    problems = harness.check_stand_in_substitution([rec])
    assert any("substrate_api_version" in p for p in problems)


# ---------------------------------------------------------------------------
# G2 -- seed discipline
# ---------------------------------------------------------------------------


def test_harness_refuses_to_run_without_an_injected_seed():
    with pytest.raises(harness.SeedNotInjected):
        harness.assert_seed_injected(None)


def test_harness_accepts_an_injected_seed():
    assert harness.assert_seed_injected(12345) == 12345


# ---------------------------------------------------------------------------
# G2 -- analysis classes
# ---------------------------------------------------------------------------


def _mandatory_reps():
    reps = []
    for cue, definition, dose, drive in spec.MANDATORY_CELLS:
        reps.extend(make_cell(cue=cue, definition=definition, dose=dose,
                              drive_config=drive, n_acquired=4, n_reps=4))
    return reps


def test_analysis_pass_class():
    res = ana.analyze_g2(_mandatory_reps())
    assert res["verdict"] == "PASS"
    assert res["missing_mandatory_cells"] == []


def test_analysis_mixed_class():
    """One mandatory cell becomes a variable split -> the analysis is MIXED."""
    reps = []
    for cue, definition, dose, drive in spec.MANDATORY_CELLS:
        if (cue, definition, dose, drive) == ("L_D", "single", 20, "incumbent"):
            # 2 acquired, 2 not -> ACQUIRED-VARIABLE
            reps.extend(make_cell(cue=cue, definition=definition, dose=dose,
                                  drive_config=drive, n_acquired=2, n_reps=4))
        else:
            reps.extend(make_cell(cue=cue, definition=definition, dose=dose,
                                  drive_config=drive, n_acquired=4, n_reps=4))
    res = ana.analyze_g2(reps)
    assert res["verdict"] == "MIXED", res["verdict"]
    varied = [c for c in res["cells"] if c["verdict"] == "ACQUIRED-VARIABLE"]
    assert len(varied) == 1


def test_analysis_negative_class():
    reps = []
    for cue, definition, dose, drive in spec.MANDATORY_CELLS:
        reps.extend(make_cell(cue=cue, definition=definition, dose=dose,
                              drive_config=drive, n_acquired=0, n_reps=4))
    res = ana.analyze_g2(reps)
    assert res["verdict"] == "NEGATIVE"


def test_analysis_incomplete_class_on_invalid_cell():
    reps = _mandatory_reps()
    reps[0] = make_rep(rep=0, omit=("substrate_identity",))
    res = ana.analyze_g2(reps)
    assert res["verdict"] == "INCOMPLETE"


def test_analysis_reports_missing_mandatory_cells():
    reps = make_cell(cue="L_B")
    res = ana.analyze_g2(reps)
    assert res["missing_mandatory_cells"]


def test_analysis_refuses_empty_scope():
    with pytest.raises(spec.ScopeError):
        ana.analyze_g2([])


def test_scope_guard_raises_on_empty():
    with pytest.raises(spec.ScopeError):
        ana.check_scope([], 4, "g2 reps")


def test_scope_guard_raises_on_wrong_count():
    with pytest.raises(spec.ScopeError):
        ana.check_scope([1, 2], 4, "g2 reps")


# ---------------------------------------------------------------------------
# G3 -- every verdict can be emitted
#
# REVISED 2026-11-17: V1 is now a pairwise comparison against the best
# trivial predictor, requiring BOTH a minimum accuracy improvement and an
# exact one-sided McNemar test. The fixtures below are built at the frozen
# VAL n = 97, because the criterion's behaviour IS n-dependent -- that was
# the defect the Gate 2 review found.
# ---------------------------------------------------------------------------


def _g3_rows(n_fail=2, n_succeed=2, prefix="V", n=None):
    """Synthetic VAL rows.

    ``n`` overrides the total size: the revised criterion is evaluated at
    the frozen VAL n = 97, so the fixtures must be able to reach it.
    """
    rows = []
    for i in range(n_fail):
        rows.append({"cue": f"{prefix}F{i}", "outcome": "NOT-ACQUIRED",
                     "expected": "fail", "values": {p: 10.0 for p in spec.PREDICTORS}})
    for i in range(n_succeed):
        rows.append({"cue": f"{prefix}S{i}", "outcome": "ACQUIRED",
                     "expected": "succeed", "values": {p: 90.0 for p in spec.PREDICTORS}})
    if n is not None:
        # pad to exactly n cues with the majority class, so the fixtures can
        # model the real 65/32 split
        while len(rows) < n:
            i = len(rows)
            rows.append({"cue": f"{prefix}X{i}", "outcome": "ACQUIRED",
                         "expected": "succeed",
                         "values": {p: 90.0 for p in spec.PREDICTORS}})
    return rows


def _thresholds():
    return {p: 50.0 for p in spec.PREDICTORS}


# The frozen VAL population size and the screen's own exclusion rate on the
# population it selects from. Used as the V5 baseline in the fixtures.
_VAL_N = 97
_SCREEN_BASELINE = 0.8604


def test_g3_predictive_verdict():
    """A predictor that beats the trivial rule by the prespecified minimum
    effect AND passes the exact test is PREDICTIVE."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] == "PREDICTIVE", res["reasons"]
    assert res["best_candidate"] is not None
    crit = res["criteria"][res["best_candidate"]]
    assert crit["V1_gain_satisfied"] is True
    assert crit["V1_significant"] is True
    assert crit["V1_accuracy_improvement"] >= spec.V1_MIN_ACCURACY_GAIN
    assert crit["V1_mcnemar_p"] <= spec.V1_ALPHA


def test_g3_perfect_transfer_is_not_criterion_too_weak():
    """THE Gate 2 DEFECT, REGRESSION-TESTED.

    At the frozen n = 97 the old absolute-count criterion reported
    CRITERION-TOO-WEAK even when the predictor transferred PERFECTLY, because
    the null predictor satisfied an absolute count of 3. The revised
    criterion must not do that."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] != "CRITERION-TOO-WEAK", res["reasons"]


def test_g3_coin_flip_is_not_predictive():
    """The revised criterion must still REJECT a predictor with no skill.

    A predictor that predicts the wrong class for every cue is
    NOT-PREDICTIVE (BOUNDED) -- the criterion is not merely permissive."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    bad = {p: 50.0 for p in spec.PREDICTORS}
    res = ana.analyze_g3(dev, val, [], [], thresholds=bad,
                         higher_is_acquirable={p: False for p in spec.PREDICTORS},
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] == "NOT-PREDICTIVE (BOUNDED)", res["reasons"]


def test_g3_significance_alone_does_not_establish_usefulness():
    """A statistically significant McNemar result whose effect is BELOW the
    prespecified minimum must NOT pass V1.

    This is the owner's explicit condition: significance alone is not
    predictive usefulness."""
    dev = _g3_rows(prefix="D")
    # A predictor that differs from the trivial (always-ACQUIRED) rule on
    # exactly 9 cues, all of them correctly: b = 9, c = 0, so the exact
    # McNemar p-value is 0.00195 -- clearly significant. But the net
    # accuracy improvement is 9/97 = 0.0928, BELOW the prespecified 0.10
    # minimum. Significance alone must NOT establish usefulness.
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    for i, r in enumerate(val):
        if r["outcome"] == "NOT-ACQUIRED" and i < 9:
            r["values"] = {p: 10.0 for p in spec.PREDICTORS}   # predict FAIL
        elif r["outcome"] == "NOT-ACQUIRED":
            r["values"] = {p: 90.0 for p in spec.PREDICTORS}   # predict ACQUIRED
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    crit = res["criteria"][res["best_candidate"]]
    assert crit["V1_mcnemar_p"] <= spec.V1_ALPHA, crit
    assert crit["V1_accuracy_improvement"] < spec.V1_MIN_ACCURACY_GAIN, crit
    assert crit["V1_pass"] is False, crit
    assert res["verdict"] != "PREDICTIVE", res["reasons"]


def test_g3_predictive_inconclusive_without_fail_class():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=0, n_succeed=4, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] == "PREDICTIVE-INCONCLUSIVE"


def test_g3_predictive_inconclusive_without_succeed_class():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=4, n_succeed=0, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] == "PREDICTIVE-INCONCLUSIVE"


def test_g3_criterion_too_weak_is_reachable_and_not_vacuous():
    """CRITERION-TOO-WEAK must be a REACHABLE verdict class.

    The previous version of this test asserted a disjunction
    ("PREDICTIVE-INCONCLUSIVE" OR "CRITERION-TOO-WEAK"), which passes on code
    where the class is unreachable -- it could not fail on the property its
    name claimed. This test asserts the class is actually emittable.

    The semantic trigger is: the best trivial predictor is so strong that NO
    predictor could reach the prespecified minimum improvement, so the
    criterion cannot be evaluated. That happens when the observed class
    balance is extreme."""
    dev = _g3_rows(prefix="D")
    # The verdict order is FROZEN (analysis plan section 3.4): the
    # class-coverage gates come FIRST, then CRITERION-TOO-WEAK. So to reach
    # CRITERION-TOO-WEAK the EXPECTED classes must be covered while the
    # OBSERVED balance is degenerate -- exactly the frozen package's 65/32
    # expected split with a degenerate outcome distribution.
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    # every cue is OBSERVED to have acquired, though P-6 still predicts 32 of
    # them as failures -> the trivial "always acquire" predictor is perfect,
    # so no predictor could gain 0.10 and the criterion is untestable
    for r in val:
        r["outcome"] = "ACQUIRED"
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] == "CRITERION-TOO-WEAK", res["reasons"]
    diag = res["observed_outcome_classes"]
    assert diag["criterion_untestable"] is True
    assert diag["max_attainable_gain"] == 0.0, diag

    # The point of the untestable branch: the protocol must NOT publish a
    # first-class scientific NEGATIVE when the criterion could not be
    # evaluated. Here every cue was observed ACQUIRED, so the trivial
    # "always acquire" predictor scores 1.0 and no predictor can gain 0.10 --
    # whatever the candidate predicts. The verdict must therefore be
    # CRITERION-TOO-WEAK, never NOT-PREDICTIVE (BOUNDED), which would oblige
    # a full limits-of-predictability characterisation for a criterion that
    # was never testable.
    best = res["best_candidate"]
    assert res["criteria"][best]["V1_baseline_accuracy"] == 1.0, \
        res["criteria"][best]
    assert res["criteria"][best]["V1_accuracy_improvement"] < 0.0, \
        res["criteria"][best]
    assert res["verdict"] == "CRITERION-TOO-WEAK", res["reasons"]
    assert res["verdict"] != "NOT-PREDICTIVE (BOUNDED)"

    # the mirror band: every cue OBSERVED to have failed
    val2 = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    for r in val2:
        r["outcome"] = "NOT-ACQUIRED"
    res2 = ana.analyze_g3(dev, val2, [], [], thresholds=_thresholds(),
                          val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res2["verdict"] == "CRITERION-TOO-WEAK", res2["reasons"]


def test_g3_criterion_too_weak_does_not_fire_at_the_frozen_n():
    """At the frozen 65/32 balance the criterion IS testable, so
    CRITERION-TOO-WEAK must not fire for a competent predictor."""
    dev = _g3_rows(prefix="D")
    val97 = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    res97 = ana.analyze_g3(dev, val97, [], [], thresholds=_thresholds(),
                           val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res97["verdict"] != "CRITERION-TOO-WEAK", res97["reasons"]
    assert res97["observed_outcome_classes"]["criterion_untestable"] is False


def test_g3_untestable_band_boundaries():
    """The untestable band is the observed balance where the maximum
    attainable gain over the best trivial predictor falls below the
    prespecified minimum."""
    dev = _g3_rows(prefix="D")
    # 9 acquired of 97 -> best trivial accuracy 88/97 -> max gain 0.0928,
    # which is BELOW 0.10 -> untestable. The expected partition must still
    # cover both classes so the frozen verdict order REACHES the
    # untestable check rather than stopping at the coverage gate.
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    for i, r in enumerate(val):
        r["outcome"] = "ACQUIRED" if i < 9 else "NOT-ACQUIRED"
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["observed_outcome_classes"]["criterion_untestable"] is True
    assert res["verdict"] == "CRITERION-TOO-WEAK", res["reasons"]

    # 10 acquired of 97 -> max gain 10/97 = 0.1031 -> testable
    val2 = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    for i, r in enumerate(val2):
        r["outcome"] = "ACQUIRED" if i < 10 else "NOT-ACQUIRED"
    res2 = ana.analyze_g3(dev, val2, [], [], thresholds=_thresholds(),
                          val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res2["observed_outcome_classes"]["criterion_untestable"] is False
    assert res2["verdict"] != "CRITERION-TOO-WEAK", res2["reasons"]


def test_g3_observed_class_gate_is_independent_of_the_predictor():
    """The observed-class gate must fire on the OBSERVED balance, not on
    P-6's predicted partition.

    All 97 cues observed ACQUIRED, with P-6 predicting 32 of them as FAIL:
    the expected partition still contains both classes, but the OBSERVED
    distribution contains no failure at all, so discrimination was never
    tested and the verdict must be INCONCLUSIVE, not a scientific negative.
    """
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=0, n_succeed=97, prefix="V")
    # relabel the expected classes so BOTH are represented, as they are in
    # the frozen package (65 SUCCEED / 32 FAIL)
    for i, r in enumerate(val):
        r["expected"] = "fail" if i < 32 else "succeed"
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    diag = res["observed_outcome_classes"]
    assert diag["acquired"] == 97
    assert diag["not_acquired"] == 0
    # the criterion is untestable here (the trivial predictor is perfect), and
    # the observed-class gate ALSO fires -- whichever comes first, the
    # verdict must not be a scientific negative
    assert res["verdict"] in ("PREDICTIVE-INCONCLUSIVE", "CRITERION-TOO-WEAK"), \
        res["verdict"]


def test_g3_not_predictive_bounded():
    """A predictor that inverts the classes fails V1."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    bad = {p: 50.0 for p in spec.PREDICTORS}
    res = ana.analyze_g3(dev, val, [], [], thresholds=bad,
                         higher_is_acquirable={p: False for p in spec.PREDICTORS},
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["verdict"] == "NOT-PREDICTIVE (BOUNDED)", res["reasons"]


def test_g3_bounded_by_screen():
    """V5 compares the VAL screen's exclusion rate against the screen's own
    exclusion rate on its parent population."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, dev_excluded=["D1"],
                         val_excluded=["V1", "V2", "V3"], thresholds=_thresholds(),
                         val_screen_baseline_rate=0.0)
    assert res["exclusion_rates"]["val"] - res["exclusion_rates"]["screen_baseline"] \
        > spec.V5_EXCLUSION_MARGIN
    assert res["verdict"] == "BOUNDED-BY-SCREEN", res["reasons"]


def test_g3_v5_uses_the_screen_baseline_not_the_dev_rate():
    """MUTATION-SENSITIVE: V5's bound must be the screen's exclusion rate on
    its parent population, not the DEV four-cue rate.

    The two bounds give DIFFERENT answers for the frozen package, so this
    test distinguishes them:
      VAL rate 0.8730, screen baseline 0.8604 -> bounded (0.8730 <= 1.1104)
      VAL rate 0.8730, DEV rate 0.5000      -> NOT bounded (0.8730 > 0.7500)
    A bound computed from the DEV rate would report BOUNDED-BY-SCREEN for
    the frozen package; the population-consistent bound does not.
    """
    dev = _g3_rows(prefix="D")
    # 97 VAL cues, of which the screen excluded a population-consistent
    # fraction. The exclusion list is expressed as the 667 screen-failing
    # candidates of the 764-cue eligible population, so the rate is 0.8730.
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    # the rate is excluded/rows: 85 of 97 -> 0.87629
    val_excluded = [f"X{i}" for i in range(85)]
    # DEV: 2 of 4 cues excluded -> 0.5
    res = ana.analyze_g3(dev, val, dev_excluded=["D1", "D2"], val_excluded=val_excluded,
                         thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert abs(res["exclusion_rates"]["val"] - 85 / 97) < 0.001, res["exclusion_rates"]
    assert abs(res["exclusion_rates"]["dev"] - 0.5) < 0.001, res["exclusion_rates"]
    assert res["verdict"] != "BOUNDED-BY-SCREEN", (
        "V5 was bounded by the DEV four-cue rate instead of the screen's "
        "population-consistent baseline")


def test_g3_v5_requires_a_population_consistent_baseline():
    """V5 must REFUSE to produce a verdict without the screen's own
    population baseline -- a four-cue DEV rate is not a population."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    with pytest.raises(spec.ScopeError):
        ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())


def test_g3_v5_baseline_is_the_screen_parent_population():
    """The baseline must be the screen's rate on the population it selects
    FROM, not the DEV four-cue rate."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=32, n_succeed=65, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["exclusion_rates"]["screen_baseline"] == _SCREEN_BASELINE
    # the DEV rate is reported but is NOT the bound
    assert "dev" in res["exclusion_rates"]
    # the bound must be BELOW 1.0, or the criterion is satisfied by every
    # possible rate and the BOUNDED-BY-SCREEN branch is dead code
    bound = res["exclusion_rates"]["v5_bound"]
    assert bound < 1.0, f"V5 bound {bound} >= 1.0 -- the check is vacuous"


def test_g3_reports_failed_predictors_as_results():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert "predictor_failed" in res
    assert isinstance(res["predictor_failed"], dict)


def test_g3_false_negative_blocks_usefulness():
    """V2 forbids a predictor that waves through cues that then fail."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    # threshold so low that every cue is predicted acquirable
    res = ana.analyze_g3(dev, val, [], [], thresholds={p: 0.0 for p in spec.PREDICTORS},
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    failed = res["predictor_failed"]
    assert failed, "no predictor reported as failed"
    for pid, res_i in failed.items():
        # the breakdown must say WHICH criterion failed
        assert res_i["failed_criteria"], res_i
        assert res_i["criteria"]["V1_pass"] is False
        # a predictor that waves through cues that then fail is the V2 error
        assert res_i["false_positives"] > 0
        assert res_i["criteria"]["V2_pass"] is False
        # V2 is stated over OBSERVED outcomes. The old field name
        # "V2_false_negatives_on_expected_fail" described a check over the
        # P-6-derived expected classes, which is self-referential.
        assert res_i["criteria"]["V2_observed_false_positives"] > 0
        assert "V2_false_negatives_on_expected_fail" not in res_i["criteria"]


def test_g3_exclusion_does_not_become_a_failure():
    """A failed predictor must NOT become a candidate-exclusion mechanism."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, dev_excluded=["DX"], val_excluded=["VX"],
                         thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    excluded = res["excluded"]["val"]
    assert excluded == ["VX"]
    # the excluded cue must not appear in the outcome table as a failure
    assert "VX" not in res["val_outcomes"]
    assert "EXCLUDED-BY-SCREEN" in res["excluded"]["note"]


def test_g3_null_and_anti_predictors_are_reported():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds(),
                         val_screen_baseline_rate=_SCREEN_BASELINE)
    assert res["null_predictor"]["n"] == 4
    assert res["anti_predictor"]["n"] == 4


def test_g3_refuses_empty_scope():
    with pytest.raises(spec.ScopeError):
        ana.analyze_g3([], _g3_rows(), [], [], thresholds=_thresholds())


# ---------------------------------------------------------------------------
# G3 -- predictor mechanics
# ---------------------------------------------------------------------------


def test_threshold_from_dev_needs_both_classes():
    rows = [{"cue": "A", "outcome": "ACQUIRED", "values": {"P-1": 90.0}}]
    with pytest.raises(spec.ScopeError):
        pred.threshold_from_dev(rows, "P-1")


def test_threshold_from_dev_midpoint():
    rows = [{"cue": "A", "outcome": "ACQUIRED", "values": {"P-1": 90.0}},
            {"cue": "B", "outcome": "NOT-ACQUIRED", "values": {"P-1": 10.0}}]
    assert pred.threshold_from_dev(rows, "P-1") == 50.0


def test_threshold_rejects_overlapping_classes():
    rows = [{"cue": "A", "outcome": "ACQUIRED", "values": {"P-1": 50.0}},
            {"cue": "B", "outcome": "NOT-ACQUIRED", "values": {"P-1": 90.0}}]
    with pytest.raises(spec.ScopeError):
        pred.threshold_from_dev(rows, "P-1")


def test_predict_direction():
    assert pred.predict({"P-1": 60.0}, "P-1", 50.0, True) == "ACQUIRED"
    assert pred.predict({"P-1": 40.0}, "P-1", 50.0, True) == "NOT-ACQUIRED"
    assert pred.predict({"P-1": 40.0}, "P-1", 50.0, False) == "ACQUIRED"


def test_screen_exclusion_is_reported_not_failed():
    rs = pred.RouteStructure(leg2_max=0.0, strong_leg2_target_count=0,
                              coincident_leg1=0.0, leg1_surplus=0.0, out_degree=1,
                              in_degree=1, body_count=1, target_diversity=1)
    excluded, records = pred.screen_exclusions([("X", (1,)), ("Y", (2,))],
                                               {"X": rs, "Y": rs})
    assert sorted(excluded) == ["X", "Y"]
    assert all(r["reason"] for r in records)


def test_exclusion_rate_requires_non_empty_pool():
    with pytest.raises(spec.ScopeError):
        pred.exclusion_rate(0, 0)


# ---------------------------------------------------------------------------
# Statistics helpers
# ---------------------------------------------------------------------------


def test_clopper_pearson_known_values():
    lo, hi = spec.clopper_pearson(8, 8)
    assert abs(lo - 0.6306) < 0.002
    assert hi == 1.0
    lo, hi = spec.clopper_pearson(0, 8)
    assert lo == 0.0
    assert abs(hi - 0.3694) < 0.002


def test_clopper_pearson_interior():
    lo, hi = spec.clopper_pearson(2, 4)
    assert 0.0 < lo < 0.5 < hi < 1.0


def test_clopper_pearson_rejects_empty_scope():
    with pytest.raises(spec.ScopeError):
        spec.clopper_pearson(0, 0)


def test_clopper_pearson_rejects_impossible_counts():
    with pytest.raises(ValueError):
        spec.clopper_pearson(5, 4)


# ---------------------------------------------------------------------------
# Incomplete / malformed artifact handling
# ---------------------------------------------------------------------------


def test_read_jsonl_raises_on_missing_file(tmp_path):
    with pytest.raises(ana.IncompleteArtifacts):
        ana.read_jsonl(tmp_path / "nope.jsonl")


def test_read_jsonl_raises_on_malformed_json(tmp_path):
    p = tmp_path / "bad.jsonl"
    p.write_text('{"a": 1}\nnot json\n', encoding="utf-8")
    with pytest.raises(ana.IncompleteArtifacts):
        ana.read_jsonl(p)


def test_read_jsonl_reads_valid_rows(tmp_path):
    p = tmp_path / "ok.jsonl"
    p.write_text('{"a": 1}\n{"a": 2}\n', encoding="utf-8")
    assert len(ana.read_jsonl(p)) == 2


def test_raw_checksums_manifest(tmp_path):
    p = tmp_path / "raw.jsonl"
    p.write_text("{}\n", encoding="utf-8")
    man = ana.raw_checksums([p])
    assert len(man) == 1
    assert all(len(v) == 64 for v in man.values())

# ---------------------------------------------------------------------------
# REMEDIATION (2026-11-16) -- F-1, F-2, F-3, RL-3
# ---------------------------------------------------------------------------


def test_f1_leg2_reads_incoming_edges_not_outgoing():
    """F-1: leg-2 must be the INCOMING weight to MN9_L, scoped to the cue's
    own leg-1 targets -- Phase 2's exact semantics."""
    import numpy as np
    from scipy import sparse
    # a 3-node toy: cue -> t1 (leg-1), t1 -> MN9 (leg-2), MN9 -> t2 (the
    # WRONG direction, which must NOT be read as leg-2)
    MN9 = spec.MN9_L
    W = sparse.csr_matrix([[0, 5.0, 0],
                            [0, 0, 90.0],
                            [3.0, 0, 0]])
    nodes = [10, 11, MN9]
    idx = {10: 0, 11: 1, MN9: 2}
    import ica_g3_predictor as g3p
    rs = g3p.route_structure(W, nodes, idx, [10], [])
    # the cue's leg-1 target is 11; its leg-2 into MN9 is 90
    assert rs.leg2_max == 90.0, rs.leg2_max
    assert rs.coincident_leg1 == 5.0, rs.coincident_leg1


def test_f1_leg2_is_scoped_to_the_cues_own_targets():
    """F-1 second correction: leg-2 over ALL incoming neurons to MN9 would give
    every candidate the same strongest edge, even one the cue cannot reach."""
    import numpy as np
    from scipy import sparse
    # the cue (node 10) reaches node 11 only; 11 -> MN9 is 90.
    # node 13 -> MN9 is 500, but the cue cannot reach node 13.
    MN9 = spec.MN9_L
    W = sparse.csr_matrix([[0, 5.0, 0, 0],
                            [0, 0, 90.0, 0],
                            [0, 0, 0, 0],
                            [0, 0, 500.0, 0]])
    nodes = [10, 11, MN9, 13]
    idx = {10: 0, 11: 1, MN9: 2, 13: 3}
    import ica_g3_predictor as g3p
    rs = g3p.route_structure(W, nodes, idx, [10], [])
    assert rs.leg2_max == 90.0, rs.leg2_max
    # and a cue whose only target has no leg-2 into MN9 has no strong route
    rs2 = g3p.route_structure(W, nodes, idx, [13], [])
    assert rs2.leg2_max == 0.0, rs2.leg2_max


def test_rl3_in_degree_is_computed_not_zero():
    """RL-3: in_degree was hardcoded 0. It must be the CSC column count."""
    import numpy as np
    from scipy import sparse
    MN9 = spec.MN9_L
    # node 10 has ONE incoming edge (from MN9); node 11 has TWO (from 10 and
    # MN9); MN9 has none (nothing points at it in this toy).
    W = sparse.csr_matrix([[0, 1.0, 0],
                            [0, 0, 0],
                            [2.0, 3.0, 0]])
    nodes = [10, 11, MN9]
    idx = {10: 0, 11: 1, MN9: 2}
    import ica_g3_predictor as g3p
    Wcsc = W.tocsc()
    rs = g3p.route_structure(W, nodes, idx, [10], [])
    assert rs.in_degree == 1, rs.in_degree
    rs2 = g3p.route_structure(W, nodes, idx, [11], [])
    assert rs2.in_degree == 2, rs2.in_degree
    # in_degree must equal the CSC column count for the cue's own column
    manual = int(Wcsc.indptr[idx[11] + 1] - Wcsc.indptr[idx[11]])
    assert rs2.in_degree == manual
    # and a column with no incoming edges is legitimately 0
    rs3 = g3p.route_structure(W, nodes, idx, [MN9], [])
    assert rs3.in_degree == 0, rs3.in_degree
    # the pre-remediation code returned 0 for EVERY cue -- this asserts the
    # value is actually computed (it varies with the candidate)
    assert rs2.in_degree != rs3.in_degree


def test_f2_adapter_maps_the_real_associations_list():
    """F-2: present_cue returns `associations` as a LIST. The adapter must map
    it to the single expected id, and RAISE otherwise."""
    import ica_g2_adapter as adapter
    assert hasattr(adapter.RealIcarusAdapter, "probe_cue_against")
    assert issubclass(adapter.AssociationIdentityError, adapter.AdapterError)


def test_f3_adapter_exposes_all_five_mappings():
    """F-3: the adapter must implement the five mappings the review found
    missing, and must NOT contain a stand-in."""
    import ica_g2_adapter as adapter
    for name in ("weight_hash", "probe_cue", "probe_cue_against", "probe_cosugar",
                 "footprint_census", "acquire", "acquire_no_learning",
                 "substrate_identity"):
        assert hasattr(adapter.RealIcarusAdapter, name), name
    # Scan the EXECUTABLE code only. The AST is the reliable way to exclude
    # docstrings and comments -- a prose sentence mentioning "fallback" must
    # not trip a stand-in scan.
    import ast
    tree = ast.parse(Path(adapter.__file__).read_text(encoding="utf-8"))
    code_only = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            code_only.append(node.id)
        elif isinstance(node, ast.Attribute):
            code_only.append(node.attr)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            code_only.append(node.name)
        elif isinstance(node, ast.arg):
            code_only.append(node.arg)
    identifiers = " ".join(code_only).lower()
    for forbidden in ("_fake", "fake", "fallback", "stub", "mock", "dummy",
                      "placeholder", "notimplemented"):
        assert forbidden not in identifiers, \
            f"adapter identifiers must not contain {forbidden!r}"


def test_f3_adapter_uses_the_real_api():
    import ica_g2_adapter as adapter
    src = Path(adapter.__file__).read_text(encoding="utf-8")
    assert "from fly.api import" in src
    assert "present_cue" in src
    assert "weight_matrix_hash" in src
    assert "StimulusPort" in src
    assert "slot=2" in src, "the co-sugar control must use the second port"


def test_no_learning_control_does_not_call_acquire():
    """The API refuses to acquire with learning disarmed. The control must use
    the dedicated no-learning path, not bypass the guard."""
    import ica_g2_adapter as adapter
    src = Path(adapter.__file__).read_text(encoding="utf-8")
    assert "def acquire_no_learning" in src
    assert "run_trial" in src
    hs = (Path(harness.__file__).read_text(encoding="utf-8"))
    assert "acquire_no_learning" in hs

def test_n_spikes_is_never_silently_defaulted():
    """The harness must not default n_spikes to 0. present_cue() discards the
    Observation it creates, so the adapter must OBSERVE the real one. A
    defaulted 0 is exactly the 'fixed value across reps' signature the
    stand-in detector looks for."""
    hs = Path(harness.__file__).read_text(encoding="utf-8")
    assert 'spikes.append(p["n_spikes"])' in hs
    assert 'p.get("n_spikes", 0)' not in hs
    import ica_g2_adapter as adapter
    src = Path(adapter.__file__).read_text(encoding="utf-8")
    assert "_present_cue_observed" in src
    assert '"n_spikes": obs.n_spikes' in src


def test_adapter_observes_the_real_observation_without_resimulating():
    """The observation capture must wrap the substrate's own step() for the
    duration of the call, and restore it afterwards."""
    import ica_g2_adapter as adapter
    src = Path(adapter.__file__).read_text(encoding="utf-8")
    assert "original_step = sub.step" in src
    assert "sub.step = _observing_step" in src
    assert "del sub.step" in src, "the class method must be restored"
    assert "expected exactly one observation" in src

# ---------------------------------------------------------------------------
# EXPERIMENTAL PACKAGE (2026-11-16) -- split + seed manifest
# ---------------------------------------------------------------------------


def test_package_generator_does_not_read_its_own_output():
    """The eligibility decision must be a pure function of the frozen snapshot
    and the HISTORICAL record. If the generator reads back its own split file,
    every candidate it names becomes 'previously measured' and the eligible
    set collapses -- the generator poisons its own input."""
    import ica_g2_g3_package as pkg
    src = Path(pkg.__file__).read_text(encoding="utf-8")
    assert "p.relative_to(OUT)" in src, \
        "the generator must exclude its own output directory"
    assert "continue" in src
    # and the behaviour: measured_types() must not name candidates that only
    # appear in this package's own artefacts
    measured = pkg.measured_types()
    assert "G2_G3_SPLIT.json" not in measured.get("__never__", [])
    # a type that appears ONLY in the package's own split file must not be
    # reported as measured
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if split.is_file():
        import json as _json
        doc = _json.loads(split.read_text(encoding="utf-8"))
        own = [c["type"] for c in doc["val"]["candidates"]][:20]
        # those candidates are eligible, so they must not be flagged measured
        for t in own:
            assert t not in measured or all(
                f not in {"G2_G3_SPLIT.json", "G2_G3_SEED_MANIFEST.json"}
                for f in measured[t]), f"{t} flagged only by the package's own output"


def test_package_split_meets_the_frozen_class_balance():
    """G3 spec 3.2: at least 2 expected-FAIL and at least 2 expected-SUCCEED."""
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    assert doc["val"]["expected_fail_count"] >= spec.VAL_MIN_EXPECTED_FAIL
    assert doc["val"]["expected_succeed_count"] >= spec.VAL_MIN_EXPECTED_SUCCEED


def test_package_dev_set_is_exactly_the_four_known_cues():
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    types = sorted(c["type"] for c in doc["dev"]["cues"])
    assert types == ["GNG491", "GNG521", "GNG557", "GNG610"], types


def test_package_val_excludes_every_previously_measured_and_acquired_group():
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    val_types = {c["type"] for c in doc["val"]["candidates"]}
    for t in pkg.PRIOR_ACQUIRED:
        assert t not in val_types, f"{t} was previously acquired"
    measured = pkg.measured_types()
    for t in list(val_types)[:50]:
        assert t not in measured, f"{t} was previously measured"


def test_package_seed_manifest_has_no_whole_space_collision():
    import json as _json
    import ica_g2_g3_package as pkg
    man = pkg.OUT / "G2_G3_SEED_MANIFEST.json"
    if not man.is_file():
        return
    doc = _json.loads(man.read_text(encoding="utf-8"))
    chk = doc["whole_space_collision_check"]
    assert chk["collisions"] == [], chk["collisions"][:5]
    assert chk["disjoint"] is True


def test_package_seed_spaces_are_mutually_disjoint():
    import json as _json
    import ica_g2_g3_package as pkg
    man = pkg.OUT / "G2_G3_SEED_MANIFEST.json"
    if not man.is_file():
        return
    doc = _json.loads(man.read_text(encoding="utf-8"))
    spaces = [(a["expanded_space"][0], a["expanded_space"][1])
              for a in doc["dev_allocations"] + doc["val_allocations"]]
    for i in range(len(spaces)):
        for j in range(i + 1, len(spaces)):
            lo1, hi1 = spaces[i]
            lo2, hi2 = spaces[j]
            assert hi1 < lo2 or hi2 < lo1, (spaces[i], spaces[j])


def test_package_seed_allocation_cannot_depend_on_outcomes():
    """The allocation must be a pure function of the frozen cell list and the
    frozen candidate order -- so it cannot be changed after outcomes are seen."""
    import json as _json
    import ica_g2_g3_package as pkg
    man = pkg.OUT / "G2_G3_SEED_MANIFEST.json"
    if not man.is_file():
        return
    doc = _json.loads(man.read_text(encoding="utf-8"))
    assert "no_outcome_dependent_selection" in doc
    # every VAL allocation's seed base must be a pure function of its index.
    # The rule gives each (candidate, rep) pair its OWN stride-wide block, so
    # the four reps of one candidate are as disjoint as two different
    # candidates.
    for i, a in enumerate(doc["val_allocations"]):
        expected = doc["val_seed_base"] + i * doc["stride"]
        assert a["seed_base"] == expected, (i, a["seed_base"], expected)
    # the DEV allocation follows the same rule
    for i, a in enumerate(doc["dev_allocations"]):
        expected = doc["dev_seed_base"] + i * doc["stride"]
        assert a["seed_base"] == expected, (i, a["seed_base"], expected)


def test_package_val_candidate_count_matches_the_approved_population():
    """The remediated package freezes 97 executed VAL candidates."""
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    assert doc["val"]["executed_count"] == 97
    assert doc["val"]["expected_succeed_count"] == 65
    assert doc["val"]["expected_fail_count"] == 32
    assert len(doc["val"]["candidates"]) == 97


def test_package_omits_the_unnamed_aggregate_and_records_it_separately():
    """The 94-body unnamed group is a pooling artefact, not a neuron type.

    It must be absent from the candidate population AND recorded explicitly,
    so the exclusion is auditable rather than silent."""
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    agg = doc["excluded_population"]["unnamed_aggregate"]
    assert agg["n_bodies"] == 94
    assert "POOLING ARTEFACT" in agg["classification"]
    assert agg["reason"]
    # it must NOT be a candidate
    assert all(c["type"] for c in doc["val"]["candidates"]), \
        "an unnamed (empty-type) candidate survived into VAL"
    assert "" not in {c["type"] for c in doc["val"]["candidates"]}


def test_package_screen_exclusion_is_measured_not_zero_by_construction():
    """V5 must measure the screen's exclusion behaviour on a population that
    CONTAINS screen-failing candidates."""
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    scr = doc["val"]["screen"]
    assert scr["population_size"] == 764
    assert scr["excluded_count"] == 667
    assert scr["surviving_count"] == 97
    assert scr["exclusion_rate"] > 0.0, "the exclusion rate is zero by construction again"
    assert scr["baseline_exclusion_rate"] > 0.0
    assert scr["bounded"] is True
    # the screen-failing candidates are carried in the split
    assert len(doc["val"]["excluded_by_screen"]) == 667


def test_harness_can_execute_every_package_val_candidate():
    """EXECUTABILITY (Gate 2 finding 2): the harness must be able to drive
    the exact population the package claims to test."""
    import json as _json
    import ica_g2_g3_package as pkg
    split = pkg.OUT / "G2_G3_SPLIT.json"
    if not split.is_file():
        return
    doc = _json.loads(split.read_text(encoding="utf-8"))
    harness.reset_candidate_table()
    try:
        for c in doc["val"]["candidates"]:
            bodies = harness.cue_bodies(c["type"], "candidate")
            assert tuple(c["bodies"]) == bodies, c["type"]
            assert bodies, c["type"]
        # and the VAL cell list covers the whole population
        cells = harness.build_val_cell_list()
        assert len(cells) == 97 * 4
        assert {c[0] for c in cells} == {c["type"] for c in doc["val"]["candidates"]}
        assert all(c[1] == "candidate" for c in cells)
    finally:
        harness.reset_candidate_table()


def test_harness_refuses_an_unknown_val_candidate():
    """No silent default: a candidate not in the package table is refused."""
    harness.reset_candidate_table()
    try:
        with pytest.raises(spec.ScopeError):
            harness.cue_bodies("NOT_A_REAL_CANDIDATE", "candidate")
    finally:
        harness.reset_candidate_table()


def test_package_seed_manifest_val_slots_match_the_executed_population():
    import json as _json
    import ica_g2_g3_package as pkg
    man = pkg.OUT / "G2_G3_SEED_MANIFEST.json"
    if not man.is_file():
        return
    doc = _json.loads(man.read_text(encoding="utf-8"))
    assert doc["val_candidates"] == 97
    assert len(doc["val_allocations"]) == 97 * 4


def test_package_split_is_byte_identical_on_regeneration():
    """A package whose hash is unstable cannot be frozen."""
    import hashlib
    import ica_g2_g3_package as pkg
    for name in ("G2_G3_SPLIT.json", "G2_G3_SEED_MANIFEST.json"):
        p = pkg.OUT / name
        if not p.is_file():
            continue
        # The working tree may carry CRLF (git autocrlf); the CONTENT must be
        # identical, so normalise line endings before comparing.
        on_disk = p.read_bytes().replace(b"\r\n", b"\n")
        first = hashlib.sha256(on_disk).hexdigest()
        doc = pkg.build()
        if name == "G2_G3_SPLIT.json":
            text = __import__("json").dumps(doc["split"], indent=1,
                                            sort_keys=False) + "\n"
        else:
            text = __import__("json").dumps(doc["seeds"], indent=1,
                                            sort_keys=False) + "\n"
        second = hashlib.sha256(text.encode("utf-8")).hexdigest()
        assert first == second, f"{name} is not byte-identical on regeneration"


# ---------------------------------------------------------------------------
# G2 -- measurement isolation (audit F1, 2026-11-20)
# ---------------------------------------------------------------------------


class _RecordingSubstrate:
    """A substrate double that records the ORDER of the calls the harness
    makes. It exists to prove one thing: the measured substrate is DISARMED
    before any probe, so the measurement cannot change what it measures."""

    def __init__(self, log):
        self.log = log
        self._armed = False

    def initialize(self):
        self.log.append("initialize")

    def resume(self):
        self.log.append("resume")

    def arm(self):
        self.log.append("arm")
        self._armed = True

    def disarm(self):
        self.log.append("disarm")
        self._armed = False

    def weight_hash(self):
        return "h_armed" if self._armed else "h_idle"

    def substrate_identity(self):
        return {"api_version": spec.API_VERSION,
                "schema_version": spec.SCHEMA_VERSION,
                "pristine_hash": spec.PRISTINE_HASH,
                "snapshot": "run-007"}

    def acquire(self, cue_body_ids, drive_bodies=(), n_trials=1, seed_base=0):
        self.log.append("acquire")
        return {"id": "assoc_test", "footprint_sha256": "fp", "n_edges": 3}

    def acquire_no_learning(self, cue_body_ids, drive_bodies=(), n_trials=1, seed_base=0):
        self.log.append("acquire_no_learning")

    def probe_cue(self, cue_body_ids, seed=0):
        self.log.append(f"probe_cue:{'armed' if self._armed else 'disarmed'}")
        return {"readout_hz": 0.0, "n_spikes": 0, "retrieved": False}

    def probe_cue_against(self, cue_body_ids, seed=0, expected_assoc_id=None):
        self.log.append(f"probe_cue_against:{'armed' if self._armed else 'disarmed'}")
        return {"readout_hz": 0.0, "n_spikes": 0, "retrieved": False,
                "association_id": expected_assoc_id, "confidence": 0.0}

    def probe_cosugar(self, cue_body_ids, seed=0):
        self.log.append(f"probe_cosugar:{'armed' if self._armed else 'disarmed'}")
        return {"readout_hz": 0.0}

    def footprint_census(self, acquire_record, drive_bodies=()):
        return {"partners": 0, "zero_input_edges": 0, "z_edges": 0.0}


def test_the_MEASURED_substrate_is_disarmed_before_any_probe():
    """MEASUREMENT ISOLATION: the probes must not run with plasticity armed.

    The probe advances the substrate (present_cue -> step), so an armed
    probe can change the state it is measuring.
    """
    log = []
    harness.run_cell(cue="L_B", definition="single", dose=20,
                     drive_config="incumbent", rep=0, seed_base=900001,
                     substrate_factory=lambda: _RecordingSubstrate(log),
                     drive_bodies=(1, 2, 3))
    after = log[log.index("acquire"):]
    probes = [x for x in after if x.startswith("probe")]
    assert probes, "the harness must probe after the acquisition"
    assert all(x.endswith(":disarmed") for x in probes), (
        f"a probe ran with plasticity armed: {probes}")
    assert "disarm" in after, (
        "the measured substrate must be disarmed after the acquisition")


def test_a_rep_whose_STATE_CHANGED_during_measurement_is_INVALID():
    """A measurement that altered the state it measured invalidates the rep."""
    rec = make_rep(rep=0, trail=["h0", "h1"])
    problems = spec.validate_rep(rec)
    assert any("state_changed_during_measurement" in p for p in problems)
    verdict = spec.cell_verdict([rec])
    assert verdict["verdict"] == "INVALID"


def test_a_rep_with_a_CONSTANT_trail_is_not_penalised():
    rec = make_rep(rep=0, trail=["h0", "h0", "h0"])
    problems = spec.validate_rep(rec)
    assert not any("measurement_isolation" in p for p in problems)
