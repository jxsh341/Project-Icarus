"""ArcRegulator: the standalone interface (spec v1.1 §6, WP interface proposal).

Update ordering per trial: observe_activity -> update_eligibility ->
update_consolidation -> (caller attenuates each Hebbian delta and writes it
through the EXISTING V_CLIP path) -> record_applied. Homeostasis is called
only at episode boundaries. With enabled=False every method is inert and
attenuation is identically 1.0: baseline Icarus behaviour is bit-identical.

The module owns NO weight matrix. The caller owns w and w_pristine and
supplies total_mod = w_current - w_pristine per edge for reconciliation.
"""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from .arc_config import ArcConfig
from .arc_state import ArcState
from . import consolidation, eligibility, homeostasis, induction
from . import checkpoint as _ckpt


class ArcRegulator:
    def __init__(self, config: ArcConfig | None = None, enabled: bool = True):
        self.config = config or ArcConfig()
        self.enabled = bool(enabled)
        self.state = ArcState()

    # -- per-trial ---------------------------------------------------------
    def observe_activity(self, rates: dict[int, float]) -> None:
        if self.enabled:
            induction.induction_step(self.state, rates, self.config)

    def update_eligibility(
            self, pairs: Iterable[tuple[int, int, float, float]]) -> None:
        if self.enabled:
            eligibility.eligibility_step(self.state, pairs, self.config)

    def update_consolidation(
            self, hebbian_changes: dict[tuple[int, int], float]) -> None:
        if self.enabled and self.config.enable_consolidation:
            consolidation.consolidation_step(self.state, hebbian_changes,
                                             self.config)

    def attenuation_for(self, pair: tuple[int, int], dw_hebbian: float) -> float:
        if not self.enabled or not self.config.enable_consolidation:
            return 1.0
        return consolidation.attenuation_for(self.state, pair, dw_hebbian,
                                             self.config)

    def record_applied(self, pair: tuple[int, int], written_delta: float,
                       total_mod_now: float) -> None:
        if self.enabled and self.config.enable_consolidation:
            if not self.config.persistent_C:
                # I4: M is not accumulated across trials
                return
            consolidation.record_applied(self.state, pair, written_delta,
                                         total_mod_now, self.config)

    def protection_for(self, pair: tuple[int, int]) -> float:
        """κ for decay/interference scaling by the experimental harness.
        0.0 when disabled, unconsolidated, or below threshold; else kappa_max*C.
        Decay/interference is applied by the CALLER as base_rate*(1-κ)."""
        if not self.enabled or not self.config.enable_consolidation:
            return 0.0
        m = self.state.M.get(pair, 0.0)
        c = self.state.C.get(pair, 0.0)
        if m == 0.0 or c <= self.config.C_thresh:
            return 0.0
        return self.config.kappa_max * c

    # -- per-episode boundary ----------------------------------------------
    def update_homeostasis(self, class_of: dict[int, str]) -> None:
        if self.enabled and self.config.enable_homeostasis:
            homeostasis.homeostasis_step(self.state, class_of, self.config)

    def effective_weight(self, post: int, w: float) -> float:
        if not self.enabled:
            return float(w)
        return homeostasis.effective_weight(self.state, post, w)

    # -- lifecycle -----------------------------------------------------------
    def reset(self) -> None:
        self.state.reset()

    def state_dict(self) -> dict:
        return {"config": self.config.to_dict(), "enabled": self.enabled,
                "state": self.state.to_dict()}

    def load_state_dict(self, d: dict) -> None:
        self.config = ArcConfig.from_dict(d["config"])
        self.enabled = bool(d["enabled"])
        self.state = ArcState.from_dict(d["state"])

    def save_checkpoint(self, path: str | Path) -> Path:
        return _ckpt.save_checkpoint(self.state, path)

    def load_checkpoint(self, path: str | Path) -> None:
        self.state = _ckpt.load_checkpoint(path)
