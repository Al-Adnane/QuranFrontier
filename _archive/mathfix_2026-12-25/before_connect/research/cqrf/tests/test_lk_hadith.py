"""Reconcile LK Bukhari against the reference edition — and prove the reconciliation can fail.

The finding these tests pin: comparing by hadith number makes 30% of pairs look wrong, while
matching by text shows 99.4% agreement. The mismatch is numbering drift between editions, not
disagreement about the matn. A reconciliation that could not tell those apart would be useless.
"""
from __future__ import annotations

import json

import pytest

from research.cqrf.core import lk_hadith as L

pytestmark = pytest.mark.skipif(
    not (L.LK_DIR.exists() and L.REFERENCE.exists()),
    reason="LK Bukhari or the Arabic reference edition is not present",
)


@pytest.fixture(scope="module")
def doc():
    return L.build()


# ---- normalisation -----------------------------------------------------------
def test_diacritics_and_tatweel_are_removed():
    assert L.normalize_arabic("حَدَّثَنَا") == "حدثنا"
    assert L.normalize_arabic("عَبْـدُ") == "عبد"


def test_alef_and_ya_forms_unify():
    assert L.normalize_arabic("أحمد إبراهيم آدم") == "احمد ابراهيم ادم"
    assert L.normalize_arabic("مصلى") == "مصلي"


def test_punctuation_and_spacing_collapse():
    assert L.normalize_arabic("قال: «نعم»  ، ثم") == "قال نعم ثم"


# ---- source shape ------------------------------------------------------------
def test_counts_match_the_measured_source(doc):
    lk = doc["source"]["lk"]
    assert lk["files"] == 97
    assert lk["rowsRead"] == 7345
    assert lk["uniqueNumbers"] == 7196
    assert lk["rowsWithoutNumber"] == 129
    assert lk["duplicateRows"] == 20


def test_every_numbered_row_has_a_matn_and_an_isnad(doc):
    assert doc["quality"]["rowsWithoutMatn"] == 0
    assert doc["quality"]["rowsWithoutIsnad"] == 0


# ---- the finding -------------------------------------------------------------
def test_same_number_comparison_understates_agreement(doc):
    m = doc["matnAgreement"]
    assert m["sameNumberBelow70"] > 2000, "the naive join should look bad"
    assert m["bestMatchAtLeast90"] >= 7000, "the text join should look good"
    assert m["bestMatchAtLeast90"] > m["sameNumberAtLeast90"]
    assert m["bestMatchMedianContainment"] >= 0.99


def test_numbering_drift_is_visible_in_the_offsets(doc):
    offsets = doc["matnAgreement"]["numberingOffsetTop"]
    assert offsets["0"] > 4000, "most hadiths keep their number"
    assert len(offsets) > 1, "but a substantial block does not"


def test_the_known_offset_case(doc):
    """LK's 400 is the reference's 401 — measured, not assumed."""
    lk = L.load_lk()
    for k in ("__duplicates__", "__files__", "__total__", "__unnumbered__"):
        lk.pop(k)
    ref = L.load_reference()
    post = L._index(ref)
    ref_tokens = {n: L._tokens(t) for n, t in ref.items()}
    score, matched = L.best_match(lk[400]["arabic_matn"], post, ref_tokens)
    assert matched == 401, (matched, score)
    assert score >= 0.9


def test_a_genuinely_different_narration_is_not_forced_to_match():
    """If a matn is absent, the best score must be low — the metric cannot be a rubber stamp."""
    absent = "هذا نص لا يوجد في البخاري البته ولا يشبه حديثا فيه"
    ref = L.load_reference()
    score, _ = L.best_match(absent, L._index(ref), {n: L._tokens(t) for n, t in ref.items()})
    assert score < 0.3


# ---- gaps and scope ----------------------------------------------------------
def test_gaps_are_reported_on_both_sides(doc):
    assert doc["overlap"]["lkOnly"] > 0
    assert doc["overlap"]["referenceOnly"] > 300
    assert doc["overlap"]["intersection"] == 7164


def test_the_receipt_refuses_to_claim_independence(doc):
    text = doc["doesNotEstablish"].lower()
    assert "sunnah.com" in text and "print" in text
    assert "authentic" in text or "authenticity" in text


def test_digest_is_deterministic():
    assert L.build()["digest"] == L.build()["digest"]


def test_receipt_on_disk_is_current():
    if not L.OUT.exists():
        pytest.skip("receipt not written; run --write")
    r = L.check()
    assert r["ok"], r
