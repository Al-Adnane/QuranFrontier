from data.quran.corpus_extraction.ontology.emotional_valence_extractor import EmotionalValenceExtractor


class TestEmotionalValenceExtractor:
    def setup_method(self):
        self.extractor = EmotionalValenceExtractor()

    def test_hope_detected(self):
        result = self.extractor.extract('إن الله غفور رحيم')
        assert 'Hope/Raja' in result['valences']

    def test_fear_detected(self):
        result = self.extractor.extract('واتقوا الله واعلموا أن الله شديد العقاب')
        assert 'Fear/Khauf' in result['valences']

    def test_scholarly_tier(self):
        result = self.extractor.extract('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_subjective_caveat(self):
        result = self.extractor.extract('test')
        assert 'interpretive_caveat' in result

    def test_dominant_valence(self):
        result = self.extractor.extract('إن الله غفور رحيم')
        assert result['dominant_valence'] is not None
