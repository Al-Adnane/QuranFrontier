"""Corpus loading and data preparation utilities for Quranic corpus extraction.

This module provides functions to load the complete Quranic corpus (6,236 verses)
and normalize it for processing by the extraction pipeline.
"""

import json
from typing import List, Dict, Any
from pathlib import Path




def _read_json(path: Path):
    """Read JSON, falling back to the .gz sibling (corpora are compressed)."""
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    gz = Path(str(path) + ".gz")
    if gz.exists():
        import gzip
        with gzip.open(str(gz), "rt", encoding="utf-8") as f:
            return json.load(f)
    return None

def load_quran_corpus() -> List[Dict[str, Any]]:
    """Load the complete Quranic corpus (6,236 verses) from stored data.

    Returns:
        List of verse dictionaries with structure:
        {
            "verse_key": "1:1",
            "surah": 1,
            "ayah": 1,
            "text": "بِسْمِ اللَّهِ...",
            "text_simple": "بسم الله..."
        }

    Raises:
        FileNotFoundError: If corpus data file cannot be found
        json.JSONDecodeError: If corpus data is malformed
        ValueError: If corpus does not contain exactly 6,236 verses
    """
    # Try to load from complete_corpus.json first (already processed)
    corpus_path = Path(__file__).resolve().parents[3] / "data" / "quran" / "corpus_extraction" / "output" / "complete_corpus.json"

    data = _read_json(corpus_path)
    if data is not None:

        # Handle nested structure
        if isinstance(data, dict) and 'verses' in data:
            verses = data['verses']
        elif isinstance(data, list):
            verses = data
        else:
            raise ValueError("Unexpected corpus structure")

        # Normalize to standard format
        normalized = []
        for verse in verses:
            normalized_verse = {
                'verse_key': verse.get('verse_key'),
                'surah': verse.get('surah'),
                'ayah': verse.get('ayah'),
                'text': verse.get('arabic_text', verse.get('text_ar', '')),
                'text_simple': verse.get('text_simple', '')  # Simplified diacritics version
            }
            normalized.append(normalized_verse)

        if len(normalized) != 6236:
            raise ValueError(f"Corpus has {len(normalized)} verses, expected 6,236")

        return normalized

    # Fallback: check if corpus.json exists in data directory
    data_corpus_path = Path(__file__).resolve().parents[3] / "data" / "quran" / "corpus_extraction" / "data" / "corpus.json"
    data = _read_json(data_corpus_path)
    if data is not None:

        if isinstance(data, dict) and 'verses' in data:
            verses = data['verses']
        elif isinstance(data, list):
            verses = data
        else:
            raise ValueError("Unexpected corpus structure")

        if len(verses) != 6236:
            raise ValueError(f"Corpus has {len(verses)} verses, expected 6,236")

        return verses

    raise FileNotFoundError(
        "Quranic corpus not found. Expected locations: "
        f"{corpus_path} or {data_corpus_path}"
    )


def get_verse_by_key(corpus: List[Dict[str, Any]], verse_key: str) -> Dict[str, Any]:
    """Get a specific verse by its key (e.g., "1:1").

    Args:
        corpus: List of verse dictionaries from load_quran_corpus()
        verse_key: Verse key in format "surah:ayah"

    Returns:
        Verse dictionary or empty dict if not found
    """
    for verse in corpus:
        if verse.get('verse_key') == verse_key:
            return verse
    return {}


def get_verses_by_surah(corpus: List[Dict[str, Any]], surah: int) -> List[Dict[str, Any]]:
    """Get all verses in a specific surah.

    Args:
        corpus: List of verse dictionaries from load_quran_corpus()
        surah: Surah number (1-114)

    Returns:
        List of verses in the surah
    """
    return [v for v in corpus if v.get('surah') == surah]


def validate_corpus_structure(corpus: List[Dict[str, Any]]) -> bool:
    """Validate that corpus has correct structure and all required fields.

    Args:
        corpus: Corpus to validate

    Returns:
        True if valid, raises ValueError otherwise

    Raises:
        ValueError: If corpus structure is invalid
    """
    if not isinstance(corpus, list):
        raise ValueError("Corpus must be a list")

    if len(corpus) != 6236:
        raise ValueError(f"Corpus must have exactly 6,236 verses, got {len(corpus)}")

    required_fields = {'verse_key', 'surah', 'ayah', 'text'}

    for i, verse in enumerate(corpus):
        if not isinstance(verse, dict):
            raise ValueError(f"Verse {i} is not a dictionary")

        missing = required_fields - set(verse.keys())
        if missing:
            raise ValueError(f"Verse {i} ({verse.get('verse_key')}) missing fields: {missing}")

    # Verify verse_key format and uniqueness
    verse_keys = set()
    for verse in corpus:
        key = verse.get('verse_key')
        if not isinstance(key, str) or ':' not in key:
            raise ValueError(f"Invalid verse_key format: {key}")

        if key in verse_keys:
            raise ValueError(f"Duplicate verse_key: {key}")

        verse_keys.add(key)

    return True
