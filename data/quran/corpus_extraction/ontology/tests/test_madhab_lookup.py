import pytest
from data.quran.corpus_extraction.ontology.madhab_lookup import MadhahRulingLookup


class TestMadhahRulingLookup:
    def setup_method(self):
        self.lookup = MadhahRulingLookup()

    def test_get_ruling_by_madhab(self):
        result = self.lookup.get_ruling_by_madhab('prayer', 'Hanafi')
        assert result == 'Five daily'

    def test_get_ruling_not_found(self):
        result = self.lookup.get_ruling_by_madhab('unknown', 'Hanafi')
        assert result is None

    def test_compare_madhabs(self):
        result = self.lookup.compare_madhabs('prayer')
        assert len(result) == 4
        assert result['Hanafi'] == 'Five daily'

    def test_find_consensus_true(self):
        result = self.lookup.find_consensus('prayer')
        assert result is True

    def test_find_consensus_false(self):
        self.lookup.register_ruling('Hanafi', 'prayer', 'Different')
        result = self.lookup.find_consensus('prayer')
        assert result is False

    def test_register_ruling(self):
        success = self.lookup.register_ruling('Hanafi', 'hajj', 'Pilgrimage')
        assert success is True
        assert self.lookup.get_ruling_by_madhab('hajj', 'Hanafi') == 'Pilgrimage'
