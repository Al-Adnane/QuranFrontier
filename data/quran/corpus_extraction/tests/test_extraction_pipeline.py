"""Tests for the extraction pipeline.

Tests verify that:
1. Pipeline processes all 6,236 verses
2. Each result includes all 20 extractors
3. Results have required fields (verse_key, verse_text, extractors)
4. Error handling is in place
"""

import pytest
from data.quran.corpus_extraction.extraction_pipeline import (
    run_extraction_pipeline,
    count_extraction_errors,
    count_extraction_nulls,
    get_extraction_summary
)


class TestExtractionPipeline:
    """Test suite for extraction pipeline functionality."""

    @pytest.fixture(scope="class")
    def extraction_results(self):
        """Run extraction pipeline once for all tests in class.

        Note: This will process 6,236 verses × 20 extractors.
        May take 5-10 minutes.
        """
        print("\n" + "="*80)
        print("RUNNING FULL EXTRACTION PIPELINE (6,236 verses × 20 extractors)")
        print("This may take 5-10 minutes...")
        print("="*80)
        return run_extraction_pipeline()

    def test_extraction_pipeline_processes_all_6236_verses(self, extraction_results):
        """Verify pipeline processes all 6,236 verses."""
        assert isinstance(extraction_results, list), "Results must be a list"
        assert len(extraction_results) == 6236, \
            f"Expected 6,236 extraction results, got {len(extraction_results)}"

    def test_extraction_results_include_all_20_extractors(self, extraction_results):
        """Verify each result includes all 20 extractors."""
        # Check first 10 results for efficiency
        for i, result in enumerate(extraction_results[:10]):
            extractors = result.get('extractors', {})
            assert len(extractors) >= 20, \
                f"Verse {i} ({result['verse_key']}) has {len(extractors)} extractors, expected at least 20"

            # Verify we have all original 20 extractor names (registry may have more)
            expected_core = {
                'naskh', 'asbab', 'balagha', 'qiraat', 'cross_reference', 'asmaul_husna',
                'maqasid', 'addressee', 'emotional_valence', 'geographic', 'qawaid', 'botany',
                'ring_composition', 'ecological_ethics', 'character_network', 'pedagogical',
                'biblical_intertextuality', 'translation_variance', 'embryology', 'phonosemantics'
            }
            actual = set(extractors.keys())
            assert expected_core.issubset(actual), \
                f"Verse {i}: Missing core extractors {expected_core - actual}"

    def test_extraction_results_have_required_fields(self, extraction_results):
        """Verify each result has required top-level fields."""
        required_fields = {'verse_key', 'verse_text', 'surah', 'ayah', 'extractors'}

        for i, result in enumerate(extraction_results[:10]):
            missing = required_fields - set(result.keys())
            assert not missing, \
                f"Verse {i} missing fields: {missing}"

            # Verify types
            assert isinstance(result['verse_key'], str)
            assert isinstance(result['verse_text'], str)
            assert isinstance(result['surah'], int)
            assert isinstance(result['ayah'], int)
            assert isinstance(result['extractors'], dict)

    def test_extraction_has_verse_text_samples(self, extraction_results):
        """Verify verses have Arabic text content."""
        # Check a sample of verses for Arabic text
        sample_indices = [0, 500, 1000, 3000, 6235]

        for i in sample_indices:
            verse = extraction_results[i]
            text = verse.get('verse_text', '')
            assert len(text) > 0, f"Verse {i} has empty text"
            # Check for Arabic Unicode range (0600-06FF)
            has_arabic = any(0x0600 <= ord(char) <= 0x06FF for char in text)
            assert has_arabic, f"Verse {i} does not contain Arabic text"

    def test_extraction_summary_statistics(self, extraction_results):
        """Verify extraction summary statistics are accurate."""
        summary = get_extraction_summary(extraction_results)

        assert summary['total_verses'] == 6236
        assert summary['total_extractors'] >= 20
        assert summary['total_extractions'] >= 6236 * 20
        assert 'error_counts_by_extractor' in summary
        assert 'null_counts_by_extractor' in summary
        assert summary['error_rate'] >= 0 and summary['error_rate'] <= 1

    def test_error_handling_graceful(self, extraction_results):
        """Verify pipeline handles errors gracefully without stopping."""
        # Pipeline should complete without raising exceptions
        assert len(extraction_results) == 6236

        # Count errors - should be low (< 5%)
        summary = get_extraction_summary(extraction_results)
        error_rate = summary['error_rate']
        assert error_rate < 0.05, \
            f"Error rate {error_rate:.2%} exceeds acceptable threshold (5%)"

    def test_extraction_verse_keys_are_consistent(self, extraction_results):
        """Verify extraction result verse_keys match content."""
        for i, result in enumerate(extraction_results[::1000]):  # Sample every 1000th
            verse_key = result['verse_key']
            parts = verse_key.split(':')
            assert int(parts[0]) == result['surah']
            assert int(parts[1]) == result['ayah']

    def test_count_extraction_errors(self, extraction_results):
        """Test error counting utility."""
        error_counts = count_extraction_errors(extraction_results)

        assert isinstance(error_counts, dict)
        # Should have keys for extractors that had errors (or be empty)
        for extractor_name, count in error_counts.items():
            assert isinstance(count, int) and count > 0

    def test_count_extraction_nulls(self, extraction_results):
        """Test null counting utility."""
        null_counts = count_extraction_nulls(extraction_results)

        assert isinstance(null_counts, dict)
        # Should have keys for extractors with null results (or be empty)
        for extractor_name, count in null_counts.items():
            assert isinstance(count, int) and count > 0


class TestExtractionResultsValidity:
    """Tests for validity and completeness of extraction results."""

    @pytest.fixture(scope="class")
    def sample_results(self):
        """Load sample of extraction results for validity testing."""
        all_results = run_extraction_pipeline()
        return all_results

    def test_all_verses_have_extraction_results(self, sample_results):
        """Verify every verse has extraction results."""
        for verse in sample_results:
            assert verse.get('verse_key') is not None
            assert verse.get('extractors') is not None
            assert len(verse['extractors']) >= 20

    def test_extraction_results_are_json_serializable(self, sample_results):
        """Verify results can be serialized to JSON."""
        import json

        # Try to serialize first 10 results
        for result in sample_results[:10]:
            try:
                json_str = json.dumps(result)
                assert len(json_str) > 0
            except (TypeError, ValueError) as e:
                pytest.fail(f"Result not JSON serializable for verse {result['verse_key']}: {e}")
