#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corpus loader for the multi-layer Quranic mathematical framework.

Reads the annotation layers that live directly under ``corpus/``:

1. the quran.ai word morphology (``quran/_morphology.py``) -- 77,429 words, each
   with its root and word class. ``corpus/word_corpus.json`` is not used: its roots
   and semantic fields are wrong (see ``_morphology``).
2. ``corpus/verses_raw.json(.gz)`` -- 6,236 verses with Arabic and English text.
3. ``corpus/chapters.json`` -- the 114 surahs (names, revelation metadata).
4. ``corpus/integrations/verse_clusters.json`` -- 20 topical clusters over the
   6,236 verses.
5. ``corpus/qiraat_variants_selected.json`` -- documented recitation variants
   (Hafs-baseline differential).

The loader is thin: it decodes each file once and groups the word layer by
surah; every statistic lives in :mod:`framework`.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

# research/math/corpus/loader.py -> repo root via _paths
from .._paths import ROOT as _ROOT
from ..quran._morphology import load_json as _load_json, words as _morphology
from ..quran.alphabet import normalize_to_alphabet

_CORPUS_DIR = _ROOT / "data" / "corpus"

_VERSES_PATH = _CORPUS_DIR / "verses_raw.json"
_CHAPTERS_PATH = _CORPUS_DIR / "chapters.json"
_CLUSTERS_PATH = _CORPUS_DIR / "integrations" / "verse_clusters.json"
_QIRAAT_PATH = _CORPUS_DIR / "qiraat_variants_selected.json"


@dataclass(frozen=True)
class Word:
    """One annotated word of the corpus."""

    text: str                 # the word as written in the verse
    verse_key: str            # e.g. "1:1"
    surah: int
    root: str                 # may be empty for particles
    word_class: str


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


# written as two tokens, one word in the morphology (2:181, 8:6, 13:37; 37:130)
_ONE_WORD = {("بعد", "ما"), ("ال", "ياسين")}


def _tokens(text: str, count: int, verse_key: str) -> List[str]:
    """The verse's words as written, one per morphology word (marks dropped)."""
    toks = [t for t in text.split() if normalize_to_alphabet(t)]
    if len(toks) != count:
        for i, pair in enumerate(zip(toks, toks[1:])):
            if tuple(map(normalize_to_alphabet, pair)) in _ONE_WORD:
                toks[i:i + 2] = [" ".join(pair)]
                break
    if len(toks) != count:
        raise ValueError(f"{verse_key}: {len(toks)} written words, {count} in the morphology")
    return toks


def load_layers() -> CorpusLayers:
    """Load every layer into a :class:`CorpusLayers`.

    Raises:
        FileNotFoundError: if a required layer is missing.
        ValueError: if the word layer does not cover exactly 114 surahs.
    """
    verses = {str(v["verse_key"]): v for v in _load_json(_VERSES_PATH)}
    words: List[Word] = []
    for surah in range(1, 115):
        for vk, ws in _morphology(surah).items():
            for t, w in zip(_tokens(verses[vk]["text_ar"], len(ws), vk), ws):
                words.append(Word(text=t, verse_key=vk, surah=surah,
                                  root=w.root or "", word_class=w.cls))

    grouped: Dict[int, List[Word]] = defaultdict(list)
    for w in words:
        grouped[w.surah].append(w)
    by_surah = {s: grouped[s] for s in sorted(grouped)}
    if len(by_surah) != 114:
        raise ValueError(f"expected 114 surahs in word layer, got {len(by_surah)}")

    chapters = {int(c["number"]): c for c in _load_json(_CHAPTERS_PATH)}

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
