"""Formal property layer — Lean-inspired checks for CQRF invariants."""

from .properties import verify_all_properties, PropertyReport
from .math_research import MathResearchAgent, ResearchClaim

__all__ = [
    "verify_all_properties",
    "PropertyReport",
    "MathResearchAgent",
    "ResearchClaim",
]
