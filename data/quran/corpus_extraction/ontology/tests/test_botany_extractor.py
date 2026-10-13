from data.quran.corpus_extraction.ontology.botany_extractor import BotanyExtractor


class TestBotanyExtractor:
    def setup_method(self):
        self.extractor = BotanyExtractor()

    def test_olive_detected(self):
        result = self.extractor.extract('وَالزَّيْتُونَ وَالرُّمَّانَ')
        names = [p['arabic_name'] for p in result['plants']]
        assert 'الزيتون' in names

    def test_taxonomy_id_present(self):
        result = self.extractor.extract('النخل والأعناب')
        for p in result['plants']:
            assert p['taxonomy_id'] != ''

    def test_scholarly_tier(self):
        result = self.extractor.extract('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_bee_verse_flora(self):
        result = self.extractor.extract('ثُمَّ كُلِي مِنْ كُلِّ الثَّمَرَاتِ')
        assert isinstance(result['plants'], list)
