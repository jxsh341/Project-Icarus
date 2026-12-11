"""Homeostasis (spec v1.1 §2.4 + §5), per EPISODE boundary only (slow).

g_j <- clamp(g_j * exp(-eta_S^class * (A_j - A*)), g_min, g_max)
Postsynaptic incoming-weight scaling; g > 0 always => sign preserved.
Class of each neuron must be KNOWN ('exc'/'inh'); unknown-class neurons are
not scaled. w_eff = g_j * w_ij and nothing else (M never enters w_eff).
"""
from __future__ import annotations

from .arc_config import ArcConfig
from .arc_state import ArcState, _f


def homeostasis_step(state: ArcState, class_of: dict[int, str],
                     cfg: ArcConfig) -> None:
    for j, cls in class_of.items():
        if cls not in ("exc", "inh"):
            continue  # unknown sign class: not scaled
        eta = cfg.eta_S_exc if cls == "exc" else cfg.eta_S_inh
        a = state.A.get(j, 0.0)
        g = state.g.get(j, 1.0)
        g = g * pow(2.718281828459045, -eta * (a - cfg.A_star))
        state.g[j] = _f(min(max(g, cfg.g_min), cfg.g_max))


def effective_weight(state: ArcState, post: int, w: float) -> float:
    """w_eff = g_post * w. The ONLY effective-weight formula (spec §2.5A)."""
    return state.g_of(post) * float(w)
