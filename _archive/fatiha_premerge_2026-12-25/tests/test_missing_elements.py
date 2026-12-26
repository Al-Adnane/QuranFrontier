"""Tests for the six previously-missing elements (additive modules, not wired
into fatiha_model.build()): stratified Menger gate, institution morphisms with
loss witnesses, ARS confluence (static theorem + dynamic counterexample),
typed dispatch over five codomains, precedence-ordered silence atlas, and
sampling-based extraction error bounds."""
import math
import random

import pytest

from research.cqrf.ml import (ars_confluence, extraction_bounds, ijma_filter,
                              institution, isnad_menger, school_quotient,
                              silence_atlas, span_certificates, typed_dispatch)
from research.cqrf.qmath.errors import SpecViolation


# ---------------------------------------------------------------- Menger gate
def _indep_graph():
    return isnad_menger.IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "s2": 1, "s3": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "s2"), ("c3", "s3"),
         ("s1", "t1"), ("s2", "t2"), ("s3", "t3")])


def _madar_graph():
    # Every L2 node reachable only through `madar`: L1->L2 cut is 1.
    return isnad_menger.IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "madar": 1, "s2": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "madar"), ("c3", "s2"),
         ("madar", "t1"), ("madar", "t2"), ("madar", "t3")])


def test_mengar_madar_bottleneck_detected():
    r = isnad_menger.tawatur_gate(_madar_graph(), 2)
    assert r.verdict is isnad_menger.GateVerdict.NOT_TAWATUR
    assert r.kappa_stratified == 1


def test_mengar_cut_alone_is_necessary_only():
    r = isnad_menger.tawatur_gate(_indep_graph(), 3)
    assert r.verdict is isnad_menger.GateVerdict.NECESSARY_ONLY
    assert r.kappa_stratified == 3


def test_mengar_witness_string_rejected_not_presence_checked():
    with pytest.raises(SpecViolation):
        isnad_menger.tawatur_gate(_indep_graph(), 2, witness="yes independent")
    with pytest.raises(SpecViolation):
        isnad_menger.tawatur_gate(_indep_graph(), 2, witness=True)


def test_mengar_witness_disjointness_rechecked():
    with pytest.raises(SpecViolation):
        isnad_menger.IndependenceWitness(
            paths=(("c1", "s1", "t1"), ("c1", "s2", "t2")),
            anchor="src", curator="x")
    with pytest.raises(SpecViolation):
        isnad_menger.IndependenceWitness(paths=(("c1", "s1", "t1"),),
                                         anchor="", curator="x")


def test_mengar_attested_with_curated_witness():
    wit = isnad_menger.IndependenceWitness(
        paths=(("c1", "s1", "t1"), ("c2", "s2", "t2"), ("c3", "s3", "t3")),
        anchor="fixture work, locus 1", curator="test")
    r = isnad_menger.tawatur_gate(_indep_graph(), 3, wit)
    assert r.verdict is isnad_menger.GateVerdict.TA_WATUR_ATTESTED


def test_mengar_demo_runs():
    out = isnad_menger.demo()
    assert out["madar_k2"].verdict is isnad_menger.GateVerdict.NOT_TAWATUR
    assert out["indep_k3_witnessed"].verdict is isnad_menger.GateVerdict.TA_WATUR_ATTESTED


# --------------------------------------------------------------- institution
def test_institution_loss_witnesses_typed():
    m = institution.hanafi_to_shafii()
    w = m.witness("Mashhūr")
    assert w.kind is institution.LossKind.DEFINITIVENESS_LOSS
    assert w.target_sort == "Āḥād"
    m2 = institution.maliki_to_shafii()
    w2 = m2.witness("ʿAmalMadīnah")
    assert w2.kind is institution.LossKind.REJECTED_CATEGORY
    assert w2.target_sort is None


def test_institution_core_must_map_identically():
    bad = [(s, institution.LossWitness(institution.LossKind.NONE, s, s))
           for s in institution.CORE_SORTS if s != "Text"]
    with pytest.raises(SpecViolation):
        institution.Morphism("A", "B", tuple(bad))
    with pytest.raises(SpecViolation):
        institution.LossWitness(institution.LossKind.REJECTED_CATEGORY, "X", "Y")


def test_institution_pushout_counts_core_once():
    sig_h = institution.SchoolSignature("Hanafi", institution.CORE_SORTS + ("Mashhūr",))
    sig_s = institution.SchoolSignature("Shafi'i", institution.CORE_SORTS + ("Āḥād",))
    assert institution.pushout_sort_count(sig_h, sig_s) == len(institution.CORE_SORTS) + 2


def test_institution_satisfaction_checked_not_asserted():
    m = institution.hanafi_to_shafii()
    good = institution.check_satisfaction(m, {"Text": True}, {"Text": True})
    bad = institution.check_satisfaction(m, {"Text": True}, {"Text": False})
    assert good.ok and not bad.ok and bad.violations
    assert good.witnesses  # loss witness travels with the report


# ------------------------------------------------------------------ ARS
def test_ars_static_confluence_all_orders():
    rules = [ars_confluence.StaticRule("a", frozenset({1, 2})),
             ars_confluence.StaticRule("b", frozenset({2, 3})),
             ars_confluence.StaticRule("c", frozenset({4}))]
    ok, nfs = ars_confluence.confluence_status_static(rules, frozenset({1, 2, 3, 4, 5}))
    assert ok and nfs == {frozenset({5})}
    rng = random.Random(7)
    for _ in range(25):
        order = ["a", "b", "c"]
        rng.shuffle(order)
        assert ars_confluence.saturate_static(rules, frozenset({1, 2, 3, 4, 5}), order) == frozenset({5})


def test_ars_state_dependent_counterexample():
    rules, universe, nfs = ars_confluence.state_dependent_counterexample()
    assert nfs == {frozenset({1}), frozenset({1, 2})}
    status = ars_confluence.claim_confluence(rules, universe)
    assert status.startswith("STATE_DEPENDENT_NOT_CONFLUENT")


def test_ars_static_claim():
    rules = [ars_confluence.StaticRule("a", frozenset({1}))]
    assert ars_confluence.claim_confluence(rules, frozenset({1, 2})) == "STATIC_CONFLUENT"


# ------------------------------------------------------------ typed dispatch
def test_dispatch_valid_values_pass():
    assert typed_dispatch.validate("tafsir_mathur", "⊤") is typed_dispatch.Codomain.PROPOSITIONAL
    assert typed_dispatch.validate("munasabat", frozenset({("1:1", "1:2")})) is typed_dispatch.Codomain.STRUCTURAL
    assert typed_dispatch.validate("tajwid", typed_dispatch.Interval(0.0, 1.0, "madd")) is typed_dispatch.Codomain.PHONETIC
    assert typed_dispatch.validate("badi", "imagery") is typed_dispatch.Codomain.AESTHETIC
    assert typed_dispatch.validate("ishari", "OPEN") is typed_dispatch.Codomain.ALLUSIVE


def test_dispatch_category_errors_rejected():
    with pytest.raises(SpecViolation):  # truth verdict into rhetorical-form layer
        typed_dispatch.validate("badi", True)
    with pytest.raises(SpecViolation):  # edge set into propositional layer
        typed_dispatch.validate("tafsir_mathur", frozenset({("a", "b")}))
    with pytest.raises(SpecViolation):  # allusive layer refuses a truth verdict
        typed_dispatch.validate("ishari", "⊤")
    with pytest.raises(SpecViolation):  # the historical badi -> AUTOMATA error
        typed_dispatch.dispatch("badi", "AUTOMATA")
    with pytest.raises(SpecViolation):
        typed_dispatch.dispatch("badi", "PROPOSITIONAL")


def test_dispatch_every_layer_has_codenomain():
    from research.cqrf.ml import fatiha_model
    for name, *_ in fatiha_model.LAYERS:
        assert typed_dispatch.codomain_of(name) in set(typed_dispatch.Codomain)


# -------------------------------------------------------------- silence atlas
def test_atlas_flag_precedence_over_unanimous_pos():
    verdicts = [silence_atlas.Local.POS] * 5 + [silence_atlas.Local.FLAG]
    assert silence_atlas.aggregate(verdicts) is silence_atlas.AtlasOutcome.FLAGGED_INCOHERENT


def test_atlas_unmodeled_precedence_and_no_mubah_default():
    verdicts = [silence_atlas.Local.POS, silence_atlas.Local.UNMODELED]
    out = silence_atlas.aggregate(verdicts)
    assert out is silence_atlas.AtlasOutcome.UNMODELED_INCOMPLETE
    assert silence_atlas.deontic_default(silence_atlas.AtlasOutcome.MODEL_SILENT) is None


def test_atlas_cell_evaluation_and_opposition():
    phi = "Wajib(a)"
    assert silence_atlas.evaluate_cell([frozenset({phi})], phi) is silence_atlas.Local.POS
    assert silence_atlas.evaluate_cell([frozenset({"Haram(a)"})], phi) is silence_atlas.Local.NEG
    assert silence_atlas.evaluate_cell(
        [frozenset({phi}), frozenset({"Haram(a)"})], phi) is silence_atlas.Local.INTRA_DISPUTED
    assert silence_atlas.evaluate_cell([frozenset({"other"})], phi) is silence_atlas.Local.SILENT
    assert silence_atlas.evaluate_cell([], phi) is silence_atlas.Local.FLAG
    assert silence_atlas.evaluate_cell([frozenset({"other"})], phi,
                                       unmodeled_support=True) is silence_atlas.Local.UNMODELED


def test_atlas_cross_disputed_and_terminal():
    assert silence_atlas.aggregate(
        [silence_atlas.Local.POS, silence_atlas.Local.NEG]) is silence_atlas.AtlasOutcome.CROSS_DISPUTED
    rep = silence_atlas.atlas_for("Wajib(a)", [silence_atlas.Local.POS])
    assert rep.outcome in silence_atlas.TERMINAL_STATUSES


# --------------------------------------------------------- extraction bounds
def test_bounds_no_sample_no_bound():
    r = extraction_bounds.certify_by_sampling(None, 0, 0)
    assert r.unbounded and r.upper_rate is None


def test_bounds_zero_errors_rule_of_three():
    r = extraction_bounds.certify_by_sampling(None, 100, 0)
    assert r.upper_rate is not None and abs(r.upper_rate - 0.0295) < 0.001
    assert "population count not on file" in r.statement


def test_bounds_monotone_in_errors():
    lo = extraction_bounds.clopper_pearson_upper(1, 200)
    hi = extraction_bounds.clopper_pearson_upper(10, 200)
    assert lo is not None and hi is not None and lo < hi


def test_bounds_required_sample():
    n = extraction_bounds.required_sample_zero_errors(0.01)
    # (1-p)^n <= 0.05 at n, and fails at n-1
    assert (1 - 0.01) ** n <= 0.05 < (1 - 0.01) ** (n - 1)


# ------------------------------------------------- ijma filter / spans / schools
def test_ijma_filter_removes_contradicting_extension():
    exts = [frozenset({"φ", "ψ"}), frozenset({"¬φ", "ψ"})]
    r = ijma_filter.filter_extensions(exts, frozenset({"φ"}), {"φ": "cited locus"})
    assert r.kept == (exts[0],) and r.dropped[0][1] == "φ"
    assert not r.empty_admissibility


def test_ijma_filter_requires_citation_and_flags_empty():
    with pytest.raises(SpecViolation):
        ijma_filter.filter_extensions([frozenset({"¬φ"})], frozenset({"φ"}))
    r = ijma_filter.filter_extensions([frozenset({"¬φ"})], frozenset({"φ"}), {"φ": "x"})
    assert r.empty_admissibility


def test_span_glue_requires_overlap_agreement():
    text = "abcdefghij"
    a = span_certificates.make_certificate(text, span_certificates.Span(0, 6), "frame",
                                           frozenset({"x"}))
    b = span_certificates.make_certificate(text, span_certificates.Span(4, 10), "frame",
                                           frozenset({"y"}))
    g = span_certificates.glue(a, b)
    assert g is not None and g.span == span_certificates.Span(0, 10)
    assert g.extension == frozenset({"x", "y"})
    other = span_certificates.make_certificate("ABCDabcdxx", span_certificates.Span(4, 10),
                                               "frame", frozenset({"y"}))
    assert span_certificates.glue(a, other) is None  # overlap text disagrees


def test_span_disjoint_does_not_glue():
    text = "abcdefghij"
    a = span_certificates.make_certificate(text, span_certificates.Span(0, 3), "f", frozenset())
    b = span_certificates.make_certificate(text, span_certificates.Span(5, 9), "f", frozenset())
    assert span_certificates.glue(a, b) is None


def test_school_quotient_verdicts():
    sp = school_quotient.SchoolSpace()
    sp.add(school_quotient.Fiber("hanafi-1", ("qiyas",), ("shaybani",)))
    sp.add(school_quotient.Fiber("hanafi-2", ("qiyas",), ("hasan",)))
    sp.add(school_quotient.Fiber("shafii-1", ("hadith",), ("buwayti",)))
    assert sp.verdict() is school_quotient.GranularityVerdict.BALANCED
    assert len(sp.quotient()) == 2
    assert sp.verdict(expected_cores=4) is school_quotient.GranularityVerdict.TOO_COARSE
    sp2 = school_quotient.SchoolSpace()
    sp2.add(school_quotient.Fiber("a", ("u1",)))
    sp2.add(school_quotient.Fiber("b", ("u2",)))
    assert sp2.verdict() is school_quotient.GranularityVerdict.TOO_FINE


def test_bounds_validation():
    with pytest.raises(SpecViolation):
        extraction_bounds.certify_by_sampling(10, 20, 0)  # sample > population
    with pytest.raises(SpecViolation):
        extraction_bounds.certify_by_sampling(None, 10, 11)
