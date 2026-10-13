import pytest
from data.quran.corpus_extraction.ontology.morphological_analyzer import MorphologicalAnalyzer


class TestMorphologicalAnalyzer:
    def setup_method(self):
        self.analyzer = MorphologicalAnalyzer()

    def test_extract_roots(self):
        assert self.analyzer.extract_roots('علم') == 'عل'
        assert self.analyzer.extract_roots('مال') == 'ما'

    def test_analyze_morphology(self):
        result = self.analyzer.analyze_morphology('يفعل')
        assert result['word'] == 'يفعل'
        assert 'root' in result
        assert 'is_verb' in result

    def test_extract_affixes(self):
        result = self.analyzer.extract_affixes('الكتاب')
        assert 'prefix' in result
        assert 'suffix' in result

    def test_batch_analyze(self):
        words = ['علم', 'مال', 'أمر']
        results = self.analyzer.batch_analyze(words)
        assert len(results) == 3
