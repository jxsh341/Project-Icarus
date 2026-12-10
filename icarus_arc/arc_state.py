"""ArcState: the module's complete mutable state (spec v1.1 §1).

x, A: neuron-id -> float (dense only over neurons ever seen active).
E, C, M: (pre, post) -> float, sparse over eligible pairs only (exact).
g: neuron-id -> float, default 1.0 (no scaling).
No internal RNG anywhere: all updates are deterministic by construction.
"""
from __future__ import annotations

import dataclasses
import math


def _f(x: float) -> float:
    """Sanity guard used by every writer: no NaN/Inf may enter the state."""
    if not math.isfinite(x):
        raise ValueError("non-finite value in Arc state")
    return float(x)


@dataclasses.dataclass
class ArcState:
    x: dict[int, float] = dataclasses.field(default_factory=dict)
    A: dict[int, float] = dataclasses.field(default_factory=dict)
    E: dict[tuple[int, int], float] = dataclasses.field(default_factory=dict)
    C: dict[tuple[int, int], float] = dataclasses.field(default_factory=dict)
    M: dict[tuple[int, int], float] = dataclasses.field(default_factory=dict)
    g: dict[int, float] = dataclasses.field(default_factory=dict)

    def g_of(self, post: int) -> float:
        return self.g.get(int(post), 1.0)

    def reset(self) -> None:
        self.x.clear(); self.A.clear()
        self.E.clear(); self.C.clear(); self.M.clear()
        self.g.clear()

    # -- (de)serialisation: deterministic (sorted keys, float64 round-trip) --
    def to_dict(self) -> dict:
        def pairs(d):
            return [[int(p[0]), int(p[1]), _f(v)]
                    for p, v in sorted(d.items())]
        def singles(d):
            return [[int(k), _f(v)] for k, v in sorted(d.items())]
        return {"x": singles(self.x), "A": singles(self.A),
                "E": pairs(self.E), "C": pairs(self.C), "M": pairs(self.M),
                "g": singles(self.g)}

    @classmethod
    def from_dict(cls, d: dict) -> "ArcState":
        s = cls()
        s.x = {int(k): _f(v) for k, v in d.get("x", [])}
        s.A = {int(k): _f(v) for k, v in d.get("A", [])}
        s.g = {int(k): _f(v) for k, v in d.get("g", [])}
        for name in ("E", "C", "M"):
            getattr(s, name).update(
                {(int(p), int(q)): _f(v) for p, q, v in d.get(name, [])})
        return s

    def assert_invariants(self) -> None:
        for v in self.x.values():
            assert v >= 0.0
        for v in self.A.values():
            assert v >= 0.0
        for v in self.E.values():
            assert v >= 0.0
        for v in self.C.values():
            assert 0.0 <= v <= 1.0
        for v in self.g.values():
            assert v > 0.0
