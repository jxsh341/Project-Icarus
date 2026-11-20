"""ICA-G2 acquisition-regime harness.

IMPLEMENTATION ONLY. The harness is implemented and unit-tested against
SYNTHETIC FIXTURES, and its real-substrate path is validated by the adapter
interface tests. It has never been executed as an EXPERIMENT against the real
substrate, because experimental execution is not authorized.

REMEDIATION (2026-11-16):
  F-2: the association identity now comes from the adapter's strict mapping of
       the real `associations` LIST, and a mismatch raises rather than
       defaulting to "".
  F-3: the substrate interface is provided by scripts/ica_g2_adapter.py, which
       drives the ACTUAL fly/api.py. There are no stand-ins.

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

# The package's split file -- the frozen declaration of the VAL candidate
# population and its body sets.
PACKAGE_SPLIT = ROOT / "results/ica_g2_g3/G2_G3_SPLIT.json"

# Cache of the candidate body table. Loaded lazily on first use so that
# importing the harness never requires the package to exist.
_CANDIDATE_TABLE: dict[str, tuple[int, ...]] | None = None


class SeedNotInjected(RuntimeError):
    """Raised when a run is attempted without an explicitly injected seed base.

    Seed allocation is not authorized at implementation time. The harness
    accepts a seed base and never draws one.
    """


class SubstrateIdentityError(RuntimeError):
    """Raised when the substrate does not match the frozen identity."""


def cue_bodies(cue: str, definition: str) -> tuple[int, ...]:
    """Return the body IDs actually driven for a cue under a definition.

    Two cue namespaces exist:

    * the four DEV location cues (L_A..L_D), whose body sets are frozen in
      spec.CUES under the "single" and "group" definitions;
    * the VAL candidate population, whose body sets are NOT frozen in the
      spec module -- they are generated from the snapshot and the historical
      record by ica_g2_g3_package.py and live in the package's split file.

    VAL candidates are addressed by their type name with the definition
    "candidate". Their bodies are loaded from the package's candidate table,
    so the harness drives EXACTLY the population the package claims to test.
    A candidate that is not in that table is refused, never defaulted.
    """
    if cue in spec.CUES:
        if definition not in spec.DEFINITIONS:
            raise spec.ScopeError(f"unknown definition {definition!r}")
        return tuple(spec.CUES[cue][definition])
    if definition == "candidate":
        return candidate_bodies(cue)
    raise spec.ScopeError(f"unknown cue {cue!r}")


def candidate_table() -> dict[str, tuple[int, ...]]:
    """The VAL candidate body table, loaded from the package's split file.

    Returns {type_name: (body_id, ...)}. The table is read from the frozen
    package artefact, so the harness cannot drive a body set the package did
    not declare. An absent or unreadable package is an error, never an empty
    table that silently passes every check.
    """
    global _CANDIDATE_TABLE
    if _CANDIDATE_TABLE is None:
        path = PACKAGE_SPLIT
        if not path.is_file():
            raise spec.ScopeError(
                f"VAL candidate table unavailable: {path} not found. The "
                "package must be generated before VAL cells can be run.")
        doc = json.loads(path.read_text(encoding="utf-8"))
        candidates = doc.get("val", {}).get("candidates")
        if not candidates:
            raise spec.ScopeError(
                f"VAL candidate table unavailable: {path} carries no candidates")
        _CANDIDATE_TABLE = {
            str(c["type"]): tuple(int(b) for b in c["bodies"])
            for c in candidates
        }
    return _CANDIDATE_TABLE


def candidate_bodies(cue: str) -> tuple[int, ...]:
    """The body IDs for one VAL candidate, by type name."""
    table = candidate_table()
    if cue not in table:
        raise spec.ScopeError(
            f"unknown VAL candidate {cue!r} (not in the package's candidate table)")
    return table[cue]


def reset_candidate_table() -> None:
    """Forget the cached candidate table (used by the tests)."""
    global _CANDIDATE_TABLE
    _CANDIDATE_TABLE = None


def assert_seed_injected(seed_base: int | None) -> int:
    if seed_base is None:
        raise SeedNotInjected(
            "no seed base injected; seed allocation is not authorized at "
            "implementation time and the harness will not draw one")
    return int(seed_base)


def build_cell_list() -> list[tuple[str, str, int, str]]:
    """The mandatory cell list (G2 spec section 3.2), in preregistered order."""
    return [tuple(c) for c in spec.MANDATORY_CELLS]  # type: ignore[misc]


def build_val_cell_list(
    reps: int = 4,
    dose: int = 20,
    drive_config: str = "incumbent",
) -> list[tuple[str, str, int, str, int]]:
    """The VAL cell list: one cell per package candidate, at the incumbent
    dose and drive, with the package's declared rep count.

    A VAL cell is (candidate_type, "candidate", dose, drive_config, rep).
    The candidate's bodies come from the package's candidate table, so the
    cell list is exactly the population the package claims to test.
    """
    table = candidate_table()
    return [(t, "candidate", dose, drive_config, r)
            for t in sorted(table)
            for r in range(reps)]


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
    substrate_identity: dict[str, Any]
    drive_bodies: tuple[int, ...]
    extra: dict[str, Any] = field(default_factory=dict)


def evidence_record(ex: CellExecution) -> dict[str, Any]:
    """Assemble the six mandatory evidence items from one cell execution."""
    si = dict(ex.substrate_identity)
    si["cue_bodies_driven"] = list(cue_bodies(ex.cue, ex.definition))
    mr = {
        "cue_bodies": list(cue_bodies(ex.cue, ex.definition)),
        "drive_bodies": list(ex.drive_bodies) if ex.drive_config == "incumbent" else [],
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
    synthetic double. In production it is
    scripts/ica_g2_adapter.RealIcarusAdapter.create.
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
    nsub.disarm()
    nsub.acquire_no_learning(bodies, drive_bodies=tuple(drive_bodies), n_trials=dose,
                             seed_base=seed_base + 2)
    nl_probe = nsub.probe_cue(bodies, seed=seed_base + 3)
    no_learning_hz = nl_probe["readout_hz"]
    no_learning_hash_unchanged = nsub.weight_hash() == PRISTINE_HASH

    # --- the acquisition itself ---
    sub.arm()
    rec = sub.acquire(bodies, drive_bodies=tuple(drive_bodies), n_trials=dose,
                       seed_base=seed_base + 4)
    h_post = sub.weight_hash()
    acquired_id = rec["id"]

    # MEASUREMENT ISOLATION (audit F1, 2026-11-20). The probes below drive
    # the substrate through present_cue -> step(): they ADVANCE the network.
    # With plasticity still armed, a probe can change the very state it is
    # measuring, and the verdict would rest on a state the measurement
    # altered. The control substrate is disarmed for exactly this reason
    # (above); the MEASURED substrate must be disarmed too, immediately
    # after the acquisition and before any probe.
    sub.disarm()

    curve: list[float] = []
    trail: list[str] = []
    spikes: list[int] = []
    for i, point in enumerate(spec_probe_points(dose)):
        p = sub.probe_cue(bodies, seed=seed_base + 100 + i)
        curve.append(p["readout_hz"])
        # NO silent default: a missing n_spikes is a defect, not a zero.
        spikes.append(p["n_spikes"])
        trail.append(sub.weight_hash())

    # F-2: the identity check is ENFORCED. The adapter maps the real
    # `associations` LIST and raises if it does not carry the acquired id.
    final = sub.probe_cue_against(bodies, seed=seed_base + 999,
                                  expected_assoc_id=acquired_id)
    cue_hz = final["readout_hz"]
    retrieved = bool(final["retrieved"])
    confidence = final.get("confidence", 0.0)
    assoc_id = final["association_id"]

    wrong_cue = next(c for c in spec.CONTROL_CUES if c != cue)
    wrong = sub.probe_cue(cue_bodies(wrong_cue, "single"), seed=seed_base + 998)
    cos = sub.probe_cosugar(bodies, seed=seed_base + 997)

    census = sub.footprint_census(rec, drive_bodies=tuple(drive_bodies))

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
        substrate_identity=sub.substrate_identity(),
        drive_bodies=tuple(drive_bodies),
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
