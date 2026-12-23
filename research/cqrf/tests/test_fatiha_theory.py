"""The chapter as a theory: axioms from named mufassirūn, theorems checked by Z3.

The point of these tests is that a `PROVED` verdict must mean something. Two failure modes
are excluded: an axiom that is a tautology (proves nothing while looking formal), and a
theorem asserted without being entailed.
"""
from __future__ import annotations

import pytest

try:
    from research.cqrf.core import fatiha_theory as F
    _Z3_AVAILABLE = True
except ModuleNotFoundError:
    F = None  # type: ignore[assignment]
    _Z3_AVAILABLE = False

requires_z3 = pytest.mark.skipif(not _Z3_AVAILABLE, reason="z3 not installed")


@requires_z3
def test_every_theorem_is_proved():
    r = F.run()
    assert r["proved"] == r["total"], [t for t in r["theorems"] if not t["proved"]]


@requires_z3
def test_every_axiom_names_its_source():
    for aid, ax in F.AXIOMS.items():
        assert ax["source"].strip(), aid


@requires_z3
def test_no_tautological_axiom():
    """A tautology proves nothing while looking formal. Its negation is unsatisfiable,
    so any axiom whose negation is unsat is vacuous and must be removed."""
    from z3 import Solver, Not, unsat, sat
    for aid, ax in F.AXIOMS.items():
        s = Solver()
        s.add(Not(ax["formula"]))
        assert s.check() == sat, f"{aid} is a tautology; it constrains nothing"


@requires_z3
def test_a_theorem_without_its_axiom_is_not_proved():
    """Remove the axiom and the theorem must fail — otherwise it followed from nothing."""
    from z3 import Solver, Not, unsat
    s = Solver()
    s.add(Not(F._THEOREMS[0]["formula"]))       # T1 with no axioms asserted
    assert s.check() != unsat, "T1 must depend on its axiom"


@requires_z3
def test_group_distinctness_is_a_real_consequence():
    r = {t["id"]: t for t in F.run()["theorems"]}
    assert r["T6"]["verdict"] == "PROVED"
    assert len(r["T6"]["axioms"]) == 2, "T6 needs both epistemic axioms"


@requires_z3
def test_the_axiom_set_is_consistent():
    """An inconsistent axiom base would prove every statement and its negation.

    This is the Z3 analogue of the Lean axiom audit: PROVED means nothing if the base has
    no model. Measured 2026-11-20: all eight axioms asserted together give `sat`.
    """
    c = F.consistency()
    assert c["consistent"], c
    assert c["verdict"] == "CONSISTENT"


@requires_z3
def test_run_reports_consistency():
    """The report must carry the consistency verdict, not only the theorem count."""
    r = F.run()
    assert r["consistency"]["consistent"] is True


# ---------------------------------------------------------------------------
# Verification chain tests (fatiha_citations + fatiha_tafsir_corpus)
# ---------------------------------------------------------------------------

_ALL_AXIOM_IDS = [
    "A_RABB", "A_MERCY", "A_DAY", "A_WORSHIP", "A_HELP",
    "A_PATH", "A_KNOWS_W", "A_NOT_KNOWS_S",
]


@requires_z3
def test_every_axiom_has_citation_ids():
    """Every axiom in AXIOMS must declare at least one citation_id."""
    for aid, ax in F.AXIOMS.items():
        assert "citation_ids" in ax, f"{aid} missing citation_ids"
        assert len(ax["citation_ids"]) >= 1, f"{aid} has empty citation_ids"


def test_citation_ids_resolve_in_citations_module():
    """Every declared citation_id must resolve as a key name in fatiha_citations.py."""
    from research.cqrf.core import fatiha_citations as C

    module_names = {
        name for name in dir(C)
        if isinstance(getattr(C, name), C.CitationRef)
    }
    # Hard-coded expected citation names (mirrors AXIOMS citation_ids without z3)
    expected = [
        "A_RABB_primary", "A_RABB_katheer",
        "A_MERCY_primary",
        "A_DAY_primary", "A_DAY_qiraat",
        "A_WORSHIP_primary",
        "A_HELP_primary",
        "A_PATH_primary",
        "A_KNOWS_W_primary", "A_KNOWS_W_katheer",
        "A_NOT_KNOWS_S_primary",
    ]
    for cid in expected:
        assert cid in module_names, (
            f"Expected CitationRef '{cid}' not found in fatiha_citations"
        )


def test_all_8_axioms_verified_or_partial():
    """The verification chain must return at least PARTIAL for every axiom."""
    from research.cqrf.core.fatiha_verification import verify_axiom
    for aid in _ALL_AXIOM_IDS:
        result = verify_axiom(aid)
        assert result.verdict in ("VERIFIED", "PARTIAL"), (
            f"{aid} returned {result.verdict} — expected VERIFIED or PARTIAL"
        )


def test_no_axiom_abstains():
    """No axiom should have zero citations (ABSTAIN verdict)."""
    from research.cqrf.core.fatiha_verification import verify_axiom
    for aid in _ALL_AXIOM_IDS:
        result = verify_axiom(aid)
        assert result.verdict != "ABSTAIN", f"{aid} has no citations"


def test_corpus_covers_all_verses_and_layers():
    """The tafsir corpus must have an entry for every verse × layer cell."""
    from research.cqrf.core.fatiha_tafsir_corpus import CORPUS, VERSES, LAYER_NAMES
    for v in VERSES:
        assert v in CORPUS, f"Verse {v} missing from corpus"
        for l in LAYER_NAMES:
            assert l in CORPUS[v], f"Layer '{l}' missing for verse {v}"


def test_corpus_summary_totals_140():
    """7 verses × 20 layers = 140 cells."""
    from research.cqrf.core.fatiha_tafsir_corpus import corpus_summary
    s = corpus_summary()
    total = sum(s.values())
    assert total == 140, f"Expected 140 cells, got {total}"


def test_corpus_has_no_unexplained_abstains():
    """Every ABSTAIN cell must have a non-empty content explanation."""
    from research.cqrf.core.fatiha_tafsir_corpus import CORPUS, VERSES, LAYER_NAMES, STATUS_ABSTAIN
    for v in VERSES:
        for l in LAYER_NAMES:
            cell = CORPUS[v][l]
            if cell.status == STATUS_ABSTAIN:
                assert cell.content.strip(), (
                    f"Verse {v}, layer '{l}' is ABSTAIN with no explanation"
                )
