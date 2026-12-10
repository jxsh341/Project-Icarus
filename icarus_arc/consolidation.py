"""Consolidation (spec v1.1 §2.3 + §2.5), per trial.

C <- clamp(rho_C C + eta_C A_pre E (1-C) - eta_D contradictory C, 0, 1)
kappa = kappa_max * C ; attenuation (1-kappa) applies ONLY to opposite-signed
updates on edges with M != 0 and C > C_thresh. Reinforcement and
unconsolidated edges are baseline-identical (factor 1.0).

M is BOOKKEEPING ONLY: it records the consolidated portion of modifications
already written to w by the existing V_CLIP path. It never enters w_eff.
Reconcile enforces invariants I1-I4 after every write.
"""
from __future__ import annotations

from .arc_config import ArcConfig
from .arc_state import ArcState, _f


def consolidation_step(state: ArcState,
                       hebbian_changes: dict[tuple[int, int], float],
                       cfg: ArcConfig) -> None:
    """Update C from A/E and contradiction (raw Hebbian change vs M)."""
    keys = set(state.C) | set(state.E) | set(hebbian_changes)
    for p in keys:
        # I4 (persistent_C=False): C is recomputed from zero every trial,
        # so no consolidation state persists across trials.
        c_prev = state.C.get(p, 0.0) if cfg.persistent_C else 0.0
        a_pre = state.A.get(p[0], 0.0)
        e = state.E.get(p, 0.0)
        # spec: C' = rho_C*C + G*(1-C) with the PREVIOUS C in the saturating
        # factor (using the post-decay value here was a bug: it pinned C=1).
        c = cfg.rho_C * c_prev + cfg.eta_C * a_pre * e * (1.0 - c_prev)
        m = state.M.get(p, 0.0)
        dw = hebbian_changes.get(p, 0.0)
        if m != 0.0 and dw * m < 0.0:  # contradictory coincidence
            c -= cfg.eta_D * c
        state.C[p] = _f(min(max(c, 0.0), 1.0))


def attenuation_for(state: ArcState, pair: tuple[int, int],
                    dw_hebbian: float, cfg: ArcConfig) -> float:
    """Scale factor in [1-kappa_max, 1] applied to a raw Hebbian delta.
    Arc can only attenuate interference; never amplify, never touch
    reinforcement or unconsolidated edges (spec §2.5B)."""
    m = state.M.get(pair, 0.0)
    c = state.C.get(pair, 0.0)
    if m == 0.0 or c <= cfg.C_thresh:
        return 1.0
    if dw_hebbian * m > 0.0:
        return 1.0  # reinforcement: unattenuated
    return 1.0 - cfg.kappa_max * c


def record_applied(state: ArcState, pair: tuple[int, int],
                   written_delta: float, total_mod_now: float,
                   cfg: ArcConfig) -> None:
    """Record an actually-written delta (post-attenuation, post-clip) into M
    and reconcile against the total modification now present in w.

    total_mod_now = w_ij(current) - w_ij(pristine), supplied by the caller.
    Invariants:
      I1 |M| <= |total_mod|      I2 |M| <= w_max
      I3 M records written deltas only (by construction of this API)
      I4 sign(M) == sign(total_mod) whenever M != 0
    """
    c = state.C.get(pair, 0.0)
    m = state.M.get(pair, 0.0)
    if c > cfg.C_thresh and cfg.persistent_C:
        m += float(written_delta)
    state.M[pair] = _f(reconcile(m, total_mod_now, cfg))


def reconcile(m: float, total_mod: float, cfg: ArcConfig) -> float:
    # I2 cap consistency (w_max is the Hebbian cap; Arc reuses the same bound
    # via cfg-independent argument: w_max passed through ArcConfig? No --
    # w_max belongs to the plasticity config. The caller enforces the
    # plasticity w_max through total_mod; here we only need the plasticity
    # cap for M itself, which is bounded by |total_mod| <= w_max anyway.)
    if m == 0.0:
        return 0.0
    if total_mod == 0.0:
        return 0.0  # weight back at pristine: no modification to record
    if m * total_mod < 0.0:
        return 0.0  # I4: consolidated modification fully overwritten
    if abs(m) > abs(total_mod):
        return float(m / abs(m) * abs(total_mod))  # I1 projection
    return float(m)
