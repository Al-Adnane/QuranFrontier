"""Mining the tradition's cross-references and the root concordance.

The central test is precision: the first extractor matched `d:d` and mined bibliographic
volume:page citations (`تاريخ الطبري 8 : 160`). These tests pin the corrected behaviour
so it cannot regress to mining footnotes.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import concordance_roots as cr
from research.cqrf.core import crossrefs as xr

DATA = Path(__file__).resolve().parents[1] / "data"


# --------------------------------------------------------------------------
# extraction precision — the bug that was caught
# --------------------------------------------------------------------------
def test_bare_volume_page_is_rejected():
    """The failure mode: al-Ṭabarī's footnotes look exactly like verse references."""
    assert xr.extract_refs("تاريخ الطبري 8 : 160") == set()
    assert xr.extract_refs("التهذيب 10 : 88-89") == set()
    assert xr.extract_refs("معاني القرآن 1 : 10") == set()


def test_surah_name_anchor_resolves_correctly():
    """`سورة <name>` resolves through our own chapters.json."""
    assert (38, 48) in xr.extract_refs("سورة ص: 48، 49")
    assert (12, 17) in xr.extract_refs("سورة يوسف: 17")
    assert (83, 14) in xr.extract_refs("سورة المطففين: 14")
    # a multi-word name must not be truncated to its first token
    assert 3 in {s for s, _ in xr.extract_refs("سورة آل عمران: 113")}
    # an ayah number beyond the sūrah's verse count is rejected
    assert not any(a > 36 for s, a in xr.extract_refs("سورة المطففين: 99"))


def test_bracketed_form_is_accepted():
    assert (2, 255) in xr.extract_refs("as in (2:255) the Throne verse")
    assert (2, 255) in xr.extract_refs("كما في [2:255]")


# --------------------------------------------------------------------------
# the graph
# --------------------------------------------------------------------------
def test_graph_records_the_works_that_make_each_citation():
    spans = {"ed-a": {"2:1": {"text": "سورة ص: 48"}, "2:2": {"text": "no reference here"}},
             "ed-b": {"2:1": {"text": "(12:17) cited"}}}
    g = xr.build_graph(spans, verse_key="")
    assert "2:1->38:48" in g["edges"]
    assert "2:1->12:17" in g["edges"]
    assert g["edges"]["2:1->38:48"] == ["ed-a"]
    assert "2:2->" not in " ".join(g["edges"])       # no reference, no edge
    assert g["versesWithCitations"] == 1


def test_summary_reports_distance_structure():
    spans = {"e": {f"2:{i}": {"text": f"سورة البقرة: {i+1}"} for i in range(1, 60)}}
    g = xr.build_graph(spans, verse_key="")
    s = xr.summarise(g)
    assert s["edges"] > 0
    assert "adjacent (<=2)" in s["sameSurahDistance"]
    assert s["medianDistance"] is not None


# --------------------------------------------------------------------------
# the root concordance
# --------------------------------------------------------------------------
def test_root_index_is_an_inverted_index():
    morph = {"2": {"2:1": {"roots": ["ا"]}, "2:2": {"roots": ["ب", "ج"]},
                   "2:3": {"roots": []}}}
    ri = cr.build_root_index(morph)
    assert ri["index"]["ب"] == ["2:2"]
    assert ri["versesWithRoots"] == 2
    s = cr.summarise(ri)
    assert s["distinctRoots"] == 3
    assert s["hapaxRoots"] == 3          # each root in exactly one verse


def test_corpus_concordance_is_shipped_and_sane():
    d = json.loads((DATA / "source_mining.json").read_text(encoding="utf-8"))
    r = d["rootConcordance"]["summary"]
    # the Qur'an's distinct-root inventory is usually cited in the 1.6k-1.7k range
    assert 1400 < r["distinctRoots"] < 2000
    assert r["versesWithRoots"] > 6000
    assert 0.1 < r["hapaxShare"] < 0.5
    # and the cross-reference graph is present with its caution
    x = d["crossReferences"]
    assert x["citationInstances"] > 0
    assert "not that the tradition is silent" in x["caution"]
    assert "volume:page" in x["method"] or "volume" in x["method"]
