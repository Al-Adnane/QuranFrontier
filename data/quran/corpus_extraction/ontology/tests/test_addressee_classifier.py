from data.quran.corpus_extraction.ontology.addressee_classifier import AddresseeClassifier


class TestAddresseeClassifier:
    def setup_method(self):
        self.clf = AddresseeClassifier()

    def test_believers_address(self):
        result = self.clf.classify('يَا أَيُّهَا الَّذِينَ آمَنُوا')
        assert result['primary_addressee'] == 'Believers'

    def test_people_of_book(self):
        result = self.clf.classify('يَا أَهْلَ الْكِتَابِ')
        assert result['primary_addressee'] == 'People of the Book'

    def test_prophet_address(self):
        result = self.clf.classify('يَا أَيُّهَا النَّبِيُّ')
        assert result['primary_addressee'] == 'Prophet'

    def test_universal_address(self):
        result = self.clf.classify('يَا أَيُّهَا النَّاسُ')
        assert result['primary_addressee'] == 'Universal (All Humanity)'

    def test_scholarly_tier(self):
        result = self.clf.classify('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'
