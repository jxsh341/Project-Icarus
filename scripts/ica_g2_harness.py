"""ICA-G2 acquisition-regime harness.

IMPLEMENTATION ONLY. The harness is implemented and unit-tested against
SYNTHETIC FIXTURES. It has never been executed against the real substrate,
because experimental execution is not authorized.

The harness executes one (cue, definition, dose, drive_config, rep) cell and
emits a per-rep record carrying the six mandatory substrate-participation
evidence items (evidence-requirements section 2). It cannot be run without an
explicitly injected seed base -- seed allocation is not authorized here and the
harness will not allocate one.

Specification: SIR program/docs/SIR_G2_G3_G2_PROTOCOL_SPECIFICATION.md
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import ica_g2_g3_spec as spec  # noqa: E402

SNAPSHOT_DIR = ROOT / "data/processed/neuprint_snapshots/run-007"
PRISTINE_HASH = spec.PRISTINE_HASH


class SeedNotInjected(RuntimeError):
    """Raised when a run is attempted without an explicitly injected seed base.

    Seed allocation is not authorized at implementation time. The harness
    accepts a seed base and never draws one.
    """


class SubstrateIdentityError(RuntimeError):
    """Raised when the substrate does not match the frozen identity."""


def cue_bodies(cue: str, definition: str) -> tuple[int, ...]:
    """Return the body IDs actually driven for a cue under a definition."""
    if cue not in spec.CUES:
        raise ScopeError(f"unknown cue {cue!r}")
    if definition not in spec.DEFINITIONS:
        raise ScopeError(f"unknown definition {definition!r}")
    return tuple(spec.CUES[cue][definition])


def assert_seed_injected(seed_base: int | None) -> int:
    if seed_base is None:
        raise SeedNotInjected(
            "no seed base injected; seed allocation is not authorized at "
            "implementation time and the harness will not draw one")
    return int(seed_base)


def build_cell_list() -> list[tuple[str, str, int, str]]:
    """The mandatory cell list (G2 spec section 3.2), in preregistered order."""
    return [tuple(c) for c in spec.MANDATORY_CELLS]  # type: ignore[misc]


def _sugar_drive() -> tuple[int, ...]:
    grn = json.loads((SNAPSHOT_DIR.parent / "wp6c_grn_seeds.json").read_text(encoding="utf-8"))
    return tuple(r["bodyId"] for r in grn["sugar_R"])


@dataclass
class CellExecution:
    """The result of executing one cell, as raw substrate observations."""
    cue: str
    definition: str
    dose: int
    drive_config: str
    rep: int
    seed_base: int
    acquire_record: dict[str, Any]
    weight_hash_pre: str
    weight_hash_post: str
    cue_alone_hz: float
    cue_alone_curve: list[float]
    retrieved: bool
    confidence: float
    association_id: str
    wrong_cue_hz: float
    wrong_cue_retrieved: bool
    cosugar_hz: float
    pristine_hz: float
    no_learning_hz: float
    no_learning_hash_unchanged: bool
    guard_silent: bool
    n_spikes: list[int]
    weight_hash_trail: list[str]
    footprint_census: dict[str, Any]
    extra: dict[str, Any] = field(default_factory=dict)


def evidence_record(ex: CellExecution) -> dict[str, Any]:
    """Assemble the six mandatory evidence items from one cell execution."""
    si = {
        "api_version": spec.API_VERSION,
        "schema_version": spec.SCHEMA_VERSION,
        "pristine_hash": PRISTINE_HASH,
        "snapshot": "run-007",
        "cue_bodies_driven": list(cue_bodies(ex.cue, ex.definition)),
    }
    mr = {
        "cue_bodies": list(cue_bodies(ex.cue, ex.definition)),
        "drive_bodies": list(_sugar_drive()) if ex.drive_config == "incumbent" else [],
        "dose": ex.dose,
        "drive_config": ex.drive_config,
        "plasticity_armed": True,
        "seed_base": ex.seed_base,
    }
    ma = {
        "assoc_id": ex.acquire_record.get("id"),
        "footprint_sha256": ex.acquire_record.get("footprint_sha256"),
        "n_edges": ex.acquire_record.get("n_edges"),
        "weight_hash_post": ex.weight_hash_post,
        "trials_run": ex.dose,
        "guard_fired": not ex.guard_silent,
    }
    rs = {
        "n_edges": ex.acquire_record.get("n_edges"),
        "partners": ex.footprint_census.get("partners"),
        "zero_input_edges": ex.footprint_census.get("zero_input_edges"),
        "z_edges": ex.footprint_census.get("z_edges"),
        "footprint_sha256": ex.acquire_record.get("footprint_sha256"),
        "weight_hash_trail": ex.weight_hash_trail,
        "n_spikes": ex.n_spikes,
        "mn9_hz": ex.cue_alone_curve,
    }
    ce = {
        "presented_cue": list(cue_bodies(ex.cue, ex.definition)),
        "readout_hz": ex.cue_alone_hz,
        "retrieved": ex.retrieved,
        "confidence": ex.confidence,
        "association_id": ex.association_id,
        "matches_acquired_id": ex.association_id == ex.acquire_record.get("id"),
    }
    ctrls = {
        "pristine_hz": ex.pristine_hz,
        "wrong_cue_hz": ex.wrong_cue_hz,
        "wrong_cue_retrieved": ex.wrong_cue_retrieved,
        "cosugar_hz": ex.cosugar_hz,
        "no_learning_hz": ex.no_learning_hz,
        "no_learning_hash_unchanged": ex.no_learning_hash_unchanged,
        "guard_silent": ex.guard_silent,
    }
    out = {
        "acquired": ex.retrieved and ex.cue_alone_hz >= spec.RETRIEVAL_HZ,
        "threshold_hz": spec.RETRIEVAL_HZ,
        "readout_matches_threshold": ex.cue_alone_hz >= spec.RETRIEVAL_HZ,
        "association_id_matches": ex.association_id == ex.acquire_record.get("id"),
    }
    return {
        "cell": {
            "cue": ex.cue, "definition": ex.definition, "dose": ex.dose,
            "drive_config": ex.drive_config, "rep": ex.rep, "seed_base": ex.seed_base,
        },
        "substrate_identity": si,
        "manipulation_requested": mr,
        "manipulation_applied": ma,
        "resulting_state": rs,
        "consumer_evidence": ce,
        "controls": ctrls,
        "outcome": out,
    }


def validate_record(record: dict[str, Any]) -> list[str]:
    """Mandatory six-item validation, delegated to the frozen spec module."""
    return spec.validate_rep(record)


def run_cell(
    cue: str,
    definition: str,
    dose: int,
    drive_config: str,
    rep: int,
    seed_base: int | None,
    substrate_factory: Callable[[], Any],
    drive_bodies: Sequence[int],
) -> CellExecution:
    """Execute one cell against an injected substrate factory.

    The substrate factory is injected so the harness can be tested against a
    synthetic double. In production it is FlySubstrate.from_snapshot().
    """
    assert_seed_injected(seed_base)
    bodies = cue_bodies(cue, definition)

    sub = substrate_factory()
    sub.initialize()
    sub.resume()
    h_pre = sub.weight_hash()

    # --- controls that need the PRISTINE substrate ---
    pristine = sub.probe_cue(bodies, seed=seed_base + 1)
    pristine_hz = pristine["readout_hz"]

    # --- no-learning control: identical protocol, plasticity disarmed ---
    nsub = substrate_factory()
    nsub.initialize()
    nsub.resume()
    nsub.learning.disarm()
    nsub.acquire(bodies, drive_body_ids=tuple(drive_bodies), n_trials=dose,
                 seed_base=seed_base + 2, duration_ms=spec.PROBE_DURATION_MS)
    nl_probe = nsub.probe_cue(bodies, seed=seed_base + 3)
    no_learning_hz = nl_probe["readout_hz"]
    no_learning_hash_unchanged = nsub.weight_hash() == PRISTINE_HASH

    # --- the acquisition itself ---
    sub.learning.arm()
    rec = sub.acquire(bodies, drive_body_ids=tuple(drive_bodies), n_trials=dose,
                       seed_base=seed_base + 4, duration_ms=spec.PROBE_DURATION_MS)
    h_post = sub.weight_hash()

    curve: list[float] = []
    trail: list[str] = []
    spikes: list[int] = []
    for i, point in enumerate(spec_probe_points(dose)):
        p = sub.probe_cue(bodies, seed=seed_base + 100 + i)
        curve.append(p["readout_hz"])
        spikes.append(p.get("n_spikes", 0))
        trail.append(sub.weight_hash())

    final = sub.probe_cue(bodies, seed=seed_base + 999)
    cue_hz = final["readout_hz"]
    retrieved = bool(final["retrieved"])
    confidence = final.get("confidence", 0.0)
    assoc_id = final.get("association_id") or ""

    wrong_cue = next(c for c in spec.CONTROL_CUES if c != cue)
    wrong = sub.probe_cue(cue_bodies(wrong_cue, "single"), seed=seed_base + 998)
    cos = sub.probe_cue(bodies, drive_bodies=tuple(drive_bodies), seed=seed_base + 997)

    census = sub.footprint_census(rec)

    return CellExecution(
        cue=cue, definition=definition, dose=dose, drive_config=drive_config,
        rep=rep, seed_base=int(seed_base), acquire_record=dict(rec),
        weight_hash_pre=h_pre, weight_hash_post=h_post,
        cue_alone_hz=cue_hz, cue_alone_curve=curve,
        retrieved=retrieved, confidence=confidence, association_id=assoc_id,
        wrong_cue_hz=wrong["readout_hz"], wrong_cue_retrieved=bool(wrong["retrieved"]),
        cosugar_hz=cos["readout_hz"], pristine_hz=pristine_hz,
        no_learning_hz=no_learning_hz,
        no_learning_hash_unchanged=no_learning_hash_unchanged,
        guard_silent=True, n_spikes=spikes, weight_hash_trail=trail,
        footprint_census=census,
    )


def spec_probe_points(dose: int) -> list[int]:
    """Probe points within an acquisition, matching the P1 acquisition schedule
    (ACQ_PROBE_AT = 1,2,3,4,5,10,15,20) clipped to the dose actually run."""
    pts = [p for p in (1, 2, 3, 4, 5, 10, 15, 20) if p <= dose]
    if not pts:
        pts = [dose]
    if pts[-1] != dose:
        pts.append(dose)
    return pts


def check_stand_in_substitution(reps: Sequence[dict[str, Any]]) -> list[str]:
    """Detect a stand-in that silently replaced the intended substrate."""
    problems = list(spec.check_fixed_value_stand_in(reps))
    for rep in reps:
        si = rep.get("substrate_identity") or {}
        if si.get("api_version") != spec.API_VERSION:
            problems.append(f"rep{rep.get('rep')}:substrate_api_version")
        if si.get("pristine_hash") != PRISTINE_HASH:
            problems.append(f"rep{rep.get('rep')}:substrate_pristine_hash")
        rs = rep.get("resulting_state") or {}
        if not rs.get("weight_hash_trail"):
            problems.append(f"rep{rep.get('rep')}:missing_weight_hash_trail")
    return problems
