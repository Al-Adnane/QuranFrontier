"""Exact integers and ball arithmetic (gmpy2 + python-flint) for millennium tooling.

Scope: provides building blocks for exact rational and ball computations.
Does NOT compute ζ zeros, elliptic-curve ranks, or PDE solutions.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Tuple

import gmpy2
import flint


def exact_int(n):
    """Return an exact integer (gmpy2.mpz) from a Python int or Fraction numerator."""
    return gmpy2.mpz(int(n))


def ball_from_frac(num: int, den: int, eps: float = 1e-30) -> flint.arb:
    """Return an Arb ball centered at num/den with radius eps."""
    if den == 0:
        raise ValueError("denominator cannot be zero")
    f = Fraction(int(num), int(den))
    mid = float(f)
    if eps < 0:
        raise ValueError("eps must be non-negative")
    return flint.arb(mid, eps)


def ball_add(a: flint.arb, b: flint.arb) -> flint.arb:
    """Add two Arb balls."""
    return a + b


def ball_mul(a: flint.arb, b: flint.arb) -> flint.arb:
    """Multiply two Arb balls."""
    return a * b


def ball_div(a: flint.arb, b: flint.arb) -> flint.arb:
    """Divide two Arb balls."""
    return a / b


def ball_contains_zero(a: flint.arb) -> bool:
    """Return True if the ball contains zero."""
    return a.contains(0)