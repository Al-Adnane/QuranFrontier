"""Ansari's pointers are model output; the collection's text is the source.

Two failure modes this suite exists to prevent:

  1. Reading a bullet number as a hadith number. "1. **Bukhari 1916**" parsed naively yields
     a pointer to Bukhari 1 for every item in a numbered list.
  2. Accepting a pointer because it looks confident. Ansari printed "Tirmidhi 3119 (Sahih)"
     for 2:187; Tirmidhi 3119 is a narration about unripe dates. The verifier must say so.

The offline tests run from the on-disk editions; the network-dependent test is skipped when
the edition has not been cached, so a bare `pytest` never silently claims verification it
did not perform.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import ansari_live as al
from research.cqrf.core import hadith_ref as hr


# ---- locator extraction ---------------------------------------------------
@pytest.mark.parametrize("text,expected", [
    ("1. **Bukhari 1916** (Sahih): Adi bin Hatim took strings",
     [("Sahih al-Bukhari", "1916", "sahih")]),
    ("**1. Sahih al-Bukhari:**\n- Hadith 2311 - Grade: Sahih (Authentic)\n"
     "- Hadith 5010 - Grade: Sahih",
     [("Sahih al-Bukhari", "2311", "sahih"), ("Sahih al-Bukhari", "5010", "sahih")]),
    ("Bukhari 2311 (Sahih) and Muslim 1091 (Sahih)",
     [("Sahih al-Bukhari", "2311", "sahih"), ("Sahih Muslim", "1091", "sahih")]),
    ("Tirmidhi 3007 (Daif - Weak): protection morning and evening",
     [("Jamiʿ al-Tirmidhi", "3007", "daif")]),
])
def test_extract_locators(text, expected):
    got = [(p["collection"], p["number"], p["grade"]) for p in al.extract_locators(text)]
    assert got == expected


@pytest.mark.parametrize("text", [
    "In 2024, chapter 40 section 3 lists no hadith.",
    "Quran 2:255 is the greatest verse.",          # verse ref, not a hadith locator
    "Bukhari 7000 - content with no grade given",  # half a locator is not a locator
    "**1. Sahih al-Bukhari:**\nfree\ntext\nmore\nmore\nmore\n- Hadith 2311 - Grade: Sahih",
])
def test_no_locator_without_full_evidence(text):
    assert al.extract_locators(text) == []


def test_bullet_number_is_not_a_hadith_number():
    """The list marker must never be read as a hadith number."""
    got = al.extract_locators("1. **Bukhari 1916** (Sahih): x\n2. **Bukhari 1917** (Sahih): y")
    assert [p["number"] for p in got] == ["1916", "1917"]


def test_cross_reference_does_not_steal_the_locator():
    """'Nasa'i 2168: Similar to Tirmidhi 3119' is a Nasa'i hadith, not a Tirmidhi one.

    Found live: the extractor filed it under Tirmidhi because that name appeared in the
    claim text, so a correct Nasa'i hadith was looked up in the wrong book and reported as
    a mismatch.
    """
    got = al.extract_locators("11. **Nasa'i 2168** (Sahih): Similar to Tirmidhi 3119 - x")
    assert got[0]["collection"] == "Sunan al-Nasa'i"
    assert got[0]["number"] == "2168"


# ---- verification against the collection ----------------------------------
def _cached(collection: str) -> bool:
    meta = hr.EDITIONS.get(collection) or {}
    return bool(meta) and hr._cache_path(meta["slug"], "1").exists()


needs_bukhari = pytest.mark.skipif(not _cached("Sahih al-Bukhari"),
                                   reason="Bukhari edition not cached; run the fetch first")

TRUE_POINTERS = [
    ("1915", "Qais bin Sirma fainted while fasting and 2:187 was revealed about him"),
    ("1916", "Adi bin Hatim took black and white strings and the Prophet explained night and day"),
    ("1917", "Sahl bin Sad narrated people tied black and white threads"),
    ("4509", "Adi took a white rope and a black one until they were distinct"),
]
FALSE_POINTERS = [
    ("Sunan Abi Dawud", "2215", "Adi bin Hatim pillow is broad that is night and day"),
    ("Jamiʿ al-Tirmidhi", "3119", "Al-Bara narrated about Qais bin Sirmah and 2:187"),
]


@needs_bukhari
@pytest.mark.parametrize("number,claim", TRUE_POINTERS)
def test_correct_pointer_verifies(number, claim):
    r = hr.verify({"collection": "Sahih al-Bukhari", "number": number, "grade": "sahih",
                   "rawLine": claim})
    assert r["status"] == "verified", (r["status"], r.get("matchScore"), r.get("collectionText"))


@pytest.mark.parametrize("collection,number,claim", FALSE_POINTERS)
def test_misnumbered_pointer_is_rejected(collection, number, claim):
    if not _cached(collection):
        pytest.skip(f"{collection} edition not cached")
    r = hr.verify({"collection": collection, "number": number, "grade": "sahih",
                   "rawLine": claim})
    assert r["status"] == "mismatch", (r["status"], r.get("matchScore"))


@needs_bukhari
def test_missing_number_is_not_found():
    r = hr.verify({"collection": "Sahih al-Bukhari", "number": "999999", "rawLine": "x"})
    assert r["status"] == "not_found"


def test_uncovered_collection_is_unverifiable_not_verified():
    r = hr.verify({"collection": "Musnad Ahmad", "number": "1", "rawLine": "x"})
    assert r["status"] == "unverifiable"


# ---- language --------------------------------------------------------------
def test_scorer_sees_arabic():
    """The scorer was Latin-only, so every Arabic matn scored 0.0 — which read as
    'the hadith is wrong' when the comparison simply could not see the text."""
    claim = "ما خلق الله في السماوات ولا في الأرض أعظم من آية الكرسي"
    matn = "قَالَ مَا خَلَقَ اللَّهُ مِنْ سَمَاءٍ وَلاَ أَرْضٍ أَعْظَمَ مِنْ آيَةِ الْكُرْسِيِّ"
    assert hr.match_score(claim, matn) > 0.6


def test_arabic_claim_needs_no_alignment_step():
    """Arabic first: a claim already in the matn's language is used as-is."""
    p = al.extract_locators("1. **Tirmidhi 3009** (Sahih): قال ما خلق الله من سماء ولا أرض "
                            "أعظم من آية الكرسي")[0]
    assert p["claimIsArabic"] is True
    assert p["claimArabic"].startswith("قال")


def test_english_claim_reports_it_needs_alignment():
    p = al.extract_locators("1. **Bukhari 1916** (Sahih): Adi took threads")[0]
    assert p["claimIsArabic"] is False


# ---- provenance -----------------------------------------------------------
def test_consultation_is_marked_generated_not_retrieved():
    """Whatever Ansari returns, the record must not present it as manuscript text."""
    from research.cqrf.core import ansari as A
    assert "not a manuscript" in A.NOTE
    assert A.SOURCE == "ansari.chat"


def test_per_verse_record_never_enters_level2():
    """Structural, no network: the field exists and is False by construction."""
    import inspect
    src = inspect.getsource(al.per_verse)
    assert '"entersLevel2": False' in src
