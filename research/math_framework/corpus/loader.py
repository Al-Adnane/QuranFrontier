#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corpus loader for the multi-layer Quranic mathematical framework.

Reads the annotation layers that live directly under ``corpus/``:

1. ``corpus/word_corpus.json`` -- 77,647 words, each with root, word class,
   form number, definite-article flag, occurrence number and semantic fields,
   tagged by surah and verse.
2. ``corpus/verses_raw.json`` -- 6,236 verses with Arabic and English text.
3. ``corpus/chapters.json`` -- the 114 surahs (names, revelation metadata).
4. ``corpus/integrations/verse_clusters.json`` -- 20 topical clusters over the
   6,236 verses.
5. ``corpus/qiraat_variants_selected.json`` -- documented recitation variants
   (Hafs-baseline differential).

The loader is thin: it decodes each file once and groups the word layer by
surah; every statistic lives in :mod:`framework`.
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

# research/math_framework/corpus/loader.py -> parents[3] == repo root, data lives in <root>/corpus
_ROOT = Path(__file__).resolve().parents[3]
_CORPUS_DIR = _ROOT / "data" / "corpus"

_WORDS_PATH = _CORPUS_DIR / "word_corpus.json"
_VERSES_PATH = _CORPUS_DIR / "verses_raw.json"
_CHAPTERS_PATH = _CORPUS_DIR / "chapters.json"
_CLUSTERS_PATH = _CORPUS_DIR / "integrations" / "verse_clusters.json"
_QIRAAT_PATH = _CORPUS_DIR / "qiraat_variants_selected.json"


@dataclass(frozen=True)
class Word:
    """One annotated word of the corpus."""

    id: str
    text: str                 # text_ar_stripped (diacritics removed)
    verse_key: str            # e.g. "1:1"
    surah: int
    root: str                 # may be empty for particles
    word_class: str
    form: int
    definite_article: bool
    occurrence: int
    semantic_fields: tuple    # tuple[str, ...]


@dataclass
class CorpusLayers:
    """Everything the framework needs, loaded once."""

    words: List[Word]
    by_surah: Dict[int, List[Word]] = field(default_factory=dict)
    chapters: Dict[int, dict] = field(default_factory=dict)
    verses: Dict[str, dict] = field(default_factory=dict)      # verse_key -> verse
    cluster_of: Dict[str, int] = field(default_factory=dict)   # verse_key -> cluster id
    cluster_count: int = 0
    variant_verses_by_surah: Dict[int, int] = field(default_factory=dict)
    variant_meta: Dict = field(default_factory=dict)

    def totals(self) -> Dict[str, int]:
        return {"surahs": len(self.by_surah), "words": len(self.words)}


def _load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"corpus layer not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_layers() -> CorpusLayers:
    """Load every layer into a :class:`CorpusLayers`.

    Raises:
        FileNotFoundError: if a required layer is missing.
        ValueError: if the word layer does not cover exactly 114 surahs.
    """
    raw_words = _load_json(_WORDS_PATH)
    if not isinstance(raw_words, list):
        raise ValueError(f"{_WORDS_PATH}: expected a JSON list")

    words: List[Word] = []
    for w in raw_words:
        words.append(
            Word(
                id=str(w.get("word_id", "")),
                text=str(w.get("text_ar_stripped", "") or ""),
                verse_key=str(w.get("verse_key", "")),
                surah=int(w.get("surah_number", 0) or 0),
                root=str(w.get("root", "") or ""),
                word_class=str(w.get("word_class", "") or ""),
                form=int(w.get("form_number", 0) or 0),
                definite_article=bool(w.get("has_definite_article", False)),
                occurrence=int(w.get("occurrence_number", 0) or 0),
                semantic_fields=tuple(
                    str(f.get("field"))
                    for f in (w.get("semantic_fields") or [])
                    if isinstance(f, dict) and f.get("field")
                ),
            )
        )

    grouped: Dict[int, List[Word]] = defaultdict(list)
    for w in words:
        grouped[w.surah].append(w)
    by_surah = {s: grouped[s] for s in sorted(grouped)}
    if len(by_surah) != 114:
        raise ValueError(f"expected 114 surahs in word layer, got {len(by_surah)}")

    chapters = {int(c["number"]): c for c in _load_json(_CHAPTERS_PATH)}
    verses = {str(v["verse_key"]): v for v in _load_json(_VERSES_PATH)}

    clusters_raw = _load_json(_CLUSTERS_PATH)
    cluster_of = {
        str(k): int(v)
        for k, v in (clusters_raw.get("verse_cluster_assignments") or {}).items()
    }
    cluster_count = len(clusters_raw.get("clusters") or {})

    qiraat = _load_json(_QIRAAT_PATH)
    variant_by_surah: Dict[int, int] = defaultdict(int)
    for verse_key in (qiraat.get("variants") or {}):
        try:
            s = int(str(verse_key).split(":")[0])
        except (ValueError, IndexError):
            continue
        variant_by_surah[s] += 1

    return CorpusLayers(
        words=words,
        by_surah=by_surah,
        chapters=chapters,
        verses=verses,
        cluster_of=cluster_of,
        cluster_count=cluster_count,
        variant_verses_by_surah=dict(variant_by_surah),
        variant_meta=dict(qiraat.get("metadata") or {}),
    )
