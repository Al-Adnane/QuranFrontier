"""Tests for Quranic corpus loading and validation.

Tests verify that:
1. Corpus loads successfully with exactly 6,236 verses
2. Each verse has required structure (verse_key, surah, ayah, text)
3. All verse_keys are unique
4. All verses contain Arabic text
"""

import pytest
from data.quran.corpus_extraction.loaders import (
    load_quran_corpus,
    validate_corpus_structure,
    get_verse_by_key,
    get_verses_by_surah
)


class TestCorpusLoader:
    """Test suite for corpus loading functionality."""

    @pytest.fixture
    def corpus(self):
        """Load corpus once for all tests."""
        return load_quran_corpus()

    def test_load_quran_corpus_returns_6236_verses(self, corpus):
        """Verify corpus loads with exactly 6,236 verses."""
        assert isinstance(corpus, list), "Corpus must be a list"
        assert len(corpus) == 6236, f"Expected 6,236 verses, got {len(corpus)}"

    def test_corpus_verse_structure(self, corpus):
        """Verify each verse has required fields and structure."""
        required_fields = {'verse_key', 'surah', 'ayah', 'text'}

        for i, verse in enumerate(corpus[:100]):  # Test first 100 verses
            assert isinstance(verse, dict), f"Verse {i} must be a dict"

            for field in required_fields:
                assert field in verse, f"Verse {i} missing field '{field}'"

            # Verify types
            assert isinstance(verse['verse_key'], str), f"verse_key must be string at {i}"
            assert isinstance(verse['surah'], int), f"surah must be int at {i}"
            assert isinstance(verse['ayah'], int), f"ayah must be int at {i}"
            assert isinstance(verse['text'], str), f"text must be string at {i}"

            # Verify verse_key format
            parts = verse['verse_key'].split(':')
            assert len(parts) == 2, f"verse_key format invalid at {i}: {verse['verse_key']}"
            assert int(parts[0]) == verse['surah'], f"Surah mismatch at {i}"
            assert int(parts[1]) == verse['ayah'], f"Ayah mismatch at {i}"

    def test_corpus_verse_keys_are_unique(self, corpus):
        """Verify all verse_keys are unique."""
        verse_keys = [v['verse_key'] for v in corpus]
        unique_keys = set(verse_keys)

        assert len(verse_keys) == len(unique_keys), \
            f"Found duplicate verse_keys: {len(verse_keys)} total, {len(unique_keys)} unique"

    def test_corpus_contains_arabic_text(self, corpus):
        """Verify all verses contain Arabic text."""
        # Sample verses to check for Arabic script
        sample_indices = [0, 100, 1000, 3000, 6235]  # First, various, last

        for i in sample_indices:
            verse = corpus[i]
            text = verse['text']

            assert len(text) > 0, f"Verse {i} has empty text"
            # Check for Arabic Unicode range (0600-06FF)
            has_arabic = any(0x0600 <= ord(char) <= 0x06FF for char in text)
            assert has_arabic, f"Verse {i} does not contain Arabic text: {text[:50]}"

    def test_corpus_surah_range(self, corpus):
        """Verify surahs are in valid range (1-114)."""
        surahs = set(v['surah'] for v in corpus)

        assert min(surahs) >= 1, f"Minimum surah should be 1, got {min(surahs)}"
        assert max(surahs) <= 114, f"Maximum surah should be 114, got {max(surahs)}"
        assert surahs == set(range(1, 115)), "All surahs 1-114 should be present"

    def test_get_verse_by_key(self, corpus):
        """Test retrieval of specific verse by key."""
        # Test first verse
        verse = get_verse_by_key(corpus, "1:1")
        assert verse['verse_key'] == "1:1"
        assert verse['surah'] == 1
        assert verse['ayah'] == 1

        # Test middle verse
        verse = get_verse_by_key(corpus, "50:20")
        assert verse['verse_key'] == "50:20"

        # Test non-existent verse
        verse = get_verse_by_key(corpus, "999:999")
        assert verse == {}

    def test_get_verses_by_surah(self, corpus):
        """Test retrieval of all verses in a surah."""
        # Al-Fatiha has 7 verses
        surah_1_verses = get_verses_by_surah(corpus, 1)
        assert len(surah_1_verses) == 7
        assert all(v['surah'] == 1 for v in surah_1_verses)

        # An-Nas (last surah) has 6 verses
        surah_114_verses = get_verses_by_surah(corpus, 114)
        assert len(surah_114_verses) == 6
        assert all(v['surah'] == 114 for v in surah_114_verses)

    def test_validate_corpus_structure(self, corpus):
        """Test corpus structure validation."""
        # Should pass with valid corpus
        assert validate_corpus_structure(corpus) is True

        # Should fail with invalid corpus
        with pytest.raises(ValueError):
            validate_corpus_structure([])

        with pytest.raises(ValueError):
            validate_corpus_structure(corpus[:100])  # Incomplete

        with pytest.raises(ValueError):
            invalid = corpus.copy()
            del invalid[0]['verse_key']  # Remove required field
            validate_corpus_structure(invalid)

    def test_corpus_verse_key_surah_ayah_correspondence(self, corpus):
        """Verify verse_key, surah, and ayah are consistent."""
        for verse in corpus[::1000]:  # Sample every 1000th verse
            parts = verse['verse_key'].split(':')
            key_surah = int(parts[0])
            key_ayah = int(parts[1])

            assert key_surah == verse['surah'], \
                f"Verse {verse['verse_key']}: surah mismatch"
            assert key_ayah == verse['ayah'], \
                f"Verse {verse['verse_key']}: ayah mismatch"
