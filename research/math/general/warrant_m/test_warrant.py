"""WARRANT-M: the status lattice and the composition law."""
from __future__ import annotations

import pytest

from .warrant import Composition, GapCertificate, Lemma, Status, compose


def L(id, status, **kw):
    defaults = dict(statement=f"stmt({id})", proof=f"proof({id})")
    defaults.update(kw)
    return Lemma(id=id, status=status, **defaults)


# ---- the lattice ---------------------------------------------------------
def test_join_is_the_weakest_link():
    assert Status.join([Status.KERNEL_VERIFIED, Status.KERNEL_VERIFIED]) is Status.KERNEL_VERIFIED
    assert Status.join([Status.KERNEL_VERIFIED, Status.NUMERICAL_EVIDENCE_ONLY]) \
        is Status.NUMERICAL_EVIDENCE_ONLY
    assert Status.join([]) is Status.KERNEL_VERIFIED


def test_numerical_evidence_sits_below_every_proof_status():
    for s in (Status.VERIFIED_COMPUTATION, Status.CONDITIONAL_ON_NAMED_HYPOTHESES,
              Status.KERNEL_VERIFIED):
        assert Status.NUMERICAL_EVIDENCE_ONLY < s


# ---- composition ---------------------------------------------------------
def test_kernel_lemmas_compose_to_kernel_verified():
    lems = {"a": L("a", Status.KERNEL_VERIFIED),
            "b": L("b", Status.KERNEL_VERIFIED, deps=("a",))}
    r = compose("theorem", ["b"], lems, target_axioms={"ZFC"}, environment_domains={"Real"})
    assert r.status is Status.KERNEL_VERIFIED
    assert r.gaps.is_empty()


def test_numerical_dependency_is_never_promoted():
    lems = {"aim": L("aim", Status.KERNEL_VERIFIED),
            "num": L("num", Status.NUMERICAL_EVIDENCE_ONLY, proof=None, computation="run42")}
    r = compose("theorem", ["aim", "num"], lems)
    assert r.status is Status.NUMERICAL_EVIDENCE_ONLY
    assert any("numerical" in d for d in r.gaps.downgraded_by)


def test_cycle_makes_the_composition_open():
    lems = {"a": L("a", Status.KERNEL_VERIFIED, deps=("b",)),
            "b": L("b", Status.KERNEL_VERIFIED, deps=("a",))}
    r = compose("theorem", ["a"], lems)
    assert r.status is Status.OPEN
    assert set(r.gaps.circular_dependencies) == {"a", "b"}


def test_extra_axiom_is_reported_not_imported():
    lems = {"ch_lemma": L("ch_lemma", Status.KERNEL_VERIFIED, axiom_pack=frozenset({"ZFC", "CH"}))}
    r = compose("theorem", ["ch_lemma"], lems, target_axioms={"ZFC"})
    assert r.status is Status.CONDITIONAL_ON_NAMED_HYPOTHESES
    assert r.gaps.extra_axioms_required == ["ch_lemma:CH"]


def test_unmatched_domain_is_reported():
    lems = {"m": L("m", Status.KERNEL_VERIFIED, domains=frozenset({"Measure"}))}
    r = compose("theorem", ["m"], lems, environment_domains={"Real"})
    assert r.gaps.unmatched_domains == ["m:Measure"]
    assert r.status is Status.CONDITIONAL_ON_NAMED_HYPOTHESES


def test_missing_proof_is_a_gap():
    lems = {"p": L("p", Status.KERNEL_VERIFIED, proof=None)}
    r = compose("theorem", ["p"], lems)
    assert r.status is Status.OPEN
    assert r.gaps.missing_proofs == ["p"]


def test_missing_lemma_is_a_gap():
    r = compose("theorem", ["ghost"], {})
    assert r.status is Status.OPEN
    assert r.gaps.missing_lemmas == ["ghost"]


def test_native_decide_caps_at_verified_computation():
    lems = {"n": L("n", Status.KERNEL_VERIFIED, uses_native_decide=True)}
    r = compose("theorem", ["n"], lems)
    assert r.status is Status.VERIFIED_COMPUTATION
    assert any("native_decide" in d for d in r.gaps.downgraded_by)


def test_no_computation_certificate_blocks_a_computed_claim():
    lems = {"c": L("c", Status.VERIFIED_COMPUTATION, proof=None, computation=None)}
    r = compose("theorem", ["c"], lems)
    assert r.gaps.unverified_computations == ["c"]


def test_target_cannot_claim_more_than_it_composes_to():
    lems = {"h": L("h", Status.HEURISTIC, proof=None)}
    r = compose("theorem", ["h"], lems, target_status=Status.KERNEL_VERIFIED)
    assert r.status is Status.HEURISTIC


def test_gap_certificate_serialises_with_its_status():
    r = compose("theorem", ["ghost"], {})
    d = r.gaps.to_dict(r.status)
    assert d["target"] == "theorem" and d["status"] == "OPEN"
    assert d["missing_lemmas"] == ["ghost"]
