"""ARC-WP01 Workstream B1 — Synaptic Tagging & Capture (ISOLATED PROTOTYPE).

GO scope (reviewer decision after R3 certification): isolated implementation
and test prototype ONLY. No changes to active I2 or run-007, no production
activation, no FANC work, no substrate experiment, no changes to R3's frozen
protocol or results. A separate decision is required before B1 is integrated
into an operational path or tested on the substrate.

Mechanism (docs/arc_wp01/TAG_AND_CAPTURE_DESIGN.md section 2, formulation B1):
- tag_e in [0,1]: per-synapse eligibility trace, set to 1.0 by a detected
  local coincidence (the same detector class the HebbianRule uses), decaying
  exponentially tag_e <- tag_e * exp(-dt / tau_tag). tau_tag is the central
  free parameter. Temporal validity: capture requires tag_e > theta_tag.
- C(t) in [0, c_max]: consolidation-resource signal, PATHWAY-SCOPED
  (the design's critical decision — broadcast refuted in this anatomy by
  Phase 3). Capture applies only within the pathway the signal is scoped to.
- Update: dw_e = eta_c * C * tag_e, applied only where tag_e > theta_tag,
  composed under V_CLIP semantics and the w_max bound, on EXISTING
  structural edges only (fixed anatomy, no edge creation).

Binding acceptance conditions (reviewer, five):
1. Tag specificity      — only eligible pathway changes receive tags.
2. Capture specificity  — C(t) captures only the intended tagged association.
3. Temporal validity    — tags expire/decay per a defined rule.
4. Association isolation — capturing one association does not modify
                           unrelated associations.
5. Erasure compatibility — erasing one association leaves the other
                           bit-intact; tags NEVER protect a weight from
                           rank-targeted decay (erase clears tags on its
                           footprint FIRST — design question 7).

All state is additive to the substrate: this module owns the tag store and
the capture operation; it never mutates a weight matrix in place and never
touches the operational plasticity pathway.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
from typing import Iterable, Optional

from scipy import sparse

from fly.plasticity import Semantics


@dataclasses.dataclass(frozen=True)
class TagConfig:
    """Full specification of one tag-and-capture instance (D5 discipline:
    no read-side defaults; every field required; content-hash identity)."""

    tau_tag: float    # tag decay time constant (in decay-step units), > 0
    theta_tag: float  # minimum tag magnitude for capture eligibility, > 0
    eta_c: float      # capture potency per unit signal, > 0
    c_max: float      # maximum consolidation signal, > 0
    w_max: float      # magnitude bound shared with the substrate rule, > 0

    def __post_init__(self) -> None:
        if self.tau_tag <= 0:
            raise ValueError(f"tau_tag must be > 0, got {self.tau_tag}")
        if not 0 < self.theta_tag < 1:
            raise ValueError(f"theta_tag must be in (0, 1), got {self.theta_tag}")
        if self.eta_c <= 0:
            raise ValueError(f"eta_c must be > 0, got {self.eta_c}")
        if self.c_max <= 0:
            raise ValueError(f"c_max must be > 0, got {self.c_max}")
        if self.w_max <= 0:
            raise ValueError(f"w_max must be > 0, got {self.w_max}")

    def content_hash(self) -> str:
        payload = {f.name: repr(getattr(self, f.name))
                   for f in dataclasses.fields(self)}
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]


class EligibilityTags:
    """Per-synapse eligibility-trace store on EXISTING structural edges.

    Tags live on a fixed weight matrix's edge set (fixed anatomy). A tag is
    set to 1.0 by a detected coincidence and decays exponentially; only the
    store's own state changes — weights are never touched here.
    """

    def __init__(self, config: TagConfig) -> None:
        if not isinstance(config, TagConfig):
            raise TypeError(f"config must be TagConfig, got {type(config)!r}")
        self.config = config
        self._tags: dict[tuple[int, int], float] = {}

    # -- establishment (tag specificity starts here) ------------------------

    def tag(self, edges: Iterable[tuple[int, int]],
            weight: sparse.csr_matrix) -> int:
        """Set tag = 1.0 on the given edges, but ONLY where a structural
        edge exists (plasticity cannot create anatomy; neither can a tag).
        Returns the number of edges actually tagged. Re-tagging an existing
        tag RESETS it to 1.0 (a fresh coincidence refreshes eligibility)."""
        w = weight.tocsr()
        n = 0
        for pre, post in edges:
            lo, hi = w.indptr[int(pre)], w.indptr[int(pre) + 1]
            if int(post) in w.indices[lo:hi]:
                self._tags[(int(pre), int(post))] = 1.0
                n += 1
        return n

    # -- temporal validity ---------------------------------------------------

    def decay(self, steps: float = 1.0) -> None:
        """tag_e <- tag_e * exp(-steps / tau_tag); tags below 1e-12 expire."""
        if steps < 0:
            raise ValueError(f"decay steps must be >= 0, got {steps}")
        f = math.exp(-steps / self.config.tau_tag)
        expired = [k for k, v in self._tags.items() if v * f < 1e-12]
        for k in expired:
            del self._tags[k]
        for k in self._tags:
            self._tags[k] *= f

    def age_of_capture(self, edge: tuple[int, int]) -> Optional[float]:
        """Current tag value (None if untagged/expired) — test/audit read."""
        v = self._tags.get((int(edge[0]), int(edge[1])))
        return None if v is None else v

    def capturable(self, edge: tuple[int, int]) -> bool:
        v = self._tags.get((int(edge[0]), int(edge[1])))
        return v is not None and v > self.config.theta_tag

    # -- erasure interaction (binding condition 5, design question 7) --------

    def clear(self, edges: Iterable[tuple[int, int]]) -> int:
        """Remove tags on the given edges. THE ERASE PATHWAY RUNS THIS FIRST
        on its footprint: tags must never protect a weight from rank-targeted
        decay. Returns the number of tags cleared."""
        n = 0
        for e in edges:
            k = (int(e[0]), int(e[1]))
            if k in self._tags:
                del self._tags[k]
                n += 1
        return n

    def clear_all(self) -> int:
        n = len(self._tags)
        self._tags.clear()
        return n

    def tags(self) -> dict[tuple[int, int], float]:
        return dict(self._tags)

    # -- checkpointing -------------------------------------------------------

    def checkpoint(self) -> str:
        return json.dumps({"config_hash": self.config.content_hash(),
                           "tags": {f"{r},{c}": v
                                    for (r, c), v in self._tags.items()}},
                          sort_keys=True)

    @classmethod
    def from_checkpoint(cls, state: str, config: TagConfig) -> "EligibilityTags":
        blob = json.loads(state)
        if blob["config_hash"] != config.content_hash():
            raise RuntimeError("tag checkpoint config-hash mismatch")
        t = cls(config)
        for key, v in blob["tags"].items():
            r, c = (int(x) for v2 in [key.split(",")] for x in v2)
            t._tags[(r, c)] = float(v)
        return t


def capture(tags: EligibilityTags, weight: sparse.csr_matrix,
            signal: float, pathway: Iterable[tuple[int, int]],
            clear_captured: bool = True) -> tuple[sparse.csr_matrix, dict]:
    """Apply a pathway-scoped consolidation event.

    dw_e = eta_c * signal * tag_e for edges e in `pathway` whose tag
    exceeds theta_tag; composed under V_CLIP semantics (zeroed edges stay
    dead, zero-crossings clamp, w_max bound). C alone moves NOTHING where
    no eligible tag exists (condition 2's negative arm), and nothing
    outside `pathway` (pathway-scoped C).

    Returns (new_weight, report). The input matrix is never mutated.
    clear_captured=True (single-capture semantics) removes the captured
    tags so a second identical C event captures nothing further; the
    caller can pass False to model repeated consolidation pressure.
    """
    cfg = tags.config
    if not 0 <= signal <= cfg.c_max:
        raise ValueError(f"signal must be in [0, c_max], got {signal}")
    pathway_set = {(int(p), int(q)) for p, q in pathway}
    tmap = tags.tags()
    updates: dict[tuple[int, int], float] = {}
    for e in pathway_set:
        tag_v = tmap.get(e)
        if tag_v is None or tag_v <= cfg.theta_tag:
            continue
        updates[e] = cfg.eta_c * signal * tag_v
    report = {"signal": signal, "pathway_n": len(pathway_set),
              "captured": sorted(updates), "captured_n": len(updates),
              "config_hash": cfg.content_hash()}

    new_w = weight
    if updates:
        coo = weight.tocoo(copy=True)
        pos_of = {(int(r), int(c)): k
                  for k, (r, c) in enumerate(zip(coo.row, coo.col))}
        new_data = coo.data.copy()
        for (row, col), delta in updates.items():
            pos = pos_of.get((row, col))
            if pos is None:
                continue  # structural edge vanished; drop (no creation)
            w0 = float(coo.data[pos])
            if w0 == 0.0:
                new = 0.0  # a zeroed edge is dead; stays dead (V_CLIP)
            else:
                new = w0 + delta
                if w0 < 0 and new > 0:
                    new = 0.0
                elif w0 > 0 and new < 0:
                    new = 0.0
                new = float(min(abs(new), cfg.w_max)) * (1.0 if w0 > 0 else -1.0)
            new_data[pos] = new
        new_w = sparse.coo_matrix((new_data, (coo.row, coo.col)),
                                  shape=coo.shape).tocsr()
        if clear_captured:
            tags.clear(updates)
    return new_w, report


def erase_pathway(weight: sparse.csr_matrix, tags: Optional[EligibilityTags],
                  footprint: Iterable[tuple[int, int]],
                  decay_fraction: float) -> tuple[sparse.csr_matrix, dict]:
    """Rank-targeted decay over `footprint` with TAG CLEARING FIRST.

    The erase pathway clears tags on its footprint BEFORE decaying weights
    (tags must never protect a weight from decay), then multiplies each
    footprinted weight by exp(-decay_fraction) with the same < 1e-9 floor
    the substrate erasure uses. Edges outside the footprint are untouched
    (bit-identical) — that is binding condition 5's positive arm.
    """
    import numpy as np

    fp = {(int(i), int(j)) for i, j in footprint}
    cleared = tags.clear(fp) if tags is not None else 0
    coo = weight.tocoo(copy=True)
    pos_of = {(int(r), int(c)): k
              for k, (r, c) in enumerate(zip(coo.row, coo.col))}
    new_data = coo.data.copy()
    decayed = 0
    for e in fp:
        pos = pos_of.get(e)
        if pos is None:
            continue
        v = float(new_data[pos]) * math.exp(-decay_fraction)
        if v < 1e-9:
            v = 0.0
            decayed += 1
        else:
            decayed += 1
        new_data[pos] = v
    new_w = sparse.coo_matrix((new_data, (coo.row, coo.col)),
                              shape=coo.shape).tocsr()
    report = {"footprint_n": len(fp), "cleared_tags": cleared,
              "decayed_edges": decayed}
    return new_w, report


__all__ = ["TagConfig", "EligibilityTags", "capture", "erase_pathway",
           "Semantics"]
