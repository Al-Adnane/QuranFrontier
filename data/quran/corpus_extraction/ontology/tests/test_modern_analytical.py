from data.quran.corpus_extraction.ontology.ring_composition_detector import RingCompositionDetector
from data.quran.corpus_extraction.ontology.ecological_ethics_extractor import EcologicalEthicsExtractor
from data.quran.corpus_extraction.ontology.character_network_builder import CharacterNetworkBuilder
from data.quran.corpus_extraction.ontology.pedagogical_grader import PedagogicalGrader
from data.quran.corpus_extraction.ontology.biblical_intertextuality_mapper import BiblicalIntertextualityMapper
from data.quran.corpus_extraction.ontology.translation_variance_mapper import TranslationVarianceMapper


class TestRingCompositionDetector:
    def test_scholarly_tier(self):
        d = RingCompositionDetector()
        assert d.SCHOLARLY_TIER == 'TIER_3_MODERN'

    def test_symmetry_score_range(self):
        d = RingCompositionDetector()
        result = d.analyze_surah(112)
        assert 0.0 <= result['symmetry_score'] <= 1.0

    def test_modern_caveat(self):
        d = RingCompositionDetector()
        result = d.analyze_surah(112)
        assert 'modern_caveat' in result


class TestEcologicalEthicsExtractor:
    def test_khalifah_detected(self):
        e = EcologicalEthicsExtractor()
        result = e.extract('وَإِذْ قَالَ رَبُّكَ لِلْمَلَائِكَةِ إِنِّي جَاعِلٌ فِي الْأَرْضِ خَلِيفَةً')
        principles = [p['principle'] for p in result['ecological_principles']]
        assert 'Khalifah (Stewardship)' in principles

    def test_scholarly_tier(self):
        e = EcologicalEthicsExtractor()
        result = e.extract('test')
        assert result['scholarly_tier'] == 'TIER_3_MODERN'


class TestCharacterNetworkBuilder:
    def test_musa_detected(self):
        c = CharacterNetworkBuilder()
        result = c.get_character_interactions('موسى وفرعون')
        names = [i['character'] for i in result['characters']]
        assert 'Musa (Moses)' in names

    def test_scholarly_tier(self):
        c = CharacterNetworkBuilder()
        result = c.get_character_interactions('test')
        assert result['scholarly_tier'] == 'TIER_3_MODERN'


class TestPedagogicalGrader:
    def test_short_verse_simpler(self):
        p = PedagogicalGrader()
        r1 = p.grade('قُلْ هُوَ اللَّهُ أَحَدٌ')
        r2 = p.grade('يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا تَدَايَنتُم بِدَيْنٍ إِلَىٰ أَجَلٍ مُّسَمًّى فَاكْتُبُوهُ')
        assert r1['complexity_score'] < r2['complexity_score']

    def test_scholarly_tier(self):
        p = PedagogicalGrader()
        assert p.grade('test')['scholarly_tier'] == 'TIER_3_MODERN'


class TestBiblicalIntertextualityMapper:
    def test_known_parallel(self):
        b = BiblicalIntertextualityMapper()
        result = b.map_parallels(12, 4)
        assert len(result['parallels']) > 0

    def test_relationship_type(self):
        b = BiblicalIntertextualityMapper()
        result = b.map_parallels(12, 4)
        for p in result['parallels']:
            assert p['relationship'] in ['parallel', 'divergent', 'corrective']

    def test_scholarly_tier(self):
        b = BiblicalIntertextualityMapper()
        result = b.map_parallels(1, 1)
        assert result['scholarly_tier'] == 'TIER_3_MODERN'


class TestTranslationVarianceMapper:
    def test_known_variant_translation(self):
        t = TranslationVarianceMapper()
        result = t.get_translation_variance('خليفة')
        assert len(result['translations']) >= 2

    def test_divergence_score(self):
        t = TranslationVarianceMapper()
        result = t.get_translation_variance('خليفة')
        assert 0.0 <= result['divergence_score'] <= 1.0

    def test_scholarly_tier(self):
        t = TranslationVarianceMapper()
        result = t.get_translation_variance('test')
        assert result['scholarly_tier'] == 'TIER_3_MODERN'
