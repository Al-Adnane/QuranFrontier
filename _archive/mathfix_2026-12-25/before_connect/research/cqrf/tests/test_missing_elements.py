"""Tests for the general tools of the master model (not wired
into build()): stratified Menger gate, institution morphisms with
loss witnesses, ARS confluence (static theorem + dynamic counterexample),
typed dispatch over five codomains, precedence-ordered silence atlas, and
sampling-based extraction error bounds."""
import math
import random

import pytest

from research.cqrf.ml import fatiha_master as fm
from research.cqrf.qmath.errors import SpecViolation


# ---------------------------------------------------------------- Menger gate
def _indep_graph():
    return fm.IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "s2": 1, "s3": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "s2"), ("c3", "s3"),
         ("s1", "t1"), ("s2", "t2"), ("s3", "t3")])


def _madar_graph():
    # Every L2 node reachable only through `madar`: L1->L2 cut is 1.
    return fm.IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "madar": 1, "s2": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "madar"), ("c3", "s2"),
         ("madar", "t1"), ("madar", "t2"), ("madar", "t3")])


def test_mengar_madar_bottleneck_detected():
    r = fm.tawatur_gate(_madar_graph(), 2)
    assert r.verdict is fm.GateVerdict.NOT_TAWATUR
    assert r.kappa_stratified == 1


def test_mengar_cut_alone_is_necessary_only():
    r = fm.tawatur_gate(_indep_graph(), 3)
    assert r.verdict is fm.GateVerdict.NECESSARY_ONLY
    assert r.kappa_stratified == 3


def test_mengar_witness_string_rejected_not_presence_checked():
    with pytest.raises(SpecViolation):
        fm.tawatur_gate(_indep_graph(), 2, witness="yes independent")
    with pytest.raises(SpecViolation):
        fm.tawatur_gate(_indep_graph(), 2, witness=True)


def test_mengar_witness_disjointness_rechecked():
    with pytest.raises(SpecViolation):
        fm.IndependenceWitness(
            paths=(("c1", "s1", "t1"), ("c1", "s2", "t2")),
            anchor="src", curator="x")
    with pytest.raises(SpecViolation):
        fm.IndependenceWitness(paths=(("c1", "s1", "t1"),),
                                         anchor="", curator="x")


def test_mengar_attested_with_curated_witness():
    wit = fm.IndependenceWitness(
        paths=(("c1", "s1", "t1"), ("c2", "s2", "t2"), ("c3", "s3", "t3")),
        anchor="fixture work, locus 1", curator="test")
    r = fm.tawatur_gate(_indep_graph(), 3, wit)
    assert r.verdict is fm.GateVerdict.TA_WATUR_ATTESTED


def test_mengar_demo_runs():
    out = fm.demo_isnad()
    assert out["madar_k2"].verdict is fm.GateVerdict.NOT_TAWATUR
    assert out["indep_k3_witnessed"].verdict is fm.GateVerdict.TA_WATUR_ATTESTED


# --------------------------------------------------------------- institution
def test_institution_loss_witnesses_typed():
    m = fm.hanafi_to_shafii()
    w = m.witness("Mashhūr")
    assert w.kind is fm.LossKind.DEFINITIVENESS_LOSS
    assert w.target_sort == "Āḥād"
    m2 = fm.maliki_to_shafii()
    w2 = m2.witness("ʿAmalMadīnah")
    assert w2.kind is fm.LossKind.REJECTED_CATEGORY
    assert w2.target_sort is None


def test_institution_core_must_map_identically():
    bad = [(s, fm.LossWitness(fm.LossKind.NONE, s, s))
           for s in fm.CORE_SORTS if s != "Text"]
    with pytest.raises(SpecViolation):
        fm.Morphism("A", "B", tuple(bad))
    with pytest.raises(SpecViolation):
        fm.LossWitness(fm.LossKind.REJECTED_CATEGORY, "X", "Y")


def test_institution_pushout_counts_core_once():
    sig_h = fm.SchoolSignature("Hanafi", fm.CORE_SORTS + ("Mashhūr",))
    sig_s = fm.SchoolSignature("Shafi'i", fm.CORE_SORTS + ("Āḥād",))
    assert fm.pushout_sort_count(sig_h, sig_s) == len(fm.CORE_SORTS) + 2


def test_institution_satisfaction_checked_not_asserted():
    m = fm.hanafi_to_shafii()
    good = fm.check_satisfaction(m, {"Text": True}, {"Text": True})
    bad = fm.check_satisfaction(m, {"Text": True}, {"Text": False})
    assert good.ok and not bad.ok and bad.violations
    assert good.witnesses  # loss witness travels with the report


# ------------------------------------------------------------------ ARS
def test_ars_static_confluence_all_orders():
    rules = [fm.StaticRule("a", frozenset({1, 2})),
             fm.StaticRule("b", frozenset({2, 3})),
             fm.StaticRule("c", frozenset({4}))]
    ok, nfs = fm.confluence_status_static(rules, frozenset({1, 2, 3, 4, 5}))
    assert ok and nfs == {frozenset({5})}
    rng = random.Random(7)
    for _ in range(25):
        order = ["a", "b", "c"]
        rng.shuffle(order)
        assert fm.saturate_static(rules, frozenset({1, 2, 3, 4, 5}), order) == frozenset({5})


def test_ars_state_dependent_counterexample():
    rules, universe, nfs = fm.state_dependent_counterexample()
    assert nfs == {frozenset({1}), frozenset({1, 2})}
    status = fm.claim_confluence(rules, universe)
    assert status.startswith("STATE_DEPENDENT_NOT_CONFLUENT")


def test_ars_static_claim():
    rules = [fm.StaticRule("a", frozenset({1}))]
    assert fm.claim_confluence(rules, frozenset({1, 2})) == "STATIC_CONFLUENT"


# ------------------------------------------------------------ typed dispatch
def test_dispatch_valid_values_pass():
    assert fm.validate("tafsir_mathur", "⊤") is fm.Codomain.PROPOSITIONAL
    assert fm.validate("munasabat", frozenset({("1:1", "1:2")})) is fm.Codomain.STRUCTURAL
    assert fm.validate("tajwid", fm.Interval(0.0, 1.0, "madd")) is fm.Codomain.PHONETIC
    assert fm.validate("badi", "imagery") is fm.Codomain.AESTHETIC
    assert fm.validate("ishari", "OPEN") is fm.Codomain.ALLUSIVE


def test_dispatch_category_errors_rejected():
    with pytest.raises(SpecViolation):  # truth verdict into rhetorical-form layer
        fm.validate("badi", True)
    with pytest.raises(SpecViolation):  # edge set into propositional layer
        fm.validate("tafsir_mathur", frozenset({("a", "b")}))
    with pytest.raises(SpecViolation):  # allusive layer refuses a truth verdict
        fm.validate("ishari", "⊤")
    with pytest.raises(SpecViolation):  # the historical badi -> AUTOMATA error
        fm.dispatch("badi", "AUTOMATA")
    with pytest.raises(SpecViolation):
        fm.dispatch("badi", "PROPOSITIONAL")


def test_dispatch_every_layer_has_codenomain():
    for name, *_ in fm.LAYERS:
        assert fm.codomain_of(name) in set(fm.Codomain)


# -------------------------------------------------------------- silence atlas
def test_atlas_flag_precedence_over_unanimous_pos():
    verdicts = [fm.Local.POS] * 5 + [fm.Local.FLAG]
    assert fm.aggregate(verdicts) is fm.AtlasOutcome.FLAGGED_INCOHERENT


def test_atlas_unmodeled_precedence_and_no_mubah_default():
    verdicts = [fm.Local.POS, fm.Local.UNMODELED]
    out = fm.aggregate(verdicts)
    assert out is fm.AtlasOutcome.UNMODELED_INCOMPLETE
    assert fm.deontic_default(fm.AtlasOutcome.MODEL_SILENT) is None


def test_atlas_cell_evaluation_and_opposition():
    phi = "Wajib(a)"
    assert fm.evaluate_cell([frozenset({phi})], phi) is fm.Local.POS
    assert fm.evaluate_cell([frozenset({"Haram(a)"})], phi) is fm.Local.NEG
    assert fm.evaluate_cell(
        [frozenset({phi}), frozenset({"Haram(a)"})], phi) is fm.Local.INTRA_DISPUTED
    assert fm.evaluate_cell([frozenset({"other"})], phi) is fm.Local.SILENT
    assert fm.evaluate_cell([], phi) is fm.Local.FLAG
    assert fm.evaluate_cell([frozenset({"other"})], phi,
                                       unmodeled_support=True) is fm.Local.UNMODELED


def test_atlas_cross_disputed_and_terminal():
    assert fm.aggregate(
        [fm.Local.POS, fm.Local.NEG]) is fm.AtlasOutcome.CROSS_DISPUTED
    rep = fm.atlas_for("Wajib(a)", [fm.Local.POS])
    assert rep.outcome in fm.TERMINAL_STATUSES


# --------------------------------------------------------- extraction bounds
def test_bounds_no_sample_no_bound():
    r = fm.certify_by_sampling(None, 0, 0)
    assert r.unbounded and r.upper_rate is None


def test_bounds_zero_errors_rule_of_three():
    r = fm.certify_by_sampling(None, 100, 0)
    assert r.upper_rate is not None and abs(r.upper_rate - 0.0295) < 0.001
    assert "population count not on file" in r.statement


def test_bounds_monotone_in_errors():
    lo = fm.clopper_pearson_upper(1, 200)
    hi = fm.clopper_pearson_upper(10, 200)
    assert lo is not None and hi is not None and lo < hi


def test_bounds_required_sample():
    n = fm.required_sample_zero_errors(0.01)
    # (1-p)^n <= 0.05 at n, and fails at n-1
    assert (1 - 0.01) ** n <= 0.05 < (1 - 0.01) ** (n - 1)


# ------------------------------------------------- ijma filter / spans / schools
def test_ijma_filter_removes_contradicting_extension():
    exts = [frozenset({"φ", "ψ"}), frozenset({"¬φ", "ψ"})]
    r = fm.filter_extensions(exts, frozenset({"φ"}), {"φ": "cited locus"})
    assert r.kept == (exts[0],) and r.dropped[0][1] == "φ"
    assert not r.empty_admissibility


def test_ijma_filter_requires_citation_and_flags_empty():
    with pytest.raises(SpecViolation):
        fm.filter_extensions([frozenset({"¬φ"})], frozenset({"φ"}))
    r = fm.filter_extensions([frozenset({"¬φ"})], frozenset({"φ"}), {"φ": "x"})
    assert r.empty_admissibility


def test_span_glue_requires_overlap_agreement():
    text = "abcdefghij"
    a = fm.make_certificate(text, fm.CertificateSpan(0, 6), "frame",
                                           frozenset({"x"}))
    b = fm.make_certificate(text, fm.CertificateSpan(4, 10), "frame",
                                           frozenset({"y"}))
    g = fm.glue(a, b)
    assert g is not None and g.span == fm.CertificateSpan(0, 10)
    assert g.extension == frozenset({"x", "y"})
    other = fm.make_certificate("ABCDabcdxx", fm.CertificateSpan(4, 10),
                                               "frame", frozenset({"y"}))
    assert fm.glue(a, other) is None  # overlap text disagrees


def test_span_disjoint_does_not_glue():
    text = "abcdefghij"
    a = fm.make_certificate(text, fm.CertificateSpan(0, 3), "f", frozenset())
    b = fm.make_certificate(text, fm.CertificateSpan(5, 9), "f", frozenset())
    assert fm.glue(a, b) is None


def test_school_quotient_verdicts():
    sp = fm.SchoolSpace()
    sp.add(fm.Fiber("hanafi-1", ("qiyas",), ("shaybani",)))
    sp.add(fm.Fiber("hanafi-2", ("qiyas",), ("hasan",)))
    sp.add(fm.Fiber("shafii-1", ("hadith",), ("buwayti",)))
    assert sp.verdict() is fm.GranularityVerdict.BALANCED
    assert len(sp.quotient()) == 2
    assert sp.verdict(expected_cores=4) is fm.GranularityVerdict.TOO_COARSE
    sp2 = fm.SchoolSpace()
    sp2.add(fm.Fiber("a", ("u1",)))
    sp2.add(fm.Fiber("b", ("u2",)))
    assert sp2.verdict() is fm.GranularityVerdict.TOO_FINE


def test_bounds_validation():
    with pytest.raises(SpecViolation):
        fm.certify_by_sampling(10, 20, 0)  # sample > population
    with pytest.raises(SpecViolation):
        fm.certify_by_sampling(None, 10, 11)
