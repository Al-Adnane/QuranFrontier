"""Wujūh keyed by lemma, from Yaḥyā b. Sallām's *al-Taṣārīf* (Turath 11783).

Three OCR attempts to key the wujūh family by word all failed — the chapter heading went
stale, the record id carried no word, a gloss regex captured numerals. This source is clean
text with the science's own structure, and these tests pin it.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import layers as L
from research.cqrf.core import wujuh_tasreef as WT
from research.cqrf.tests._gates import requires_corpus


def test_the_edition_is_cached_or_fetchable():
    assert WT.CACHE.exists() or pytest.skip("Turath edition not cached")


def test_build_parses_sections_and_faces():
    doc = WT.build(write=False)
    assert doc["sections"] > 20
    assert doc["faces"] > 100
    assert doc["faces"] >= doc["sections"], "each section carries at least one face"


def test_every_face_carries_its_locator():
    doc = WT.build(write=False)
    faces = [f for v in doc["lemmas"].values() for f in v["faces"]]
    assert all(f["locator"] for f in faces)


def test_glosses_are_present_for_most_faces():
    doc = WT.build(write=False)
    faces = [f for v in doc["lemmas"].values() for f in v["faces"]]
    with_gloss = sum(1 for f in faces if f.get("gloss"))
    assert with_gloss / len(faces) > 0.5, f"{with_gloss}/{len(faces)}"


def test_sections_that_under_parse_are_reported():
    """A section states its own total («على أحد عشر وجها»); if we parse fewer, say so."""
    doc = WT.build(write=False)
    assert isinstance(doc["shortSections"], list)


def test_lemma_lookup_is_keyed_by_word_not_verse():
    idx = L._wujuh_lemma_index()
    assert idx, "lexicon must load"
    key = next(iter(idx))
    assert "faces" in idx[key] and idx[key]["faces"]


@requires_corpus
def test_verse_reports_words_looked_up():
    c = L.verse(1, 4, include_text=False)["3_disciplines"]["citedSciences"]["wujuhLemma"]
    assert c["wordsLooked"] == 3          # مالك، يوم، الدين
    assert "which sense applies HERE is a tafsir question" in c["note"]
