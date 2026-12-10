"""ICARUS-ARC-01 — Arc-inspired Activity-Dependent Synaptic Regulation (ADSRM).

Standalone prototype per docs/ICARUS_ARC_MATHEMATICAL_SPECIFICATION.md v1.1.
Arc-inspired protective consolidation, NOT a model of biological Arc protein.
No production Icarus integration; no changes to the Hebbian rule's semantics.
"""
from .arc_config import ArcConfig
from .arc_state import ArcState
from .integration_interface import ArcRegulator

__all__ = ["ArcConfig", "ArcState", "ArcRegulator"]
__version__ = "0.1.0"  # standalone prototype, spec v1.1 (+erratum v1.1.1)
