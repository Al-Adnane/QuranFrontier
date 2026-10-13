from data.quran.corpus_extraction.ontology.maqasid_mapper import MaqasidMapper


class TestMaqasidMapper:
    def setup_method(self):
        self.mapper = MaqasidMapper()

    def test_known_objective_inheritance(self):
        result = self.mapper.map_to_maqasid('يوصيكم الله في أولادكم للذكر مثل حظ الأنثيين')
        objectives = [o['objective'] for o in result['maqasid']]
        assert 'Nasl (Lineage/Progeny)' in objectives or 'Mal (Wealth/Property)' in objectives

    def test_intoxicant_maps_to_aql(self):
        result = self.mapper.map_to_maqasid('يسألونك عن الخمر والميسر')
        objectives = [o['objective'] for o in result['maqasid']]
        assert 'Aql (Intellect)' in objectives

    def test_scholarly_tier(self):
        result = self.mapper.map_to_maqasid('الصلاة')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_interpretive_caveat_present(self):
        result = self.mapper.map_to_maqasid('test')
        assert 'interpretive_caveat' in result

    def test_five_objectives_known(self):
        assert len(self.mapper.FIVE_OBJECTIVES) == 5
