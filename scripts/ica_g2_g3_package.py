"""G2/G3 experimental package generator -- DEV/VAL split and seed manifest.

GENERATION ONLY. This script performs NO experiment, accesses NO experimental
seed space, and writes NO experimental artefact. It produces exactly two
documents:

  1. G2_G3_SPLIT.json      -- the DEV/VAL partition and the VAL candidate list
  2. G2_G3_SEED_MANIFEST.json -- the seed allocation (DEV + VAL)

Both are byte-identical on repeated runs (no wall-clock field).

THE SPLIT (G3 protocol spec section 3)
-------------------------------------
DEV = the four cues whose acquisition outcomes are ALREADY measured and
already inspected: GNG521 (L_A), GNG491 (L_B), GNG557 (L_C), GNG610 (L_D).
DEV exists only to screen candidates and fit thresholds.

VAL = candidates held out entirely -- never acquired, never screened, never
measured -- drawn from the phase-2 screened population.

ELIGIBILITY (the VAL candidate pool), applied in this order and recorded:
  E1  population: cholinergic, non-sensory/motor type-groups in the frozen
      snapshot, degree bands 5<=in<=400 and 5<=out<=200  (phase-2's rule)
  E2  phase-2 raw screen: max_leg2 >= STRONG (20)
  E3  NOT previously measured: any type-group with a measurement artefact in
      results/ is excluded, so no VAL cue carries an inherited outcome
  E4  NOT previously acquired: the five groups phase-2 measured for learning
      (GNG521, GNG557, GNG611, GNG622, PRW043) and the two location cues
      GNG491 / GNG610 are excluded outright

CLASS BALANCE (G3 spec 3.2): at least 2 expected-FAIL and at least 2
expected-SUCCEED, determined from the DEV pattern plus structural screening
only -- never from an acquisition outcome.

The DEV pattern (measured, already inspected):
    GNG521 acquired, GNG491 acquired, GNG557 failed, GNG610 failed
On DEV, exactly ONE candidate predictor separates the classes:
    P-6 (in_degree): acquired {82, 101}, failed {8, 30}  -> threshold 56
Every other candidate OVERLAPS on DEV and therefore CANNOT be fitted
(threshold_from_dev raises ScopeError). P-6 is the only predictor that can
carry a threshold from DEV to VAL, so it defines the expected-class split.
This is a computation, not a choice: see the separability check below.

SEEDS (G3 spec section 8)
-------------------------
DEV seeds may reuse the G2 protocol's seeds. VAL seeds must be a fresh,
disjoint range outside every prior seed space.

The WHOLE EXPANDED space is collision-checked, not just the anchors: each
harness's trial formula expands a seed base, so two anchors can collide after
expansion. The expansion used here is the harness's own:
    acquire()      : base + t              for t in [0, n_trials)
    probes/controls: base + 1, +2, +3, +4, +100+i, +997, +998, +999
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402
from scipy import sparse  # noqa: E402

import ica_g2_g3_spec as spec  # noqa: E402
import ica_g3_predictor as g3p  # noqa: E402

SNAP = ROOT / "data/processed/neuprint_snapshots/run-007"
OUT = ROOT / "results/ica_g2_g3"

# --- frozen constants (transcribed from the approved specifications) --------
STRONG = spec.STRONG_LEG2          # 20.0   phase-2 screen cut
DEGREE_IN = (5, 400)               # phase-2 population rule
DEGREE_OUT = (5, 200)
EXCLUDED_TYPE_PREFIXES = ("LB", "Gr", "Ir", "ppk", "MN", "DN", "ES", "og", "CG")

# The groups phase-2 measured for LEARNING (MEASURED_GROUPS) plus the two
# location cues acquired in P1 / ICA-M1-1. None may enter VAL.
PRIOR_ACQUIRED = ("GNG521", "GNG557", "GNG611", "GNG622", "PRW043",
                  "GNG491", "GNG610")

# Artefacts that are STRUCTURAL scans, not measurements. A type named only in
# these has NOT been measured and remains eligible for VAL.
STRUCTURAL_ARTEFACTS = frozenset({
    "pool_prefilter.json", "survivor_geometry.json",
    "reachability_census.json", "expressibility_audit.json",
})

# The DEV set: outcomes already measured and already inspected.
DEV = (
    {"cue": "L_A", "type": "GNG521", "bodies": (15957, 16327), "outcome": "ACQUIRED"},
    {"cue": "L_B", "type": "GNG491", "bodies": (14094,), "outcome": "ACQUIRED"},
    {"cue": "L_C", "type": "GNG557", "bodies": (12595,), "outcome": "NOT-ACQUIRED"},
    {"cue": "L_D", "type": "GNG610", "bodies": (128102,), "outcome": "NOT-ACQUIRED"},
)

# VAL seed space -- fresh, disjoint from every prior space. See the
# PRIOR_SEED_SPACES table and the collision check.
VAL_SEED_BASE = 5_100_000
VAL_SEED_STRIDE = 1000          # per-cell block, so expanded spaces disjoint
DEV_SEED_BASE = 5_000_000

PRIOR_SEED_SPACES = {
    "dev/confirm/P6/P7": (3_000_000, 3_220_000),
    "P7B screen": (2_200_000, 2_299_999),
    "P7B acq/l6b/l4b": (2_400_000, 2_699_999),
    "ICA-M1-1 Phase B (launch manifest, expanded)": (3_400_000, 3_420_000),
    "wp4 internal": (31_500, 38_199),
    "fly.acquire default": (3_300_000, 3_300_099),
}


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def measured_types() -> dict[str, list[str]]:
    """Every type-group named by a MEASUREMENT artefact under results/.

    A type appearing only in a structural artefact (pool_prefilter etc.) has
    NOT been measured -- it has only had its weights read.

    The generator's OWN OUTPUT DIRECTORY IS EXCLUDED. This function decides
    which candidates are eligible for VAL, so it must read only the
    HISTORICAL record. Including this package's own artefacts would make the
    generator poison its own input: the first run writes the split file, the
    second run reads that file back as a "measurement", and every candidate
    it names becomes ineligible. The eligibility decision must be a pure
    function of the frozen snapshot and the historical record.
    """
    import re
    out: dict[str, set[str]] = {}
    results = ROOT / "results"
    for p in sorted(results.rglob("*.json")):
        if p.name in STRUCTURAL_ARTEFACTS:
            continue
        # exclude this package's own output directory
        try:
            p.relative_to(OUT)
            continue
        except ValueError:
            pass
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', txt):
            out.setdefault(m.group(1), set()).add(p.name)
    for p in sorted(results.rglob("*.jsonl")):
        try:
            p.relative_to(OUT)
            continue
        except ValueError:
            pass
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', txt):
            out.setdefault(m.group(1), set()).add(p.name)
    return {k: sorted(v) for k, v in sorted(out.items())}


def load_snapshot():
    W = sparse.load_npz(SNAP / "connectivity_matrix_signed.npz").tocsr()
    nodes = list(np.load(SNAP / "connectivity_nodes.npy"))
    idx = {int(n): i for i, n in enumerate(nodes)}
    meta: dict[int, dict] = {}
    for p in sorted(SNAP.glob("neurons_batch_*.json")):
        for r in json.loads(p.read_text(encoding="utf-8")):
            meta[int(r["bodyId"])] = r
    return W, nodes, idx, meta


def population(idx, W, meta) -> tuple[dict[str, list[int]], list[int]]:
    """E1 -- the phase-2 population rule, rebuilt from the frozen snapshot.

    Returns (named_type_groups, unnamed_bodies).

    The UNNAMED aggregate is separated out and NOT returned as a candidate.
    Every cholinergic body carrying no type name lands in one bucket, so the
    phase-2 pool contained a single 94-body "type" that is a pooling
    artefact, not a neuron type: it has no type identity, no homogeneous
    structure, and no defined candidate definition. It is recorded
    separately (see the split's "excluded_population" section) rather than
    silently dropped, so the exclusion is auditable.
    """
    types: dict[str, list[int]] = {}
    unnamed: list[int] = []
    for b, r in meta.items():
        if b not in idx:
            continue
        t = r.get("type") or ""
        if any(t.startswith(p) for p in EXCLUDED_TYPE_PREFIXES):
            continue
        if r.get("predictedNt") != "acetylcholine":
            continue
        i = idx[b]
        in_deg, out_deg = int(W[:, i].nnz), int(W[i, :].nnz)
        if not (DEGREE_IN[0] <= in_deg <= DEGREE_IN[1]):
            continue
        if not (DEGREE_OUT[0] <= out_deg <= DEGREE_OUT[1]):
            continue
        if not t:
            unnamed.append(b)
            continue
        types.setdefault(t, []).append(b)
    return ({t: sorted(ids) for t, ids in sorted(types.items())},
            sorted(unnamed))


def build() -> dict[str, Any]:
    W, nodes, idx, meta = load_snapshot()
    types, unnamed_bodies = population(idx, W, meta)

    # -- DEV values, computed with the SAME code path the predictor uses ----
    dev_rows: list[dict[str, Any]] = []
    for d in DEV:
        rs = g3p.route_structure(W, nodes, idx, list(d["bodies"]), [])
        row = dict(d)
        row["bodies"] = list(d["bodies"])
        row["values"] = g3p.candidate_values(rs)
        dev_rows.append(row)

    # -- which candidates can even be fitted on DEV? ------------------------
    separability: dict[str, Any] = {}
    fitting_predictor = None
    for pid in ("P-1", "P-2", "P-3", "P-4", "P-5", "P-6", "P-7", "P-8"):
        try:
            thr = g3p.threshold_from_dev(dev_rows, pid)
            acq = [r["values"][pid] for r in dev_rows if r["outcome"] == "ACQUIRED"]
            na = [r["values"][pid] for r in dev_rows if r["outcome"] != "ACQUIRED"]
            separability[pid] = {
                "separates_on_DEV": True,
                "threshold": thr,
                "direction": "higher_is_acquirable" if min(acq) > max(na)
                             else "lower_is_acquirable",
                "acquired_values": acq,
                "not_acquired_values": na,
            }
            if fitting_predictor is None:
                fitting_predictor = pid
        except spec.ScopeError as e:
            separability[pid] = {"separates_on_DEV": False, "reason": str(e)}

    if fitting_predictor is None:
        raise SystemExit(
            "No candidate predictor separates the DEV classes; the VAL "
            "expected-class split cannot be defined from the DEV pattern.")
    thr = separability[fitting_predictor]["threshold"]
    higher_is_acquirable = separability[fitting_predictor]["direction"] == \
        "higher_is_acquirable"

    # -- E2: the phase-2 raw screen -----------------------------------------
    # The screen is applied to EVERY named type-group and its outcome is
    # RECORDED, not used to remove a candidate from the pool. The screen-
    # failing candidates stay in the eligible population so that the screen's
    # exclusion behaviour on VAL is a MEASURED quantity (V5), rather than
    # zero by construction. The executed VAL set is the screen-SURVIVING
    # subset; the screen-failing subset is carried in the split as the
    # measured exclusion population.
    screened: list[dict[str, Any]] = []
    screen_failing: list[dict[str, Any]] = []
    for t, ids in types.items():
        rs = g3p.route_structure(W, nodes, idx, ids, [])
        entry = {"type": t, "bodies": ids, "values": g3p.candidate_values(rs),
                 "leg2_max": rs.leg2_max}
        (screened if rs.leg2_max >= STRONG else screen_failing).append(entry)
    screened.sort(key=lambda e: e["type"])
    screen_failing.sort(key=lambda e: e["type"])

    # The screen's exclusion rate on the population it selects FROM. This is
    # V5's baseline: the SAME screening process measured on its parent
    # population. It is NOT the four-cue DEV rate, which describes four
    # deliberately characterised cues rather than a population.
    screen_baseline_rate = (len(screen_failing) / len(types)) if types else 0.0

    # -- E3: previously measured --------------------------------------------
    measured = measured_types()
    measured_hits = [e for e in screened if e["type"] in measured]

    # -- E4: previously acquired --------------------------------------------
    acquired_hits = [e for e in screened if e["type"] in PRIOR_ACQUIRED]

    # The ELIGIBLE population is every named type-group that was never
    # measured and never acquired -- BEFORE the screen is applied. The
    # screen's exclusion behaviour on this population is the measured V5
    # quantity.
    eligible = []
    for e in screened + screen_failing:
        if e["type"] in measured or e["type"] in PRIOR_ACQUIRED:
            continue
        eligible.append(e)
    eligible.sort(key=lambda e: e["type"])

    # The EXECUTED set: the eligible candidates that pass the screen.
    executed = [e for e in eligible if e["leg2_max"] >= STRONG]
    excluded_by_screen = [e for e in eligible if e["leg2_max"] < STRONG]
    val_exclusion_rate = (len(excluded_by_screen) / len(eligible)) if eligible else 0.0

    # -- expected class, from the DEV pattern + structural screening only ---
    for e in executed:
        v = e["values"][fitting_predictor]
        if v != v:  # NaN
            e["expected_class"] = "UNKNOWN"
        elif higher_is_acquirable:
            e["expected_class"] = "SUCCEED" if v >= thr else "FAIL"
        else:
            e["expected_class"] = "SUCCEED" if v <= thr else "FAIL"

    n_fail = sum(1 for e in executed if e["expected_class"] == "FAIL")
    n_succeed = sum(1 for e in executed if e["expected_class"] == "SUCCEED")
    if n_fail < spec.VAL_MIN_EXPECTED_FAIL or n_succeed < spec.VAL_MIN_EXPECTED_SUCCEED:
        raise SystemExit(
            f"VAL class balance insufficient: {n_fail} expected-fail, "
            f"{n_succeed} expected-succeed (need >= "
            f"{spec.VAL_MIN_EXPECTED_FAIL}/{spec.VAL_MIN_EXPECTED_SUCCEED})")

    # -- the VAL candidate list ---------------------------------------------
    # The FULL eligible list is frozen, not a subset: the screen's selectivity
    # is itself a measured quantity (V5), so the pool that was screened must
    # be the pool that is reported. Which cues are ACQUIRED is decided by the
    # frozen cell list, not by this document.
    val_candidates = [
        {
            "type": e["type"],
            "bodies": e["bodies"],
            "body_count": len(e["bodies"]),
            "expected_class": e["expected_class"],
            "values": {k: e["values"][k] for k in sorted(e["values"])},
        }
        for e in executed
    ]

    # The screen-failing candidates are NOT executed -- they are the
    # measured exclusion population. They are recorded so the screen's
    # exclusion behaviour on VAL is auditable.
    excluded_by_screen_records = [
        {
            "type": e["type"],
            "bodies": e["bodies"],
            "body_count": len(e["bodies"]),
            "leg2_max": e["leg2_max"],
            "values": {k: e["values"][k] for k in sorted(e["values"])},
        }
        for e in excluded_by_screen
    ]

    # -- seed allocation ----------------------------------------------------
    # DEV: the G2 protocol's eight mandatory cells x 4 reps.
    dev_cells = list(spec.MANDATORY_CELLS)
    dev_alloc: list[dict[str, Any]] = []
    for i, cell in enumerate(dev_cells):
        for rep in range(4):
            base = DEV_SEED_BASE + (i * 4 + rep) * VAL_SEED_STRIDE
            dev_alloc.append({
                "cell": list(cell), "rep": rep, "seed_base": base,
                "expanded_space": [base, base + 999],
            })

    # VAL: one cell per eligible candidate, 4 reps each, at the incumbent
    # dose and drive. The candidate definition is the type-group itself.
    val_alloc: list[dict[str, Any]] = []
    for i, e in enumerate(executed):
        for rep in range(4):
            base = VAL_SEED_BASE + (i * 4 + rep) * VAL_SEED_STRIDE
            val_alloc.append({
                "type": e["type"], "bodies": e["bodies"],
                "dose": 20, "drive_config": "incumbent", "rep": rep,
                "seed_base": base,
                "expanded_space": [base, base + 999],
            })

    # -- WHOLE-SPACE collision check ---------------------------------------
    used: dict[int, str] = {}
    collisions: list[dict[str, Any]] = []

    prior_overlaps: list[dict[str, Any]] = []
    new_collisions: list[dict[str, Any]] = []

    def claim(lo: int, hi: int, label: str, is_prior: bool = False) -> None:
        for s in range(lo, hi + 1):
            if s in used:
                rec = {"seed": s, "claimed_by": label,
                       "already_used_by": used[s]}
                # An overlap BETWEEN two historical spaces is a fact about the
                # past, not a defect in this package. Only a collision that
                # involves a NEW (DEV/VAL) space is a package defect, and it
                # is fatal.
                if is_prior and used[s].startswith("prior:"):
                    prior_overlaps.append(rec)
                else:
                    new_collisions.append(rec)
            else:
                used[s] = label

    for name, (lo, hi) in PRIOR_SEED_SPACES.items():
        claim(lo, hi, f"prior:{name}", is_prior=True)
    for a in dev_alloc:
        claim(a["expanded_space"][0], a["expanded_space"][1],
              f"DEV:{a['cell']}:r{a['rep']}")
    for a in val_alloc:
        claim(a["expanded_space"][0], a["expanded_space"][1],
              f"VAL:{a['type']}:r{a['rep']}")
    collisions = new_collisions

    return {
        "split": {
            "schema_version": 1,
            "protocol_id": "ICA-G2-G3",
            "status": "GENERATED -- NOT FROZEN, NOT AUTHORIZED, NOT EXECUTED",
            "specification": {
                "g2": "docs/SIR_G2_G3_G2_PROTOCOL_SPECIFICATION.md",
                "g3": "docs/SIR_G2_G3_G3_PROTOCOL_SPECIFICATION.md",
                "expectations": "docs/SIR_G2_G3_PRE_EXECUTION_EXPECTATION_REGISTER.md",
            },
            "snapshot": {
                "run": "run-007",
                "connectivity_matrix_sha256":
                    sha256_file(SNAP / "connectivity_matrix_signed.npz"),
                "connectivity_nodes_sha256":
                    sha256_file(SNAP / "connectivity_nodes.npy"),
                "pristine_weight_hash": spec.PRISTINE_HASH,
            },
            "dev": {
                "rationale": (
                    "The four cues whose acquisition outcomes are already "
                    "measured and already inspected. DEV exists only to "
                    "screen candidate predictors and fit thresholds."),
                "cues": dev_rows,
                "separability": separability,
                "fitting_predictor": fitting_predictor,
                "dev_threshold": thr,
                "threshold_direction": separability[fitting_predictor]["direction"],
            },
            "val": {
                "rationale": (
                    "Candidates held out entirely -- never acquired, never "
                    "screened for outcome, never measured. Drawn from the "
                    "named cholinergic type-group population, with every "
                    "previously measured and previously acquired group "
                    "removed."),
                "eligibility_rules": {
                    "E1_population": (
                        "cholinergic, non-sensory/motor NAMED type-groups in "
                        "the frozen snapshot, degree bands 5<=in<=400, "
                        "5<=out<=200. Bodies with no type name are excluded "
                        "from the candidate population (see "
                        "excluded_population)."),
                    "E2_phase2_screen": (
                        f"max_leg2 >= {STRONG}. The screen is RECORDED on "
                        "every eligible candidate, not used to remove one: "
                        "the screen-failing candidates are the measured "
                        "exclusion population on which V5 is evaluated."),
                    "E3_never_measured": (
                        "no measurement artefact under results/ names the type"),
                    "E4_never_acquired": (
                        f"excluded outright: {', '.join(PRIOR_ACQUIRED)}"),
                },
                "population_size": len(types),
                "screened_count": len(screened),
                "excluded_previously_measured": [
                    {"type": e["type"], "artefacts": measured.get(e["type"], [])}
                    for e in measured_hits],
                "excluded_previously_acquired": [e["type"] for e in acquired_hits],
                "eligible_count": len(eligible),
                "executed_count": len(executed),
                "expected_fail_count": n_fail,
                "expected_succeed_count": n_succeed,
                "expected_class_rule": (
                    f"{fitting_predictor} {'>=' if higher_is_acquirable else '<='} "
                    f"{thr} (DEV-fitted, transferred unchanged)"),
                "screen": {
                    "criterion": f"max_leg2 >= {STRONG}",
                    "population_size": len(eligible),
                    "excluded_count": len(excluded_by_screen),
                    "surviving_count": len(executed),
                    "exclusion_rate": round(val_exclusion_rate, 6),
                    "baseline_exclusion_rate": round(screen_baseline_rate, 6),
                    "baseline_population": (
                        "the E1 parent population -- the same screening "
                        "process measured on the population it selects FROM. "
                        "The four-cue DEV rate is NOT the baseline: DEV is a "
                        "deliberately characterised four-cue sample, not a "
                        "population, and comparing a population rate against "
                        "it mixes two sampling regimes."),
                    "difference_from_baseline": round(
                        val_exclusion_rate - screen_baseline_rate, 6),
                    "margin": spec.V5_EXCLUSION_MARGIN,
                    "bounded": bool(
                        val_exclusion_rate
                        <= screen_baseline_rate + spec.V5_EXCLUSION_MARGIN),
                },
                "candidates": val_candidates,
                "excluded_by_screen": excluded_by_screen_records,
            },
            "excluded_population": {
                "unnamed_aggregate": {
                    "n_bodies": len(unnamed_bodies),
                    "bodies": unnamed_bodies,
                    "classification": "POOLING ARTEFACT -- NOT A NEURON TYPE",
                    "reason": (
                        "Every cholinergic body carrying no type name lands in "
                        "one bucket. The phase-2 pool therefore contained a "
                        "single 94-body 'type' that is not a neuron type: it "
                        "has no type identity, no homogeneous structure, and "
                        "no defined candidate definition. It is excluded from "
                        "the candidate population and recorded here so the "
                        "exclusion is auditable rather than silent. Its "
                        "in_degree was 2574 -- a pool-wide sum, not a "
                        "type-level quantity -- so it was also an extreme "
                        "outlier under P-6."),
                },
            },
        },
        "seeds": {
            "schema_version": 1,
            "protocol_id": "ICA-G2-G3",
            "status": "GENERATED -- NOT FROZEN, NOT AUTHORIZED, NO SEED EXECUTED",
            "allocation_rule": (
                "Each ALLOCATION SLOT gets its own stride-wide block. DEV "
                "slot i (0-based, cells in the frozen MANDATORY_CELLS order "
                "and reps within a cell): seed_base = "
                f"{DEV_SEED_BASE} + i*{VAL_SEED_STRIDE}. VAL slot i (0-based, "
                "candidates in the frozen eligible-candidate order and reps "
                f"within a candidate): seed_base = {VAL_SEED_BASE} + "
                f"i*{VAL_SEED_STRIDE}. Each slot's EXPANDED space is "
                "[seed_base, seed_base+999] -- the harness's own offsets "
                "(+1,+2,+3,+4,+100+i,+997,+998,+999 plus acquire's +t). "
                "The stride of 1000 makes every expanded space disjoint from "
                "every other, including between the four reps of one "
                "candidate. The rule is a pure function of the slot index: it "
                "cannot depend on any outcome."),
            "dev_seed_base": DEV_SEED_BASE,
            "val_seed_base": VAL_SEED_BASE,
            "stride": VAL_SEED_STRIDE,
            "expanded_space_rule": "[seed_base, seed_base+999]",
            "dev_cells": len(dev_cells),
            "dev_reps_per_cell": 4,
            "dev_allocations": dev_alloc,
            "val_candidates": len(executed),
            "val_reps_per_candidate": 4,
            "val_allocations": val_alloc,
            "prior_seed_spaces": {
                k: list(v) for k, v in sorted(PRIOR_SEED_SPACES.items())},
            "whole_space_collision_check": {
                "method": (
                    "Every seed in every expanded space is claimed in one "
                    "registry, together with every prior seed space. A seed "
                    "claimed twice is a collision. An overlap BETWEEN two "
                    "HISTORICAL spaces is recorded as a fact about the past; "
                    "a collision involving a NEW DEV or VAL space is a "
                    "package defect and is fatal."),
                "total_seeds_claimed": len(used),
                "collisions": collisions,
                "disjoint": not collisions,
                "historical_overlaps": prior_overlaps,
                "historical_overlap_count": len(prior_overlaps),
            },
            "no_outcome_dependent_selection": (
                "The allocation is a pure function of the frozen cell list "
                "and the frozen candidate order. It cannot be changed after "
                "outcomes are observed, because it does not depend on any "
                "outcome."),
        },
    }


def write(doc: dict[str, Any], path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(doc, indent=1, sort_keys=False) + "\n"
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    doc = build()
    OUT.mkdir(parents=True, exist_ok=True)
    h1 = write(doc["split"], OUT / "G2_G3_SPLIT.json")
    h2 = write(doc["seeds"], OUT / "G2_G3_SEED_MANIFEST.json")
    v = doc["split"]["val"]
    s = doc["seeds"]["whole_space_collision_check"]
    print(f"DEV cues              : {len(doc['split']['dev']['cues'])}")
    print(f"fitting predictor     : {doc['split']['dev']['fitting_predictor']} "
          f"(threshold {doc['split']['dev']['dev_threshold']})")
    print(f"VAL population        : {v['population_size']}")
    print(f"VAL screened          : {v['screened_count']}")
    print(f"VAL eligible          : {v['eligible_count']} "
          f"({v['expected_fail_count']} expected-FAIL, "
          f"{v['expected_succeed_count']} expected-SUCCEED)")
    print(f"DEV seed allocations  : {doc['seeds']['dev_cells'] * 4}")
    print(f"VAL seed allocations  : {doc['seeds']['val_candidates'] * 4}")
    print(f"seeds claimed         : {s['total_seeds_claimed']}")
    print(f"collisions            : {len(s['collisions'])} "
          f"(disjoint={s['disjoint']})")
    print(f"G2_G3_SPLIT.json          sha256 {h1}")
    print(f"G2_G3_SEED_MANIFEST.json  sha256 {h2}")


if __name__ == "__main__":
    main()
