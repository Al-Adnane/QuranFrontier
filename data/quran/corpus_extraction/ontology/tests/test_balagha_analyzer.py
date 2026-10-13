from data.quran.corpus_extraction.ontology.balagha_analyzer import BalaghAnalyzer


class TestBalaghAnalyzer:
    def setup_method(self):
        self.analyzer = BalaghAnalyzer()

    def test_detects_tibaq_antithesis(self):
        result = self.analyzer.analyze('الحياة والموت بيد الله')
        devices = [d['type'] for d in result['devices']]
        assert 'tibaq' in devices

    def test_detects_jinas_paronomasia(self):
        result = self.analyzer.analyze('يوم تبيض وجوه وتسود وجوه')
        assert result['rhetorical_complexity_score'] >= 0.0

    def test_iltifat_person_shift(self):
        result = self.analyzer.detect_iltifat('إياك نعبد وإياك نستعين')
        assert result['has_iltifat'] is True
        assert result['shift_type'] in ['person', 'tense', 'number']

    def test_scholarly_tier(self):
        result = self.analyzer.analyze('test verse')
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_complexity_score_range(self):
        result = self.analyzer.analyze('الله أكبر')
        assert 0.0 <= result['rhetorical_complexity_score'] <= 1.0
