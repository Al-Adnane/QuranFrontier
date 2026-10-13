from data.quran.corpus_extraction.ontology.qiraat_analyzer import QiraatAnalyzer


class TestQiraatAnalyzer:
    def setup_method(self):
        self.analyzer = QiraatAnalyzer()

    def test_known_variant_verse(self):
        result = self.analyzer.get_variants(1, 4)
        assert len(result['variants']) >= 2
        assert result['has_semantic_divergence'] is not None

    def test_wudu_verse_fiqh_impact(self):
        result = self.analyzer.get_variants(5, 6)
        assert result['has_fiqh_impact'] is True

    def test_scholarly_tier(self):
        result = self.analyzer.get_variants(1, 1)
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_no_variant_verse(self):
        result = self.analyzer.get_variants(112, 1)
        assert isinstance(result['variants'], list)

    def test_variant_has_reader_attribution(self):
        result = self.analyzer.get_variants(1, 4)
        for v in result['variants']:
            assert 'reader' in v
