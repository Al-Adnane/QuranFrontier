"""Everything the Qurʾān model relies on is proved in Lean, and the check that says so can fail."""
from __future__ import annotations

import dataclasses
import re

import pytest

from research.cqrf.ml import certify as C
from research.cqrf.qmath import lean, worlds
from research.cqrf.qmath.errors import QMathError
from research.cqrf.qmath.formula import to_lean
from research.cqrf.qmath.kernel import Prover, question
from research.cqrf.qmath.model import signature


@pytest.fixture(scope="module")
def built():
    asked, suras, names = C.ask()
    inv = C.inventory(asked, suras, names)
    want = {**C.files(inv), "QuranKernel": lean.source(suras, signature())[0]}
    text = {f: (C.OUT / f"{f}.lean").read_text("utf-8") for f in want}
    return asked, inv, want, text, C.axioms(text)


def test_no_gap_between_the_model_and_lean(built):
    asked, inv, want, text, said = built
    assert C.stale(want, text) == [], "the Lean files are stale: run python -m research.cqrf.ml.certify"
    assert C.gaps(asked, inv, text, said) == []
    assert len(asked) > 3000 and all(inv.values())
    assert all(lean.foreign_axioms(n, said) == frozenset() for n in C.declared(text["QuranBaqarah"]))


def test_a_removed_proof_a_changed_statement_and_a_sorry_are_each_caught(built):
    asked, inv, _, text, said = built
    for f in inv:
        t = inv[f][0]
        gone = {**text, f: text[f].replace(f"theorem {t.name}", "example")}
        assert gone[f] != text[f] and any(t.name in g for g in C.gaps(asked, inv, gone, said))
        other = {**text, f: text[f].replace(t.statement, t.statement + " ∨ True")}
        assert any(t.name in g for g in C.gaps(asked, inv, other, said))
        cheat = re.sub(rf"'{t.name}' (does not depend on any axioms|depends on axioms: \[[^\]]*\])",
                       f"'{t.name}' depends on axioms: [sorryAx]", said)
        assert cheat != said and any("sorryAx" in g for g in C.gaps(asked, inv, text, cheat))
    assert len(C.gaps(asked, inv, text, "")) > len(asked)       # a failed build proves nothing


def test_a_claim_added_without_a_proof_is_caught(built):
    asked, inv, _, text, said = built
    new = ["om1", "m1", "b2", "b1"]
    for answer in (True, False):
        more = {**asked, question([new, ["zz"]]): ([new, ["zz"]], None, answer)}
        assert len(C.gaps(more, inv, text, said)) == 1
    with pytest.raises(QMathError):
        C.inventory({question([new]): ([new], None, None)}, [], {})     # Z3 could not decide


def test_every_module_is_in_the_build(built):
    roots = (C.ROOT / "lakefile.lean").read_text("utf-8")
    assert all(f"`{f}" in roots for f in built[3])
    assert all(f"`{p.stem}" in roots for p in C.OUT.glob("*.lean"))
    assert all(f"`{p.stem}" in roots for p in (C.ROOT / "research" / "math" / "formal").glob("*.lean"))


def test_no_world_is_invented_for_what_cannot_hold():
    with pytest.raises(QMathError):
        worlds.find([["sm", "b1"], ["~", ["sm", "b1"]]], signature())


def test_a_world_with_more_than_two_of_a_kind():
    sig = signature()
    fs = [["!=", "b1", "b2"], ["!=", "b2", "b3"], ["!=", "b1", "b3"]]
    assert worlds.find(fs, sig)[0] == {"B": 3}


def test_a_world_is_checked_formula_by_formula(tmp_path):
    t = worlds.world([["!=", "b1", "b2"], ["!=", "b2", "b3"], ["!=", "b1", "b3"]], signature())
    assert t.statement.count("zz0.b") == 6                     # every formula is in the one statement
    q = tmp_path / "World.lean"
    q.write_text(f"{t.text}#print axioms {t.name}\n", encoding="utf-8")
    lean.verify(q, [t.name])
    wrong = re.sub(r"abbrev b3 : B := \d", lambda m: re.search(r"abbrev b1 : B := \d", t.before)[0].replace("b1", "b3"),
                   t.text)
    assert wrong != t.text
    q.write_text(f"{wrong}#print axioms {t.name}\n", encoding="utf-8")
    with pytest.raises(QMathError, match="Lean rejected"):     # now b1 = b3, so one formula is false
        lean.verify(q, [t.name])


def test_prove_answers_only_with_lean_behind_it(monkeypatch):
    r = C.prove(["~", ["sm", "b3"]], ["saadi"], "asim.hafs")
    assert r.verdict.value == "proved"
    real = lean.proof
    monkeypatch.setattr(lean, "proof", lambda *a: dataclasses.replace(real(*a), proof="by skip"))
    with pytest.raises(QMathError, match="Lean does not confirm"):
        C.prove(["~", ["sm", "b3"]], ["saadi"], "asim.hafs")
    assert Prover.asked is None
