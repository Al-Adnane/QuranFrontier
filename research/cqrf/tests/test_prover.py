"""Formal verification of the model's algebraic claims (modelled on openai/math).

Two things are being tested: that the SMT queries genuinely discharge, and that the
catalogue does not overstate what has been proved.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from pathlib import Path as _P

from research.cqrf.core import prover
from research.cqrf.core.model import A, DIM, SIGMA28, CLAIMS

DATA = Path(__file__).resolve().parents[1] / "data"

z3 = pytest.importorskip("z3")


# --------------------------------------------------------------------------
# the queries discharge
# --------------------------------------------------------------------------
@pytest.mark.parametrize("builder,expected", [
    (prover.smt_kernel_nontrivial, "sat"),
    (prover.smt_one_and_abjad_independent, "unsat"),
    (prover.smt_abjad_extremes, "unsat"),
    (prover.smt_chsh_classical_bound, "unsat"),
])
def test_each_smt_query_reaches_its_expected_verdict(builder, expected):
    name, smt, exp = builder()
    assert exp == expected
    s = z3.Solver()
    s.add(z3.parse_smt2_string(smt))
    assert str(s.check()) == expected, f"{name} did not discharge"


def test_verify_all_reports_every_query_proved():
    r = prover.verify_all()
    assert r["encoded"] == len(prover.BUILDERS)
    assert r["proved"] == r["encoded"], [x for x in r["results"] if not x["proved"]]


# --------------------------------------------------------------------------
# the witness is independently valid — recomputed here, not trusted
# --------------------------------------------------------------------------
def test_the_P4_witness_really_is_a_collision():
    """Z3 produced two multisets; verify the arithmetic ourselves rather than trusting it."""
    r = prover.verify_all()
    w = next(x for x in r["results"] if x["id"] == "S_letter_not_injective")["witness"]
    u, v = w["u"], w["w"]
    assert u != v
    ell_u, ell_w = sum(u.values()), sum(v.values())
    alpha_u = sum(A[SIGMA28.index(k)] * n for k, n in u.items())
    alpha_w = sum(A[SIGMA28.index(k)] * n for k, n in v.items())
    assert ell_u == ell_w, "letter counts must match"
    assert alpha_u == alpha_w, "Abjad totals must match"
    # so S_letter maps two different multisets to the same pair
    assert (ell_u, alpha_u) == (ell_w, alpha_w)


# --------------------------------------------------------------------------
# the catalogue does not overstate
# --------------------------------------------------------------------------
def test_catalogue_covers_every_proposition_and_grades_honestly():
    cat = prover.formalization_catalogue()
    ids = {r["id"] for r in cat["claims"]}
    assert ids == {c["id"] for c in CLAIMS} | {"CHSH"}
    root = _P(__file__).resolve().parents[3]
    for r in cat["claims"]:
        assert r["status"] in ("lean_proved", "computation_verified")
        assert r.get("proved", True) is True and r["pythonTest"]
        # what says lean_proved names theorems that are in the Lean file it names
        for name in r.get("theorems", []):
            assert f"theorem {name} " in (root / r["checker"]).read_text(encoding="utf-8"), name
        assert (r["status"] == "lean_proved") == bool(r.get("theorems"))
    assert [r["id"] for r in cat["claims"] if r["status"] != "lean_proved"] == ["P7"]
    assert 0 < cat["percentFormalized"] < 100
    assert "could have issues" in cat["disclosure"]


def test_shipped_artefacts_present_and_scoped():
    f = DATA / "formalization.json"
    if not f.exists():
        pytest.skip("run `python3 -m cqrf.tools.formalize` first")
    cat = json.loads(f.read_text(encoding="utf-8"))
    assert cat["prover"].startswith("z3")
    assert len(cat["smtQueries"]) == len(prover.BUILDERS)
    # every query is also on disk, re-runnable with any solver
    for q in cat["smtQueries"]:
        p = DATA / "smt" / f"{q['id']}.smt2"
        assert p.exists() and "(check-sat)" in p.read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# the proof-hygiene ledger — applied to our own theorem
# --------------------------------------------------------------------------
def test_theorem_ledger_grades_our_own_result_honestly():
    """The instrument that matters: it must not let a hand proof be reported as checked."""
    import json as _json
    from pathlib import Path as _P
    p = _P(__file__).resolve().parents[1] / "data" / "theorem_ledger.json"
    if not p.exists():
        import pytest as _pt
        _pt.skip("run `python3 -m cqrf.tools.proof_ledger` first")
    d = _json.loads(p.read_text(encoding="utf-8"))
    grades = {c["grade"] for c in d["claims"]}
    assert grades <= {"machine_complete", "machine_bounded", "hand_proof", "cited",
                      "measured", "assumption"}, grades
    # a hand proof must never be recorded as machine-checked: whatever says machine_complete
    # names a theorem that is in the Lean file it names
    claim = {c["id"]: c for c in d["claims"]}
    formal = _P(__file__).resolve().parents[2] / "math" / "formal"
    for cid in ("T1", "T2", "T3", "T4", "T7"):
        assert claim[cid]["grade"] == "machine_complete", cid
        file, name = claim[cid]["checker"].split(" :: ")
        assert f"theorem {name} " in (formal / _P(file).name).read_text(encoding="utf-8"), cid
    assert claim["T6"]["grade"] == "machine_complete"
    assert claim["T6"].get("upgraded_from"), "the upgrade must be recorded"
    assert "Lean" in claim["T6"]["evidence"] or "LEAN" in claim["T6"]["evidence"]
    assert d["percentMachineChecked"] < 100
    # the general BEST formula must still be named as unformalised
    assert any("GENERAL" in x["item"] or "general" in x["item"] for x in d["notChecked"])
    # the bounded evidence must say so
    assert claim["T5"]["grade"] == "machine_bounded"
    # T5 was `cited`; it is now machine-checked on a bounded domain, and the upgrade is
    # recorded rather than silently absorbed
    t5 = next(c for c in d["claims"] if c["id"] == "T5")
    assert t5["grade"] == "machine_bounded"
    assert t5.get("upgraded_from") == "cited"
    assert "1836/1836" in t5["evidence"]
    # the general statement must still be named as not checked
    assert any("GENERAL" in x["item"] or "general" in x["item"] for x in d["notChecked"])
    # and the unverifiable items must be named with reasons
    assert d["notChecked"] and all(x["why"] for x in d["notChecked"])
    assert "formalised" in d["verdict"] or "would be false" in d["verdict"]
