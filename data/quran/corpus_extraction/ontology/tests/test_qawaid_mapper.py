from data.quran.corpus_extraction.ontology.qawaid_mapper import QawaidMapper


class TestQawaidMapper:
    def setup_method(self):
        self.mapper = QawaidMapper()

    def test_harm_maxim(self):
        result = self.mapper.extract_maxims('لا ضرر ولا ضرار')
        maxims = [m['maxim_arabic'] for m in result['maxims']]
        assert 'الضرر يزال' in maxims

    def test_scholarly_tier(self):
        result = self.mapper.extract_maxims('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_maxim_has_source(self):
        result = self.mapper.extract_maxims('لا ضرر ولا ضرار')
        for m in result['maxims']:
            assert m['source'] != ''

    def test_five_major_maxims_catalogued(self):
        assert len(self.mapper.MAJOR_MAXIMS) >= 5
