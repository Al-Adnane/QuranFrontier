"""Tests for the millennium tooling package (arb_int + spectral + registry).

Honest scope: these tests verify the tools RUN and produce finite data.
They do NOT verify any open Millennium problem statement.
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.cqrf.problems.millennium.tooling.arb_int import (
    exact_int,
    ball_from_frac,
    ball_contains_zero,
)
from research.cqrf.problems.millennium.tooling.registry import TOOLING
from research.cqrf.problems.millennium.tooling.spectral import (
    spectral_yang_mills_2d,
    spectral_navier_stokes_linearized,
)

import gmpy2


def test_exact_int():
    n = exact_int(12345)
    assert isinstance(n, gmpy2.mpz)
    assert int(n) == 12345


def test_ball_from_frac_contains_rational():
    b = ball_from_frac(1, 4, eps=1e-30)
    # the ball must contain 1/4
    assert b.contains(0.25)


def test_ball_contains_zero():
    b = ball_from_frac(0, 1, eps=1e-30)
    assert ball_contains_zero(b)


def test_ball_add_mul_div():
    from flint import arb
    a = ball_from_frac(1, 2, eps=1e-30)
    b = ball_from_frac(1, 4, eps=1e-30)
    c = a + b
    assert c.contains(0.75)
    d = a * b
    assert d.contains(0.125)
    e = a / b
    assert e.contains(2.0)


def test_spectral_yang_mills_2d_runs():
    evals, evecs = spectral_yang_mills_2d(2)
    assert evals.shape[0] == 4
    assert evecs.shape[0] == 4


def test_spectral_navier_stokes_linearized_runs():
    evals = spectral_navier_stokes_linearized(4, viscosity=1.0)
    assert evals.shape[0] == 4
    # eigenvalues must be non-positive (k=0 mode is exactly 0; k>0 modes are < 0)
    for lam in evals:
        assert lam <= 0


def test_registry_covers_seven_problems():
    ids = {"PNP", "HODGE", "RH", "BSD", "YM", "NS", "POINCARE"}
    assert set(TOOLING.keys()) == ids
    # honest declarations
    assert TOOLING["HODGE"]["tool"] is None
    assert TOOLING["PNP"]["tool"] is None
    assert TOOLING["RH"]["tool"] == "arb_int"
    assert TOOLING["BSD"]["tool"] == "arb_int"
    assert TOOLING["YM"]["tool"] == "spectral"
    assert TOOLING["NS"]["tool"] == "arb_int"
    assert TOOLING["POINCARE"]["tool"] is None