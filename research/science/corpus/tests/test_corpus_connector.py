#!/usr/bin/env python3
"""Comprehensive tests for CorpusConnector — verifies real corpus data access.

Run with:  python3 -m pytest science/test_corpus_connector.py -v
"""
import os
import json
import pytest

from research.science.corpus.corpus_connector import CorpusConnector

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def cc():
    """Module-scoped CorpusConnector using the real corpus directory."""
    return CorpusConnector()


@pytest.fixture(scope="module")
def empty_cc(tmp_path_factory):
    """CorpusConnector pointed at an empty directory — tests graceful fallback."""
    empty_dir = str(tmp_path_factory.mktemp("empty_corpus"))
    return CorpusConnector(corpus_dir=empty_dir)


# ===========================================================================
# 1. get_verse
# ===========================================================================

class TestGetVerse:
    def test_fatiha_first_verse(self, cc):
        v = cc.get_verse(1, 1)
        assert v, "Verse 1:1 should exist"
        assert v["surah_number"] == 1
        assert v["ayah_number"] == 1
        assert "بِسْمِ" in v.get("text_ar", "")

    def test_fatiha_last_verse(self, cc):
        v = cc.get_verse(1, 7)
        assert v, "Verse 1:7 should exist"
        assert v["ayah_number"] == 7

    def test_verse_has_english(self, cc):
        v = cc.get_verse(1, 1)
        assert "text_en" in v
        assert len(v["text_en"]) > 0

    def test_nonexistent_verse_returns_empty(self, cc):
        v = cc.get_verse(999, 999)
        assert v == {}

    def test_verse_21_30_exists(self, cc):
        """Verse 21:30 (Big Bang ratq-fatq) must be present."""
        v = cc.get_verse(21, 30)
        assert v, "Verse 21:30 must exist"
        assert v["surah_number"] == 21

    def test_empty_corpus_returns_empty(self, empty_cc):
        assert empty_cc.get_verse(1, 1) == {}


# ===========================================================================
# 2. get_root_derivations
# ===========================================================================

class TestGetRootDerivations:
    def test_root_khlq_has_derivations(self, cc):
        derivs = cc.get_root_derivations("خلق")
        assert len(derivs) > 0, "Root خلق must have derivations"

    def test_root_khlq_entries_have_verse_keys(self, cc):
        derivs = cc.get_root_derivations("خلق")
        for d in derivs[:5]:
            assert "verse_key" in d
            assert "word_class" in d

    def test_nonexistent_root_returns_empty(self, cc):
        assert cc.get_root_derivations("zzz_nonexistent") == []

    def test_root_derivation_count_khlq(self, cc):
        """The root خلق should have a substantial number of derivations."""
        derivs = cc.get_root_derivations("خلق")
        assert len(derivs) == 261
        assert cc.get_root_derivations("خ-ل-ق") == derivs

    def test_empty_corpus_returns_empty(self, empty_cc):
        assert empty_cc.get_root_derivations("خلق") == []


# ===========================================================================
# 3. get_word_occurrences
# ===========================================================================

class TestGetWordOccurrences:
    def test_word_lookup(self, cc):
        occurrences = cc.get_word_occurrences("خلق")
        assert len(occurrences) > 0

    def test_word_entries_have_fields(self, cc):
        occurrences = cc.get_word_occurrences("خلق")
        if occurrences:
            first = occurrences[0]
            assert "verse_key" in first
            assert "root" in first

    def test_nonexistent_word_returns_empty(self, cc):
        assert cc.get_word_occurrences("xxxxxxx_no_such_word") == []


# ===========================================================================
# 4. get_verses_by_surah
# ===========================================================================

class TestGetVersesBySurah:
    def test_fatiha_has_7_verses(self, cc):
        verses = cc.get_verses_by_surah(1)
        assert len(verses) == 7, f"Al-Fatiha must have 7 verses, got {len(verses)}"

    def test_surah_2_has_many_verses(self, cc):
        verses = cc.get_verses_by_surah(2)
        assert len(verses) > 200, "Al-Baqarah should have > 200 verses"

    def test_nonexistent_surah_returns_empty(self, cc):
        assert cc.get_verses_by_surah(999) == []


# ===========================================================================
# 5. search_arabic
# ===========================================================================

class TestSearchArabic:
    def test_search_bismillah(self, cc):
        results = cc.search_arabic("بِسْمِ")
        assert len(results) > 0, "بِسْمِ should match at least verse 1:1"

    def test_search_returns_verse_dicts(self, cc):
        results = cc.search_arabic("بِسْمِ")
        if results:
            assert "surah_number" in results[0]
            assert "text_ar" in results[0]

    def test_empty_query_returns_empty(self, cc):
        assert cc.search_arabic("") == []

    def test_search_no_match(self, cc):
        results = cc.search_arabic("ZZZNOTARABIC")
        assert results == []


# ===========================================================================
# 6. get_qiraat_variants
# ===========================================================================

class TestGetQiraatVariants:
    def test_fatiha_14_has_variants(self, cc):
        v = cc.get_qiraat_variants("1:4")
        assert v, "Verse 1:4 must have qiraat variants (Malik/Maalik)"
        assert "variant_readings" in v

    def test_variant_has_hafs_and_warsh(self, cc):
        v = cc.get_qiraat_variants("1:4")
        readings = v.get("variant_readings", {})
        assert "hafs" in readings
        assert "warsh" in readings

    def test_nonexistent_variant_returns_empty(self, cc):
        assert cc.get_qiraat_variants("999:999") == {}


# ===========================================================================
# 7. get_asbab
# ===========================================================================

class TestGetAsbab:
    def test_asbab_2_158_exists(self, cc):
        entry = cc.get_asbab("2:158")
        assert entry, "Asbab entry for 2:158 (Safa/Marwa) must exist"
        assert entry.get("verse_key") == "2:158"
        assert entry.get("has_specific_sabab") is True

    def test_asbab_has_sabab_summary(self, cc):
        entry = cc.get_asbab("2:255")
        assert "sabab_summary" in entry or "has_specific_sabab" in entry

    def test_nonexistent_asbab_returns_empty(self, cc):
        assert cc.get_asbab("999:999") == {}


# ===========================================================================
# 8. get_qiraat_traditions
# ===========================================================================

class TestGetQiraatTraditions:
    def test_has_10_traditions(self, cc):
        traditions = cc.get_qiraat_traditions()
        assert len(traditions) == 10

    def test_traditions_have_names(self, cc):
        traditions = cc.get_qiraat_traditions()
        for t in traditions:
            assert "name_en" in t
            assert "name_ar" in t


# ===========================================================================
# 9. get_all_roots / root_exists
# ===========================================================================

class TestRoots:
    def test_root_list_length(self, cc):
        roots = cc.get_all_roots()
        assert len(roots) == 1642

    def test_root_khlq_exists(self, cc):
        assert cc.root_exists("خلق")

    def test_nonexistent_root(self, cc):
        assert not cc.root_exists("zzz_no_root")


# ===========================================================================
# 10. corpus_stats
# ===========================================================================

class TestCorpusStats:
    def test_stats_keys(self, cc):
        stats = cc.corpus_stats()
        assert "total_verses" in stats
        assert "total_words" in stats
        assert "total_roots" in stats

    def test_stats_values(self, cc):
        stats = cc.corpus_stats()
        assert stats["total_verses"] == 6236
        assert stats["total_words"] == 77429
        assert stats["total_roots"] == 1642


# ===========================================================================
# 11. Graceful degradation with empty corpus
# ===========================================================================

class TestGracefulDegradation:
    def test_empty_search(self, empty_cc):
        assert empty_cc.search_arabic("test") == []

    def test_empty_qiraat(self, empty_cc):
        assert empty_cc.get_qiraat_variants("1:4") == {}

    def test_empty_asbab(self, empty_cc):
        assert empty_cc.get_asbab("2:158") == {}

    def test_empty_traditions(self, empty_cc):
        assert empty_cc.get_qiraat_traditions() == []

    def test_empty_stats(self, empty_cc):
        stats = empty_cc.corpus_stats()
        assert stats["total_verses"] == 0
        assert stats["total_words"] == 0
