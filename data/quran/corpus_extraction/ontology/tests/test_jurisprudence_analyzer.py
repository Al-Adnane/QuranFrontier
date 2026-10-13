import pytest
from data.quran.corpus_extraction.ontology.jurisprudence_analyzer import JurisprudenceAnalyzer


class TestJurisprudenceAnalyzer:
    def setup_method(self):
        self.analyzer = JurisprudenceAnalyzer()

    def test_identify_ruling_type_haram(self):
        result = self.analyzer.identify_ruling_type('حرم الخمر')
        assert result == 'Haram'

    def test_identify_ruling_type_obligatory(self):
        result = self.analyzer.identify_ruling_type('فرض الصلاة')
        assert result == 'Obligatory'

    def test_extract_conditions(self):
        result = self.analyzer.extract_conditions('بنية خالصة')
        assert 'Niyyah (Intention)' in result

    def test_analyze_principle(self):
        result = self.analyzer.analyze_principle('فرض الصلاة بنية')
        assert 'ruling_type' in result
        assert 'conditions' in result
        assert result['evidence_strength'] >= 0.0

    def test_batch_analyze(self):
        verses = ['آية 1', 'آية 2']
        results = self.analyzer.batch_analyze(verses)
        assert len(results) == 2
