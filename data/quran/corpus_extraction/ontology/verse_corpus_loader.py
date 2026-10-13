"""
Load Quranic verses from the consolidated corpus JSON.

Loads all 6,236 verses from verse_to_concepts.json with:
- Arabic text (verse_text_ar)
- English translation (verse_text)
- Verse reference (surah:ayah)

Ensures consistent format and proper sorting.
"""

import json
from pathlib import Path
from typing import List, Dict, Any


class VerseCorpusLoader:
    """Loads and parses Quranic verses from corpus JSON."""

    def __init__(self, corpus_path: str = None):
        """
        Initialize loader with corpus path.

        Args:
            corpus_path: Path to verse_to_concepts.json.
                        Defaults to standard location.
        """
        if corpus_path is None:
            corpus_path = str(Path(__file__).resolve().parents[4]) + '/data/quran/corpus_extraction/ontology/verse_to_concepts.json'
        self.corpus_path = Path(corpus_path)

    def load(self) -> List[Dict[str, Any]]:
        """
        Load verses from corpus JSON.

        Returns:
            List of verses sorted by surah then ayah.
            Each verse has: surah, ayah, text, full_reference

        Format:
            {
                'surah': int (1-114),
                'ayah': int (1+),
                'text': str (Arabic text),
                'full_reference': str ('surah:ayah')
            }
        """
        with open(self.corpus_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Extract verse concept mappings
        mappings = data.get('verse_concept_mappings', [])

        verses = []
        for mapping in mappings:
            # Parse verse_id like "1:1" to surah and ayah
            verse_id = mapping['verse_id']
            surah_str, ayah_str = verse_id.split(':')
            surah = int(surah_str)
            ayah = int(ayah_str)

            verse = {
                'surah': surah,
                'ayah': ayah,
                'text': mapping['verse_text_ar'],  # Arabic text
                'full_reference': verse_id,
            }
            verses.append(verse)

        # Sort by surah, then ayah
        verses.sort(key=lambda v: (v['surah'], v['ayah']))

        return verses
