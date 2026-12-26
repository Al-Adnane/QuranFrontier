from typing import List, Dict


class MorphologicalAnalyzer:
    """Analyze Arabic morphological structure in Quranic text."""

    def __init__(self):
        """Initialize analyzer."""
        pass

    def extract_roots(self, word: str) -> str:
        """Extract 3-letter root from Arabic word.

        Common Quranic roots: علم (knowledge), مال (property), أمر (command),
        نور (light), قلب (heart), جسد (body), روح (spirit)

        For now: Return first 2 chars if word length >= 2, else return word.
        """
        return word[:2] if len(word) >= 2 else word

    def analyze_morphology(self, word: str) -> Dict:
        """Analyze morphological structure.

        Return dict with:
        - root: extracted root
        - length: word length
        - is_verb: True if contains verb patterns
        - is_noun: True if contains noun patterns
        - is_particle: True if is preposition/conjunction
        """
        root = self.extract_roots(word)
        # Simple pattern matching for demo
        is_verb = any(char in word for char in 'يفعل')
        is_noun = not is_verb
        is_particle = len(word) <= 2

        return {
            'word': word,
            'root': root,
            'length': len(word),
            'is_verb': is_verb,
            'is_noun': is_noun,
            'is_particle': is_particle
        }

    def extract_affixes(self, word: str) -> Dict:
        """Extract prefix/suffix affixes.

        Return dict with:
        - prefix: extracted prefix (or empty)
        - root: middle part
        - suffix: extracted suffix (or empty)
        """
        prefix = word[0] if len(word) > 0 and word[0] in 'الب' else ''
        root = word[len(prefix):len(word)-1] if len(word) > 2 else word
        suffix = word[-1] if len(word) > 2 and word[-1] in 'ةها' else ''

        return {
            'prefix': prefix,
            'root': root,
            'suffix': suffix
        }

    def batch_analyze(self, words: List[str]) -> List[Dict]:
        """Analyze multiple words.

        Return list of dicts from analyze_morphology().
        """
        return [self.analyze_morphology(w) for w in words]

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
