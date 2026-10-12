"""Backward-compat shim: cqrf.frontier moved to mathsuite.frontier (no behavior change)."""
import sys as _sys

from research.science.mathsuite import frontier as _m

_sys.modules[__name__] = _m
