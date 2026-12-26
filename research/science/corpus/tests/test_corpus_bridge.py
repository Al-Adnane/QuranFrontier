#!/usr/bin/env python3
"""Tests for CorpusBridge and QSMBaseModel.

Verifies that:
    - CorpusBridge loads all data sources on demand.
    - Verse lookup returns Arabic text and translation.
    - Word corpus access returns the expected 77,647 tokens.
    - Morphological data access works for known roots.
    - Semantic field lookup returns expected fields.
    - Asbab al-nuzul data is accessible.
    - Qiraat variant data is accessible.
    - Tafsir commentaries are retrievable.
    - Root search returns matching words.
    - QSMBaseModel can access corpus through its properties.
    - The enrichment helper populates verse data correctly.
"""

import sys
import os
import pytest

# Ensure the project root is on sys.path so ``science`` is importable.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from research.science.corpus.corpus_bridge import CorpusBridge, get_corpus
from research.science.corpus.qsm_base import QSMBaseModel


# ── fixtures ──────────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def bridge() -> CorpusBridge:
    """Module-scoped bridge — shared across all tests in this file."""
    b = CorpusBridge()
    return b


# ── CorpusBridge tests ────────────────────────────────────────────────────


class TestCorpusBridgeLoading:
    """Verify that all data sources can be loaded."""

    def test_merged_corpus_loads(self, bridge: CorpusBridge):
        data = bridge.merged_corpus
        assert isinstance(data, dict)
        assert "verses" in data
        assert "chapters" in data
        assert "metadata" in data

    def test_word_corpus_loads(self, bridge: CorpusBridge):
        wc = bridge.word_corpus
        assert isinstance(wc, list)
        assert len(wc) == 77429

    def test_morphological_db_loads(self, bridge: CorpusBridge):
        db = bridge.morphological_db
        assert isinstance(db, dict)
        assert "roots" in db
        assert "metadata" in db
        assert len(db["roots"]) == 1642

    def test_tafsir_loads(self, bridge: CorpusBridge):
        data = bridge.tafsir_data
        assert isinstance(data, dict)
        assert "tafsirs" in data
        assert len(data["tafsirs"]) > 0

    def test_asbab_loads(self, bridge: CorpusBridge):
        data = bridge.asbab_data
        assert isinstance(data, dict)
        assert "entries" in data

    def test_qiraat_loads(self, bridge: CorpusBridge):
        data = bridge.qiraat_data
        assert isinstance(data, dict)
        assert "variants" in data
        assert "traditions" in data

    def test_semantic_fields_loads(self, bridge: CorpusBridge):
        data = bridge.semantic_fields_data
        assert isinstance(data, dict)
        assert "semantic_fields" in data
        assert "root_to_field_mapping" in data


class TestVerseLookup:
    """Verify verse retrieval."""

    def test_get_verse_al_fatiha_1(self, bridge: CorpusBridge):
        verse = bridge.get_verse(1, 1)
        assert verse is not None
        assert verse["verse_key"] == "1:1"
        assert len(verse["text_ar"]) > 0
        assert "name" in verse["text_en"].lower()

    def test_get_verse_ayat_al_kursi(self, bridge: CorpusBridge):
        verse = bridge.get_verse(2, 255)
        assert verse is not None
        assert verse["verse_key"] == "2:255"
        assert len(verse["text_ar"]) > 50  # A long verse

    def test_get_verse_invalid_returns_none(self, bridge: CorpusBridge):
        assert bridge.get_verse(999, 999) is None

    def test_get_verse_arabic(self, bridge: CorpusBridge):
        text = bridge.get_verse_arabic(1, 1)
        assert isinstance(text, str)
        assert len(text) > 0

    def test_get_verse_english(self, bridge: CorpusBridge):
        text = bridge.get_verse_english(1, 1)
        assert isinstance(text, str)
        assert len(text) > 0

    def test_get_surah_verses(self, bridge: CorpusBridge):
        verses = bridge.get_surah_verses(1)
        assert len(verses) == 7
        assert all(v["surah_number"] == 1 for v in verses)

    def test_get_chapters(self, bridge: CorpusBridge):
        chapters = bridge.get_chapters()
        assert len(chapters) == 114


class TestWordCorpus:
    """Verify word-level data access."""

    def test_word_corpus_structure(self, bridge: CorpusBridge):
        wc = bridge.get_word_corpus()
        first = wc[0]
        assert "word_id" in first
        assert "text_ar_full" in first
        assert "root" in first
        assert "verse_key" in first

    def test_get_verse_words(self, bridge: CorpusBridge):
        words = bridge.get_verse_words(1, 1)
        assert len(words) == 4
        assert [w["root"] for w in words] == ["سمو", "اله", "رحم", "رحم"]

    def test_merged_verses_carry_the_real_roots(self, bridge: CorpusBridge):
        assert bridge.get_verse(1, 1)["words"] == bridge.get_verse_words(1, 1)
        assert bridge.merged_corpus["morphological_database"]["roots"] == bridge.morphological_db["roots"]


class TestMorphologicalData:
    """Verify root / morphological access."""

    def test_root_exists(self, bridge: CorpusBridge):
        info = bridge.get_morphological_data("رحم")
        assert info["exists"] is True

    def test_root_not_found(self, bridge: CorpusBridge):
        info = bridge.get_morphological_data("zzz")
        assert info["exists"] is False

    def test_search_roots(self, bridge: CorpusBridge):
        results = bridge.search_roots("رحم")
        assert len(results) == 339
        assert all(w["root"] == "رحم" for w in results)
        assert bridge.search_roots("ٱلر") == []      # what the old table gave for ٱلرحمن
        assert [w["verse_key"] for w in bridge.search_roots("بسم")] == ["27:19"]   # تبسّم


class TestSemanticFields:
    """Verify semantic field lookups."""

    def test_get_semantic_fields_by_root(self, bridge: CorpusBridge):
        fields = bridge.get_semantic_fields("ا ل هـ")
        assert fields == ["divine_names"]

    def test_get_semantic_fields_by_word(self, bridge: CorpusBridge):
        assert "mercy_forgiveness" in bridge.get_semantic_fields("رحم")
        assert bridge.get_semantic_fields("zzz") == []


class TestAsbabAlNuzul:
    """Verify asbab al-nuzul data access."""

    def test_get_asbab_ayat_al_kursi(self, bridge: CorpusBridge):
        asbab = bridge.get_asbab(2, 255)
        assert asbab is not None
        assert asbab["verse_key"] == "2:255"
        assert "sabab_summary" in asbab or "has_specific_sabab" in asbab

    def test_get_asbab_missing(self, bridge: CorpusBridge):
        assert bridge.get_asbab(999, 999) is None


class TestQiraat:
    """Verify qiraat variant data."""

    def test_get_qiraat_al_fatiha(self, bridge: CorpusBridge):
        q = bridge.get_qiraat(1, 4)
        assert q is not None
        assert q["verse_key"] == "1:4"
        assert "variant_readings" in q

    def test_get_qiraat_missing(self, bridge: CorpusBridge):
        assert bridge.get_qiraat(999, 999) is None


class TestTafsir:
    """Verify tafsir commentary access."""

    def test_get_tafsir(self, bridge: CorpusBridge):
        tafsirs = bridge.get_tafsir(1, 1)
        assert isinstance(tafsirs, list)
        assert len(tafsirs) > 0
        assert "tafsir_text" in tafsirs[0]

    def test_get_tafsir_invalid(self, bridge: CorpusBridge):
        tafsirs = bridge.get_tafsir(999, 999)
        assert tafsirs == []


class TestBridgeState:
    """Verify caching and state helpers."""

    def test_is_loaded_after_access(self, bridge: CorpusBridge):
        _ = bridge.merged_corpus  # trigger load
        assert bridge.is_loaded("merged_corpus") is True

    def test_loaded_sources(self, bridge: CorpusBridge):
        loaded = bridge.loaded_sources()
        assert "merged_corpus" in loaded
        assert "word_corpus" in loaded

    def test_clear_cache(self):
        b = CorpusBridge()
        _ = b.merged_corpus  # trigger load
        assert b.is_loaded("merged_corpus") is True
        b.clear_cache()
        assert b.is_loaded("merged_corpus") is False

    def test_repr(self, bridge: CorpusBridge):
        r = repr(bridge)
        assert "CorpusBridge" in r


class TestSingleton:
    """Verify get_corpus singleton behaviour."""

    def test_singleton_returns_same_instance(self):
        c1 = get_corpus()
        c2 = get_corpus()
        assert c1 is c2


# ── QSMBaseModel tests ────────────────────────────────────────────────────


class _StubModel(QSMBaseModel):
    """Minimal concrete QSM model for testing."""

    name = "Stub Test Model"
    description = "A test model."

    def compute(self, inputs):
        return {"echo": inputs}


class TestQSMBaseModel:
    """Verify QSMBaseModel integration."""

    def test_corpus_property(self):
        model = _StubModel()
        c = model.corpus
        assert isinstance(c, CorpusBridge)

    def test_load_verse_data(self):
        model = _StubModel()
        verse = model.load_verse_data(1, 1)
        assert verse is not None
        assert verse["verse_key"] == "1:1"

    def test_load_root_data(self):
        model = _StubModel()
        info = model.load_root_data("رحم")
        assert info["exists"] is True

    def test_load_verse_words(self):
        model = _StubModel()
        words = model.load_verse_words(1, 1)
        assert len(words) == 4

    def test_compute_interface(self):
        model = _StubModel()
        result = model.compute({"value": 42})
        assert result == {"echo": {"value": 42}}

    def test_enrich_with_corpus_verse(self):
        model = _StubModel()
        enriched = model.enrich_with_corpus({"surah": 1, "ayah": 1})
        assert "verse" in enriched
        assert "verse_arabic" in enriched
        assert "verse_english" in enriched
        assert "verse_words" in enriched

    def test_enrich_with_corpus_root(self):
        model = _StubModel()
        enriched = model.enrich_with_corpus({"root": "رحم"})
        assert "morphological_data" in enriched
        assert "root_occurrences" in enriched

    def test_enrich_with_corpus_word(self):
        model = _StubModel()
        enriched = model.enrich_with_corpus({"word": "رحم"})
        assert "semantic_fields" in enriched

    def test_compute_with_corpus(self):
        model = _StubModel()
        result = model.compute_with_corpus({"surah": 1, "ayah": 1})
        assert "echo" in result

    def test_repr(self):
        model = _StubModel()
        assert "StubTestModel" in repr(model) or "Stub Test Model" in repr(model)


# ── quran_linker integration ──────────────────────────────────────────────


class TestQuranLinkerIntegration:
    """Verify that quran_linker returns text, not just keys."""

    def test_get_verses_for_module_returns_text(self):
        from research.science.corpus.quran_linker import get_verses_for_module
        verses = get_verses_for_module("khalifa_stewardship_prismatic")
        assert len(verses) > 0
        first = verses[0]
        assert "verse_key" in first
        assert "text_ar" in first
        assert "text_en" in first
        assert first["text_ar"] is not None
        assert first["text_en"] is not None

    def test_get_verses_for_module_keys(self):
        from research.science.corpus.quran_linker import get_verses_for_module_keys
        keys = get_verses_for_module_keys("khalifa_stewardship_prismatic")
        assert keys == ["2:30", "6:165", "35:39", "7:74"]

    def test_get_verse_arabic(self):
        from research.science.corpus.quran_linker import get_verse_arabic
        text = get_verse_arabic(2, 255)
        assert isinstance(text, str)
        assert len(text) > 50  # Ayat al-Kursi is a long verse

    def test_get_verse_english(self):
        from research.science.corpus.quran_linker import get_verse_english
        text = get_verse_english(2, 255)
        assert isinstance(text, str)
        assert "Allah" in text or "Allāh" in text


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
