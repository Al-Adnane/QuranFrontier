"""The chapter as a theory: axioms from named mufassirūn, theorems checked by Z3.

The point of these tests is that a `PROVED` verdict must mean something. Two failure modes
are excluded: an axiom that is a tautology (proves nothing while looking formal), and a
theorem asserted without being entailed.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import fatiha_theory as F


def test_every_theorem_is_proved():
    r = F.run()
    assert r["proved"] == r["total"], [t for t in r["theorems"] if not t["proved"]]


def test_every_axiom_names_its_source():
    for aid, ax in F.AXIOMS.items():
        assert ax["source"].strip(), aid


def test_no_tautological_axiom():
    """A tautology proves nothing while looking formal. Its negation is unsatisfiable,
    so any axiom whose negation is unsat is vacuous and must be removed."""
    from z3 import Solver, Not, unsat, sat
    for aid, ax in F.AXIOMS.items():
        s = Solver()
        s.add(Not(ax["formula"]))
        assert s.check() == sat, f"{aid} is a tautology; it constrains nothing"


def test_a_theorem_without_its_axiom_is_not_proved():
    """Remove the axiom and the theorem must fail — otherwise it followed from nothing."""
    from z3 import Solver, Not, unsat
    s = Solver()
    s.add(Not(F._THEOREMS[0]["formula"]))       # T1 with no axioms asserted
    assert s.check() != unsat, "T1 must depend on its axiom"


def test_group_distinctness_is_a_real_consequence():
    r = {t["id"]: t for t in F.run()["theorems"]}
    assert r["T6"]["verdict"] == "PROVED"
    assert len(r["T6"]["axioms"]) == 2, "T6 needs both epistemic axioms"
