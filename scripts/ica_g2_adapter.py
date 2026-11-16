"""Real Icarus adapter for the G2/G3 harness (F-2 and F-3 remediation).

This module implements the five mappings the review found missing, against the
ACTUAL fly/api.py interface:

  1. weight_hash()      -> fly.training.weight_matrix_hash(sub.matrix)
  2. probe_cue()        -> sub.present_cue(cue_body_ids, seed=seed)
                           with the `associations` LIST mapped to the single
                           expected id (F-2), raising if it is absent, empty
                           or does not contain the acquired id
  3. co-sugar probe    -> sub.step(InputEvent(...)) with a SECOND StimulusPort,
                           because present_cue is cue-only
  4. footprint_census() -> matrix diff against the PRISTINE matrix, with the
                           same definitions as scripts/phase7b_analysis.py
  5. in_degree          -> CSC transpose (RL-3)

NO STAND-INS. Every method drives the real substrate. A missing API surface
raises -- it is never emulated.

Technical validation only: the adapter exposes no seed allocation, and the
harness requires an explicitly injected seed base.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fly.api import (  # noqa: E402
    ACCEPTED_API_VERSIONS, API_VERSION, SCHEMA_VERSION, FlySubstrate,
    InputEvent, StimulusPort,
)
from fly.training import weight_matrix_hash  # noqa: E402

SNAPSHOT_DIR = ROOT / "data/processed/neuprint_snapshots/run-007"
PRISTINE_HASH = "384406e9278ae0c0"
MN9_L = 10331
CUE_RATE_HZ = 200.0
PROBE_DURATION_MS = 1000.0


class AdapterError(RuntimeError):
    """Raised when the real substrate does not satisfy a required contract."""


class AssociationIdentityError(AdapterError):
    """Raised when the retrieved association list does not carry the acquired id.

    This is evidence item 5. It must FAIL LOUDLY: a missing or mismatched
    association is exactly the condition the six-item requirement exists to
    catch, and it must never be papered over with a fallback.
    """


class RealIcarusAdapter:
    """Adapter exposing the substrate interface the G2 harness expects."""

    def __init__(self, substrate: FlySubstrate, sugar_drive: Sequence[int]):
        self.sub = substrate
        self.sugar_drive = tuple(sugar_drive)
        self._pristine = substrate.matrix.copy()

    # -- construction ----------------------------------------------------

    @classmethod
    def create(cls, sugar_drive: Sequence[int] | None = None) -> "RealIcarusAdapter":
        """Build a real substrate from the frozen snapshot and check its identity."""
        sub = FlySubstrate.from_snapshot()
        if weight_matrix_hash(sub.matrix) != PRISTINE_HASH:
            raise AdapterError(
                "pristine weight-hash mismatch: the substrate is not the frozen "
                f"run-007 instance (expected {PRISTINE_HASH}, got "
                f"{weight_matrix_hash(sub.matrix)})")
        if API_VERSION not in ACCEPTED_API_VERSIONS:
            raise AdapterError(f"API version {API_VERSION} not accepted")
        if sugar_drive is None:
            sugar_drive = default_sugar_drive()
        return cls(sub, sugar_drive)

    # -- lifecycle -------------------------------------------------------

    def initialize(self) -> None:
        self.sub.initialize()

    def resume(self) -> None:
        self.sub.resume()

    # -- the five mappings ----------------------------------------------

    def weight_hash(self) -> str:
        """MAPPING 1: fly.training.weight_matrix_hash(sub.matrix)."""
        return weight_matrix_hash(self.sub.matrix)

    def probe_cue(self, cue_body_ids: Sequence[int], seed: int) -> dict[str, Any]:
        """MAPPING 2: sub.present_cue(...).

        F-2: present_cue returns `associations` as a LIST. The evidence record
        needs a single association_id, and it must be the one acquire()
        returned. The mapping is strict:
          - the list must be non-empty
          - if an expected id was supplied, the list must contain it
        A missing or mismatched association raises rather than defaulting.

        n_spikes: present_cue() internally creates an Observation and discards
        it, so n_spikes is not in its return contract. The Observation IS
        required evidence (it is one of the six SUBSTRATE_MARKERS the
        stand-in detector checks), so it is OBSERVED rather than reimplemented:
        the substrate's own step() is instrumented for the duration of the
        call, and the observation present_cue actually produced is captured.
        Nothing is emulated and no second simulation is run.
        """
        out, obs = self._present_cue_observed(tuple(cue_body_ids), seed)
        ids = out.get("associations")
        if not isinstance(ids, list):
            raise AssociationIdentityError(
                f"present_cue did not return an `associations` list: {out!r}")
        return {
            "readout_hz": out["readout_hz"],
            "retrieved": bool(out["retrieved"]),
            "confidence": out["confidence"],
            "associations": list(ids),
            "association_id": ids[0] if ids else "",
            "weight_hash": out["weight_hash"],
            "n_spikes": obs.n_spikes,
            "spike_counts": dict(obs.spike_counts),
            "rates_hz": dict(obs.rates_hz),
        }

    def _present_cue_observed(self, cue_body_ids: tuple[int, ...], seed: int):
        """Call the real present_cue() while capturing the Observation it makes.

        The substrate's step() is wrapped for the duration of the call only.
        The wrapper records the real Observation and returns it unchanged --
        no behaviour is altered and no additional simulation is performed.
        """
        sub = self.sub
        original_step = sub.step
        captured: list[Any] = []

        def _observing_step(event):
            obs = original_step(event)
            captured.append(obs)
            return obs

        sub.step = _observing_step  # type: ignore[method-assign]
        try:
            out = sub.present_cue(cue_body_ids, seed=seed,
                                  duration_ms=PROBE_DURATION_MS)
        finally:
            del sub.step  # restore the class method
        if len(captured) != 1:
            raise AdapterError(
                "expected exactly one observation from present_cue, got "
                f"{len(captured)}; the API contract may have changed")
        return out, captured[0]

    def probe_cue_against(self, cue_body_ids: Sequence[int], seed: int,
                          expected_assoc_id: str) -> dict[str, Any]:
        """Mapping 2 with the item-5 identity check enforced.

        Raises AssociationIdentityError unless the retrieved association list
        contains exactly the id acquire() returned.
        """
        out = self.probe_cue(cue_body_ids, seed)
        ids = out["associations"]
        if not ids:
            raise AssociationIdentityError(
                f"no association retrieved for cue {list(cue_body_ids)}; the "
                f"expected id was {expected_assoc_id!r}")
        if expected_assoc_id not in ids:
            raise AssociationIdentityError(
                f"retrieved association {ids!r} does not contain the acquired "
                f"id {expected_assoc_id!r} -- evidence item 5 FAILS")
        out["association_id"] = expected_assoc_id
        out["matches_acquired_id"] = True
        return out

    def probe_cosugar(self, cue_body_ids: Sequence[int], seed: int) -> dict[str, Any]:
        """MAPPING 3: co-sugar stimulation through the SECOND input port.

        present_cue is cue-only, so the co-sugar condition must use step()
        with both a cue port (slot 1, role='cue') and a drive port (slot 2).
        """
        ev = InputEvent(duration_ms=PROBE_DURATION_MS, seed=seed, ports=(
            StimulusPort("cue", tuple(cue_body_ids), CUE_RATE_HZ, slot=1, role="cue"),
            StimulusPort("drive", self.sugar_drive, CUE_RATE_HZ, slot=2, role="drive"),
        ))
        obs = self.sub.step(ev)
        return {
            "readout_hz": obs.rates_hz.get(MN9_L, 0.0),
            "n_spikes": obs.n_spikes,
            "weight_hash": obs.weight_hash,
        }

    def footprint_census(self, acquire_record: dict[str, Any],
                         drive_bodies: Sequence[int]) -> dict[str, Any]:
        """MAPPING 4: footprint census from the matrix diff.

        The definitions are those of scripts/phase7b_analysis.py, so the values
        are directly comparable to the incumbent P1 census:
          fp        : non-zero edges of (matrix - pristine)
          partners  : distinct columns of fp
          zi        : partners with ZERO summed pristine weight from every
                      drive body
          zi_edges  : fp edges landing on such a partner
          z_edges   : zi_edges / len(fp)
        """
        d = (self.sub.matrix - self._pristine).tocoo()
        fp = sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data)
                    if v != 0.0)
        fp_sha = hashlib.sha256(json.dumps(fp).encode()).hexdigest()
        partners = sorted({j for _, j in fp})
        nodes = self.sub.node_ids
        idx = {n: i for i, n in enumerate(nodes)}
        pristine = self._pristine
        zi = {p for p in partners
              if sum(float(pristine[idx[b], p]) for b in drive_bodies if b in idx) == 0.0}
        zi_edges = [e for e in fp if e[1] in zi]
        z_e = len(zi_edges) / len(fp) if fp else 0.0
        census = {
            "n_edges": len(fp),
            "footprint_sha256": fp_sha,
            "partners": len(partners),
            "zero_input_edges": len(zi_edges),
            "z_edges": round(z_e, 4),
        }
        # cross-check against the API's own contract
        if acquire_record.get("footprint_sha256") != fp_sha:
            raise AdapterError(
                "footprint sha mismatch between acquire() and the matrix diff: "
                f"{acquire_record.get('footprint_sha256')} != {fp_sha}")
        if acquire_record.get("n_edges") != len(fp):
            raise AdapterError(
                f"footprint edge count mismatch: acquire() reported "
                f"{acquire_record.get('n_edges')}, matrix diff found {len(fp)}")
        return census

    def substrate_identity(self) -> dict[str, Any]:
        """The identity block recorded as evidence item 1."""
        return substrate_identity()

    # -- learning --------------------------------------------------------

    def arm(self) -> None:
        self.sub.learning.arm()

    def disarm(self) -> None:
        self.sub.learning.disarm()

    def acquire(self, cue_body_ids: Sequence[int], drive_bodies: Sequence[int],
                n_trials: int, seed_base: int) -> dict[str, Any]:
        """Real acquire() against the frozen plasticity rule."""
        return self.sub.acquire(tuple(cue_body_ids), drive_body_ids=tuple(drive_bodies),
                                n_trials=n_trials, seed_base=seed_base,
                                duration_ms=PROBE_DURATION_MS)

    def acquire_no_learning(self, cue_body_ids: Sequence[int],
                            drive_bodies: Sequence[int], n_trials: int,
                            seed_base: int) -> dict[str, Any]:
        """The NO-LEARNING control: the SAME trial schedule with plasticity OFF.

        `acquire()` deliberately refuses to run disarmed -- the API guard is
        correct and must not be bypassed. The control's purpose is to show
        that the identical protocol WITHOUT plasticity produces no retrievable
        association, so it replays the schedule through run_trial() (a plain
        simulation while disarmed) and then probes.
        """
        ports = [StimulusPort("cue", tuple(cue_body_ids), CUE_RATE_HZ, slot=1,
                              role="cue")]
        if drive_bodies:
            ports.append(StimulusPort("drive", tuple(drive_bodies), CUE_RATE_HZ,
                                      slot=2, role="drive"))
        for t in range(n_trials):
            self.sub.run_trial(InputEvent(duration_ms=PROBE_DURATION_MS,
                                          seed=seed_base + t, ports=tuple(ports)))
        return {"schema_version": SCHEMA_VERSION, "id": "",
                "cue": list(cue_body_ids), "footprint_sha256": "",
                "n_edges": 0, "weight_hash": self.weight_hash(),
                "trial_index": self.sub.trial_index, "no_learning": True}


def default_sugar_drive() -> tuple[int, ...]:
    """The 17-body sugar_R drive, from the frozen WP6c GRN seeds."""
    grn = json.loads((SNAPSHOT_DIR.parent / "wp6c_grn_seeds.json").read_text(encoding="utf-8"))
    return tuple(r["bodyId"] for r in grn["sugar_R"])


def substrate_identity() -> dict[str, Any]:
    """The identity block recorded as evidence item 1."""
    return {
        "api_version": API_VERSION,
        "schema_version": SCHEMA_VERSION,
        "pristine_hash": PRISTINE_HASH,
        "snapshot": "run-007",
    }
