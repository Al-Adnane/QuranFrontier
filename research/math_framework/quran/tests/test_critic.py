"""Tests for the Pydantic ontology, the Z3-backed critic and the state gate."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from research.math_framework.quran.critic import Critic
from research.math_framework.quran.ontology import (
    Atom,
    Betti,
    Evidence,
    Level,
    Relation,
    Ruling,
    Silence,
    State,
    Status,
)


def _prim(rel=Relation.THEMATIC_LINK, s="covenant", o="obligation", pol=True):
    return Evidence(
        level=Level.L2_EXEGESIS, source_id="L2_tf1", confidence=1.0,
        atoms=[Atom(relation=rel, subject=s, obj=o, polarity=pol)],
        translator="tafsir_v1",
    )


def _aux(rel=Relation.THEMATIC_LINK, s="covenant", o="obligation", pol=True):
    return Evidence(
        level=Level.L18_TOPOLOGICAL_DATA, source_id="L18_loop", confidence=0.88,
        atoms=[Atom(relation=rel, subject=s, obj=o, polarity=pol)],
        translator="betti_v1", translator_hash="sha256:t",
    )


def _state(evidence, queried=True):
    return State(query="q", primary_queried=queried, evidence=evidence)


# ---------------------------------------------------------------------------
# Ontology
# ---------------------------------------------------------------------------
def test_hierarchy_predicates():
    assert Level.L1_TEXTUAL.is_primary and Level.L3_RHETORIC.is_primary
    assert not Level.L4_METRICS.is_primary
    assert Level.L4_METRICS.is_auxiliary and Level.L20_META_TAFSIR.is_auxiliary
    assert not Level.L1_TEXTUAL.is_auxiliary


def test_evidence_payload_xor_atoms():
    with pytest.raises(ValidationError):
        Evidence(level=Level.L18_TOPOLOGICAL_DATA, source_id="x", confidence=0.5,
                 payload=Betti(betti=[1], dimension=0),
                 atoms=[Atom(relation=Relation.THEMATIC_LINK, subject="a", obj="b")])
    with pytest.raises(ValidationError):
        Evidence(level=Level.L1_TEXTUAL, source_id="x", confidence=0.5)


def test_atoms_require_registered_translator():
    with pytest.raises(ValidationError):
        Evidence(level=Level.L18_TOPOLOGICAL_DATA, source_id="x", confidence=0.5,
                 atoms=[Atom(relation=Relation.THEMATIC_LINK, subject="a", obj="b")])


def test_auxiliary_payload_is_inert_without_translator():
    with pytest.raises(ValidationError):
        Evidence(level=Level.L18_TOPOLOGICAL_DATA, source_id="x", confidence=0.5,
                 payload=Betti(betti=[1], dimension=0))
    # with a translator it is admitted as inert structure
    e = Evidence(level=Level.L18_TOPOLOGICAL_DATA, source_id="x", confidence=0.5,
                 payload=Betti(betti=[1], dimension=0), translator="betti_v1")
    assert e.payload is not None


def test_confidence_and_strength_bounds():
    with pytest.raises(ValidationError):
        Evidence(level=Level.L4_METRICS, source_id="x", confidence=1.5,
                 payload=Betti(betti=[1], dimension=0), translator="t")
    with pytest.raises(ValidationError):
        Atom(relation=Relation.EXEMPLIFIES, subject="a", obj="b", strength=2.0)


def test_silence_requires_block_and_forbids_ruling():
    with pytest.raises(ValidationError):
        State(query="q", status=Status.SILENT)
    with pytest.raises(ValidationError):
        State(query="q", status=Status.SILENT,
              silence=Silence(scope="x", queried_primary=[Level.L1_TEXTUAL],
                              prohibition="none"),
              ruling=Ruling(text="t", grounded_by=[Level.L1_TEXTUAL]))
    ok = State(query="q", status=Status.SILENT,
               silence=Silence(scope="x", queried_primary=[Level.L1_TEXTUAL],
                               prohibition="none"))
    assert ok.status is Status.SILENT and ok.ruling is None



# ---------------------------------------------------------------------------
# Critic rules
# ---------------------------------------------------------------------------
def test_r0_empty_evidence():
    c = Critic()
    f = c.evaluate(State(query="q", primary_queried=True))
    assert f.status is Status.REJECTED and f.rule == "R0_empty"


def test_r9_untranslated_auxiliary_payload():
    c = Critic()
    raw = Evidence(level=Level.L18_TOPOLOGICAL_DATA, source_id="raw", confidence=0.5,
                   payload=Betti(betti=[1], dimension=0), translator="betti_v1")
    f = c.evaluate(_state([_prim(), raw]))
    assert f.status is Status.REJECTED and f.rule == "R9_untranslated"


def test_r10_ungrounded_auxiliary():
    """L4-20 standing alone, with L1-L3 never consulted, is rejected."""
    c = Critic()
    f = c.evaluate(_state([_aux()], queried=False))
    assert f.status is Status.REJECTED and f.rule == "R10_ungrounded"


def test_r11_silence_when_primary_consulted_and_empty():
    """L1-L3 consulted but silent => humility verdict, not rejection."""
    c = Critic()
    f = c.evaluate(_state([_aux()], queried=True))
    assert f.status is Status.SILENT and f.rule == "R11_silence"
    # and the schema permits building the humility state
    s = State(query="q", status=Status.SILENT, evidence=[_aux()], primary_queried=True,
              silence=Critic.silence_block(State(query="q")))
    assert s.ruling is None and s.silence is not None


def test_r12_contradiction_detected_by_z3():
    """Primary affirms, auxiliary denies the same atom => provably UNSAT."""
    c = Critic()
    f = c.evaluate(_state([_prim(pol=True), _aux(pol=False)]))
    assert f.status is Status.REJECTED
    assert f.rule == "R12_contradiction"
    assert "thematic_link(covenant, obligation)" in f.reason


def test_r12_absent_when_claims_agree():
    c = Critic()
    f = c.evaluate(_state([_prim(pol=True), _aux(pol=True)]))
    assert f.status is Status.VALIDATED and f.rule == "ok"


def test_different_relations_do_not_contradict():
    c = Critic()
    f = c.evaluate(_state([
        _prim(rel=Relation.THEMATIC_LINK),
        _aux(rel=Relation.EXEMPLIFIES),
    ]))
    assert f.status is Status.VALIDATED


def test_contradiction_is_relation_and_argument_sensitive():
    c = Critic()
    # same relation, different objects -> not a contradiction
    f = c.evaluate(_state([_prim(s="a", o="b", pol=True), _aux(s="a", o="c", pol=False)]))
    assert f.status is Status.VALIDATED


def test_sat_models_hold_under_negated_axiom_shape():
    """Aux denying something the axioms do not assert stays satisfiable."""
    c = Critic()
    f = c.evaluate(_state([_prim(rel=Relation.PRESUPPOSES), _aux(rel=Relation.ABROGATES, pol=False)]))
    assert f.status is Status.VALIDATED


def test_trace_records_every_verdict():
    c = Critic()
    c.evaluate(_state([_prim()]))
    c.evaluate(State(query="q"))
    assert len(c.trace) == 2
    assert {t["rule"] for t in c.trace} == {"ok", "R0_empty"}


def test_critic_never_issues_a_ruling_itself():
    """The gate judges provenance/consistency only; it returns no Ruling."""
    c = Critic()
    f = c.evaluate(_state([_prim(), _aux()]))
    assert not hasattr(f, "ruling")
    assert f.status in (Status.VALIDATED, Status.REJECTED, Status.SILENT)


def test_validated_requires_ruling_and_no_silence():
    with pytest.raises(ValidationError):
        State(query="q", status=Status.VALIDATED)
    with pytest.raises(ValidationError):
        State(query="q", status=Status.VALIDATED,
              silence=Silence(scope="x", queried_primary=[Level.L1_TEXTUAL],
                              prohibition="none"),
              ruling=Ruling(text="t", grounded_by=[Level.L1_TEXTUAL]))
    ok = State(query="q", status=Status.VALIDATED,
               ruling=Ruling(text="t", grounded_by=[Level.L1_TEXTUAL]))
    assert ok.status is Status.VALIDATED and ok.silence is None
