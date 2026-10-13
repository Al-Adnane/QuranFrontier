from data.quran.corpus_extraction.ontology.embryology_extractor import EmbryologyExtractor
from data.quran.corpus_extraction.ontology.phonosemantics_analyzer import PhonosemanticsAnalyzer


class TestEmbryologyExtractor:
    def test_nutfah_detected(self):
        e = EmbryologyExtractor()
        result = e.extract('مِن نُّطْفَةٍ خَلَقَهُ')
        stages = [s['stage_arabic'] for s in result['stages']]
        assert 'نطفة' in stages

    def test_mandatory_disclaimer_present(self):
        e = EmbryologyExtractor()
        result = e.extract('test')
        assert 'mandatory_disclaimer' in result
        assert len(result['mandatory_disclaimer']) > 50

    def test_scholarly_tier(self):
        e = EmbryologyExtractor()
        assert e.extract('test')['scholarly_tier'] == 'TIER_4_SPECULATIVE'

    def test_classical_meaning_separate_from_modern(self):
        e = EmbryologyExtractor()
        result = e.extract('مِن نُّطْفَةٍ')
        for s in result['stages']:
            assert 'classical_meaning' in s
            assert 'modern_scientific_claim' in s

    def test_five_stages_complete(self):
        # Ansari-validated: 23:14 has 5 stages — nutfah, alaqa, mudgha, izam, lahm
        e = EmbryologyExtractor()
        assert len(e.EMBRYOLOGICAL_TERMS) == 5
        assert 'لحم' in e.EMBRYOLOGICAL_TERMS  # Lahm (flesh) — 5th stage

    def test_lahm_detected(self):
        e = EmbryologyExtractor()
        result = e.extract('فَكَسَوْنَا الْعِظَامَ لَحْمًا')  # 23:14 — clothed bones with flesh
        stages = [s['stage_arabic'] for s in result['stages']]
        assert 'لحم' in stages


class TestPhonosemanticsAnalyzer:
    def test_scholarly_tier(self):
        p = PhonosemanticsAnalyzer()
        assert p.analyze('نور')['scholarly_tier'] == 'TIER_4_SPECULATIVE'

    def test_mandatory_disclaimer_present(self):
        p = PhonosemanticsAnalyzer()
        result = p.analyze('test')
        assert 'mandatory_disclaimer' in result

    def test_phoneme_distribution(self):
        p = PhonosemanticsAnalyzer()
        result = p.analyze('نور النور')
        assert 'phoneme_counts' in result
