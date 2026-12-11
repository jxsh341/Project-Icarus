"""Induction (spec v1.1 §2.1), per trial:
x <- rho_x x + (1-rho_x) r ; A <- clamp(rho_A A + alpha max(0, x-theta_A), 0, A_cap)
"""
from __future__ import annotations

from .arc_config import ArcConfig
from .arc_state import ArcState, _f


def induction_step(state: ArcState, rates: dict[int, float], cfg: ArcConfig) -> None:
    seen = set(state.x) | set(state.A) | set(rates)
    for i in seen:
        r = float(rates.get(i, 0.0))
        if r < 0.0:
            raise ValueError("rates must be non-negative")
        x = cfg.rho_x * state.x.get(i, 0.0) + (1.0 - cfg.rho_x) * r
        A = cfg.rho_A * state.A.get(i, 0.0) + cfg.alpha * max(0.0, x - cfg.theta_A)
        state.x[i] = _f(x)
        state.A[i] = _f(min(max(A, 0.0), cfg.A_cap))
