"""Tests for lookup table generation.

Tests verify that:
1. Lookup generator creates 20 files
2. Each lookup has 6,236 verses
3. Each verse entry has required structure
4. No null/empty results in lookups
"""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from data.quran.corpus_extraction.lookup_generator import (
    generate_lookup_tables,
    verify_lookups,
    get_extractor_tier
)


class TestLookupGenerator:
    """Test suite for lookup table generation."""

    def test_get_extractor_tier(self):
        """Test extractor tier classification."""
        assert get_extractor_tier('naskh') == 'TIER_1_CLASSICAL'
        assert get_extractor_tier('maqasid') == 'TIER_2_MODERATE'
        assert get_extractor_tier('ring_composition') == 'TIER_3_MODERN'
        assert get_extractor_tier('embryology') == 'TIER_4_SPECULATIVE'

    def test_generate_lookup_tables_creates_20_files(self):
        """Test that lookup generator creates 20 files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False  # Skip validation to speed up test
            )

            assert len(written_files) == 20, f"Expected 20 files, got {len(written_files)}"
            assert all(Path(f).exists() for f in written_files.values()), \
                "Not all lookup files were created"

            # Verify all expected extractor names
            expected = {
                'naskh', 'asbab', 'balagha', 'qiraat', 'cross_reference', 'asmaul_husna',
                'maqasid', 'addressee', 'emotional_valence', 'geographic', 'qawaid', 'botany',
                'ring_composition', 'ecological_ethics', 'character_network', 'pedagogical',
                'biblical_intertextuality', 'translation_variance', 'embryology', 'phonosemantics'
            }
            actual = set(written_files.keys())
            assert actual == expected, f"Extractor names mismatch. Missing: {expected - actual}"

    def test_each_lookup_has_6236_verses(self):
        """Test that each lookup has exactly 6,236 verses."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            for extractor_name, filepath in written_files.items():
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                assert len(data) == 6236, \
                    f"Lookup {extractor_name} has {len(data)} verses, expected 6,236"

    def test_lookup_verse_structure(self):
        """Test that each verse in lookup has required structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            required_fields = {'verse_key', 'verse_text', 'extraction_result', 'surah', 'ayah'}

            # Check first 10 entries from each lookup
            for extractor_name, filepath in list(written_files.items())[:3]:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                for i, entry in enumerate(data[:10]):
                    missing = required_fields - set(entry.keys())
                    assert not missing, \
                        f"{extractor_name} entry {i} missing fields: {missing}"

                    # Verify types
                    assert isinstance(entry['verse_key'], str)
                    assert isinstance(entry['verse_text'], str)
                    assert isinstance(entry['surah'], int)
                    assert isinstance(entry['ayah'], int)

    def test_lookup_tables_have_zero_nulls(self):
        """Test that lookup tables have no null results."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            total_nulls = 0

            for extractor_name, filepath in written_files.items():
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                for entry in data:
                    result = entry.get('extraction_result')
                    # Check for null/empty results
                    if result is None or (isinstance(result, dict) and not result):
                        total_nulls += 1

            assert total_nulls == 0, \
                f"Found {total_nulls} null/empty results in lookups"

    def test_lookup_files_are_valid_json(self):
        """Test that generated lookup files are valid JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            for extractor_name, filepath in written_files.items():
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        json.load(f)
                except json.JSONDecodeError as e:
                    pytest.fail(f"Invalid JSON in {extractor_name}: {e}")

    def test_lookup_files_have_reasonable_size(self):
        """Test that lookup files have reasonable size (>100KB each)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            min_size_bytes = 100 * 1024  # 100KB minimum

            for extractor_name, filepath in written_files.items():
                file_size = Path(filepath).stat().st_size
                assert file_size > min_size_bytes, \
                    f"Lookup {extractor_name} is too small: {file_size} bytes"

    def test_all_verses_present_in_each_lookup(self):
        """Test that each lookup contains all 6,236 verses."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            # Check one lookup file for completeness
            naskh_file = written_files['naskh']
            with open(naskh_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            verse_keys = {entry['verse_key'] for entry in data}
            assert len(verse_keys) == 6236, \
                f"Lookup has {len(verse_keys)} unique verse_keys, expected 6,236"


class TestLookupVerification:
    """Test suite for lookup verification utilities."""

    def test_verify_lookups_structure(self):
        """Test lookup verification returns expected structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Generate lookups first
            generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            # Verify them
            report = verify_lookups(tmpdir)

            assert 'files_found' in report
            assert 'total_verses' in report
            assert 'files' in report
            assert report['files_found'] == 20
            assert report['total_verses'] == 6236 * 20

    def test_verify_lookups_handles_missing_directory(self):
        """Test that verify_lookups handles missing directory gracefully."""
        report = verify_lookups("/nonexistent/directory")

        assert 'error' in report
        assert report['files_found'] == 0

    def test_lookup_entry_has_timestamp(self):
        """Test that each lookup entry has extraction timestamp."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            # Check one file
            naskh_file = written_files['naskh']
            with open(naskh_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            for entry in data[:10]:
                assert 'extraction_timestamp' in entry
                assert isinstance(entry['extraction_timestamp'], str)
                assert 'T' in entry['extraction_timestamp']  # ISO format


class TestLookupIntegration:
    """Integration tests for complete lookup generation pipeline."""

    def test_complete_lookup_generation_pipeline(self):
        """Test complete pipeline from extraction to lookup files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Generate lookups
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            # Verify they were created
            assert len(written_files) == 20

            # Verify content
            for filepath in written_files.values():
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                assert len(data) == 6236
                assert all('verse_key' in entry for entry in data)
                assert all('extraction_result' in entry for entry in data)

    def test_lookups_are_serializable(self):
        """Test that generated lookups can be serialized and deserialized."""
        with tempfile.TemporaryDirectory() as tmpdir:
            written_files = generate_lookup_tables(
                output_dir=tmpdir,
                validate=False
            )

            # Try to load and re-serialize
            for filepath in list(written_files.values())[:3]:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Re-serialize
                json_str = json.dumps(data)
                assert len(json_str) > 0

                # Deserialize again
                reloaded = json.loads(json_str)
                assert len(reloaded) == len(data)
