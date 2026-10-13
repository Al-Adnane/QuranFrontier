import pytest
from data.quran.corpus_extraction.ontology.metaphor_extraction import (
    MetaphorExtractor, FIGURATIVE_MARKERS, METAPHOR_ROOT_PATTERNS
)


class TestMetaphorExtractor:
    """Test metaphor extraction functionality."""

    def setup_method(self):
        self.extractor = MetaphorExtractor()
        self.sample_text = "وَضَرَبَ لَنَا مَثَلاً وَنَسِيَ خَلْقَهُ"

    def test_extract_metaphors(self):
        """Test extracting metaphors from text."""
        result = self.extractor.extract_metaphors(self.sample_text)
        assert isinstance(result, list)
        assert all('marker' in r for r in result)
        assert all('type' in r for r in result)

    def test_classify_marker_simile(self):
        """Test classification of simile markers."""
        assert self.extractor._classify_marker('مثل') == 'simile'
        assert self.extractor._classify_marker('كأن') == 'simile'

    def test_classify_marker_metaphor(self):
        """Test classification of metaphor markers."""
        assert self.extractor._classify_marker('استعار') == 'metaphor'
        assert self.extractor._classify_marker('مجاز') == 'metaphor'

    def test_figurative_density_empty(self):
        """Test density with empty text."""
        assert self.extractor.get_figurative_density("") == 0.0

    def test_figurative_density_with_metaphors(self):
        """Test density calculation."""
        density = self.extractor.get_figurative_density(self.sample_text)
        assert 0.0 <= density <= 1.0

    def test_identify_image_clusters(self):
        """Test clustering texts by metaphor markers."""
        texts = [self.sample_text, "والذين آمنوا"]
        clusters = self.extractor.identify_image_clusters(texts)
        assert isinstance(clusters, dict)

    def test_extract_root_patterns(self):
        """Test extracting Arabic root patterns."""
        text = "الله نور السماوات والأرض"
        results = self.extractor.extract_root_patterns(text)
        assert isinstance(results, list)

    def test_rank_metaphors_by_frequency(self):
        """Test frequency ranking."""
        texts = [self.sample_text, self.sample_text]
        ranked = self.extractor.rank_metaphors_by_frequency(texts)
        assert isinstance(ranked, list)
        if ranked:
            assert ranked[0][1] >= ranked[-1][1]
