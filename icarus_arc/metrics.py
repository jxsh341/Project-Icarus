"""E/I metrics (spec v1.1 §5 measurement obligation for Experiment D).

Excitatory and inhibitory effective-weight mass and their ratio, from the
effective weights w_eff = g_post * w. Reported per episode; a result is
accepted only if the ratio stays inside a preregistered band AND retrieval
survives -- balance is measured, never assumed.
"""
from __future__ import annotations

from collections.abc import Iterable

from .arc_state import ArcState


def ei_mass(state: ArcState,
            edges: Iterable[tuple[int, int, float]]) -> dict[str, float]:
    """edges: (pre, post, w) with signed w. Returns exc/inh mass and ratio."""
    exc = inh = 0.0
    for _pre, post, w in edges:
        we = state.g_of(post) * float(w)
        if we > 0.0:
            exc += we
        elif we < 0.0:
            inh += -we
    return {"exc_mass": exc, "inh_mass": inh,
            "ei_ratio": (exc / inh) if inh > 0.0 else float("inf")}
