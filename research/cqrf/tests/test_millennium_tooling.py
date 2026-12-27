"""Tests for the millennium tooling package (arb_int + spectral + registry + bsd_rank_survey).

Honest scope: these tests verify the tools RUN and produce finite data.
They do NOT verify any open Millennium problem statement.
"""
from __future__ import annotations

import json
import shutil
import sys
from fractions import Fraction

sys.path.insert(0, ".")

import pytest

from research.cqrf.problems.millennium.tooling import bsd_rank_survey as survey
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


def test_bsd_survey_excludes_exactly_the_three_singular_pairs():
    box = [(a, b) for a in range(-10, 11) for b in range(-10, 11)]
    assert [p for p in box if survey.is_singular(*p)] == [(-3, -2), (-3, 2), (0, 0)]
    assert len(box) == 441
    assert len(survey.family(10)) == 438


def test_bsd_survey_classifies_from_the_rank_bounds():
    # ellrank gives r1 <= rank <= r2; the rank is determined only when r1 == r2
    assert survey.classify(1, 1, 1) == "proven_equal"
    assert survey.classify(0, 2, 1) == "consistent_unproven"
    assert survey.classify(2, 2, 1) == "contradiction"  # analytic rank below the lower bound
    assert survey.classify(0, 1, 2) == "contradiction"  # analytic rank above the upper bound


def test_bsd_survey_gp_script_is_flat():
    # nested GP loops do not parse reliably; the script must be one block per curve
    script = survey.build_gp_script([(-1, 0), (0, 1)])
    assert "for(" not in script
    assert "ellinit([0,0,0,-1,0])" in script
    assert "ellinit([0,0,0,0,1])" in script
    # both rank bounds and the analytic rank are printed for every curve
    assert script.count("g[1],rk[1],rk[2],an[1],Str(an[2])") == 2


def test_bsd_survey_isomorphism_criterion():
    assert survey.q_isomorphic(-1, 0, -16, 0)       # u = 2
    assert not survey.q_isomorphic(-1, 0, -4, 0)    # quadratic twist by 2: not isomorphic over Q
    assert survey.q_isomorphic(0, 1, 0, 64)         # u = 2
    assert not survey.q_isomorphic(0, 1, 0, -1)     # twist by -1
    assert survey.rational_root(Fraction(81, 16), 4) == Fraction(3, 2)
    assert survey.rational_root(Fraction(2), 4) is None


def test_bsd_survey_family_has_no_hidden_duplicates():
    pairs = survey.family(10)
    # exact: 438 pairs are 438 isomorphism classes over Q ...
    assert survey.isomorphism_class_count(pairs) == 438
    # ... and the counter does merge a known isomorphic copy of y^2 = x^3 - x
    assert survey.isomorphism_class_count(pairs + [(-16, 0)]) == 438


@pytest.mark.skipif(not survey.EVIDENCE.exists(),
                    reason="bounded rank survey evidence file is not present")
def test_bsd_survey_stored_evidence_is_self_consistent():
    s = json.loads(survey.EVIDENCE.read_text())["bounded_rank_survey"]
    rows = s["curves"]
    assert len(rows) == s["total_curves"] == s["coefficient_pairs"] == 438
    assert s["proven_equal"] + s["consistent_unproven"] + s["contradictions"] == 438
    assert not any(survey.is_singular(r["a"], r["b"]) for r in rows)
    for r in rows:
        assert r["rank"] <= r["rank_upper_bound"]
        assert r["rank_proven"] == (r["rank"] == r["rank_upper_bound"])
        expected = survey.classify(r["rank"], r["rank_upper_bound"], r["analytic_rank"])
        assert r["classification"] == expected
        assert r["match"] == (expected == "proven_equal")
    smallest = min(abs(r["first_nonzero_derivative"]) for r in rows)
    assert smallest == s["smallest_first_nonzero_derivative"]
    # no first nonzero L-value in the family is near PARI's assumed-zero threshold
    assert smallest > s["analytic_rank_threshold"]


@pytest.mark.skipif(shutil.which("gp") is None, reason="PARI/GP is not installed")
def test_bsd_survey_live_run_on_radius_one():
    result = survey.survey(1)
    assert result["coefficient_pairs"] == 8
    by_pair = {(r["a"], r["b"]): r for r in result["curves"]}
    # textbook curves: y^2 = x^3 - x (conductor 32, rank 0) and y^2 = x^3 + 1 (conductor 36, rank 0)
    assert by_pair[(-1, 0)]["conductor"] == 32
    assert by_pair[(-1, 0)]["rank"] == by_pair[(-1, 0)]["analytic_rank"] == 0
    assert by_pair[(0, 1)]["conductor"] == 36
    assert by_pair[(0, 1)]["rank"] == by_pair[(0, 1)]["analytic_rank"] == 0