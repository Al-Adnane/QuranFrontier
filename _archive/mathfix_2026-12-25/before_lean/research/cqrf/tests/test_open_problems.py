"""Open-problem probes: each must actually be able to return 'no', and must not
overclaim. Most of the Wikipedia list has no contact with this framework, and the
module is supposed to say so."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import open_problems as op

DATA = Path(__file__).resolve().parents[1] / "data"


# --------------------------------------------------------------------------
# honesty of the catalogue itself
# --------------------------------------------------------------------------
def test_contact_levels_are_declared_and_honest():
    assert set(op.CONTACT_LEVELS) == {"instance", "test", "analogy", "no contact"}
    for p in op.PROBLEMS:
        assert p["contact"] in op.CONTACT_LEVELS, p["id"]
        assert p["open_problem"] and p["our_object"] and p["note"], p["id"]
    # the vocabulary-overlap case is explicitly marked as NO contact, not borrowed
    op6 = next(p for p in op.PROBLEMS if p["id"] == "OP6")
    assert op6["contact"] == "no contact"
    assert "claim nothing" in op6["note"] or "no contact" in op6["note"].lower()


def test_no_contact_list_is_populated():
    assert len(op.NO_CONTACT) >= 8
    assert any("Riemann" in s for s in op.NO_CONTACT)
    assert any("P vs NP" in s for s in op.NO_CONTACT)


# --------------------------------------------------------------------------
# OP1 — reconstruction
# --------------------------------------------------------------------------
def test_reconstruction_deck_determines_word_for_n_at_least_2():
    for w in ("ابجد", "هدى", "بسمالله"):
        assert op.reconstruction_deck(w, 2)["determinesWord"] is True
        assert op.reconstruction_deck(w, 3)["determinesWord"] is True
    assert op.reconstruction_deck("ابجد", 1)["determinesWord"] is False


# --------------------------------------------------------------------------
# OP2 — Sidon (must be able to answer both ways)
# --------------------------------------------------------------------------
def test_sidon_detects_both_cases():
    # a genuine Sidon set in one dimension: {1,2,4,8} -> sums distinct
    sidon = [[1], [2], [4], [8]]
    assert op.additive_structure(sidon)["isSidon"] is True
    # a non-Sidon set: 1+4 = 2+3
    nonstd = [[1], [2], [3], [4]]
    r = op.additive_structure(nonstd)
    assert r["isSidon"] is False and r["collidingSums"] >= 1


# --------------------------------------------------------------------------
# OP3 — sunflowers (constructed to be found, and constructed to be absent)
# --------------------------------------------------------------------------
def test_sunflower_scan_finds_a_planted_sunflower():
    # core {a}, petals {b},{c},{d} — pairwise disjoint
    sets = [frozenset("ab"), frozenset("ac"), frozenset("ad"), frozenset("xy")]
    r = op.sunflower_scan(sets, max_core=1)
    assert r["sunflowersFound"] >= 1
    assert any(s["core"] == ["a"] for s in r["examples"])


def test_sunflower_scan_reports_absence_honestly():
    # three sets with pairwise intersections but no common core -> no 1-core sunflower
    sets = [frozenset("ab"), frozenset("bc"), frozenset("ca")]
    assert op.sunflower_scan(sets, max_core=1)["sunflowersFound"] == 0


def test_sunflower_scan_declares_its_core_scope():
    """A core of size 2 must NOT be reported when max_core=1 — the scan must not
    claim coverage it does not have."""
    core2 = [frozenset("abc"), frozenset("abd"), frozenset("abe")]   # core {a,b}
    assert op.sunflower_scan(core2, max_core=1)["sunflowersFound"] == 0
    assert op.sunflower_scan(core2, max_core=1)["maxCore"] == 1


# --------------------------------------------------------------------------
# OP4 — Frankl (must refuse rather than guess)
# --------------------------------------------------------------------------
def test_frankl_refuses_an_intractable_closure():
    big = [frozenset({i, j}) for i in range(12) for j in range(i + 1, 12)]
    r = op.frankl_union_closure(big, cap=50)
    assert r["computed"] is False
    assert "cap" in r["reason"] or "exceeds" in r["reason"]
    assert "cannot be tested" in r["note"]


def test_frankl_holds_on_a_tiny_valid_family():
    fam = [frozenset("a"), frozenset("ab"), frozenset("abc"), frozenset("ab")]
    r = op.frankl_union_closure(fam, cap=1000)
    assert r["computed"] is True
    assert r["franklHolds"] is True          # 'a' appears in all of them


# --------------------------------------------------------------------------
# OP5 — Brouwer: the check must be able to FAIL
# --------------------------------------------------------------------------
def test_brouwer_bound_check_can_fail():
    """A check that cannot say no is a rubber stamp."""
    assert op.brouwer_violates([100.0], m=1) is True          # 100 > 1 + 1
    assert op.brouwer_violates([2.0, 2.0, 0.0], m=3) is False  # K3: within bounds


def test_brouwer_check_runs_on_real_graphs():
    texts = ["بسم الله الرحمن الرحيم", "الحمد لله رب العالمين"]
    r = op.brouwer_check(texts)
    assert r["graphsChecked"] == 2
    assert r["violations"] == 0
    assert all(isinstance(p["violates"], bool) for p in r["perSurah"])


# --------------------------------------------------------------------------
# the shipped report
# --------------------------------------------------------------------------
def test_shipped_report_is_present_and_scoped():
    p = DATA / "open_problems.json"
    if not p.exists():
        pytest.skip("run `python3 -m cqrf.tools.open_problems_report` first")
    d = json.loads(p.read_text(encoding="utf-8"))
    assert "cannot settle" in d["scope"] or "Probes only" in d["scope"]
    assert d["OP2_additive"]["isSidon"] is False
    assert d["OP5_brouwer"]["graphsChecked"] > 0
    # whatever the numbers, the honest refusals must be recorded
    if d["OP4_frankl"].get("computed") is False:
        assert d["OP4_frankl"].get("reason")
