"""Tests for Phase 3 Verse Extraction Framework.

Covers:
  - verse_mapping (verse_key_to_index, index_to_verse_key)
  - VerseExtractor (quran.verse_extraction)
  - Phase3Coordinator (quran.verse_extraction)
  - New Phase 3 parallel system (quran.phases.phase3)
"""

import json
import sys
import os
import tempfile
from pathlib import Path

# Ensure the project root is on sys.path so the quran package is importable.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import pytest

from quran.verse_extraction.verse_mapping import (
    verse_key_to_index,
    index_to_verse_key,
    get_surah_range,
    VERSE_COUNTS,
    TOTAL_VERSES,
)
from quran.verse_extraction.verse_extractor import VerseExtractor
from quran.verse_extraction.phase3_coordinator import Phase3Coordinator

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Cumulative verse count preceding each surah (0-based list, same length as VERSE_COUNTS).
def _cumulative_start(surah: int) -> int:
    """Return how many verses come before surah (1-indexed)."""
    return sum(VERSE_COUNTS[: surah - 1])


# ---------------------------------------------------------------------------
# Test 1: verse_key_to_index correctness
# ---------------------------------------------------------------------------

class TestVerseKeyToIndex:
    """verse_key_to_index maps Surah:Ayah to the correct sequential index."""

    def test_first_verse(self):
        """Al-Fatiha 1:1 must map to index 1."""
        assert verse_key_to_index(1, 1) == 1

    def test_last_verse_of_surah_1(self):
        """Al-Fatiha 1:7 (last ayah) must map to index 7."""
        assert verse_key_to_index(1, 7) == 7

    def test_first_verse_of_surah_2(self):
        """Al-Baqarah 2:1 is verse number 8 (7 from Al-Fatiha + 1)."""
        expected = VERSE_COUNTS[0] + 1  # 7 + 1 = 8
        assert verse_key_to_index(2, 1) == expected

    def test_ayat_al_kursi(self):
        """Ayat al-Kursi is 2:255; its sequential index must be calculable."""
        expected = _cumulative_start(2) + 255  # 7 + 255 = 262
        assert verse_key_to_index(2, 255) == expected

    def test_last_verse_of_quran(self):
        """An-Nas 114:6 must map to index 6236."""
        assert verse_key_to_index(114, 6) == 6236

    def test_invalid_surah_zero(self):
        with pytest.raises(ValueError):
            verse_key_to_index(0, 1)

    def test_invalid_surah_too_high(self):
        with pytest.raises(ValueError):
            verse_key_to_index(115, 1)

    def test_invalid_ayah_zero(self):
        with pytest.raises(ValueError):
            verse_key_to_index(1, 0)

    def test_invalid_ayah_too_high(self):
        with pytest.raises(ValueError):
            verse_key_to_index(1, 8)  # Al-Fatiha only has 7 ayahs


# ---------------------------------------------------------------------------
# Test 2: index_to_verse_key round-trip
# ---------------------------------------------------------------------------

class TestIndexToVerseKeyRoundTrip:
    """index_to_verse_key must be the exact inverse of verse_key_to_index."""

    @pytest.mark.parametrize("surah,ayah", [
        (1, 1),
        (1, 7),
        (2, 1),
        (2, 255),
        (36, 1),   # Surah Ya-Sin
        (114, 6),  # Last verse
    ])
    def test_round_trip(self, surah, ayah):
        index = verse_key_to_index(surah, ayah)
        result_surah, result_ayah = index_to_verse_key(index)
        assert (result_surah, result_ayah) == (surah, ayah)

    def test_index_1_maps_back(self):
        assert index_to_verse_key(1) == (1, 1)

    def test_index_6236_maps_back(self):
        assert index_to_verse_key(6236) == (114, 6)

    def test_invalid_index_zero(self):
        with pytest.raises(ValueError):
            index_to_verse_key(0)

    def test_invalid_index_too_high(self):
        with pytest.raises(ValueError):
            index_to_verse_key(6237)

    def test_all_indices_round_trip(self):
        """Exhaustive check: every index 1-6236 must round-trip correctly."""
        for idx in range(1, 6237):
            surah, ayah = index_to_verse_key(idx)
            assert verse_key_to_index(surah, ayah) == idx, (
                f"Round-trip failed at index {idx}: surah={surah} ayah={ayah}"
            )


# ---------------------------------------------------------------------------
# Test 3: Phase3Coordinator initializes correctly
# ---------------------------------------------------------------------------

class TestPhase3CoordinatorInit:
    """Phase3Coordinator should initialize with sensible defaults."""

    def test_default_init(self):
        coord = Phase3Coordinator()
        assert coord is not None

    def test_default_status_is_idle(self):
        coord = Phase3Coordinator()
        report = coord.status_report()
        assert report["status"] == "idle"

    def test_total_verses_in_report(self):
        coord = Phase3Coordinator()
        report = coord.status_report()
        assert report["total_verses"] == 6236

    def test_extracted_count_zero_before_run(self):
        coord = Phase3Coordinator()
        assert coord.status_report()["extracted_count"] == 0

    def test_custom_n_batches_stored(self):
        coord = Phase3Coordinator(n_batches=16)
        assert coord._default_n_batches == 16


# ---------------------------------------------------------------------------
# Test 4: split_into_batches returns correct count and covers all verses
# ---------------------------------------------------------------------------

class TestSplitIntoBatches:
    """split_into_batches must produce the right number of batches covering all verses."""

    def test_default_32_batches(self):
        coord = Phase3Coordinator()
        batches = coord.split_into_batches(32)
        assert len(batches) == 32

    def test_custom_batch_count(self):
        coord = Phase3Coordinator()
        for n in [1, 7, 16, 64]:
            batches = coord.split_into_batches(n)
            assert len(batches) == n, f"Expected {n} batches, got {len(batches)}"

    def test_all_verses_covered(self):
        coord = Phase3Coordinator()
        batches = coord.split_into_batches(32)
        total = sum(len(b) for b in batches)
        assert total == 6236

    def test_no_duplicate_verse_keys(self):
        coord = Phase3Coordinator()
        batches = coord.split_into_batches(32)
        all_keys = [key for batch in batches for key in batch]
        assert len(all_keys) == len(set(all_keys)), "Duplicate verse keys detected"

    def test_single_batch_covers_all(self):
        coord = Phase3Coordinator()
        batches = coord.split_into_batches(1)
        assert len(batches) == 1
        assert len(batches[0]) == 6236

    def test_invalid_n_batches_raises(self):
        coord = Phase3Coordinator()
        with pytest.raises(ValueError):
            coord.split_into_batches(0)


# ---------------------------------------------------------------------------
# Test 5: status_report returns a dict with required keys
# ---------------------------------------------------------------------------

class TestStatusReport:
    """status_report must return a well-formed dictionary."""

    _REQUIRED_KEYS = {
        "status",
        "total_verses",
        "extracted_count",
        "batch_count",
        "default_n_batches",
        "started_at",
        "finished_at",
        "elapsed_seconds",
    }

    def test_returns_dict(self):
        coord = Phase3Coordinator()
        assert isinstance(coord.status_report(), dict)

    def test_has_required_keys(self):
        coord = Phase3Coordinator()
        report = coord.status_report()
        assert self._REQUIRED_KEYS.issubset(report.keys())

    def test_status_values_are_strings(self):
        coord = Phase3Coordinator()
        assert isinstance(coord.status_report()["status"], str)

    def test_after_split_batch_count_updated(self):
        coord = Phase3Coordinator()
        coord.split_into_batches(8)
        assert coord.status_report()["batch_count"] == 8

    def test_timestamps_none_before_run(self):
        coord = Phase3Coordinator()
        report = coord.status_report()
        assert report["started_at"] is None
        assert report["finished_at"] is None
        assert report["elapsed_seconds"] is None


# ---------------------------------------------------------------------------
# Test 6: VerseExtractor
# ---------------------------------------------------------------------------

class TestVerseExtractor:
    """VerseExtractor stub-mode behaviour."""

    def test_extract_valid_verse(self):
        ex = VerseExtractor()
        record = ex.extract_verse("1:1")
        assert record is not None
        assert record["surah"] == 1
        assert record["ayah"] == 1
        assert record["index"] == 1

    def test_extract_returns_none_for_bad_key(self):
        ex = VerseExtractor()
        assert ex.extract_verse("bad_key") is None
        assert ex.extract_verse("0:1") is None
        assert ex.extract_verse("1:999") is None

    def test_extract_batch_length(self):
        ex = VerseExtractor()
        keys = ["1:1", "1:2", "2:1", "BAD"]
        results = ex.extract_batch(keys)
        # "BAD" is invalid, so we expect 3 results
        assert len(results) == 3

    def test_validate_extraction_valid(self):
        ex = VerseExtractor()
        record = {"surah": 2, "ayah": 255, "index": 262, "text_arabic": "some text"}
        result = ex.validate_extraction(record)
        assert result["is_valid"] is True
        assert result["errors"] == []

    def test_validate_extraction_missing_field(self):
        ex = VerseExtractor()
        record = {"surah": 1, "ayah": 1, "index": 1}  # missing text_arabic
        result = ex.validate_extraction(record)
        assert result["is_valid"] is False
        assert any("text_arabic" in e for e in result["errors"])


# ---------------------------------------------------------------------------
# Test 7: get_surah_range
# ---------------------------------------------------------------------------

class TestGetSurahRange:
    """get_surah_range should return correct first/last indices per surah."""

    def test_surah_1_range(self):
        first, last = get_surah_range(1)
        assert first == 1
        assert last == 7

    def test_surah_2_starts_at_8(self):
        first, _ = get_surah_range(2)
        assert first == 8

    def test_surah_114_last_index_is_6236(self):
        _, last = get_surah_range(114)
        assert last == 6236

    def test_range_length_matches_verse_count(self):
        for surah in range(1, 115):
            first, last = get_surah_range(surah)
            assert last - first + 1 == VERSE_COUNTS[surah - 1]

    def test_invalid_surah(self):
        with pytest.raises(ValueError):
            get_surah_range(0)
        with pytest.raises(ValueError):
            get_surah_range(115)


# ---------------------------------------------------------------------------
# Import guard for TOTAL_VERSES constant
# ---------------------------------------------------------------------------

class TestConstants:
    def test_total_verses_constant(self):
        assert TOTAL_VERSES == 6236

    def test_verse_counts_sum(self):
        assert sum(VERSE_COUNTS) == 6236

    def test_verse_counts_length(self):
        assert len(VERSE_COUNTS) == 114


# ---------------------------------------------------------------------------
# Phase 3 parallel extraction system tests (quran.phases.phase3)
# ---------------------------------------------------------------------------

from quran.phases.phase3 import (
    VerseMapper as Phase3VerseMapper,
    VerseExtractor as Phase3VerseExtractor,
    Phase3Coordinator as ParallelPhase3Coordinator,
)


def test_verse_mapper_all_6236_verses():
    """VerseMapper.get_all_verse_keys() returns exactly 6,236 well-formed keys."""
    mapper = Phase3VerseMapper()
    keys = mapper.get_all_verse_keys()

    assert len(keys) == 6236, f"Expected 6236 verse keys, got {len(keys)}"
    assert keys[0] == "1:1", "First key must be '1:1'"
    assert keys[-1] == "114:6", "Last key must be '114:6'"

    # Verify every key is a valid "surah:ayah" string.
    for key in keys:
        parts = key.split(":")
        assert len(parts) == 2, f"Malformed key: {key!r}"
        surah, ayah = int(parts[0]), int(parts[1])
        assert 1 <= surah <= 114
        assert ayah >= 1


def test_batch_creates_32_groups():
    """batch_verses(195) creates exactly 32 batches covering all 6,236 verses."""
    mapper = Phase3VerseMapper()
    batches = mapper.batch_verses(batch_size=195)

    assert len(batches) == 32, f"Expected 32 batches, got {len(batches)}"

    # No verse key should appear more than once.
    all_keys = [k for batch in batches for k in batch]
    assert len(all_keys) == 6236, "Total verses across batches must be 6236"
    assert len(set(all_keys)) == len(all_keys), "Duplicate verse keys detected"

    # Every batch must have at most 195 verses.
    for i, batch in enumerate(batches):
        assert len(batch) <= 195, f"Batch {i} exceeds 195 verses"


def test_extractor_single_verse():
    """Phase3VerseExtractor.extract_verse returns a valid structured dict."""
    extractor = Phase3VerseExtractor(batch_id=1, verse_keys=["2:255"])
    result = extractor.extract_verse("2:255")

    assert result is not None
    assert result["verse_key"] == "2:255"
    assert result["surah"] == 2
    assert result["ayah"] == 255
    assert "text_arabic" in result
    assert "text_english" in result
    assert isinstance(result["concepts"], list)
    assert isinstance(result["scientific_domains"], list)
    assert "extraction_timestamp" in result


def test_coordinator_status():
    """ParallelPhase3Coordinator.get_status() returns expected keys in idle state."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        coordinator = ParallelPhase3Coordinator(output_dir=tmp_dir)
        status = coordinator.get_status()

    assert isinstance(status, dict), "get_status must return a dict"
    assert "state" in status, "status must have 'state' key"
    assert status["state"] == "idle", "Initial state must be 'idle'"
    assert "total_batches" in status
    assert "completed_batches" in status
    assert "failed_batches" in status
    assert "total_verses_extracted" in status
    assert status["total_verses_extracted"] == 0
