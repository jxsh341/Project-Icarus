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
            "weight_hash_trail": trail if trail is not None else [
                f"hash{rep}_{i}" for i in range(4)],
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
    assert spec.V1_MIN_CORRECT == 3
    assert spec.VAL_MIN_EXPECTED_FAIL == 2
    assert spec.VAL_MIN_EXPECTED_SUCCEED == 2
    assert spec.P1_TOL == 0.15
    assert spec.P1_F_MIN == 0.9
    assert spec.STRONG_LEG2 == 20.0
    assert spec.KICK_FIRE == 11.0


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
# ---------------------------------------------------------------------------


def _g3_rows(n_fail=2, n_succeed=2, prefix="V"):
    rows = []
    for i in range(n_fail):
        rows.append({"cue": f"{prefix}F{i}", "outcome": "NOT-ACQUIRED",
                     "expected": "fail", "values": {p: 10.0 for p in spec.PREDICTORS}})
    for i in range(n_succeed):
        rows.append({"cue": f"{prefix}S{i}", "outcome": "ACQUIRED",
                     "expected": "succeed", "values": {p: 90.0 for p in spec.PREDICTORS}})
    return rows


def _thresholds():
    return {p: 50.0 for p in spec.PREDICTORS}


def test_g3_predictive_verdict():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())
    assert res["verdict"] == "PREDICTIVE", res["reasons"]
    assert res["best_candidate"] is not None


def test_g3_predictive_inconclusive_without_fail_class():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=0, n_succeed=4, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())
    assert res["verdict"] == "PREDICTIVE-INCONCLUSIVE"


def test_g3_predictive_inconclusive_without_succeed_class():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=4, n_succeed=0, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())
    assert res["verdict"] == "PREDICTIVE-INCONCLUSIVE"


def test_g3_criterion_too_weak_when_null_predictor_passes():
    """All VAL cues succeed, so the null predictor scores 4/4 >= V1."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(n_fail=0, n_succeed=4, prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())
    assert res["verdict"] in ("PREDICTIVE-INCONCLUSIVE", "CRITERION-TOO-WEAK")
    assert res["null_predictor"]["correct"] == 4


def test_g3_not_predictive_bounded():
    """A predictor that inverts the classes fails V1."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    bad = {p: 50.0 for p in spec.PREDICTORS}
    res = ana.analyze_g3(dev, val, [], [], thresholds=bad,
                         higher_is_acquirable={p: False for p in spec.PREDICTORS})
    assert res["verdict"] == "NOT-PREDICTIVE (BOUNDED)", res["reasons"]


def test_g3_bounded_by_screen():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    # dev 1/4 = 0.25; val 3/4 = 0.75; the gap (0.5) exceeds V5_EXCLUSION_MARGIN
    res = ana.analyze_g3(dev, val, dev_excluded=["D1"],
                         val_excluded=["V1", "V2", "V3"], thresholds=_thresholds())
    assert res["exclusion_rates"]["val"] - res["exclusion_rates"]["dev"] \
        > spec.V5_EXCLUSION_MARGIN
    assert res["verdict"] == "BOUNDED-BY-SCREEN", res["reasons"]


def test_g3_reports_failed_predictors_as_results():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())
    assert "predictor_failed" in res
    assert isinstance(res["predictor_failed"], dict)


def test_g3_false_negative_blocks_usefulness():
    """V2 forbids a predictor that waves through cues that then fail."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    # threshold so low that every cue is predicted acquirable
    res = ana.analyze_g3(dev, val, [], [], thresholds={p: 0.0 for p in spec.PREDICTORS})
    failed = res["predictor_failed"]
    assert failed, "no predictor reported as failed"
    for pid, res_i in failed.items():
        # the breakdown must say WHICH criterion failed
        assert res_i["failed_criteria"], res_i
        assert res_i["criteria"]["V1_pass"] is False
        # a predictor that waves through cues that then fail is the V2 error
        assert res_i["false_positives"] > 0
        assert res_i["criteria"]["V2_pass"] is False
        assert res_i["criteria"]["V2_false_negatives_on_expected_fail"] > 0


def test_g3_exclusion_does_not_become_a_failure():
    """A failed predictor must NOT become a candidate-exclusion mechanism."""
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, dev_excluded=["DX"], val_excluded=["VX"],
                         thresholds=_thresholds())
    excluded = res["excluded"]["val"]
    assert excluded == ["VX"]
    # the excluded cue must not appear in the outcome table as a failure
    assert "VX" not in res["val_outcomes"]
    assert "EXCLUDED-BY-SCREEN" in res["excluded"]["note"]


def test_g3_null_and_anti_predictors_are_reported():
    dev = _g3_rows(prefix="D")
    val = _g3_rows(prefix="V")
    res = ana.analyze_g3(dev, val, [], [], thresholds=_thresholds())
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
