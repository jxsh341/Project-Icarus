"""Eligibility (spec v1.1 §2.2), per trial, sparse over eligible pairs only.

f(x,y) = x*y / (x*y + sigma_E) computed from non-negative RATES, never from
signed weights. E <- clamp(rho_E E + f, 0, E_cap).
Pairs are exactly the eligible_pairs yielded by fly.plasticity (pre, post,
x_hz, y_hz); outside that set E stays 0, so sparse storage is exact.
"""
from __future__ import annotations

from collections.abc import Iterable

from .arc_config import ArcConfig
from .arc_state import ArcState, _f


def eligibility_step(state: ArcState,
                     pairs: Iterable[tuple[int, int, float, float]],
                     cfg: ArcConfig) -> None:
    # decay every existing trace first
    for p in list(state.E):
        state.E[p] = _f(cfg.rho_E * state.E[p])
    for pre, post, x_hz, y_hz in pairs:
        if x_hz <= 0.0 or y_hz <= 0.0:
            continue  # matches eligible_pairs' positive-rate restriction
        xy = float(x_hz) * float(y_hz)
        f = xy / (xy + cfg.sigma_E)
        key = (int(pre), int(post))
        e = state.E.get(key, 0.0) + f
        state.E[key] = _f(min(e, cfg.E_cap))
