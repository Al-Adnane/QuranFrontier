import pytest
from data.quran.corpus_extraction.ontology.naskh_mapper import NaskhMapper


class TestNaskhMapper:
    def setup_method(self):
        self.mapper = NaskhMapper()

    def test_known_abrogated_verse(self):
        result = self.mapper.check_abrogation(2, 180)
        assert result['is_mansukh'] is True
        assert result['nasikh_ref'] is not None
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_non_abrogated_verse(self):
        result = self.mapper.check_abrogation(1, 1)
        assert result['is_mansukh'] is False

    def test_abrogation_typology(self):
        result = self.mapper.check_abrogation(2, 180)
        assert result['abrogation_type'] in ['ruling_only', 'recitation_only', 'both']

    def test_scholarly_disagreement_flagged(self):
        result = self.mapper.check_abrogation(2, 234)
        assert 'scholarly_disagreement' in result

    def test_source_attribution(self):
        result = self.mapper.check_abrogation(2, 180)
        assert result['source_attribution'] != ''
