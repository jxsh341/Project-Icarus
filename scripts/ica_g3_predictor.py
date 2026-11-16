"""ICA-G3 learnability-prediction module.

IMPLEMENTATION ONLY. Computes candidate predictors from the FROZEN SNAPSHOT
ALONE -- no acquisition run, no probe of the candidate cue, no outcome data.
A predictor that requires a run is not a predictor; it is a measurement.

The G3 verdict logic itself lives in ica_g2_g3_spec.g3_verdict so that the
frozen analysis script and the tests share one implementation.

Specification: SIR program/docs/SIR_G2_G3_G3_PROTOCOL_SPECIFICATION.md
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import ica_g2_g3_spec as spec  # noqa: E402

SNAPSHOT_DIR = ROOT / "data/processed/neuprint_snapshots/run-007"
MN9_L = spec.MN9_L


@dataclass
class RouteStructure:
    """Structural route facts about one cue candidate, computed from the snapshot.

    The route semantics follow scripts/phase2_pool_prefilter.py EXACTLY:
      leg-1 : positive out-edges from the cue's members onto 1-hop targets
      leg-2 : the POSITIVE weight of a target's edge INTO MN9_L
              (i.e. W[:, MN9_L], INCOMING to the readout -- NOT MN9_L's
              outgoing edges, which is what the pre-remediation code read)
      strong: a target whose leg-2 >= STRONG_LEG2 (20)
    """
    leg2_max: float
    strong_leg2_target_count: int
    coincident_leg1: float
    leg1_surplus: float
    out_degree: int
    in_degree: int
    body_count: int
    target_diversity: int
    innate_mn9_hz: float | None = None
    spike_response_rate: float | None = None


def route_structure(
    matrix,
    nodes: list[int],
    idx: dict[int, int],
    cue_bodies: Sequence[int],
    drive_bodies: Sequence[int],
) -> RouteStructure:
    """Compute the structural candidates P-1..P-8 for one cue candidate.

    matrix: signed sparse adjacency (csr). idx: bodyId -> matrix index.
    """
    member_idx = [idx[b] for b in cue_bodies if b in idx]
    if not member_idx:
        raise spec.ScopeError(f"no cue bodies found in snapshot: {list(cue_bodies)}")

    # out-edges of the cue members, positive only
    leg1_targets: dict[int, float] = {}
    for i in member_idx:
        start, end = matrix.indptr[i], matrix.indptr[i + 1]
        for j, v in zip(matrix.indices[start:end], matrix.data[start:end]):
            if v > 0:
                leg1_targets[j] = leg1_targets.get(j, 0.0) + float(v)

    # leg-2: the POSITIVE weight of each target's edge INTO MN9_L.
    #
    # F-1 FIX (2026-11-16). The pre-remediation code read
    # matrix.indptr[mn9_i], i.e. MN9_L's OUTGOING edges. A leg-2 ROUTE INTO
    # the readout is the INCOMING direction: W[:, MN9_L], exactly as
    # scripts/phase2_pool_prefilter.py computes it. Reading the wrong
    # direction returned leg2_max = 3.0 for every candidate and made the
    # structural screen admit everything.
    mn9_i = idx.get(MN9_L)
    leg2: dict[int, float] = {}
    if mn9_i is not None:
        column = matrix.tocsc()[:, mn9_i].tocoo()
        for r, v in zip(column.row, column.data):
            if v > 0:
                leg2[int(r)] = float(v)

    # CRITICAL SCOPING (F-1 fix, second correction): leg-2 is only meaningful
    # for targets the cue can ACTUALLY REACH, i.e. the cue's own leg-1
    # targets. Phase 2 restricts into_mn9 to those targets:
    #     strong = {t: into_mn9[t] for t in per_target_leg1
    #                if into_mn9.get(t, 0.0) >= STRONG}
    # Reading leg-2 over ALL incoming neurons to MN9_L instead (without the
    # leg-1 scoping) gives every candidate the same 96 -- the strongest
    # incoming edge to MN9_L, which most cues cannot reach.
    strong = {t: leg2[t] for t in leg1_targets
              if leg2.get(t, 0.0) >= spec.STRONG_LEG2}
    # Phase 2 semantics: max_leg2 is taken over the STRONG routes only.
    leg2_max = max(strong.values()) if strong else 0.0
    coincident_leg1 = 0.0
    leg1_surplus = 0.0
    if strong:
        # coincident leg-1: the summed positive leg-1 weight of the cue's members
        # onto the target(s) carrying the maximum leg-2
        max_leg2 = leg2_max
        coincident_leg1 = max(
            (leg1_targets.get(t, 0.0) for t, w in strong.items() if w == max_leg2),
            default=0.0)
        leg1_surplus = coincident_leg1 - spec.KICK_FIRE

    out_deg = 0
    for i in member_idx:
        out_deg += int(matrix.indptr[i + 1] - matrix.indptr[i])
    # RL-3 FIX (2026-11-16): in-degree was hardcoded 0. It is computable from
    # the frozen snapshot via the CSC transpose (the column's non-zeros).
    in_deg = 0
    csc = matrix.tocsc()
    for i in member_idx:
        in_deg += int(csc.indptr[i + 1] - csc.indptr[i])
    target_diversity = len(leg1_targets)

    return RouteStructure(
        leg2_max=leg2_max,
        strong_leg2_target_count=len(strong),
        coincident_leg1=coincident_leg1,
        leg1_surplus=leg1_surplus,
        out_degree=out_deg,
        in_degree=in_deg,
        body_count=len(cue_bodies),
        target_diversity=target_diversity,
    )


def candidate_values(rs: RouteStructure) -> dict[str, float]:
    """Map the route structure onto the named candidate predictors."""
    return {
        "P-1": rs.leg2_max,
        "P-2": rs.coincident_leg1,
        "P-3": float(rs.strong_leg2_target_count),
        "P-4": rs.leg1_surplus,
        "P-5": float(rs.out_degree),
        "P-6": float(rs.in_degree),
        "P-7": float(rs.body_count),
        "P-8": float(rs.target_diversity),
        # P-9 and P-10 are set from measurement, not from structure
        "P-9": rs.spike_response_rate if rs.spike_response_rate is not None else float("nan"),
        "P-10": rs.innate_mn9_hz if rs.innate_mn9_hz is not None else float("nan"),
    }


def threshold_from_dev(dev_rows: Sequence[dict[str, Any]], predictor: str) -> float:
    """Fit a threshold on DEV outcomes: the midpoint between the two classes.

    Ties resolve to the lower class boundary so the rule is deterministic.
    """
    acquired = [r["values"][predictor] for r in dev_rows if r["outcome"] == "ACQUIRED"]
    not_acquired = [r["values"][predictor] for r in dev_rows if r["outcome"] == "NOT-ACQUIRED"]
    if not acquired or not not_acquired:
        raise spec.ScopeError(
            f"DEV threshold for {predictor} needs both outcome classes; "
            f"got {len(acquired)} acquired, {len(not_acquired)} not acquired")
    # The threshold separates the classes when the NOT-ACQUIRED values sit
    # BELOW the ACQUIRED values (higher_is_acquirable). Overlap -- i.e. some
    # not-acquired value at or above the lowest acquired value -- means the
    # predictor does not separate the classes on DEV and cannot be fitted.
    hi = min(acquired)
    lo = max(not_acquired)
    if lo >= hi:
        raise spec.ScopeError(
            f"DEV classes overlap for {predictor} (max not-acquired {lo} >= min acquired {hi})")
    return (lo + hi) / 2.0


def predict(values: dict[str, float], predictor: str, threshold: float,
            higher_is_acquirable: bool) -> str:
    """Apply a transferred threshold to one cue's values."""
    v = values[predictor]
    if v != v:  # NaN -> unknown
        return "UNKNOWN"
    if higher_is_acquirable:
        return "ACQUIRED" if v >= threshold else "NOT-ACQUIRED"
    return "ACQUIRED" if v <= threshold else "NOT-ACQUIRED"


def confusion(predictions: dict[str, str], outcomes: dict[str, str]) -> dict[str, Any]:
    """Confusion matrix plus the counts the V1/V2 criteria need."""
    correct = 0
    false_negatives = 0
    false_positives = 0
    unknown = 0
    matrix = {"TP": 0, "FP": 0, "TN": 0, "FN": 0, "UNKNOWN": 0}
    for cue, outcome in outcomes.items():
        pred = predictions.get(cue, "UNKNOWN")
        if pred == "UNKNOWN":
            unknown += 1
            matrix["UNKNOWN"] += 1
            continue
        if pred == outcome:
            correct += 1
            matrix["TP" if outcome == "ACQUIRED" else "TN"] += 1
        else:
            if pred == "ACQUIRED" and outcome == "NOT-ACQUIRED":
                false_positives += 1
                matrix["FP"] += 1
            else:
                false_negatives += 1
                matrix["FN"] += 1
    n = len(outcomes)
    ci = spec.clopper_pearson(correct, n) if n else None
    return {
        "correct": correct,
        "n": n,
        "false_negatives": false_negatives,
        "false_positives": false_positives,
        "unknown": unknown,
        "matrix": matrix,
        "ci95": {"lower": round(ci[0], 4), "upper": round(ci[1], 4)} if ci else None,
    }


def null_predictor(outcomes: dict[str, str], always: str = "ACQUIRED") -> dict[str, Any]:
    """The null and anti-predictor controls (G3 spec section 5)."""
    preds = {cue: always for cue in outcomes}
    return confusion(preds, outcomes)


def screen_exclusions(
    candidates: Sequence[tuple[str, Sequence[int]]],
    route_by_cue: dict[str, RouteStructure],
    min_leg2: float = spec.STRONG_LEG2,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Apply the frozen structural screen to a candidate pool.

    Returns (excluded_cues, exclusion_records). Excluded cues are reported as
    EXCLUDED-BY-SCREEN -- never FAILED. The caller publishes this list.
    """
    excluded: list[str] = []
    records: list[dict[str, Any]] = []
    for cue, bodies in candidates:
        rs = route_by_cue.get(cue)
        if rs is None:
            excluded.append(cue)
            records.append({"cue": cue, "reason": "no_route_structure"})
            continue
        if rs.leg2_max < min_leg2:
            excluded.append(cue)
            records.append({"cue": cue, "reason": "leg2_below_screen",
                            "leg2_max": rs.leg2_max, "min_leg2": min_leg2})
    return excluded, records


def exclusion_rate(n_excluded: int, n_total: int) -> float:
    if n_total <= 0:
        raise spec.ScopeError("exclusion rate requires a non-empty candidate pool")
    return n_excluded / n_total
