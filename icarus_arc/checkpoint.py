"""Arc-state checkpointing: a SEPARATE JSON document (spec v1.1 §10).
The existing Icarus checkpoint format is untouched. Deterministic bytes:
sorted keys, fixed separators, float64 round-trip via repr.
"""
from __future__ import annotations

import json
from pathlib import Path

from .arc_state import ArcState

FORMAT = "icarus-arc-state/1.1"


def save_checkpoint(state: ArcState, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"format": FORMAT, "state": state.to_dict()}
    path.write_text(json.dumps(payload, sort_keys=True,
                               separators=(",", ":")), encoding="utf-8")
    return path


def load_checkpoint(path: str | Path) -> ArcState:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if payload.get("format") != FORMAT:
        raise ValueError(f"not an Arc checkpoint: {payload.get('format')!r}")
    return ArcState.from_dict(payload["state"])
