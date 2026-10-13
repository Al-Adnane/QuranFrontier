from data.quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry


class TestExtractorRegistry:
    def setup_method(self):
        self.registry = ExtractorRegistry()

    def test_all_25_extractors_registered(self):
        # Phase 5: Added 5 new science modules (20 + 5 = 25)
        assert len(self.registry.all_extractors()) == 25

    def test_tier1_extractors(self):
        # Phase 5: Added 2 new TIER_1 science modules (6 + 2 = 8)
        tier1 = self.registry.by_tier('TIER_1_CLASSICAL')
        assert len(tier1) == 8

    def test_tier2_extractors(self):
        # Phase 5: Added 3 new TIER_2 science modules (6 + 3 = 9)
        tier2 = self.registry.by_tier('TIER_2_MODERATE')
        assert len(tier2) == 9

    def test_tier3_extractors(self):
        tier3 = self.registry.by_tier('TIER_3_MODERN')
        assert len(tier3) == 6

    def test_tier4_extractors(self):
        tier4 = self.registry.by_tier('TIER_4_SPECULATIVE')
        assert len(tier4) == 2

    def test_each_extractor_has_source(self):
        for name, extractor in self.registry.all_extractors().items():
            assert hasattr(extractor, 'SOURCE'), f"{name} missing SOURCE"

    def test_analyze_verse_runs_all(self):
        results = self.registry.analyze_verse('بسم الله الرحمن الرحيم')
        # Phase 5: 25 extractors (20 + 5 science modules)
        assert len(results) == 25
