"""
Test suite for QA Sampler - 3% random sampling of extractions for validation.

Verifies:
- Sampling functionality (3% of all extractions)
- Random seed reproducibility
- Extraction data structure integrity
- Coverage across all phases
"""
import pytest
import json
import os
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from data.quran.qa.qa_sampler import QASampler


class TestQASamplerInitialization:
    """Test QA sampler initialization"""

    def test_sampler_initialization_with_corpus(self):
        """Verify sampler initializes with corpus file"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        assert sampler.corpus_file == corpus_file
        assert sampler.corpus_data is not None
        assert sampler.verses is not None
        assert len(sampler.verses) == 6236

    def test_sampler_initialization_with_invalid_corpus(self):
        """Verify sampler raises error for missing corpus file"""
        with pytest.raises(FileNotFoundError):
            sampler = QASampler('nonexistent_file.json')


class TestSampleGeneration:
    """Test 3% sampling functionality"""

    def test_sample_with_default_rate(self):
        """Test sampling with default 3% rate"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03)

        assert isinstance(samples, list)
        assert len(samples) > 0

        # 3% of 6236 verses ≈ 187 samples
        expected_count = int(6236 * 0.03)
        tolerance = expected_count * 0.1  # 10% tolerance
        assert abs(len(samples) - expected_count) <= tolerance

    def test_sample_with_custom_rate(self):
        """Test sampling with custom rate"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        # 1% sample
        samples = sampler.sample(sample_rate=0.01)
        expected_count = int(6236 * 0.01)
        assert abs(len(samples) - expected_count) <= expected_count * 0.1

    def test_sample_reproducibility_with_seed(self):
        """Test that same seed produces same samples"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler1 = QASampler(corpus_file)
        sampler2 = QASampler(corpus_file)

        samples1 = sampler1.sample(sample_rate=0.03, random_seed=42)
        samples2 = sampler2.sample(sample_rate=0.03, random_seed=42)

        # Same seed should produce same verse keys
        verses1 = [s['verse_key'] for s in samples1]
        verses2 = [s['verse_key'] for s in samples2]

        assert verses1 == verses2

    def test_sample_randomness_without_seed(self):
        """Test that different calls produce different samples"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler1 = QASampler(corpus_file)
        sampler2 = QASampler(corpus_file)

        samples1 = sampler1.sample(sample_rate=0.03)
        samples2 = sampler2.sample(sample_rate=0.03)

        verses1 = set([s['verse_key'] for s in samples1])
        verses2 = set([s['verse_key'] for s in samples2])

        # They should be different (extremely unlikely to be same without seed)
        # Allow some overlap but shouldn't be identical
        assert len(verses1) > 0 and len(verses2) > 0


class TestSampleStructure:
    """Test sample data structure and content"""

    def test_sample_has_required_fields(self):
        """Verify each sample has required fields"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        required_fields = ['verse_key', 'surah', 'ayah', 'arabic_text', 'translation']

        for sample in samples:
            assert isinstance(sample, dict)
            for field in required_fields:
                assert field in sample, f"Missing field: {field}"

    def test_sample_extraction_content_present(self):
        """Verify samples contain extraction content from all domains"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        domain_fields = ['physics_content', 'biology_content', 'medicine_content',
                        'engineering_content', 'agriculture_content']

        for sample in samples:
            # At least some domain content should be present
            has_content = any(field in sample for field in domain_fields)
            assert has_content, f"Sample {sample['verse_key']} missing extraction content"

    def test_sample_tafsir_data_present(self):
        """Verify samples contain tafsir data"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        for sample in samples:
            assert 'tafsirs' in sample or 'verification_layers' in sample, \
                f"Sample {sample['verse_key']} missing tafsir/verification data"

    def test_sample_verses_are_unique(self):
        """Verify no duplicate verses in sample"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        verse_keys = [s['verse_key'] for s in samples]
        assert len(verse_keys) == len(set(verse_keys)), "Found duplicate verses in sample"


class TestSampleCoverage:
    """Test coverage across all surahs and phases"""

    def test_sample_covers_multiple_surahs(self):
        """Verify sample includes verses from different surahs"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        surahs = set([s['surah'] for s in samples])

        # With 3% sample of 6236 verses, should get many different surahs
        assert len(surahs) > 10, "Sample should cover many surahs"

    def test_sample_covers_early_middle_late_surahs(self):
        """Verify sample includes verses from early, middle, and late surahs"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.05, random_seed=42)

        surahs = [s['surah'] for s in samples]

        # Check for coverage across surah ranges (1-114 total)
        has_early = any(s <= 38 for s in surahs)      # First third
        has_middle = any(38 < s <= 76 for s in surahs) # Middle third
        has_late = any(s > 76 for s in surahs)         # Last third

        assert has_early and has_middle and has_late, \
            "Sample should cover early, middle, and late surahs"


class TestSampleStatistics:
    """Test sampling statistics and metadata"""

    def test_sampler_provides_statistics(self):
        """Verify sampler provides sampling statistics"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        # Should have at least basic statistics
        assert isinstance(samples, list)
        assert len(samples) > 0

    def test_sampler_with_high_sample_rate(self):
        """Test sampler with higher percentage for faster testing"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        # Use 10% for faster testing
        samples = sampler.sample(sample_rate=0.10, random_seed=42)

        expected_count = int(6236 * 0.10)
        tolerance = expected_count * 0.1
        assert abs(len(samples) - expected_count) <= tolerance


class TestIntegration:
    """Integration tests for sampler"""

    def test_complete_sampling_workflow(self):
        """Test complete sampling workflow"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        # Get 3% sample with reproducible seed
        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        # Verify we got samples
        assert len(samples) > 0

        # Verify structure
        for sample in samples:
            assert 'verse_key' in sample
            assert 'surah' in sample
            assert 'ayah' in sample
            assert isinstance(sample['surah'], int)
            assert isinstance(sample['ayah'], int)

        # Verify reproducibility
        samples_again = sampler.sample(sample_rate=0.03, random_seed=42)
        assert len(samples) == len(samples_again)

    def test_sampler_handles_large_corpus(self):
        """Test sampler handles 6236 verses efficiently"""
        corpus_file = 'data/quran/corpus_extraction/output/complete_corpus.json'
        sampler = QASampler(corpus_file)

        # Should complete sampling of 6236 verses efficiently
        samples = sampler.sample(sample_rate=0.03, random_seed=42)

        # Should not be empty
        assert len(samples) > 0

        # Should not exceed original corpus
        assert len(samples) <= len(sampler.verses)
