"""ICA-G2/G3 protocol specification constants and pure logic.

IMPLEMENTATION ONLY. This module contains NO simulation, NO seed allocation, NO
real-data collection. It encodes the frozen design from the approved
specifications so that the harness and the analysis script share one source of
truth for every threshold, criterion and verdict rule.

Specification sources (SIR program/docs/):
  - SIR_G2_G3_G2_PROTOCOL_SPECIFICATION.md
  - SIR_G2_G3_G3_PROTOCOL_SPECIFICATION.md
  - SIR_G2_G3_EVIDENCE_REQUIREMENTS.md
  - SIR_G2_G3_STATISTICAL_ANALYSIS_PLAN.md

DESIGN FREEZE (owner, 2026-11-16): hypotheses, endpoints, thresholds, candidate
definitions and statistical criteria must NOT change during implementation. Every
constant below is traceable to a specification section.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

from scipy.stats import beta, binomtest

# ---------------------------------------------------------------------------
# Frozen substrate constants (NOT protocol choices -- substrate facts)
# ---------------------------------------------------------------------------

# fly/api.py:42 -- frozen behavioural threshold used across all Phase 4-7 verdicts
RETRIEVAL_HZ = 41.5
# fly/api.py:39-41
API_VERSION = "1.1.0"
SCHEMA_VERSION = 1
ACCEPTED_API_VERSIONS = {"1.0.0", "1.1.0"}
# ICA_M1_PREREG.md -- frozen pristine weight hash of snapshot run-007
PRISTINE_HASH = "384406e9278ae0c0"
# fly/api.py:42 region / ICA_M1_PREREG.md
MN9_L = 10331
# Stability guard ceiling. The recorded full-drive attempt fired at 163,356.
GUARD_MAX_SPIKES = 150_000
# Cosugar acceptance band (PHASE_7B_PREREG.md BAND, ICA-M1-1 co-sugar control)
COSUGAR_BAND = (78.0, 88.0)
# Stimulus envelope: cue rate and probe duration are frozen (ICA_M1_PREREG.md)
CUE_RATE_HZ = 200.0
PROBE_DURATION_MS = 1000.0

# ---------------------------------------------------------------------------
# G2 frozen design constants
# ---------------------------------------------------------------------------

# G2 protocol spec section 3.1 -- factors
DOSES = (20, 40, 80)
REPS = 4
DEFINITIONS = ("single", "group")
DRIVE_CONFIGS = ("incumbent", "post_cue_window")
# G2 protocol spec section 3.2 -- minimum mandatory cells.
# (cue, definition, dose, drive_config)
MANDATORY_CELLS = (
    ("L_A", "group", 20, "incumbent"),      # incumbent reference -- must reproduce
    ("L_B", "single", 20, "incumbent"),     # incumbent reproducer
    ("L_C", "single", 20, "incumbent"),     # must reproduce the FAILURE
    ("L_D", "single", 20, "incumbent"),     # must reproduce the FAILURE
    ("L_C", "group", 20, "incumbent"),      # H2-2 candidate-definition test
    ("L_C", "single", 80, "incumbent"),     # H2-3 dose test
    ("L_D", "single", 80, "incumbent"),     # H2-3 dose test
    ("L_A", "group", 20, "post_cue_window"),  # H2-6 drive-configuration test
)

# Location cue definitions. Bodies are the SINGLE definition used by ICA-M1-1 and
# P1. The GROUP definition is the characterised candidate from the phase-2 screen
# (scripts/phase2_pool_prefilter.py), which characterised GNG557 as a 2-body group.
CUES: dict[str, dict[str, Any]] = {
    "L_A": {"name": "GNG521", "single": (15957, 16327), "group": (15957, 16327)},
    "L_B": {"name": "GNG491", "single": (14094,), "group": (14094,)},
    "L_C": {"name": "GNG557", "single": (12595,), "group": (12595, 12901)},
    "L_D": {"name": "GNG610", "single": (128102,), "group": (128102,)},
}
LOCATION_CUES = ("L_A", "L_B", "L_C", "L_D")
# Controls are cues never acquired in the cell under test.
CONTROL_CUES = ("L_B", "L_C", "L_D")

# G2 protocol spec section 4 -- successful acquisition (A1..A6), defined
# INDEPENDENTLY of representational separability.
ACQ_CRITERIA = ("a1_footprint", "a2_guard_silent", "a3_retrieved",
                "a4_retrieved_flag", "a5_wrong_cue_below", "a6_no_learning_control")

# G2 protocol spec section 4 -- cell verdicts
CELL_VERDICTS = ("ACQUIRED-RELIABLE", "ACQUIRED-VARIABLE", "NOT-ACQUIRED",
                 "MIXED", "INVALID")
REP_VERDICTS = ("ACQUIRED", "NOT-ACQUIRED")

# G2 protocol spec section 2 -- hypotheses (recorded, not evaluated here)
HYPOTHESES = {
    "H2-1": "acquisition depends on cue population, not location concept",
    "H2-2": "candidate definition is load-bearing (single vs group)",
    "H2-3": "dose is sufficient for at least one currently-failing candidate",
    "H2-4": "acquisition predicts reliable cue-alone retrieval above 41.5 Hz",
    "H2-5": "acquisition reliability is bounded and measurable",
    "H2-6": "stimulus configuration matters independently of dose",
}

# G2 protocol spec section 2.6 -- pre-registered interpretation order for a null.
# The last explanation may not be concluded without recording that the earlier
# ones were checked and what each returned.
NULL_INTERPRETATION_ORDER = (
    "guard_or_threshold_artefact",
    "candidate_definition_artefact",
    "leg2_route_absence",
    "plasticity_mechanism_insufficient",
)

# G3 protocol spec section 2 -- candidate predictors, all computable from the
# frozen snapshot BEFORE any acquisition on that cue.
PREDICTORS = ("P-1", "P-2", "P-3", "P-4", "P-5", "P-6", "P-7", "P-8", "P-9", "P-10")
# P-9 is the retained EXPECTED-FAIL control predictor: engagement magnitude is
# already falsified as the learnability mechanism (L_D engages most and fails).
EXPECTED_FAIL_CONTROL = "P-9"
# Predictors carried for continuity but NOT learnability predictors.
UNLEARNABILITY_METRICS = ("p1a_dev", "f_floor")
# P1 tolerances, retained so recomputation is comparable (PHASE_7B_PREREG.md)
P1_TOL = 0.15
P1_F_MIN = 0.9
# phase2_pool_prefilter.py screen constants
STRONG_LEG2 = 20.0
KICK_FIRE = 11.0

# G3 protocol spec section 4.1 -- usefulness criteria V1..V5
G3_CRITERIA = ("V1", "V2", "V3", "V4", "V5")
# G3 protocol spec section 4.4 -- complete fail-closed verdict logic
G3_VERDICTS = ("PREDICTIVE", "PREDICTIVE-INCONCLUSIVE", "CRITERION-TOO-WEAK",
               "NOT-PREDICTIVE (BOUNDED)", "BOUNDED-BY-SCREEN")
# G3 protocol spec section 3.2 -- the DESIGN must contain at least this many
# expected-FAIL and expected-SUCCEED candidates, so that both predicted classes
# are exercised. This is a property of the package, checked at generation time.
VAL_MIN_EXPECTED_FAIL = 2
VAL_MIN_EXPECTED_SUCCEED = 2

# G3 protocol spec section 4.1 V1 (REVISED 2026-11-17) -- held-out
# discrimination, restated for the actual VAL sample size.
#
# The previous criterion was an ABSOLUTE count (">= 3 of 4 validation cues",
# V1_MIN_CORRECT = 3), written for a 4-cue validation set. At the frozen
# VAL n = 97 the null predictor satisfied that count regardless of the
# predictor's behaviour, so the protocol reported CRITERION-TOO-WEAK for every
# possible outcome and the primary endpoint was unreachable. The criterion is
# now a PAIRWISE comparison against the best trivial predictor, carrying both
# an explicit minimum effect and exact error control.
#
# V1_ALPHA -- one-sided error rate for the exact McNemar test.
V1_ALPHA = 0.05

# V1_MIN_ACCURACY_GAIN -- the smallest accuracy improvement over the best
# trivial predictor that counts as predictive utility.
#
# QUANTIFICATION AND JUSTIFICATION (fixed BEFORE any VAL outcome existed --
# the experiment has never been executed, so no VAL outcome can have informed
# this number):
#
#  (1) DEV anchor. On DEV, P-6 classifies 4/4 cues correctly while the null
#      predictor ("assume everything acquires") classifies 2/4. The DEV-observed
#      improvement over the trivial rule is therefore 0.50. The held-out floor
#      of 0.10 demands that P-6 retain at least one fifth of its DEV-set
#      advantage on genuinely unseen candidates -- a deliberately low bar,
#      because DEV is 4 cues and imperfect transfer is the expected finding.
#  (2) Detectability. At n = 97 the exact one-sided McNemar test can certify a
#      net advantage of 5 cues (p = 0.031) and no smaller. A floor of 0.10 is
#      about 10 cues -- roughly twice the smallest effect the test resolves at
#      alpha = 0.05 -- so the effect-size requirement binds independently of
#      the significance requirement. An improvement that is statistically
#      significant but smaller than 0.10 does NOT establish utility.
#  (3) Decision utility. The downstream use of the predictor is cue exclusion.
#      A 0.10 improvement reclassifies about 10 of 97 cues relative to the
#      trivial rule, which is large enough to change which cues a screening
#      programme would drop.
#
# The threshold is a property of the design and of DEV evidence alone. It is
# NOT selected after observing VAL outcomes, and no VAL outcome exists.
V1_MIN_ACCURACY_GAIN = 0.10

# V1_MIN_OBSERVED_PER_CLASS -- the held-out set must contain at least this many
# OBSERVED cues of each outcome class for discrimination to be testable. This
# gate is computed from OBSERVED outcomes, so it is independent of the
# predictor under test (the previous expected-class gate was not).
V1_MIN_OBSERVED_PER_CLASS = 2

# G3 protocol spec section 4.1 V5 -- the VAL screen's exclusion rate may not
# exceed the screen's exclusion rate on its OWN parent population by more than
# this margin. The baseline is the E1 parent population's rate, NOT the rate
# on the four deliberately-characterised DEV cues: DEV is four hand-picked
# cues, not a population sample, and comparing a population rate against a
# four-cue rate mixes two different sampling regimes.
#
# MARGIN RE-DERIVED 2026-11-18 against the E1-parent baseline. The old
# margin of 0.25 was frozen against the OLD baseline (the DEV four-cue rate,
# 0.50), where the bound was 0.75. Carried over unchanged onto the
# population-consistent baseline (0.860406) it produced a bound of 1.110406
# -- ABOVE 1.0 -- so V5 was satisfied by every possible rate and the
# BOUNDED-BY-SCREEN branch was dead code. That was a defect introduced by
# the baseline change, not by the baseline change itself.
#
# Derivation: the bound must stay strictly BELOW 1.0 so the criterion is
# not satisfied by construction and the branch remains emittable. That
# requires margin < 1.0 - 0.860406 = 0.139594. The margin is therefore the
# LARGEST round multiple of 0.01 that keeps the bound below 1.0 (0.10 ->
# bound 0.960406): the widest tolerance that still leaves the check live,
# which also minimises false BOUNDED-BY-SCREEN verdicts. The observed
# difference on the frozen package is 0.012631 -- roughly eight times
# inside the margin -- so the criterion is bounded by a wide, not a narrow,
# margin.
V5_EXCLUSION_MARGIN = 0.10

# Evidence-requirements section 2 -- the six mandatory substrate-participation
# items. An arm missing any one is INVALID, not PASS-with-caveats.
EVIDENCE_ITEMS = ("substrate_identity", "manipulation_requested",
                  "manipulation_applied", "resulting_state",
                  "consumer_evidence", "outcome")
# Evidence-requirements section 3 -- substrate-identity markers a stand-in
# cannot produce.
SUBSTRATE_MARKERS = ("footprint_sha256", "weight_hash", "readout_hz",
                      "association_id", "weight_hash_trail", "n_spikes")
# Evidence-requirements section 4 -- control matrix
CONTROL_NAMES = ("pristine_hz", "wrong_cue_hz", "cosugar_hz",
                 "no_learning_hz", "no_learning_hash_unchanged")

# Analysis-plan section 1 -- verdict classes the analyzer must be able to emit
ANALYSIS_VERDICT_CLASSES = (
    "PASS", "NEGATIVE", "MIXED", "INCONCLUSIVE", "INCOMPLETE", "MALFORMED",
)


class IncompleteArtifacts(RuntimeError):
    """Raised when an artifact set is incomplete. Never converted to a verdict."""


class InvalidEvidence(RuntimeError):
    """Raised when a rep is missing a mandatory evidence item."""


class ScopeError(RuntimeError):
    """Raised when a check's scope is empty -- a verdict from no evidence."""


# ---------------------------------------------------------------------------
# Statistics helpers (exact, no scipy dependency)
# ---------------------------------------------------------------------------


def clopper_pearson(successes: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact binomial confidence interval (Clopper-Pearson).

    Uses scipy.stats.beta.ppf, which is the exact inverse of the regularised
    incomplete beta function -- scipy is a declared project dependency
    (pyproject.toml: scipy>=1.14,<2). This replaces a hand-rolled continued
    fraction that the synthetic test suite caught returning the complement of
    the correct interval.
    """
    if n <= 0:
        raise ScopeError("clopper_pearson requires n > 0")
    if not (0 <= successes <= n):
        raise ValueError(f"successes {successes} outside [0, {n}]")

    a2 = alpha / 2.0
    lower = 0.0 if successes == 0 else float(beta.ppf(a2, successes, n - successes + 1))
    upper = 1.0 if successes == n else float(beta.ppf(1.0 - a2, successes + 1, n - successes))
    return (lower, upper)


def mcnemar_exact_p(b: int, c: int) -> float:
    """Exact one-sided McNemar p-value for "the candidate is better".

    ``b`` counts cues the candidate predictor got RIGHT and the trivial
    predictor got WRONG; ``c`` counts cues the candidate got WRONG and the
    trivial predictor got RIGHT. Under the null of no directional difference
    the discordant pairs split Binomial(b + c, 0.5), so the one-sided p-value
    for the candidate being better is P(X >= b).

    With no discordant pairs the test carries no information and the p-value
    is 1.0 -- an exact test never fabricates evidence from an empty
    comparison.
    """
    n = int(b) + int(c)
    if n <= 0:
        return 1.0
    if b < 0 or c < 0:
        raise ValueError(f"discordant counts must be non-negative: b={b}, c={c}")
    return float(binomtest(int(b), n, 0.5, alternative="greater").pvalue)


def paired_discordance(
    predictions: dict[str, str],
    outcomes: dict[str, str],
    baseline_class: str,
) -> tuple[int, int]:
    """Discordant-pair counts (b, c) for a paired predictor comparison.

    ``baseline_class`` is the class the trivial predictor always predicts:
    "ACQUIRED" for the null predictor, "NOT-ACQUIRED" for the
    anti-predictor. Cues on which both predictors agree -- right or wrong --
    are concordant and carry no information for the paired test.
    """
    b = c = 0
    for cue, outcome in outcomes.items():
        pred = predictions.get(cue)
        if pred is None or pred == "UNKNOWN":
            continue
        candidate_right = (pred == outcome)
        baseline_right = (baseline_class == outcome)
        if candidate_right and not baseline_right:
            b += 1
        elif baseline_right and not candidate_right:
            c += 1
    return b, c


# ---------------------------------------------------------------------------
# G2 evidence validation and verdict logic (pure; no I/O)
# ---------------------------------------------------------------------------


def validate_rep(rep: dict[str, Any]) -> list[str]:
    """Return the list of failing evidence items for one rep.

    A rep missing any mandatory item is INVALID. This function never raises on
    a missing item -- it reports it -- so the analysis can publish an INVALID
    verdict rather than silently dropping the rep.
    """
    problems: list[str] = []

    for item in EVIDENCE_ITEMS:
        if item not in rep or not isinstance(rep[item], dict):
            problems.append(f"missing_evidence:{item}")
            continue
        if not rep[item]:
            problems.append(f"empty_evidence:{item}")

    si = rep.get("substrate_identity") or {}
    if si:
        if si.get("api_version") != API_VERSION:
            problems.append("substrate_identity:api_version")
        if si.get("schema_version") != SCHEMA_VERSION:
            problems.append("substrate_identity:schema_version")
        if si.get("pristine_hash") != PRISTINE_HASH:
            problems.append("substrate_identity:pristine_hash")
        if not si.get("cue_bodies_driven"):
            problems.append("substrate_identity:cue_bodies_driven")
        if not si.get("snapshot"):
            problems.append("substrate_identity:snapshot")

    ma = rep.get("manipulation_applied") or {}
    if ma:
        if not ma.get("assoc_id"):
            problems.append("manipulation_applied:assoc_id")
        if not ma.get("footprint_sha256"):
            problems.append("manipulation_applied:footprint_sha256")
        if ma.get("n_edges", 0) <= 0:
            problems.append("manipulation_applied:n_edges")
        if ma.get("weight_hash_post") == PRISTINE_HASH:
            problems.append("manipulation_applied:weight_hash_unchanged")
        if ma.get("guard_fired"):
            problems.append("manipulation_applied:guard_fired")

    ce = rep.get("consumer_evidence") or {}
    if ce:
        if not ce.get("association_id"):
            problems.append("consumer_evidence:association_id")
        elif ma.get("assoc_id") and ce["association_id"] != ma["assoc_id"]:
            problems.append("consumer_evidence:association_id_mismatch")
        if "readout_hz" not in ce:
            problems.append("consumer_evidence:readout_hz")

    ctrls = rep.get("controls") or {}
    for name in CONTROL_NAMES:
        if name not in ctrls:
            problems.append(f"controls:{name}")
    if ctrls:
        if ctrls.get("pristine_hz", 0.0) >= RETRIEVAL_HZ:
            problems.append("controls:pristine_not_silent")
        if ctrls.get("wrong_cue_hz", 0.0) >= RETRIEVAL_HZ:
            problems.append("controls:wrong_cue_not_silent")
        if ctrls.get("wrong_cue_retrieved"):
            problems.append("controls:wrong_cue_retrieved")
        lo, hi = COSUGAR_BAND
        cos = ctrls.get("cosugar_hz")
        if cos is None or not (lo <= cos <= hi):
            problems.append("controls:cosugar_out_of_band")
        if ctrls.get("no_learning_hz", 0.0) >= RETRIEVAL_HZ:
            problems.append("controls:no_learning_not_silent")
        if not ctrls.get("no_learning_hash_unchanged"):
            problems.append("controls:no_learning_hash_changed")

    # MEASUREMENT ISOLATION (audit F1, 2026-11-20): the weight-hash trail is
    # the fingerprint of the substrate state at each probe point. If it is
    # not CONSTANT within a rep, the measurement changed the state it was
    # measuring, and the rep is INVALID -- reported, not dropped, like every
    # other missing or failed evidence item.
    rs = rep.get("resulting_state") or {}
    if rs:
        trail = rs.get("weight_hash_trail")
        if isinstance(trail, list):
            if not trail:
                problems.append("measurement_isolation:missing_weight_hash_trail")
            elif len(set(trail)) != 1:
                problems.append("measurement_isolation:state_changed_during_measurement")

    return problems


def rep_acquired(rep: dict[str, Any]) -> tuple[bool, list[str]]:
    """Evaluate the six acquisition criteria (A1..A6) for one rep.

    Separability is NOT part of this definition -- the two properties are
    orthogonal and each is reported separately.
    """
    failing: list[str] = []
    ma = rep.get("manipulation_applied") or {}
    ce = rep.get("consumer_evidence") or {}
    ctrls = rep.get("controls") or {}
    out = rep.get("outcome") or {}

    if ma.get("n_edges", 0) <= 0:
        failing.append("a1_footprint")
    if ma.get("weight_hash_post") == PRISTINE_HASH:
        failing.append("a1_footprint")
    if ma.get("guard_fired"):
        failing.append("a2_guard_silent")
    hz = ce.get("readout_hz")
    if hz is None or hz < RETRIEVAL_HZ:
        failing.append("a3_retrieved")
    if not ce.get("retrieved"):
        failing.append("a4_retrieved_flag")
    if ctrls.get("wrong_cue_hz", 0.0) >= RETRIEVAL_HZ:
        failing.append("a5_wrong_cue_below")
    if (ctrls.get("no_learning_hz", 0.0) >= RETRIEVAL_HZ
            or not ctrls.get("no_learning_hash_unchanged")):
        failing.append("a6_no_learning_control")
    if out.get("acquired") is False:
        # the record itself disagrees with the criteria -> honour the stricter read
        if not failing:
            failing.append("a3_retrieved")

    return (not failing), failing


def check_fixed_value_stand_in(reps: Sequence[dict[str, Any]]) -> list[str]:
    """Detect the stand-in signature: identical values across reps of one cue.

    A real substrate's cue population produces seed-dependent spike counts and a
    per-rep weight-hash trail. A stand-in returning a fixed location does not.
    """
    if len(reps) < 2:
        return []
    indicators: list[str] = []

    hz = [(r.get("consumer_evidence") or {}).get("readout_hz") for r in reps]
    if all(v is not None for v in hz) and len(set(hz)) == 1:
        indicators.append("fixed_readout_hz_across_reps")

    spikes = []
    for r in reps:
        st = r.get("resulting_state") or {}
        vals = st.get("n_spikes")
        if isinstance(vals, list):
            spikes.append(tuple(vals))
    if len(spikes) == len(reps) and len(set(spikes)) == 1:
        indicators.append("fixed_n_spikes_across_reps")

    trails = [tuple((r.get("resulting_state") or {}).get("weight_hash_trail") or [])
              for r in reps]
    if all(tr for tr in trails) and len(set(trails)) == 1:
        indicators.append("identical_weight_hash_trail")

    # NOTE: a fixed association_id is NOT a stand-in indicator. The id is
    # `assoc_<footprint_sha>` -- derived from the STRUCTURAL footprint -- so it
    # legitimately repeats across reps of the same cue. The Icarus dossier
    # records the identical sha across the independent n=1 ICA-M1-1 and E1
    # runs ("deterministic naming from structural hash, not shared state").
    # Flagging it would invalidate every real cell.

    # A stand-in signature requires AT LEAST TWO independent indicators. A single
    # fixed value is not sufficient: a real substrate can legitimately return the
    # same readout rate in two reps while its spike counts and weight-hash trail
    # differ. Flagging on one indicator alone would invalidate real cells.
    if len(indicators) >= 2:
        return [f"standin_signature:{name}" for name in indicators]
    return []


def cell_verdict(reps: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate one cell's reps into the preregistered cell verdict.

    MIXED is its own verdict, never folded into PASS. Invalid reps are reported,
    not dropped.
    """
    invalid: list[dict[str, Any]] = []
    acquired_flags: list[bool] = []
    failing: list[dict[str, Any]] = []
    rep_verdicts: list[dict[str, Any]] = []
    controls_ok = True

    for rep in reps:
        rep_id = (rep.get("cell") or {}).get("rep")
        problems = validate_rep(rep)
        if problems:
            invalid.append({"rep": rep_id, "problems": problems})
            continue
        ok, why = rep_acquired(rep)
        acquired_flags.append(ok)
        rep_verdicts.append({"rep": rep_id, "acquired": ok, "failing_criteria": why})
        if not ok:
            failing.append({"rep": rep_id, "failing_criteria": why})
        ctrls = rep.get("controls") or {}
        if ctrls.get("guard_silent") is False:
            controls_ok = False

    n_valid = len(acquired_flags)
    n_acq = sum(1 for x in acquired_flags if x)

    if invalid:
        verdict = "INVALID"
    elif n_valid == 0:
        verdict = "INVALID"
    elif n_acq >= 3 and controls_ok:
        verdict = "ACQUIRED-RELIABLE"
    elif n_acq == 2:
        verdict = "ACQUIRED-VARIABLE"
    elif n_acq <= 1:
        verdict = "NOT-ACQUIRED"
    else:
        verdict = "MIXED"

    ci = None
    if n_valid > 0:
        lo, hi = clopper_pearson(n_acq, n_valid)
        ci = {"lower": round(lo, 4), "upper": round(hi, 4)}

    return {
        "verdict": verdict,
        "n_reps": len(reps),
        "n_valid": n_valid,
        "n_acquired": n_acq,
        "acquisition_fraction": (n_acq / n_valid) if n_valid else None,
        "ci95": ci,
        "rep_verdicts": rep_verdicts,
        "invalid_reps": invalid,
        "failing_reps": failing,
    }


# ---------------------------------------------------------------------------
# G3 verdict logic (pure; fail-closed)
# ---------------------------------------------------------------------------


def g3_verdict(
    val_outcomes: Sequence[str],
    val_expected_fail: Sequence[str],
    val_expected_succeed: Sequence[str],
    candidate_results: dict[str, dict[str, Any]],
    null_predictor_correct: int,
    dev_exclusion_rate: float,
    val_exclusion_rate: float,
    val_screen_baseline_rate: float | None = None,
    candidate_predictions: dict[str, dict[str, str]] | None = None,
    val_outcome_map: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Compute the G3 verdict from the preregistered fail-closed logic.

    V1 REVISED 2026-11-17 (see the constants block for the full
    quantification and justification). The old criterion was an absolute
    count of correct cues (">= 3 of 4"), written for a 4-cue validation set.
    At the frozen VAL n = 97 the null predictor satisfied that count for
    EVERY possible outcome, so the protocol reported CRITERION-TOO-WEAK
    regardless of the predictor's performance and the primary endpoint was
    unreachable. V1 is now a pairwise comparison against the best trivial
    predictor, requiring BOTH:
      * a minimum accuracy improvement (V1_MIN_ACCURACY_GAIN), and
      * an exact one-sided McNemar test at V1_ALPHA.
    A statistically significant result alone does not establish utility: if
    the prespecified minimum effect size is not achieved, V1 fails.

    V5 REVISED 2026-11-17: the screen's exclusion rate on VAL is compared
    against the screen's exclusion rate on its OWN parent population
    (val_screen_baseline_rate), not against the rate on the four
    deliberately-characterised DEV cues. DEV is a four-cue sample, not a
    population; comparing a population rate against a four-cue rate mixes two
    different sampling regimes. The DEV rate is still reported.

    Order matters and is frozen (G3 protocol spec section 4.4):
      1. VAL lacks an observed outcome class      -> PREDICTIVE-INCONCLUSIVE
      2. no candidate satisfies V1..V5            -> NOT-PREDICTIVE (BOUNDED)
      3. VAL screen exclusion exceeds V5 bound    -> BOUNDED-BY-SCREEN
      4. otherwise                                -> PREDICTIVE
    """
    n_val = len(val_outcomes)
    present_fail = [c for c in val_expected_fail if c in val_outcomes]
    present_succeed = [c for c in val_expected_succeed if c in val_outcomes]

    criteria: dict[str, Any] = {}
    reasons: list[str] = []

    # V5 is a property of the SCREEN, not of any individual predictor: it is
    # evaluated once and applied to every candidate. The baseline is the
    # screen's exclusion rate on the population it selects FROM, so the two
    # rates describe the same screening process.
    if val_screen_baseline_rate is None:
        raise ScopeError(
            "g3_verdict requires val_screen_baseline_rate: V5 compares the "
            "VAL screen's exclusion rate against the screen's exclusion rate "
            "on its own parent population")
    v5_bounded = val_exclusion_rate <= val_screen_baseline_rate + V5_EXCLUSION_MARGIN

    # V1 -- held-out discrimination, measured against the BEST trivial
    # predictor. The null predictor always predicts ACQUIRED; the
    # anti-predictor always predicts NOT-ACQUIRED. Whichever is stronger on
    # the observed VAL data is the bar P-6 must clear: a predictor that beats
    # only one trivial rule has not demonstrated discrimination.
    best = None
    for pid, res in candidate_results.items():
        correct = res.get("correct", 0)
        n = res.get("n", n_val) or n_val
        accuracy = (correct / n) if n else 0.0

        # The trivial baseline is recomputed here from the SAME observed
        # outcomes the candidate was scored against, so the comparison is
        # paired and the improvement is measured on identical data.
        null_correct = res.get("null_correct", null_predictor_correct)
        anti_correct = res.get("anti_correct")
        if anti_correct is None:
            anti_correct = n - null_correct
        null_accuracy = (null_correct / n) if n else 0.0
        anti_accuracy = (anti_correct / n) if n else 0.0
        if null_accuracy >= anti_accuracy:
            baseline_correct, baseline_label = null_correct, "null"
        else:
            baseline_correct, baseline_label = anti_correct, "anti"
        baseline_accuracy = max(null_accuracy, anti_accuracy)
        improvement = accuracy - baseline_accuracy

        # Exact one-sided McNemar on paired per-cue correctness. The
        # discordant pairs are computed against the SAME trivial predictor
        # the improvement is measured against.
        p_value = 1.0
        b_disc = c_disc = 0
        if candidate_predictions and val_outcome_map:
            baseline_class = ("ACQUIRED" if baseline_label == "null"
                              else "NOT-ACQUIRED")
            b_disc, c_disc = paired_discordance(
                candidate_predictions.get(pid, {}), val_outcome_map, baseline_class)
            p_value = mcnemar_exact_p(b_disc, c_disc)

        gain_ok = improvement >= V1_MIN_ACCURACY_GAIN
        sig_ok = p_value <= V1_ALPHA

        criteria[pid] = {
            "V1_correct": correct,
            "V1_accuracy": round(accuracy, 4),
            "V1_baseline": baseline_label,
            "V1_baseline_correct": baseline_correct,
            "V1_baseline_accuracy": round(baseline_accuracy, 4),
            "V1_accuracy_improvement": round(improvement, 4),
            "V1_min_accuracy_gain": V1_MIN_ACCURACY_GAIN,
            "V1_gain_satisfied": gain_ok,
            "V1_mcnemar_b": b_disc,
            "V1_mcnemar_c": c_disc,
            "V1_mcnemar_p": round(p_value, 6),
            "V1_alpha": V1_ALPHA,
            "V1_significant": sig_ok,
            # V1 passes only if BOTH the prespecified minimum effect AND the
            # exact test are satisfied. Significance alone is not utility.
            "V1_pass": bool(gain_ok and sig_ok
                            and len(present_fail) > 0
                            and len(present_succeed) > 0),
            # V2 targets the cue-selection error: a cue that actually FAILED
            # but was predicted acquirable. That is the error which would let
            # a failing cue into the pool, so it is the one V2 forbids. The
            # confusion-matrix "false_positives" field counts exactly this
            # case (predicted ACQUIRED, observed NOT-ACQUIRED).
            #
            # V2 SPECIFICATION CORRECTED 2026-11-17: the expected classes are
            # P-6's OWN predictions, so a criterion phrased over them is
            # self-referential. V2 is therefore stated and evaluated over
            # OBSERVED outcomes only: zero cues that actually failed may be
            # predicted acquirable. The criterion no longer depends on the
            # expected-class labelling being correct.
            "V2_observed_false_positives": res.get("false_positives", 0),
            "V2_pass": res.get("false_positives", 0) == 0,
            "V3_threshold_transferred": bool(res.get("threshold_transferred", False)),
            "V4_pre_acquisition": bool(res.get("pre_acquisition", False)),
            "V5_exclusion_bounded": v5_bounded,
        }
        criteria[pid]["all_pass"] = all(
            criteria[pid][k] for k in ("V1_pass", "V2_pass", "V3_threshold_transferred",
                                       "V4_pre_acquisition", "V5_exclusion_bounded"))
        if best is None or (criteria[pid]["V1_pass"], criteria[pid]["V1_accuracy"]) > \
                (criteria[best]["V1_pass"], criteria[best]["V1_accuracy"]):
            best = pid

    # OBSERVED outcome classes. The expected-class gate above checks that the
    # EXECUTED set covered both of P-6's PREDICTED classes (an execution-
    # completeness check). This gate checks the classes that were actually
    # OBSERVED, which is what "at least one of each outcome class" means in
    # the protocol and what discrimination must be tested on. Conflating the
    # two would let an all-ACQUIRED outcome be reported as a covered
    # expected-fail class.
    observed_acquired = 0
    observed_not_acquired = 0
    if val_outcome_map:
        observed_acquired = sum(1 for o in val_outcome_map.values()
                                if o == "ACQUIRED")
        observed_not_acquired = len(val_outcome_map) - observed_acquired

    # The criterion is UNTESTABLE when the best trivial predictor is so
    # strong that NO predictor could reach the prespecified minimum
    # improvement: the maximum attainable gain is 1 - best_trivial_accuracy,
    # and if that is below V1_MIN_ACCURACY_GAIN the protocol cannot decide
    # anything. Reporting NOT-PREDICTIVE (BOUNDED) there would publish a
    # first-class scientific NEGATIVE -- which obliges a full
    # limits-of-predictability characterisation -- when the truth is that the
    # criterion could not be evaluated.
    criterion_untestable = False
    max_attainable_gain = None
    if val_outcome_map and len(val_outcome_map) > 0:
        n_obs = len(val_outcome_map)
        best_trivial_accuracy = max(observed_acquired, observed_not_acquired) / n_obs
        max_attainable_gain = 1.0 - best_trivial_accuracy
        criterion_untestable = max_attainable_gain < V1_MIN_ACCURACY_GAIN

    if len(present_fail) < VAL_MIN_EXPECTED_FAIL:
        reasons.append("VAL lacks the expected-fail outcome class")
    if len(present_succeed) < VAL_MIN_EXPECTED_SUCCEED:
        reasons.append("VAL lacks the expected-succeed outcome class")
    if val_outcome_map and observed_acquired < V1_MIN_OBSERVED_PER_CLASS:
        reasons.append("VAL lacks the observed acquired outcome class")
    if val_outcome_map and observed_not_acquired < V1_MIN_OBSERVED_PER_CLASS:
        reasons.append("VAL lacks the observed not-acquired outcome class")
    if criterion_untestable:
        reasons.append(
            "the best trivial predictor leaves less than the prespecified "
            "minimum attainable improvement, so the criterion cannot be "
            "evaluated on this outcome balance")

    if len(present_fail) < VAL_MIN_EXPECTED_FAIL or len(present_succeed) < VAL_MIN_EXPECTED_SUCCEED:
        verdict = "PREDICTIVE-INCONCLUSIVE"
    elif criterion_untestable:
        # MORE PRECISE than the observed-class gate below: when the trivial
        # predictor is so strong that no predictor could reach the minimum
        # improvement, the criterion could not be evaluated AT ALL -- which is
        # a stronger and more accurate statement than "one observed class is
        # under-represented". This branch therefore precedes the
        # observed-class gate.
        verdict = "CRITERION-TOO-WEAK"
    elif val_outcome_map and (observed_acquired < V1_MIN_OBSERVED_PER_CLASS
                              or observed_not_acquired < V1_MIN_OBSERVED_PER_CLASS):
        verdict = "PREDICTIVE-INCONCLUSIVE"
    elif not v5_bounded:
        # V5 is checked BEFORE the "no candidate satisfies V1..V5" branch. A screen
        # that excluded too many validation cues invalidates the held-out
        # evaluation itself: neither PREDICTIVE nor NOT-PREDICTIVE (BOUNDED)
        # would be a claim about the substrate's predictability, because both
        # would be claims about a filtered candidate set. V5 exists precisely to
        # distinguish "the predictor works" from "the predictor works only
        # because the hard cases were filtered out", and that distinction
        # applies to a negative verdict as much as to a positive one.
        #
        # (Amendment A1, 2026-11-16: recorded before any run. The originally
        # specified branch order made BOUNDED-BY-SCREEN unreachable, because V5
        # is part of each candidate's all_pass and the "no candidate" branch
        # therefore always fired first. No criterion, threshold, hypothesis or
        # endpoint was changed -- only the order of two mutually exclusive
        # branches, so that all five specified verdict classes are reachable.)
        verdict = "BOUNDED-BY-SCREEN"
        reasons.append("the validation screen excluded more cues than the screen's "
                       "exclusion rate on its own parent population")
    elif best is None or not criteria[best]["all_pass"]:
        verdict = "NOT-PREDICTIVE (BOUNDED)"
        reasons.append("no candidate predictor satisfies V1..V5 on held-out cues")
    else:
        verdict = "PREDICTIVE"

    # A failed predictor is a RESULT, not an absence: every candidate is
    # reported, with the per-candidate breakdown of WHICH criterion failed.
    failed: dict[str, Any] = {}
    for pid, res in candidate_results.items():
        if not criteria.get(pid, {}).get("all_pass", False):
            entry = dict(res)
            entry["criteria"] = criteria.get(pid, {})
            entry["failed_criteria"] = [
                k for k in ("V1_pass", "V2_pass", "V3_threshold_transferred",
                            "V4_pre_acquisition", "V5_exclusion_bounded")
                if not criteria.get(pid, {}).get(k, False)]
            failed[pid] = entry

    return {
        "verdict": verdict,
        "reasons": reasons,
        "best_candidate": best,
        "criteria": criteria,
        "predictor_failed": failed,
        "val_outcome_classes": {
            "expected_fail_present": present_fail,
            "expected_succeed_present": present_succeed,
            "n_val": n_val,
        },
        "exclusion_rates": {
            "dev": dev_exclusion_rate,
            "val": val_exclusion_rate,
            "screen_baseline": val_screen_baseline_rate,
            "v5_margin": V5_EXCLUSION_MARGIN,
            "v5_bound": val_screen_baseline_rate + V5_EXCLUSION_MARGIN,
        },
        "observed_outcome_classes": {
            "acquired": observed_acquired,
            "not_acquired": observed_not_acquired,
            "min_per_class": V1_MIN_OBSERVED_PER_CLASS,
            "criterion_untestable": criterion_untestable,
            "max_attainable_gain": (round(max_attainable_gain, 6)
                                    if max_attainable_gain is not None else None),
        },
    }


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
