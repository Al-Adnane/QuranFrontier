"""Acceptance tests for docs/MATH_FRAMEWORK_SPEC.md. Numbers V1..V15 refer to its checklist.
Each guard is also shown to fail when its subject is broken (V10)."""
from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from research.cqrf.qmath import errors, layers, lean, model, render, store
from research.cqrf.qmath.dispute import Attack, Graph
from research.cqrf.qmath.formula import Signature, check, show, to_lean
from research.cqrf.qmath.kernel import Inconsistent, Prover, Verdict, theory
from research.cqrf.qmath.records import Basis, Claim, Grade, Status, Utterance
from research.cqrf.ml.fatiha_cosmic import RuleSpec, ARSState, admit, shell

ROOT = Path(__file__).resolve().parents[4]
PKG = Path(store.HERE)
HAFS, WARSH = "asim.hafs", "nafi.warsh"


@pytest.fixture(scope="module")
def sig():
    return model.signature()


@pytest.fixture(scope="module")
def prover(sig):
    return Prover(sig)


@pytest.fixture(scope="module")
def built(sig, prover):
    out = []
    for n in model.available():
        s = model.load(n, sig)
        out.append((s, model.results(s, prover)))
    return out


def _sura(built, n):
    return next(s for s, _ in built if s.number == n)


# -- V1, V2: fail closed ----------------------------------------------------

def test_v1_without_z3_the_run_fails():
    code = "import sys; sys.modules['z3']=None; from research.cqrf.qmath.__main__ import main; sys.exit(main())"
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 1 and "ProverMissing" in r.stderr


def test_v1_without_lean_the_check_fails(monkeypatch):
    monkeypatch.setattr(lean.shutil, "which", lambda _: None)
    monkeypatch.setattr(lean.Path, "home", staticmethod(lambda: Path("/nonexistent")))
    with pytest.raises(errors.ProverMissing):
        lean.verify(lean.OUT, [])


def test_v2_no_assert_statement_in_the_package():
    for f in PKG.glob("*.py"):
        assert not re.search(r"^\s*assert\b", f.read_text("utf-8"), re.M), f.name


def test_v2_guards_survive_optimised_mode():
    code = ("from research.cqrf.qmath.store import verify_quotation\n"
            "try: verify_quotation('saadi/1:5','كلام غير موجود')\n"
            "except Exception as e: print(type(e).__name__)")
    r = subprocess.run([sys.executable, "-O", "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert r.stdout.strip() == "SpecViolation"


# -- V3, V4, V12: sources ---------------------------------------------------

def test_v3_every_claim_is_sourced_or_labelled(built):
    for s, _ in built:
        for c in s.claims:
            if c.basis is Basis.ASSUMPTION:
                assert c.source is None
            else:
                store.verify_quotation(c.passage, c.quotation)


def test_v3_altered_quotation_and_passage_are_caught(monkeypatch):
    with pytest.raises(errors.SpecViolation):
        store.verify_quotation("saadi/1:5", "نعبدك, ونعبد غيرك")
    with pytest.raises(errors.StoreMissing):
        store.verify_quotation("saadi/2:1", "x")
    broken = copy.deepcopy(store.load_json(store.DATA / "passages.json"))
    broken["saadi/1:5"]["text"] += " زيادة"
    monkeypatch.setattr(store, "load_json", lambda _: broken)
    store.passages.cache_clear()
    try:
        with pytest.raises(errors.SpecViolation):
            store.passages()
    finally:
        monkeypatch.undo()
        store.passages.cache_clear()


def test_v3_quotation_parts_must_keep_their_order():
    store.verify_quotation("saadi/1:7", "المغضوب عليهم … الضالين")
    with pytest.raises(errors.SpecViolation):
        store.verify_quotation("saadi/1:7", "الضالين … المغضوب عليهم")


def _claim(**k):
    base = dict(id="X", locus="1:5", readings=frozenset({HAFS}), layer="L31", formula=["th1", "b4"],
                source=None, passage=None, quotation=None, school=None,
                grade=Grade(None, None, Basis.ASSUMPTION), meaning="")
    return Claim(**{**base, **k})


def test_v3_unsourced_claim_must_say_so():
    _claim()
    with pytest.raises(errors.SpecViolation):
        _claim(grade=Grade(None, None, Basis.QUOTED))
    with pytest.raises(errors.SpecViolation):
        _claim(source="saadi")
    with pytest.raises(errors.SpecViolation):
        _claim(readings=frozenset())


def test_v4_contradicted_record_is_barred(built):
    s = _sura(built, 1)
    assert [b["recordId"] for b in s.barred] == ["naskh:1:6:-:ibn_hazm:scan-p-68"]
    naskh = layers.BY_NAME["Nāsikh wa al-Mansūkh"].id
    assert {c.status for c in s.cells if c.layer == naskh} == {Status.UNMODELED}


def test_v12_school_needs_a_passage(built):
    with pytest.raises(errors.SpecViolation):
        _claim(school="hanafi")
    assert all(c.school is None or c.passage for s, _ in built for c in s.claims)


# -- V5, V6: theories and cores ----------------------------------------------

def test_v5_results_match_their_declared_contexts(built):
    for s, res in built:
        for t, c, r in res:
            assert r.verdict.value == c["expect"], (s.number, t["id"], c)
            assert c["reading"] and "sources" in c


def test_v5_every_core_proves_and_is_minimal(built, prover):
    for s, res in built:
        by = {c.id: c.formula for c in s.claims}
        for t, _, r in res:
            goal = t["formula"] if r.verdict is Verdict.PROVED else ["~", t["formula"]]
            for core in r.cores:
                assert prover.entails(by, goal, core)
                assert not any(prover.entails(by, goal, core - {k}) for k in core)


def test_v5_ownership_theorem_depends_on_reading_and_opinion(built, prover):
    s = _sura(built, 1)
    k5 = next(t["formula"] for t in s.theorems if t["id"] == "K5")
    v = lambda r, S: prover.prove(theory(s.claims, r, S), k5).verdict
    assert v(HAFS, ["saadi"]) is Verdict.PROVED
    assert v(WARSH, ["saadi"]) is Verdict.OPEN
    assert v(WARSH, ["baghawi", "baghawi:qawm"]) is Verdict.PROVED


def test_v6_idle_claims_are_named(built):
    s, res = next(x for x in built if x[0].number == 1)
    assert model.idle(s, res) == ["A1", "A2", "A15", "E2", "A7", "BG2", "BG3"]


def test_contradictory_sources_prove_nothing(built, prover):
    s = _sura(built, 109)
    th = theory(s.claims, HAFS, ["baghawi:text", "baghawi:editors"])
    with pytest.raises(Inconsistent, match="N1, N2"):
        prover.prove(th, ["th1", "b4"])


def test_a_request_cannot_enter_a_theory(built):
    s = _sura(built, 1)
    assert all(isinstance(u, Utterance) for u in s.utterances)
    with pytest.raises(errors.SpecViolation):
        theory(s.utterances, HAFS, ["saadi"])


# -- V7: distinguishability ---------------------------------------------------

def test_v7_worship_and_help_are_told_apart_only_by_the_sourced_axiom(built, prover):
    s = _sura(built, 1)
    th = theory(s.claims, HAFS, ["saadi"])
    assert prover.orbits(th) == [("rho2", "rho3", "rho4")]
    del th["A13"]
    assert ("om1", "om2") in prover.orbits(th)


def test_v7_ordinary_requests_for_help_are_not_made_worship(built, prover):
    s = _sura(built, 1)
    th = theory(s.claims, HAFS, ["saadi"])
    bad = ["all", [["m", "M"], ["u", "B"], ["v", "B"]], ["->", ["om2", "m", "u", "v"], ["om1", "m", "u", "v"]]]
    assert prover.prove(th, bad).verdict is Verdict.OPEN


# -- V8: Lean -----------------------------------------------------------------

def test_v8_lean_accepts_the_kernel_and_rejects_a_false_one(built, sig, tmp_path):
    src, names = lean.source(built, sig)
    assert lean.OUT.read_text("utf-8") == src, "generated Lean file is stale"
    good = tmp_path / "Good.lean"
    good.write_text(src, "utf-8")
    lean.verify(good, names)
    bad = tmp_path / "Bad.lean"
    bad.write_text(src.replace(": om1 m1 b2 b1 := by grind", ": ¬(om1 m1 b2 b1) := by grind", 1), "utf-8")
    with pytest.raises(errors.QMathError):
        lean.verify(bad, names)
    cheat = tmp_path / "Cheat.lean"
    cheat.write_text(src.replace("by grind", "by sorry", 1), "utf-8")
    with pytest.raises(errors.QMathError):
        lean.verify(cheat, names)


# -- V9: Dung semantics on standard examples -----------------------------------

def _g(args, pairs, **k):
    return Graph(args, [Attack(a, b, "rebut") for a, b in pairs], **k)


F = frozenset


@pytest.mark.parametrize("args,pairs,grounded,preferred,stable", [
    ("ab", ["ab"], F("a"), [F("a")], [F("a")]),                                   # simple defeat
    ("abc", ["ab", "bc"], F("ac"), [F("ac")], [F("ac")]),                         # reinstatement
    ("ab", ["ab", "ba"], F(), [F("a"), F("b")], [F("a"), F("b")]),                # Nixon diamond
    ("abc", ["ab", "bc", "ca"], F(), [F()], []),                                  # odd cycle
    ("a", ["aa"], F(), [F()], []),                                                # self-attack
    ("abcd", ["ab", "ba", "ac", "bc", "cd"], F(), [F("ad"), F("bd")], [F("ad"), F("bd")]),  # floating
    ("abcde", ["ab", "cb", "cd", "dc", "de", "ee"], F("a"), [F("ac"), F("ad")], [F("ad")]),
])
def test_v9_known_answers(args, pairs, grounded, preferred, stable):
    g = _g(args, pairs)
    assert g.grounded() == grounded
    assert g.preferred() == sorted(preferred, key=sorted)
    assert sorted(g.stable(), key=sorted) == sorted(stable, key=sorted)


def test_v9_undefended_set_is_not_admissible():
    """The candidates' error: {b, c} is conflict-free and large, but undefended."""
    g = _g("abc", ["ab", "ac"])
    assert g.conflict_free(F("bc")) and F("bc") not in g.admissible()


def test_preference_stops_a_rebuttal_but_not_an_undercut():
    pref = [("b", "a")]
    assert Graph("ab", [Attack("a", "b", "rebut")], pref).grounded() == F("ab")
    assert Graph("ab", [Attack("a", "b", "undercut")], pref).grounded() == F("a")


def test_unmodeled_attack_is_listed_but_not_applied():
    g = Graph("ab", [Attack("a", "b", "undercut", "unmodeled")])
    assert g.grounded() == F("ab") and len(g.not_applied) == 1


def test_disputes_are_listed_not_decided(built):
    for s, _ in built:
        for d in s.disputes:
            g = model.graph(s, d)
            assert g.grounded() == F() and len(g.preferred()) == 2
    g = model.graph(_sura(built, 109), _sura(built, 109).disputes[0])
    assert [a.kind for a in g.not_applied] == ["undercut"]


# -- V11: coverage --------------------------------------------------------------

def test_v11_missing_store_is_never_silence():
    st = {c.status for c in layers.cells("1:1", None, {})}
    assert st == {Status.UNMODELED, Status.BASE, Status.NOT_REPRESENTABLE}


def test_v11_silence_names_the_source_searched(built):
    for s, _ in built:
        assert all(c.evidence for c in s.cells
                   if c.status in (Status.SOURCE_SILENT, Status.ATTESTED, Status.STRUCTURAL))


def test_layers_are_57_and_frozen():
    assert len(layers.LAYERS) == 57
    assert layers.DIGEST.startswith("97828c446be1")


# -- V13: no scores ---------------------------------------------------------------

def test_v13_grades_are_a_partial_order_and_never_numbers():
    a = Grade("mutawatir", "zanni", Basis.QUOTED)
    b = Grade("ahad", "qati", Basis.QUOTED)
    assert a.compare(b) == "∥" and a.compare(a) == "="
    assert Grade("ahad", "zanni", Basis.QUOTED).compare(a) == "<"
    assert Grade(None, None, Basis.QUOTED).compare(a) == "∥"
    with pytest.raises(errors.SpecViolation):
        float(a)


def test_v13_no_decimal_weight_in_the_data():
    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        else:
            assert not isinstance(o, float)
    for p in store.DATA.glob("*.json"):
        walk(json.loads(p.read_text("utf-8")))


# -- V14, V15: generality and limits ------------------------------------------------

def test_v14_code_names_no_sura():
    for f in PKG.glob("*.py"):
        assert not re.search(r"(?<!18:)\b109\b|fatiha|kafirun", f.read_text("utf-8"), re.I), f.name


def test_v15_symbol_output_has_no_words_and_states_the_limit(built, sig, prover):
    out = render.symbols_only(built, sig, prover)
    assert "Ω ≠ ∅" in out and "𝔐 ≅ 𝔐′ ⇒ 𝔐′ ⊨ Θ" in out
    assert (PKG / "output" / "SYMBOLS.txt").read_text("utf-8") == out, "output is stale"


def test_v15_a_word_in_the_symbols_is_caught(built, sig, prover):
    bad = Signature(sig.sorts, sig.consts, sig.preds, {**sig.glyphs, "b1": "God"})
    with pytest.raises(ValueError):
        render.symbols_only(built, bad, prover)


# -- text and formulas -----------------------------------------------------------------

def test_letter_counts_follow_the_reading(built):
    t = _sura(built, 1).text
    assert (len(t.letters(HAFS)), len(t.letters(WARSH))) == (145, 144)
    for s, _ in built:
        for v, n in s.text.expected.items():
            a, b = s.text.span(HAFS, v)
            assert b - a == n


def test_alignment_carries_the_disputed_word(built):
    t = _sura(built, 1).text
    a, b = t.span(HAFS, "1:4#1")
    c, d = t.align(HAFS, WARSH, (a, b))
    assert (t.letters(HAFS)[a:b], t.letters(WARSH)[c:d]) == ("مالك", "ملك")
    with pytest.raises(errors.SpecViolation):
        t.align(HAFS, WARSH, (a + 1, b))


@pytest.mark.parametrize("bad", [["nope", "b1"], ["th1", "d1"], ["th1", "b1", "b1"], ["=", "b1", "d1"],
                                 ["all", [["b1", "B"]], ["th1", "b1"]], ["th1", "u"], [], ["&", ["th1", "b1"]]])
def test_ill_formed_formulas_are_rejected(sig, bad):
    with pytest.raises(errors.FormulaError):
        check(bad, sig)


def test_one_tree_gives_both_renderings(sig):
    f = ["all", [["u", "B"]], ["->", ["th1", "u"], ["~", ["ka2", "u"]]]]
    assert show(f, sig) == "∀u∈𝔹: θ₁(u) → ¬κ₂(u)"
    assert to_lean(f, sig) == "∀ (u : B), (th1 u) → ¬(ka2 u)"


# -- V11: documents agree with the measurement ----------------------------------------------

def test_v11_coverage_file_is_current_and_documents_quote_it():
    from research.cqrf.qmath import coverage
    m = coverage.measure()
    out = PKG / "output"
    assert json.loads((out / "COVERAGE.json").read_text("utf-8")) == m
    n = lambda name: m[layers.BY_NAME[name].id].get("structural", 0)
    docs = PKG.parent
    tax, mod = (docs / "TAXONOMY_31.md").read_text("utf-8"), (docs / "MODEL.md").read_text("utf-8")
    assert f"{n('Waqf wa al-Ibtidāʾ'):,} with either" in tax
    assert f"verse endings for {n('ʿIlm al-Fawāṣil'):,} verses" in tax
    assert f"on file for {n('Tajwīd'):,} verses" in mod


def test_v11_missing_database_is_unmeasured_not_absent(monkeypatch):
    from research.cqrf.core import discipline_map as dm
    monkeypatch.setattr(dm, "_TAFSIR_DB", Path("/nonexistent.db"))
    s = dm.measured_state()
    assert "tajwid" in s["unmeasured"] and "tajwid" not in s["absent"]
    assert s["evidence"]["tajwid"] is None


def test_the_settled_document_no_longer_counts_the_false_record():
    t = (PKG.parent / "FATIHA_SETTLED.md").read_text("utf-8")
    assert not re.search(r"^\*\*Legal\*\* — naskh 1", t, re.M)


# -- V16: grade-aware undercut admission (admit_at / downgrade_to) -----------

def _bottom_grade():
    return Grade(transmission="ahad", indication="zanni", attribution=Basis.ASSUMPTION)


def _top_grade():
    return Grade(transmission="mutawatir", indication="qati", attribution=Basis.QUOTED)


def test_admit_fires_when_admit_at_at_or_below_state_grade():
    rs = RuleSpec(rid="r1", status="admitted", anchor="test",
                  admit_at=_bottom_grade(), downgrade_to=_bottom_grade())
    st = ARSState(grade=_top_grade(), active_rules=frozenset())
    assert admit(rs, st) is True


def test_admit_refused_when_admit_at_above_state_grade():
    rs = RuleSpec(rid="r2", status="admitted", anchor="test",
                  admit_at=_top_grade(), downgrade_to=_bottom_grade())
    st = ARSState(grade=_bottom_grade(), active_rules=frozenset())
    assert admit(rs, st) is False


def test_admit_refused_when_status_not_admitted():
    rs = RuleSpec(rid="r3", status="rejected", anchor="test",
                  admit_at=_bottom_grade(), downgrade_to=_bottom_grade())
    st = ARSState(grade=_top_grade(), active_rules=frozenset())
    assert admit(rs, st) is False


def test_admit_refused_when_already_active():
    rs = RuleSpec(rid="r4", status="admitted", anchor="test",
                  admit_at=_bottom_grade(), downgrade_to=_bottom_grade())
    st = ARSState(grade=_top_grade(), active_rules=frozenset({"r4"}))
    assert admit(rs, st) is False


# -- V17: terminal shell post-processor ---------------------------------------

def shell_exhausted():
    return shell(frozenset({"a", "b"}), frozenset())


def test_shell_exhausted_when_final_empty_initial_nonempty():
    assert shell_exhausted() == {"exhausted": True, "escalation": "NASH"}


def test_shell_not_exhausted_when_final_nonempty():
    assert shell(frozenset({"a", "b"}), frozenset({"c"})) == \
        {"exhausted": False, "escalation": None}


def test_shell_not_exhausted_when_initial_empty():
    assert shell(frozenset(), frozenset()) == \
        {"exhausted": False, "escalation": None}


# --------------------------------------------------------------------------- Menger independence

def test_menger_vertex_connectivity_diamond():
    """Diamond graph: prophet → A, prophet → B, A → sink, B → sink has κ=2."""
    from research.cqrf.ml.fatiha_cosmic import MengerCut
    adj = {"prophet": ["A", "B"], "A": ["sink"], "B": ["sink"]}
    m = MengerCut(adj, "prophet", "sink", k_threshold=2)
    assert m.vertex_connectivity == 2
    assert m.topological_ok()


def test_menger_single_path_blocked():
    """Single chain: prophet → A → sink has κ=1, blocked at k=2."""
    from research.cqrf.ml.fatiha_cosmic import MengerCut
    adj = {"prophet": ["A"], "A": ["sink"]}
    m = MengerCut(adj, "prophet", "sink", k_threshold=2)
    assert m.vertex_connectivity == 1
    assert not m.topological_ok()
    assert m.certify() == "blocked"


def test_menger_unwitnessed_without_witness():
    """κ ≥ k but no witness → unwitnessed, not certified."""
    from research.cqrf.ml.fatiha_cosmic import MengerCut
    adj = {"prophet": ["A", "B"], "A": ["sink"], "B": ["sink"]}
    m = MengerCut(adj, "prophet", "sink", k_threshold=2, witness=None)
    assert m.certify() == "unwitnessed"


def test_menger_certified_with_substantive_witness():
    """κ ≥ k and substantive witness → certified."""
    from research.cqrf.ml.fatiha_cosmic import MengerCut, IndependenceWitness
    adj = {"prophet": ["A", "B"], "A": ["sink"], "B": ["sink"]}
    w = IndependenceWitness(("prophet", "A", "sink"), ("prophet", "B", "sink"),
                            "A / B", "Ibn al-Jazarī, al-Nashr")
    m = MengerCut(adj, "prophet", "sink", k_threshold=2, witness=w)
    assert m.certify() == "certified"


def test_menger_k2_is_not_tawatur():
    """k=2 (mashhūr) must never certify tawātur, even with a witness."""
    from research.cqrf.ml.fatiha_cosmic import MengerCut, IndependenceWitness
    adj = {"prophet": ["A", "B"], "A": ["sink"], "B": ["sink"]}
    w = IndependenceWitness(("prophet", "A", "sink"), ("prophet", "B", "sink"),
                            "A / B", "Ibn al-Jazarī, al-Nashr")
    m = MengerCut(adj, "prophet", "sink", k_threshold=2, witness=w)
    assert not m.is_tawatur()


def test_menger_decorative_witness_rejected():
    """A witness with identical paths is not substantive."""
    from research.cqrf.ml.fatiha_cosmic import IndependenceWitness
    w = IndependenceWitness(("A", "B"), ("A", "B"), "none", "ref")
    assert not w.is_substantive()


def test_menger_empty_attestation_rejected():
    """A witness with empty attestation is not substantive."""
    from research.cqrf.ml.fatiha_cosmic import IndependenceWitness
    w = IndependenceWitness(("A",), ("B",), "A/B", "")
    assert not w.is_substantive()
