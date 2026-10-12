"""Backward-compat shim: cqrf.math_frontier moved to mathsuite.prover (no behavior change)."""
import sys as _sys

from research.science.mathsuite import prover as _m

_sys.modules[__name__] = _m
