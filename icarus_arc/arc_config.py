"""ArcConfig: every parameter explicit, validated on construction (D5-style).

Defaults come from spec v1.1 §8 (stability analysis, NOT biological constants).
"""
from __future__ import annotations

import dataclasses


@dataclasses.dataclass(frozen=True)
class ArcConfig:
    # induction
    rho_x: float = 0.8
    rho_A: float = 0.95
    alpha: float = 0.1
    theta_A: float = 5.0
    A_cap: float = 10.0
    # eligibility
    rho_E: float = 0.9
    sigma_E: float = 100.0
    E_cap: float = 2.0
    # consolidation
    rho_C: float = 0.99
    eta_C: float = 0.05
    eta_D: float = 0.1
    C_thresh: float = 0.3
    kappa_max: float = 0.9
    # homeostasis
    A_star: float = 2.0
    eta_S_exc: float = 0.02
    eta_S_inh: float = 0.005
    g_min: float = 0.5
    g_max: float = 2.0
    N_episode: int = 5
    # Phase 4 condition toggles (defaults preserve pre-toggle behaviour)
    enable_consolidation: bool = True   # I3: False disables C/M/attenuation
    enable_homeostasis: bool = True     # I2: False -> g stays 1.0
    persistent_C: bool = True           # I4: False -> C fresh per trial, M never accumulates

    def __post_init__(self) -> None:
        for name in ("rho_x", "rho_A", "rho_E", "rho_C"):
            if not 0.0 < getattr(self, name) < 1.0:
                raise ValueError(f"{name} must be in (0,1)")
        if not 0.0 <= self.kappa_max < 1.0:
            raise ValueError("kappa_max must be in [0,1) (anti-freeze bound)")
        if not 0.0 <= self.C_thresh < 1.0:
            raise ValueError("C_thresh must be in [0,1)")
        for name in ("alpha", "eta_C", "eta_D", "eta_S_exc", "eta_S_inh"):
            if not 0.0 < getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in (0,1]")
        for name in ("A_cap", "E_cap", "sigma_E"):
            if getattr(self, name) <= 0.0:
                raise ValueError(f"{name} must be > 0")
        if not 0.0 < self.g_min <= 1.0 <= self.g_max:
            raise ValueError("need 0 < g_min <= 1 <= g_max")
        if not 0.0 <= self.A_star <= self.A_cap:
            raise ValueError("A_star must be in [0, A_cap]")
        if self.theta_A < 0.0:
            raise ValueError("theta_A must be >= 0")
        if self.N_episode < 1:
            raise ValueError("N_episode must be >= 1")

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ArcConfig":
        return cls(**d)
