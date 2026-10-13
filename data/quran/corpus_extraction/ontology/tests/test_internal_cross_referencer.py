from data.quran.corpus_extraction.ontology.internal_cross_referencer import InternalCrossReferencer


class TestInternalCrossReferencer:
    def setup_method(self):
        self.ref = InternalCrossReferencer()

    def test_known_cross_reference(self):
        result = self.ref.get_cross_references(2, 3)
        assert len(result['references']) > 0

    def test_reference_has_relationship_type(self):
        result = self.ref.get_cross_references(2, 3)
        for r in result['references']:
            assert r['relationship'] in ['explains', 'specifies', 'complements', 'parallels']

    def test_scholarly_tier(self):
        result = self.ref.get_cross_references(1, 1)
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_bidirectional_lookup(self):
        refs_a = self.ref.get_cross_references(2, 3)
        for r in refs_a['references']:
            s, a = r['target_surah'], r['target_ayah']
            back_refs = self.ref.get_cross_references(s, a)
            targets = [(x['target_surah'], x['target_ayah']) for x in back_refs['references']]
            assert (2, 3) in targets
