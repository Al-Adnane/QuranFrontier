from data.quran.corpus_extraction.ontology.geographic_tagger import GeographicTagger


class TestGeographicTagger:
    def setup_method(self):
        self.tagger = GeographicTagger()

    def test_mecca_detected(self):
        result = self.tagger.tag('وَإِذْ جَعَلْنَا الْبَيْتَ مَثَابَةً')
        places = [p['name_english'] for p in result['places']]
        assert 'Mecca (Al-Bayt)' in places

    def test_coordinates_present(self):
        result = self.tagger.tag('مكة')
        for p in result['places']:
            assert 'lat' in p and 'lon' in p

    def test_scholarly_tier(self):
        result = self.tagger.tag('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_sinai_detected(self):
        result = self.tagger.tag('وَالطُّورِ')
        places = [p['name_arabic'] for p in result['places']]
        assert 'الطور' in places
