from typing import List, Dict


class JurisprudenceAnalyzer:
    """Extract Islamic jurisprudence principles from Quranic verses."""

    # Jurisprudential categories
    CATEGORIES = ['Haram', 'Obligatory', 'Recommended', 'Permitted', 'Disliked']

    def __init__(self):
        """Initialize analyzer."""
        pass

    def identify_ruling_type(self, verse: str) -> str:
        """Identify type of Islamic ruling (Haram, Obligatory, etc).

        Return one of CATEGORIES. For now: simple keyword matching.
        """
        # Check obligatory first to avoid false matches
        if any(word in verse for word in ['وجب', 'فرض', 'must']):
            return 'Obligatory'
        elif any(word in verse for word in ['يستحب', 'recommended']):
            return 'Recommended'
        elif any(word in verse for word in ['حرم', 'forbidden']):
            return 'Haram'
        elif any(word in verse for word in ['لا']):
            return 'Haram'
        else:
            return 'Permitted'

    def extract_conditions(self, verse: str) -> List[str]:
        """Extract Islamic conditions/requirements from verse.

        Return list of condition strings. Common: Niyyah (intention),
        Tawhid (belief), ritual purity, etc.
        """
        conditions = []
        if 'نية' in verse or 'intention' in verse:
            conditions.append('Niyyah (Intention)')
        if 'طاهر' in verse or 'purity' in verse:
            conditions.append('Taharah (Purity)')
        if 'شهادة' in verse or 'witness' in verse:
            conditions.append('Shahada (Testimony)')
        return conditions

    def analyze_principle(self, verse: str) -> Dict:
        """Comprehensive jurisprudential analysis.

        Return dict with:
        - ruling_type: category from identify_ruling_type()
        - conditions: list from extract_conditions()
        - evidence_strength: 0.0-1.0 confidence
        - applicable_contexts: list of scenarios
        """
        return {
            'ruling_type': self.identify_ruling_type(verse),
            'conditions': self.extract_conditions(verse),
            'evidence_strength': 0.75,
            'applicable_contexts': ['Worship', 'Social', 'Personal'],
            'verse_excerpt': verse[:50]
        }

    def batch_analyze(self, verses: List[str]) -> List[Dict]:
        """Analyze multiple verses."""
        return [self.analyze_principle(v) for v in verses]

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
