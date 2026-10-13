#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corpus loader for the hadith mathematical framework.

Reads ``hadith/corpus/normalized_hadith.json``: 15,152 authenticated hadiths
from Sahih al-Bukhari and Sahih Muslim, each carrying the Arabic text, the
English translation, the collection/book provenance, a narrator chain, and any
cross-referenced Quran verses.

The loader is deliberately thin: it decodes the JSON once and groups hadiths by
collection and book, leaving all statistics to :mod:`framework`.
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

# research/math_framework/hadith/loader.py -> parents[3] == repo root, data lives in <root>/hadith
_ROOT = Path(__file__).resolve().parents[3]
_HADITH_DIR = _ROOT / "core" / "hadith"
# The hadith corpus was consolidated into data/corpus/ (see data/MANIFEST.md)
_CORPUS_PATH = _ROOT / "core" / "hadith" / "corpus" / "normalized_hadith.json"


@dataclass(frozen=True)
class Narrator:
    """One link of an isnad chain, reduced to what the framework needs."""

    name: str          # raw chain entry (may carry the transmitted-form prefix)
    clean: str         # diacritics stripped; used as the graph node label


@dataclass(frozen=True)
class Hadith:
    """One hadith, reduced to the fields the framework consumes."""

    id: str
    source: str            # sahih_bukhari / sahih_muslim
    collection: str        # human name
    book: int              # book_number
    number: int            # hadith_number
    grade: str
    text: str              # Arabic (diacritics present)
    text_en: str           # English
    chain: tuple           # tuple[Narrator, ...]
    verses: tuple          # tuple[str, ...] of linked verse keys (QURAN_s_a)

    @property
    def chain_length(self) -> int:
        """Number of narrators in the isnad chain."""
        return len(self.chain)


@dataclass
class HadithCorpus:
    """Everything the framework needs, loaded once."""

    hadiths: List[Hadith]
    by_collection: Dict[str, List[Hadith]] = field(default_factory=dict)
    by_book: Dict[tuple, List[Hadith]] = field(default_factory=dict)

    def totals(self) -> Dict[str, int]:
        """Corpus-wide totals used as denominators in layer H7."""
        return {
            "hadiths": len(self.hadiths),
            "collections": len(self.by_collection),
            "books": len(self.by_book),
        }


def _clean_name(raw: str) -> str:
    """Strip Arabic diacritics from a narrator name for use as a graph node.

    The chain entries in this corpus occasionally keep the transmitted-form
    prefix (e.g. ``: حَدَّثَنَا سُفْيَانُ``).  We strip combining marks so the
    same narrator spelled with and without vocalisation maps to one node.
    """
    import unicodedata

    out = []
    for ch in raw:
        if unicodedata.category(ch) == "Mn":
            continue
        out.append(ch)
    return "".join(out).strip(" \u060c:.").strip()


def load_corpus() -> HadithCorpus:
    """Load every hadith into a :class:`HadithCorpus`.

    Returns:
        A fully populated :class:`HadithCorpus`, grouped by collection and by
        ``(collection, book)``.

    Raises:
        FileNotFoundError: if the corpus file is missing.
        ValueError: if the payload is malformed.
    """
    if _CORPUS_PATH.exists():
        payload = json.loads(_CORPUS_PATH.read_text(encoding="utf-8"))
    elif Path(str(_CORPUS_PATH) + ".gz").exists():
        import gzip
        with gzip.open(str(_CORPUS_PATH) + ".gz", "rt", encoding="utf-8") as _f:
            payload = json.load(_f)
    else:
        raise FileNotFoundError(f"hadith corpus not found: {_CORPUS_PATH}")
    raw = payload.get("hadiths")
    if not isinstance(raw, list):
        raise ValueError(f"{_CORPUS_PATH}: missing 'hadiths' list")

    hadiths: List[Hadith] = []
    for item in raw:
        chain = tuple(
            Narrator(name=str(n.get("name", "")),
                     clean=_clean_name(str(n.get("name", ""))))
            for n in (item.get("narrator_chain") or [])
        )
        verses = tuple(str(v) for v in (item.get("all_related_verses") or []))
        hadiths.append(
            Hadith(
                id=str(item.get("id", "")),
                source=str(item.get("source", "")),
                collection=str(item.get("collection_name", "")),
                book=int(item.get("book_number", 0) or 0),
                number=int(item.get("hadith_number", 0) or 0),
                grade=str(item.get("grade", "")),
                text=str(item.get("hadith_text", "") or ""),
                text_en=str(item.get("hadith_text_english", "") or ""),
                chain=chain,
                verses=verses,
            )
        )

    by_collection: Dict[str, List[Hadith]] = defaultdict(list)
    by_book: Dict[tuple, List[Hadith]] = defaultdict(list)
    for h in hadiths:
        by_collection[h.source].append(h)
        by_book[(h.source, h.book)].append(h)

    return HadithCorpus(
        hadiths=hadiths,
        by_collection=dict(by_collection),
        by_book=dict(by_book),
    )


def corpus_metadata() -> Dict:
    """Return the ``metadata`` block of the hadith corpus file."""
    payload = json.loads(_CORPUS_PATH.read_text(encoding="utf-8"))
    return dict(payload.get("metadata", {}))
