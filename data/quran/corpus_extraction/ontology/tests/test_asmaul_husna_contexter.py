from data.quran.corpus_extraction.ontology.asmaul_husna_contexter import AsmaulHusnaContexter


class TestAsmaulHusnaContexter:
    def setup_method(self):
        self.contexter = AsmaulHusnaContexter()

    def test_explicit_name_detected(self):
        result = self.contexter.extract_names('بسم الله الرحمن الرحيم')
        names = [n['name_arabic'] for n in result['divine_names']]
        assert 'الرحمن' in names
        assert 'الرحيم' in names

    def test_implied_name_detected(self):
        result = self.contexter.extract_names('وَيَرْزُقُهُ مِنْ حَيْثُ لَا يَحْتَسِبُ')
        implied = [n['name_arabic'] for n in result['divine_names'] if n['occurrence'] == 'implied']
        assert 'الرزاق' in implied

    def test_scholarly_tier(self):
        result = self.contexter.extract_names('الله أكبر')
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_name_has_meaning(self):
        result = self.contexter.extract_names('بسم الله الرحمن الرحيم')
        for n in result['divine_names']:
            assert n['meaning_english'] != ''
