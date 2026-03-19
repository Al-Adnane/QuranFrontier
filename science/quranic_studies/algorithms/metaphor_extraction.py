"""Metaphor extraction from Quranic text using pattern matching."""

import re
from typing import List, Dict, Tuple

# Figurative language markers in Arabic
FIGURATIVE_MARKERS = [
    'كأن', 'مثل', 'شبه', 'يشبه', 'كما', 'سبيل',  # simile markers
    'استعار', 'ترشيح', 'تجريد',                     # metaphor markers
    'كناية', 'مجاز',                                 # metonymy/figure
]

METAPHOR_ROOT_PATTERNS = [
    r'\bن\w\wر\b',   # light/nur roots
    r'\bظل\w*\b',    # shadow roots
    r'\bجر\w*\b',    # flow roots
]


class MetaphorExtractor:
    """Extract metaphorical expressions from Arabic Quranic text."""

    def extract_metaphors(self, text: str) -> List[Dict]:
        """Extract metaphorical expressions from Arabic text.

        Args:
            text: Quranic Arabic text

        Returns:
            List of dicts with keys: marker, type, position, context
        """
        results = []
        for marker in FIGURATIVE_MARKERS:
            if marker in text:
                idx = text.index(marker)
                results.append({
                    'marker': marker,
                    'type': self._classify_marker(marker),
                    'position': idx,
                    'context': text[max(0, idx-20):idx+30]
                })
        return results

    def _classify_marker(self, marker: str) -> str:
        """Classify marker as simile or metaphor.

        Args:
            marker: Arabic figurative language marker

        Returns:
            'simile' or 'metaphor'
        """
        simile = ['كأن', 'مثل', 'شبه', 'يشبه', 'كما', 'سبيل']
        return 'simile' if marker in simile else 'metaphor'

    def get_figurative_density(self, text: str) -> float:
        """Return ratio of figurative expressions to total words.

        Args:
            text: Quranic text

        Returns:
            Float between 0.0 and 1.0
        """
        words = text.split()
        if not words:
            return 0.0
        metaphors = self.extract_metaphors(text)
        return len(metaphors) / len(words)

    def identify_image_clusters(self, texts: List[str]) -> Dict[str, List[str]]:
        """Group texts by dominant metaphor markers.

        Args:
            texts: List of Quranic text passages

        Returns:
            Dict mapping marker to list of texts containing that marker
        """
        clusters = {}
        for text in texts:
            metaphors = self.extract_metaphors(text)
            if metaphors:
                key = metaphors[0]['marker']
                if key not in clusters:
                    clusters[key] = []
                clusters[key].append(text)
        return clusters

    def extract_root_patterns(self, text: str) -> List[Dict]:
        """Extract Arabic root patterns matching METAPHOR_ROOT_PATTERNS.

        Args:
            text: Quranic text

        Returns:
            List of dicts with keys: pattern, match, position, context
        """
        results = []
        for pattern in METAPHOR_ROOT_PATTERNS:
            matches = re.finditer(pattern, text)
            for match in matches:
                results.append({
                    'pattern': pattern,
                    'match': match.group(),
                    'position': match.start(),
                    'context': text[max(0, match.start()-10):match.end()+10]
                })
        return results

    def rank_metaphors_by_frequency(self, texts: List[str]) -> List[Tuple[str, int]]:
        """Rank metaphors in corpus by frequency.

        Args:
            texts: List of Quranic text passages

        Returns:
            List of (marker, frequency) tuples sorted by frequency descending
        """
        freq = {}
        for text in texts:
            metaphors = self.extract_metaphors(text)
            for m in metaphors:
                marker = m['marker']
                freq[marker] = freq.get(marker, 0) + 1
        return sorted(freq.items(), key=lambda x: x[1], reverse=True)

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
