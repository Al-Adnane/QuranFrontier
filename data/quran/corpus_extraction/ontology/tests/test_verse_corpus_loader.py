"""
TDD tests for verse corpus loader.
Tests loading 6,236 Quranic verses with proper structure.
"""

import pytest
import json
from pathlib import Path
from data.quran.corpus_extraction.ontology.verse_corpus_loader import VerseCorpusLoader


@pytest.fixture
def loader():
    """Create a verse corpus loader instance."""
    return VerseCorpusLoader()


@pytest.fixture
def quran_file():
    """Get path to the Quran JSON file."""
    return Path(str(Path(__file__).resolve().parents[4]) + '/quran/corpus_extraction/ontology/verse_to_concepts.json')


class TestVerseCorpusLoaderCount:
    """Test verse count and loading."""

    def test_loads_exactly_6236_verses(self, loader):
        """Verify exactly 6,236 verses are loaded."""
        verses = loader.load()
        assert len(verses) == 6236, f"Expected 6,236 verses, got {len(verses)}"

    def test_all_verses_are_dicts(self, loader):
        """Verify all verses are dictionaries."""
        verses = loader.load()
        assert all(isinstance(v, dict) for v in verses), "Not all verses are dictionaries"


class TestVerseCorpusLoaderStructure:
    """Test verse data structure."""

    def test_each_verse_has_required_fields(self, loader):
        """Verify each verse has surah, ayah, text, and full_reference."""
        verses = loader.load()
        required_fields = {'surah', 'ayah', 'text', 'full_reference'}

        for i, verse in enumerate(verses):
            missing = required_fields - set(verse.keys())
            assert not missing, f"Verse {i} missing fields: {missing}"

    def test_surah_is_integer_1_to_114(self, loader):
        """Verify surah numbers are integers between 1-114."""
        verses = loader.load()
        for verse in verses:
            assert isinstance(verse['surah'], int), f"Surah must be int, got {type(verse['surah'])}"
            assert 1 <= verse['surah'] <= 114, f"Surah out of range: {verse['surah']}"

    def test_ayah_is_positive_integer(self, loader):
        """Verify ayah numbers are positive integers."""
        verses = loader.load()
        for verse in verses:
            assert isinstance(verse['ayah'], int), f"Ayah must be int, got {type(verse['ayah'])}"
            assert verse['ayah'] > 0, f"Ayah must be positive: {verse['ayah']}"

    def test_text_is_non_empty_string(self, loader):
        """Verify verse text is non-empty string."""
        verses = loader.load()
        for i, verse in enumerate(verses):
            assert isinstance(verse['text'], str), f"Verse {i} text is not string"
            assert len(verse['text'].strip()) > 0, f"Verse {i} text is empty"

    def test_full_reference_format(self, loader):
        """Verify full_reference is in format 'surah:ayah'."""
        verses = loader.load()
        for verse in verses:
            ref = verse['full_reference']
            assert isinstance(ref, str), f"full_reference must be string, got {type(ref)}"
            parts = ref.split(':')
            assert len(parts) == 2, f"Invalid reference format: {ref}"
            assert parts[0].isdigit() and parts[1].isdigit(), f"Invalid reference: {ref}"


class TestVerseCorpusLoaderSorting:
    """Test verse sorting."""

    def test_verses_sorted_by_surah_then_ayah(self, loader):
        """Verify verses are sorted by surah, then by ayah."""
        verses = loader.load()

        for i in range(1, len(verses)):
            prev = verses[i - 1]
            curr = verses[i]

            # Either surah is greater, or surah equal and ayah greater
            if prev['surah'] == curr['surah']:
                assert prev['ayah'] < curr['ayah'], \
                    f"Verses {i-1} and {i} not ordered by ayah: {prev['full_reference']} >= {curr['full_reference']}"
            else:
                assert prev['surah'] < curr['surah'], \
                    f"Verses {i-1} and {i} not ordered by surah: {prev['full_reference']} >= {curr['full_reference']}"

    def test_first_verse_is_1_1(self, loader):
        """Verify first verse is Surah 1, Ayah 1."""
        verses = loader.load()
        assert verses[0]['surah'] == 1
        assert verses[0]['ayah'] == 1
        assert verses[0]['full_reference'] == '1:1'

    def test_last_verse_is_114_6(self, loader):
        """Verify last verse is Surah 114, Ayah 6."""
        verses = loader.load()
        assert verses[-1]['surah'] == 114
        assert verses[-1]['ayah'] == 6
        assert verses[-1]['full_reference'] == '114:6'


class TestVerseCorpusLoaderConsistency:
    """Test consistency across multiple loads."""

    def test_repeated_loads_return_same_data(self, loader):
        """Verify loading twice returns identical data."""
        verses1 = loader.load()
        verses2 = loader.load()

        assert len(verses1) == len(verses2)
        for v1, v2 in zip(verses1, verses2):
            assert v1 == v2, "Repeated loads return different data"

    def test_reference_matches_surah_ayah(self, loader):
        """Verify full_reference always matches surah:ayah."""
        verses = loader.load()
        for verse in verses:
            expected_ref = f"{verse['surah']}:{verse['ayah']}"
            assert verse['full_reference'] == expected_ref, \
                f"Reference mismatch: {verse['full_reference']} != {expected_ref}"
