"""
Theological Integrity Framework

Enforces theological validation, prevents false claims, and ensures
all science-Islam mappings are properly reviewed and documented.
"""

from .decorators import (
    validated,
    research_only,
    speculative,
    unproven,
    PolicyViolationError,
)

__all__ = [
    'validated',
    'research_only',
    'speculative',
    'unproven',
    'PolicyViolationError',
]
