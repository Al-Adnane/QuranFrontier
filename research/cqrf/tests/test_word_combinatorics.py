"""Word-combinatorics probes and the scan register.

The algorithm tests use small Latin words because the pure functions are
alphabet-agnostic; the corpus path normalises to Σ₂₈. Values asserted here were
computed and checked by hand first — a test built on a guessed expectation would
bake in the bug it is meant to catch (as one did, for runs).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import open_problems as op
from research.cqrf.core import word_combinatorics as wc

DATA = Path(__file__).resolve().parents[1] / "data"


# --------------------------------------------------------------------------
# squares
# --------------------------------------------------------------------------
@pytest.mark.parametrize("w,expected", [("aaaa", 2), ("abab", 1), ("aabb", 2),
                                        ("aba", 0), ("abcabc", 1), ("ab", 0)])
def test_distinct_squares(w, expected):
    assert wc.distinct_squares(w)["distinctSquares"] == expected


# --------------------------------------------------------------------------
# runs — the case that caught a real bug
# --------------------------------------------------------------------------
@pytest.mark.parametrize("w,expected", [("aaaa", 1), ("aaaaa", 1), ("abab", 1),
                                        ("aabb", 2), ("abcabc", 1), ("aabaa", 2),
                                        ("aba", 0)])
def test_runs_use_minimal_period(w, expected):
    """'aaaa' has ONE run (period 1), not two: a run's period is its smallest.
    The first implementation counted p=1 and p=2 separately and returned 2."""
    assert wc.runs(w)["runs"] == expected


def test_minimal_period():
    assert wc._minimal_period("abab") == 2
    assert wc._minimal_period("aaaa") == 1
    assert wc._minimal_period("abc") == 3


# --------------------------------------------------------------------------
# complexity
# --------------------------------------------------------------------------
def test_factor_complexity():
    assert wc.factor_complexity("abab", 4)["p"] == {1: 2, 2: 2, 3: 2, 4: 1}


def test_palindromic_complexity():
    assert wc.palindromic_complexity("aba")["distinctPalindromes"] == 3   # a, b, aba
    assert wc.palindromic_complexity("aaaa")["distinctPalindromes"] == 4  # a, aa, aaa, aaaa


def test_abelian_squares_counts_parikh_equality():
    # "aba": u='a',v='b' differ; u='b',v='a' differ -> 0.
    # (An earlier version returned 2 here because pi() on a Latin letter normalises to
    # the EMPTY vector, so every Latin pair compared equal. The local counter fixes it.)
    assert wc.abelian_squares("aba")["abelianSquares"] == 0
    assert wc.abelian_squares("aaaa")["abelianSquares"] == 4
    # abelian, not literal: "abab" -> u=ab, v=ab
    assert wc.abelian_squares("abab")["abelianSquares"] == 1


def test_max_exponent():
    assert wc.max_exponent("aaaa") == 4.0
    assert wc.max_exponent("abab") == 2.0
    assert wc.max_exponent("aba") == 1.0


# --------------------------------------------------------------------------
# corpus measurement
# --------------------------------------------------------------------------
def test_measure_on_a_sample_reports_consistency_not_proof():
    texts = ["بسم الله الرحمن الرحيم", "الحمد لله رب العالمين", "مالك يوم الدين"]
    r = wc.measure(texts)
    assert r["wordsMeasured"] == 3
    assert r["squareConjecture"]["violations"] == 0
    assert r["runsConjecture"]["testableHere"] is False   # 28-letter alphabet
    assert "not proof" in r["disclaimer"] or "not proof" in r["disclaimer"].lower() \
        or "consistency" in r["disclaimer"].lower()


# --------------------------------------------------------------------------
# the scan register
# --------------------------------------------------------------------------
def test_scan_entries_are_classified_and_honest():
    s = op.scan_summary()
    assert s["problemsApproximatelyScanned"] > 1000
    assert len(s["sources"]) == 4
    for e in op.SCAN_ENTRIES:
        assert e["contact"] in op.CONTACT_LEVELS, e["problem"]
        assert e["source"] in {x["id"] for x in op.SCAN_SOURCES}
        assert e["ourObject"] and e["field"]
    # most contact is in combinatorics on words, and the no-contact cases are explicit
    assert s["byContact"].get("no contact", 0) >= 3
    assert any(e["source"] == "words" and e["contact"] == "test" for e in op.SCAN_ENTRIES)
    assert "NO contact" in s["note"] or "no contact" in s["note"]
    # a probe named in an entry must exist
    for e in op.SCAN_ENTRIES:
        if e["probe"]:
            mod, _, fn = e["probe"].partition(".")
            assert hasattr(__import__(f"research.cqrf.core.{mod}", fromlist=[fn]), fn), e["probe"]


def test_shipped_report_carries_the_scan():
    p = DATA / "open_problems.json"
    if not p.exists():
        pytest.skip("run `python3 -m cqrf.tools.open_problems_report` first")
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["scan"]["entriesWithContact"] == len(op.SCAN_ENTRIES)
    assert "wordCombinatorics" in d
    assert d["wordCombinatorics"]["wordsMeasured"] > 0
