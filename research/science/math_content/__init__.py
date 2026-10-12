"""math_content — extraction of the *mathematical* content of the repository.

Where ``math_ledger`` records that a file contains mathematics, this module
records *what mathematics*.  For every model-bearing file it recovers the
named framework, the declared mathematical structures, the equations stated in
the documentation, the algebraic objects the code builds, and the invariants it
computes.

This is the layer that models the *subject matter* rather than the filesystem.
"""

from __future__ import annotations

from research.science.math_content.extract import (
    MathContent,
    DISCIPLINES,
    extract_math_content,
)

__all__ = ["MathContent", "DISCIPLINES", "extract_math_content"]

__version__ = "1.0.0"