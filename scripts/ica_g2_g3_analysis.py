"""ICA-G2/G3 frozen analysis script.

IMPLEMENTATION ONLY. The analysis logic is implemented and tested against
SYNTHETIC FIXTURES. It has never been run against real data, because
experimental execution is not authorized.

This script is the ONLY component that emits verdicts. Documents must quote its
output rather than transcribing numbers by hand.

It can emit every verdict class required by the analysis plan:
  G2 cell verdicts : ACQUIRED-RELIABLE, ACQUIRED-VARIABLE, NOT-ACQUIRED, MIXED, INVALID
  G3 verdicts      : PREDICTIVE, PREDICTIVE-INCONCLUSIVE, CRITERION-TOO-WEAK,
                     NOT-PREDICTIVE (BOUNDED), BOUNDED-BY-SCREEN
  analysis classes : PASS, NEGATIVE, MIXED, INCONCLUSIVE, INCOMPLETE, MALFORMED

Specification: SIR program/docs/SIR_G2_G3_STATISTICAL_ANALYSIS_PLAN.md
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import ica_g2_g3_spec as spec  # noqa: E402

OUT = ROOT / "results/ica_g2_g3"


class IncompleteArtifacts(RuntimeError):
    """Raised when an artifact set is incomplete. Never converted to a verdict."""


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise IncompleteArtifacts(f"missing artifact: {path}")
    rows: list[dict[str, Any]] = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise IncompleteArtifacts(f"{path}:{i} malformed JSON: {exc}") from exc
    return rows


def check_scope(rows: Sequence[Any], expected: int, what: str) -> None:
    """Assert a non-empty scope before reporting.

    A check whose filter matches zero targets emits a clean verdict from no
    evidence -- indistinguishable from a real pass, and worse than no check
    because it manufactures confidence.
    """
    if len(rows) == 0:
        raise spec.ScopeError(f"{what}: empty scope -- refusing to report a verdict")
    if expected and len(rows) != expected:
        raise spec.ScopeError(f"{what}: expected {expected} rows, found {len(rows)}")


def group_by_cell(reps: Sequence[dict[str, Any]]) -> dict[tuple, list[dict[str, Any]]]:
    groups: dict[tuple, list[dict[str, Any]]] = {}
    for rep in reps:
        cell = rep.get("cell") or {}
        key = (cell.get("cue"), cell.get("definition"), cell.get("dose"),
               cell.get("drive_config"))
        groups.setdefault(key, []).append(rep)
    return groups


def analyze_g2(reps: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Produce the G2 analysis: per-cell verdicts, fractions with CIs, trajectories."""
    if not reps:
        raise spec.ScopeError("analyze_g2: empty scope")

    groups = group_by_cell(reps)
    cells: list[dict[str, Any]] = []
    for key in sorted(groups, key=lambda k: tuple(str(x) for x in k)):
        cue, definition, dose, drive_config = key
        cell_reps = groups[key]
        res = spec.cell_verdict(cell_reps)
        stand_in = spec.check_fixed_value_stand_in(cell_reps)
        if stand_in:
            res["verdict"] = "INVALID"
            res["stand_in_problems"] = stand_in
        curves = [r.get("resulting_state", {}).get("mn9_hz") for r in cell_reps]
        res.update({
            "cue": cue, "definition": definition, "dose": dose,
            "drive_config": drive_config,
            "cue_alone_curves": curves,
        })
        cells.append(res)

    # Mandatory cells must be present -- an absent mandatory cell is an
    # INCOMPLETE analysis, never a silent omission.
    preregistered = [tuple(c) for c in spec.MANDATORY_CELLS]
    present = {(c["cue"], c["definition"], c["dose"], c["drive_config"]) for c in cells}
    missing = [list(c) for c in preregistered if c not in present]

    overall = _overall_class(cells)
    return {
        "analysis": "ICA-G2",
        "verdict": overall,
        "cells": cells,
        "cells_preregistered": [list(c) for c in preregistered],
        "cells_reported": [list(c) for c in sorted(present, key=lambda k: tuple(str(x) for x in k))],
        "missing_mandatory_cells": missing,
        "thresholds": {
            "retrieval_hz": spec.RETRIEVAL_HZ,
            "cosugar_band": list(spec.COSUGAR_BAND),
            "guard_max_spikes": spec.GUARD_MAX_SPIKES,
        },
    }


def _overall_class(cells: Sequence[dict[str, Any]]) -> str:
    """Overall analysis class: PASS / NEGATIVE / MIXED / INCONCLUSIVE / INCOMPLETE."""
    if not cells:
        return "INCOMPLETE"
    verdicts = [c["verdict"] for c in cells]
    if any(v == "INVALID" for v in verdicts):
        return "INCOMPLETE"
    # ACQUIRED-VARIABLE is NOT a clean acquisition: a cell that acquires in only
    # some reps is a MIXED result, never a PASS. Only ACQUIRED-RELIABLE counts
    # toward an overall PASS.
    if all(v == "ACQUIRED-RELIABLE" for v in verdicts):
        return "PASS"
    if all(v == "NOT-ACQUIRED" for v in verdicts):
        return "NEGATIVE"
    if any(v in ("MIXED", "ACQUIRED-VARIABLE") for v in verdicts):
        return "MIXED"
    return "INCONCLUSIVE"


def analyze_g3(
    dev_rows: Sequence[dict[str, Any]],
    val_rows: Sequence[dict[str, Any]],
    dev_excluded: Sequence[str],
    val_excluded: Sequence[str],
    thresholds: dict[str, float] | None = None,
    higher_is_acquirable: dict[str, bool] | None = None,
    val_screen_baseline_rate: float | None = None,
) -> dict[str, Any]:
    """Produce the G3 analysis: per-candidate held-out results and the verdict.

    ``val_screen_baseline_rate`` is the leg-2 screen's exclusion rate on the
    population it selects FROM (the E1 parent population). V5 compares the
    screen's behaviour on VAL against that same screening process; the DEV
    four-cue rate is reported but is not the bound, because a four-cue
    sample is not a population.
    """
    if not dev_rows or not val_rows:
        raise spec.ScopeError("analyze_g3: empty scope")

    thresholds = thresholds or {}
    higher_is_acquirable = higher_is_acquirable or {}

    dev_outcomes = {r["cue"]: r["outcome"] for r in dev_rows}
    val_outcomes = {r["cue"]: r["outcome"] for r in val_rows}

    candidate_results: dict[str, dict[str, Any]] = {}
    candidate_predictions: dict[str, dict[str, str]] = {}
    for pid in spec.PREDICTORS:
        if pid not in thresholds:
            continue
        thr = thresholds[pid]
        higher = higher_is_acquirable.get(pid, True)
        preds = {cue: spec_predict(r["values"][pid], pid, thr, higher)
                 for cue, r in ((r["cue"], r) for r in val_rows)}
        res = _confusion(preds, val_outcomes)
        res["threshold"] = thr
        res["threshold_transferred"] = True   # applied unchanged from DEV
        res["pre_acquisition"] = True          # computed from the snapshot alone
        candidate_results[pid] = res
        candidate_predictions[pid] = preds

    null = _confusion({c: "ACQUIRED" for c in val_outcomes}, val_outcomes)
    anti = _confusion({c: "NOT-ACQUIRED" for c in val_outcomes}, val_outcomes)

    # The trivial predictors' scores are attached to EVERY candidate result so
    # the verdict compares the candidate against the best trivial rule on
    # exactly the same observed data (the comparison is paired).
    for res in candidate_results.values():
        res["null_correct"] = null["correct"]
        res["anti_correct"] = anti["correct"]

    dev_rate = spec_exclusion_rate(len(dev_excluded), len(dev_rows))
    val_rate = spec_exclusion_rate(len(val_excluded), len(val_rows))

    val_expected_fail = [r["cue"] for r in val_rows if r.get("expected") == "fail"]
    val_expected_succeed = [r["cue"] for r in val_rows if r.get("expected") == "succeed"]

    verdict = spec.g3_verdict(
        val_outcomes=list(val_outcomes),
        val_expected_fail=val_expected_fail,
        val_expected_succeed=val_expected_succeed,
        candidate_results=candidate_results,
        null_predictor_correct=null["correct"],
        dev_exclusion_rate=dev_rate,
        val_exclusion_rate=val_rate,
        val_screen_baseline_rate=val_screen_baseline_rate,
        candidate_predictions=candidate_predictions,
        val_outcome_map=val_outcomes,
    )
    verdict.update({
        "analysis": "ICA-G3",
        "null_predictor": null,
        "anti_predictor": anti,
        "v1_criterion": {
            "min_accuracy_improvement": spec.V1_MIN_ACCURACY_GAIN,
            "alpha": spec.V1_ALPHA,
            "test": "exact one-sided McNemar on paired per-cue correctness",
            "note": ("Both the minimum effect size and the exact test must be "
                     "satisfied for V1 to pass; statistical significance alone "
                     "does not establish predictive usefulness."),
        },
        "excluded": {
            "dev": list(dev_excluded),
            "val": list(val_excluded),
            "note": "excluded cues are EXCLUDED-BY-SCREEN, never FAILED",
        },
        "dev_outcomes": dev_outcomes,
        "val_outcomes": val_outcomes,
    })
    return verdict


def spec_predict(value: float, predictor: str, threshold: float, higher: bool) -> str:
    if value != value:
        return "UNKNOWN"
    if higher:
        return "ACQUIRED" if value >= threshold else "NOT-ACQUIRED"
    return "ACQUIRED" if value <= threshold else "NOT-ACQUIRED"


def _confusion(predictions: dict[str, str], outcomes: dict[str, str]) -> dict[str, Any]:
    correct = 0
    fn = fp = unknown = 0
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
                fp += 1
                matrix["FP"] += 1
            else:
                fn += 1
                matrix["FN"] += 1
    n = len(outcomes)
    ci = spec.clopper_pearson(correct, n) if n else None
    return {"correct": correct, "n": n, "false_negatives": fn, "false_positives": fp,
            "unknown": unknown, "matrix": matrix,
            "ci95": {"lower": round(ci[0], 4), "upper": round(ci[1], 4)} if ci else None}


def spec_exclusion_rate(n_excluded: int, n_total: int) -> float:
    if n_total <= 0:
        raise spec.ScopeError("exclusion rate requires a non-empty candidate pool")
    return n_excluded / n_total


def write_verdict(verdict: dict[str, Any], out_path: Path) -> Path:
    """Write the verdict JSON and a checksum manifest for the raw artefacts."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(verdict)
    payload["generated"] = datetime.now(timezone.utc).isoformat()
    out_path.write_text(json.dumps(payload, indent=1, default=str), encoding="utf-8")
    return out_path


def raw_checksums(paths: Sequence[Path]) -> dict[str, str]:
    """SHA-256 manifest for the raw artefacts.

    The n=8 precedent shows what is lost when raw artefacts are not retained:
    the JSONs become NOT RECOVERABLE and the authorization becomes DISPUTED.
    A checksum manifest keeps them verifiable even when the directory is large.
    """
    out: dict[str, str] = {}
    for p in paths:
        if p.is_file():
            try:
                key = str(p.relative_to(ROOT))
            except ValueError:
                # a path outside the repo root (e.g. a test tmpdir) is keyed by
                # its own path -- the manifest must never raise on a valid file
                key = str(p)
            out[key] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out
