#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corpus and metadata loaders for the surah mathematical framework.

Three sources are read, all of them already present in this repository:

1. ``quran/normalized_quran.json`` -- symlink to
   ``corpus/normalized_quran_searchable.json``; 6,236 ayahs with
   ``text_ar_searchable``.
2. ``corpus/chapters.json`` -- revelation order, page span,
   ``bismillah_pre``, translated name, per surah.
3. ``islamic/quran_core/src/data/quran_metadata.py`` -- ``VERSE_COUNTS`` and
   ``SURAH_METADATA`` (revelation class, surah type, themes).

The third file lives under ``quran_core`` (underscore) and is loaded with
:mod:`importlib` straight from its path rather than imported, so the loader
does not depend on the package being importable; the module only defines
constants and two assertions, so executing it has no side effects.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Dict, List

# research/math_framework/quran/loader.py -> parents[3] == repo root, data lives in <root>/quran
_QURAN_DIR = Path(__file__).resolve().parents[3] / "data" / "quran"
_ROOT = Path(__file__).resolve().parents[3]

# Symlink inside the quran folder; resolves to corpus/normalized_quran_searchable.json
_VERSES_PATH = Path(__file__).resolve().parents[3] / "data" / "corpus" / "normalized_quran_searchable.json"
_CHAPTERS_PATH = Path(__file__).resolve().parents[3] / "data" / "corpus" / "chapters.json"
_METADATA_PATH = _ROOT / "core" / "islamic" / "quran_core" / "src" / "data" / "quran_metadata.py"


@dataclass(frozen=True)
class Ayah:
    """One ayah of the corpus, reduced to what the framework needs."""

    surah: int
    ayah: int
    text: str  # text_ar_searchable: diacritics stripped, no English markup

    @property
    def key(self) -> str:
        """Canonical ``surah_ayah`` identifier used across the repository."""
        return f"{self.surah}_{self.ayah}"


@dataclass
class Corpus:
    """Everything the framework needs, loaded once."""

    #: all ayahs, ordered by (surah, ayah)
    ayahs: List[Ayah]
    #: surah number -> its ayahs in order
    by_surah: Dict[int, List[Ayah]] = field(default_factory=dict)
    #: surah number -> corpus/chapters.json entry
    chapters: Dict[int, dict] = field(default_factory=dict)
    #: surah number -> SURAH_METADATA entry
    metadata: Dict[int, dict] = field(default_factory=dict)
    #: surah number -> VERSE_COUNTS entry (canonical ayah count)
    verse_counts: Dict[int, int] = field(default_factory=dict)

    def totals(self) -> Dict[str, int]:
        """Corpus-wide totals used as denominators in layer L7."""
        return {"surahs": len(self.by_surah), "ayahs": len(self.ayahs)}


_metadata_module: ModuleType | None = None


def load_surah_metadata() -> ModuleType:
    """Load ``islamic/quran_core/src/data/quran_metadata.py`` via importlib.

    The result is cached at module level, so repeated calls return the same
    module object.

    Returns:
        The module, exposing ``VERSE_COUNTS``, ``SURAH_METADATA``,
        ``TOTAL_SURAHS``, ``TOTAL_VERSES``, ``TOTAL_WORDS``, ``TOTAL_LETTERS``.

    Raises:
        FileNotFoundError: if the metadata file is missing.
    """
    global _metadata_module
    if _metadata_module is not None:
        return _metadata_module

    path = _METADATA_PATH
    if not path.exists():
        raise FileNotFoundError(f"quran metadata module not found: {path}")

    spec = importlib.util.spec_from_file_location("qf_quran_metadata", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot create import spec for {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    _metadata_module = module
    return module


def load_chapters() -> Dict[int, dict]:
    """Load ``corpus/chapters.json`` keyed by surah number.

    Returns:
        Mapping ``1..114 -> entry`` with ``revelation_order``,
        ``revelation_place``, ``pages``, ``bismillah_pre`` and the names.

    Raises:
        FileNotFoundError: if the file is missing.
        ValueError: if it does not contain exactly 114 entries.
    """
    if not _CHAPTERS_PATH.exists():
        raise FileNotFoundError(f"chapters file not found: {_CHAPTERS_PATH}")
    raw = json.loads(_CHAPTERS_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError(f"{_CHAPTERS_PATH} must contain a JSON list")
    chapters = {int(entry["number"]): entry for entry in raw}
    if len(chapters) != 114:
        raise ValueError(f"expected 114 chapters, got {len(chapters)}")
    return chapters


def load_corpus() -> Corpus:
    """Load ayahs, chapters and metadata into a single :class:`Corpus`.

    Ayahs are grouped by surah and sorted by ayah number, so a surah's ayah
    order is the canonical sequence for layer L4.

    Returns:
        A fully populated :class:`Corpus`.

    Raises:
        FileNotFoundError: if any of the three sources is missing.
        ValueError: if surah coverage is not exactly 114.
    """
    _plain = _VERSES_PATH
    _gz = Path(str(_VERSES_PATH) + ".gz")
    if _plain.exists():
        payload = json.loads(_plain.read_text(encoding="utf-8"))
    elif _gz.exists():
        import gzip
        with gzip.open(str(_gz), "rt", encoding="utf-8") as _f:
            payload = json.load(_f)
    else:
        raise FileNotFoundError(
            f"verse corpus not found at {_plain} or {_gz} "
            f"(expected data/corpus/merged_corpus.json{'.gz' if True else ''})"
        )
    raw_verses = payload.get("verses")
    if not isinstance(raw_verses, list):
        raise ValueError(f"{_VERSES_PATH}: missing 'verses' list")

    ayahs = [
        Ayah(
            surah=int(v["surah_number"]),
            ayah=int(v["ayah_number"]),
            text=v.get("text_ar_searchable") or v.get("text_ar") or "",
        )
        for v in raw_verses
    ]
    ayahs.sort(key=lambda a: (a.surah, a.ayah))

    grouped: Dict[int, List[Ayah]] = defaultdict(list)
    for a in ayahs:
        grouped[a.surah].append(a)
    by_surah = {s: grouped[s] for s in sorted(grouped)}
    if len(by_surah) != 114:
        raise ValueError(f"expected 114 surahs in corpus, got {len(by_surah)}")

    meta_module = load_surah_metadata()

    return Corpus(
        ayahs=ayahs,
        by_surah=by_surah,
        chapters=load_chapters(),
        metadata=dict(meta_module.SURAH_METADATA),
        verse_counts=dict(meta_module.VERSE_COUNTS),
    )


def per_surah_counts(ayahs: List[Ayah]) -> Counter:
    """Count ayahs per surah for an arbitrary ayah list.

    Args:
        ayahs: any subset of the corpus.

    Returns:
        ``Counter`` mapping surah number to ayah count.
    """
    return Counter(a.surah for a in ayahs)

