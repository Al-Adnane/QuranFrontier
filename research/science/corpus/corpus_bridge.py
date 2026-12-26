#!/usr/bin/env python3
"""Corpus data bridge for QSM (Quranic Scientific Models).

Provides lazy-loaded, cached access to all corpus data sources from
within QSM modules without requiring manual file I/O or large memory
commitments.

Data sources:
    - merged_corpus.json    (59 MB)  — main corpus with verses, chapters, words
    - quran.ai word morphology       — 77,429 words, 1,642 roots, through
      research/math/quran/_morphology.py. word_corpus.json and
      morphological_database.json are not used, and the copies of them inside
      merged_corpus.json are replaced on load: their roots are wrong.
    - normalized_tafsir.json (11 MB) — 50,000 tafsir commentaries
    - asbab_corpus.json              — asbab al-nuzul entries
    - qiraat_corpus.json             — 10 qiraat traditions
    - complete_semantic_fields.json  — 17 semantic field categories

Usage:
    from research.science.corpus.corpus_bridge import CorpusBridge

    bridge = CorpusBridge()
    verse = bridge.get_verse(2, 255)
    words = bridge.get_verse_words(2, 255)
    roots = bridge.search_roots("رحم")
    fields = bridge.get_semantic_fields("رحمة")
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from research.math.quran._morphology import root_key, word_records


# Repository root, found by walking up until data/corpus is visible. This file
# lives at research/science/corpus/ and used to hardcode parents[2] (correct
# when it sat one level shallower at research/science/); a self-correcting
# lookup survives any further move instead of silently reading an empty tree.
_PROJECT_ROOT = Path(__file__).resolve()
while _PROJECT_ROOT != _PROJECT_ROOT.parent and not (_PROJECT_ROOT / "data" / "corpus").is_dir():
    _PROJECT_ROOT = _PROJECT_ROOT.parent
_CORPUS_DIR = _PROJECT_ROOT / "data" / "corpus"
_SEMANTIC_DIR = (_PROJECT_ROOT / "data" / "quran" / "corpus_extraction"
                 / "data" / "comprehensive")

# File paths (all relative to project root).
_FILES = {
    "merged_corpus": _CORPUS_DIR / "merged_corpus.json",
    "normalized_tafsir": _CORPUS_DIR / "normalized_tafsir.json",
    "asbab_corpus": _CORPUS_DIR / "asbab_corpus.json",
    "qiraat_corpus": _CORPUS_DIR / "qiraat_corpus.json",
    "semantic_fields": _SEMANTIC_DIR / "complete_semantic_fields.json",
}


class CorpusBridge:
    """Lazy-loading bridge to all QuranFrontier corpus data.

    Each data source is loaded on first access and cached for the
    lifetime of the instance.  The bridge never loads more than
    what is actually requested.

    Attributes:
        corpus_root: Path override for non-standard layouts.
    """

    def __init__(self, corpus_root: Optional[Union[str, Path]] = None) -> None:
        self._corpus_root = Path(corpus_root) if corpus_root else _CORPUS_DIR
        self._semantic_root = _SEMANTIC_DIR

        # Lazy-loaded caches (None means not yet loaded).
        self._merged_corpus: Optional[Dict[str, Any]] = None
        self._word_corpus: Optional[List[Dict[str, Any]]] = None
        self._word_corpus_by_verse: Optional[Dict[str, List[Dict[str, Any]]]] = None
        self._morphological_db: Optional[Dict[str, Any]] = None
        self._tafsir: Optional[Dict[str, Any]] = None
        self._asbab: Optional[Dict[str, Any]] = None
        self._qiraat: Optional[Dict[str, Any]] = None
        self._semantic_fields: Optional[Dict[str, Any]] = None

        # Verse index: "surah:ayah" -> verse dict (built lazily).
        self._verse_index: Optional[Dict[str, Dict[str, Any]]] = None

    # ── file loading ──────────────────────────────────────────────────────

    def _load_json(self, key: str) -> Any:
        """Load a JSON file by logical key and return parsed data."""
        if key in _FILES:
            path = _FILES[key]
        else:
            # Fall back to corpus_root for unknown keys.
            path = self._corpus_root / f"{key}.json"
        if path.exists():
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        gz = Path(str(path) + ".gz")
        if gz.exists():
            import gzip
            with gzip.open(str(gz), "rt", encoding="utf-8") as fh:
                return json.load(fh)
        raise FileNotFoundError(f"Corpus file not found: {path}")

    # ── lazy property accessors ───────────────────────────────────────────

    @property
    def merged_corpus(self) -> Dict[str, Any]:
        """The full merged corpus dict (verses, chapters, etc.).

        The file embeds the false word table; its word lists and root database
        are replaced by the real ones here.
        """
        if self._merged_corpus is None:
            data = self._load_json("merged_corpus")
            self._ensure_word_index()
            for v in data["verses"]:
                v["words"] = self._word_corpus_by_verse[v["verse_key"]]  # type: ignore[index]
            data["morphological_database"] = self.morphological_db
            data["metadata"]["total_roots"] = len(self.morphological_db["roots"])
            self._merged_corpus = data
        return self._merged_corpus

    @property
    def word_corpus(self) -> List[Dict[str, Any]]:
        """Full list of 77,429 word dicts (see ``word_records``)."""
        if self._word_corpus is None:
            self._word_corpus = word_records()
        return self._word_corpus

    @property
    def morphological_db(self) -> Dict[str, Any]:
        """The roots that occur in the Qur'an, with metadata."""
        if self._morphological_db is None:
            rooted = [w["root"] for w in self.word_corpus if w["root"]]
            roots = sorted(set(rooted))
            self._morphological_db = {
                "metadata": {"source": "quran.ai morphology", "total_roots": len(roots),
                             "total_derivations": len(rooted)},
                "roots": roots,
            }
        return self._morphological_db

    @property
    def tafsir_data(self) -> Dict[str, Any]:
        """Normalized tafsir corpus."""
        if self._tafsir is None:
            self._tafsir = self._load_json("normalized_tafsir")
        return self._tafsir

    @property
    def asbab_data(self) -> Dict[str, Any]:
        """Asbab al-nuzul corpus."""
        if self._asbab is None:
            self._asbab = self._load_json("asbab_corpus")
        return self._asbab

    @property
    def qiraat_data(self) -> Dict[str, Any]:
        """Qiraat variants corpus."""
        if self._qiraat is None:
            self._qiraat = self._load_json("qiraat_corpus")
        return self._qiraat

    @property
    def semantic_fields_data(self) -> Dict[str, Any]:
        """Complete semantic fields dataset."""
        if self._semantic_fields is None:
            self._semantic_fields = self._load_json("semantic_fields")
        return self._semantic_fields

    # ── internal index builders ───────────────────────────────────────────

    def _ensure_verse_index(self) -> None:
        """Build the verse lookup index if it doesn't exist yet."""
        if self._verse_index is not None:
            return
        verses = self.merged_corpus.get("verses", [])
        self._verse_index = {}
        for v in verses:
            vk = v.get("verse_key", "")
            if vk:
                self._verse_index[vk] = v

    def _ensure_word_index(self) -> None:
        """Build the word-by-verse index if it doesn't exist yet."""
        if self._word_corpus_by_verse is not None:
            return
        idx: Dict[str, List[Dict[str, Any]]] = {}
        for w in self.word_corpus:
            vk = w.get("verse_key", "")
            if vk:
                idx.setdefault(vk, []).append(w)
        # Sort each verse's words by position.
        for vk in idx:
            idx[vk].sort(key=lambda w: w.get("position_in_verse", 0))
        self._word_corpus_by_verse = idx

    # ── verse methods ─────────────────────────────────────────────────────

    def get_verse(
        self, surah: int, ayah: int
    ) -> Optional[Dict[str, Any]]:
        """Return full verse data including Arabic, translation, and words.

        Args:
            surah: Surah number (1-114).
            ayah: Ayah number within the surah.

        Returns:
            Verse dict with keys: verse_key, text_ar, text_en, words,
            revelation_context, etc.  Returns None if not found.
        """
        self._ensure_verse_index()
        key = f"{surah}:{ayah}"
        return self._verse_index.get(key)  # type: ignore[union-attr]

    def get_verse_arabic(self, surah: int, ayah: int) -> Optional[str]:
        """Return Arabic text for a verse, or None."""
        verse = self.get_verse(surah, ayah)
        return verse.get("text_ar") if verse else None

    def get_verse_english(self, surah: int, ayah: int) -> Optional[str]:
        """Return English translation for a verse, or None."""
        verse = self.get_verse(surah, ayah)
        return verse.get("text_en") if verse else None

    def get_surah_verses(self, surah: int) -> List[Dict[str, Any]]:
        """Return all verse dicts for a given surah number.

        Args:
            surah: Surah number (1-114).

        Returns:
            List of verse dicts sorted by ayah number.
        """
        self._ensure_verse_index()
        results = [
            v
            for v in self._verse_index.values()  # type: ignore[union-attr]
            if v.get("surah_number") == surah
        ]
        results.sort(key=lambda v: v.get("ayah_number", 0))
        return results

    # ── word methods ──────────────────────────────────────────────────────

    def get_word_corpus(self) -> List[Dict[str, Any]]:
        """Return the full word corpus (77,429 word dicts)."""
        return self.word_corpus

    def get_verse_words(self, surah: int, ayah: int) -> List[Dict[str, Any]]:
        """Return all word-level data for a specific verse.

        Each word dict includes: word_id, text_ar_full, text_ar_stripped,
        root, word_class. form_number, has_definite_article and
        semantic_fields are None: no valid source.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            List of word dicts sorted by position, or empty list.
        """
        self._ensure_word_index()
        key = f"{surah}:{ayah}"
        return self._word_corpus_by_verse.get(key, [])  # type: ignore[union-attr]

    # ── morphological methods ─────────────────────────────────────────────

    def get_morphological_data(self, root: str) -> Dict[str, Any]:
        """Return morphological info for a given Arabic root.

        Args:
            root: Arabic root string (e.g. "رحم").

        Returns:
            Dict with 'root', 'exists' (bool), and metadata.
        """
        db = self.morphological_db
        found = bool(self.search_roots(root))
        return {
            "root": root,
            "exists": found,
            "metadata": db.get("metadata", {}),
        }

    def search_roots(self, root: str) -> List[Dict[str, Any]]:
        """Find all word occurrences sharing a given Arabic root.

        Args:
            root: Arabic root string (e.g. "رحم").

        Returns:
            List of word dicts from the word corpus that share the root.
        """
        key = root_key(root)
        return [w for w in self.word_corpus if w["root"] and root_key(w["root"]) == key]

    # ── semantic field methods ────────────────────────────────────────────

    def get_semantic_fields(self, word: str) -> List[str]:
        """Return the semantic fields of a root, or of a word through its real root.

        The only source is the hand-made list of 83 roots in
        ``complete_semantic_fields.json``; it is not derived from the verses. An
        empty list means the root is not on that list, not that it has no meaning.

        Args:
            word: Arabic root (joined, spaced or hyphenated) or undiacritised word.

        Returns:
            Sorted list of semantic field identifiers (e.g. ["divine_names"]).
        """
        mapping = {root_key(r): f for r, f in
                   self.semantic_fields_data.get("root_to_field_mapping", {}).items()}
        keys = {root_key(word)}
        if not keys & mapping.keys():
            keys = {root_key(w["root"]) for w in self.word_corpus
                    if w["root"] and w["text_ar_stripped"] == word}
        return sorted({f for k in keys for f in mapping.get(k, [])})

    # ── asbab al-nuzul methods ────────────────────────────────────────────

    def get_asbab(self, surah: int, ayah: int) -> Optional[Dict[str, Any]]:
        """Return asbab al-nuzul data for a verse.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            Asbab dict with occasion, source, context_type, etc.
            Returns None if no asbab data exists for this verse.
        """
        entries = self.asbab_data.get("entries", {})
        key = f"{surah}:{ayah}"
        return entries.get(key)

    # ── qiraat methods ────────────────────────────────────────────────────

    def get_qiraat(self, surah: int, ayah: int) -> Optional[Dict[str, Any]]:
        """Return qiraat variants for a verse.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            Qiraat dict with variant_readings across traditions.
            Returns None if no variant exists for this verse.
        """
        variants = self.qiraat_data.get("variants", {})
        key = f"{surah}:{ayah}"
        return variants.get(key)

    # ── tafsir methods ────────────────────────────────────────────────────

    def get_tafsir(self, surah: int, ayah: int) -> List[Dict[str, Any]]:
        """Return tafsir commentaries for a verse.

        The tafsir list contains entries from multiple sources
        (e.g. tafsir_tabari, tafsir_kathir, etc.).

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            List of tafsir dicts, each with source and tafsir_text.
        """
        tafsirs = self.tafsir_data.get("tafsirs", [])
        return [
            t
            for t in tafsirs
            if t.get("surah") == surah and t.get("verse") == ayah
        ]

    # ── convenience / bulk methods ────────────────────────────────────────

    def get_chapters(self) -> List[Dict[str, Any]]:
        """Return the list of all 114 surah/chapter metadata."""
        return self.merged_corpus.get("chapters", [])

    def get_corpus_metadata(self) -> Dict[str, Any]:
        """Return the merged corpus metadata block."""
        return self.merged_corpus.get("metadata", {})

    def is_loaded(self, source: str) -> bool:
        """Check whether a specific data source has been loaded into cache.

        Args:
            source: One of 'merged_corpus', 'word_corpus',
                    'morphological_database', 'normalized_tafsir',
                    'asbab_corpus', 'qiraat_corpus', 'semantic_fields'.

        Returns:
            True if the source has been loaded.
        """
        cache_map = {
            "merged_corpus": self._merged_corpus,
            "word_corpus": self._word_corpus,
            "morphological_database": self._morphological_db,
            "normalized_tafsir": self._tafsir,
            "asbab_corpus": self._asbab,
            "qiraat_corpus": self._qiraat,
            "semantic_fields": self._semantic_fields,
        }
        return cache_map.get(source) is not None

    def loaded_sources(self) -> List[str]:
        """Return names of all currently loaded data sources."""
        return [
            name
            for name in [
                "merged_corpus",
                "word_corpus",
                "morphological_database",
                "normalized_tafsir",
                "asbab_corpus",
                "qiraat_corpus",
                "semantic_fields",
            ]
            if self.is_loaded(name)
        ]

    def clear_cache(self) -> None:
        """Drop all loaded data from memory."""
        self._merged_corpus = None
        self._word_corpus = None
        self._word_corpus_by_verse = None
        self._morphological_db = None
        self._tafsir = None
        self._asbab = None
        self._qiraat = None
        self._semantic_fields = None
        self._verse_index = None

    def __repr__(self) -> str:
        loaded = self.loaded_sources()
        return f"<CorpusBridge loaded={loaded}>"


# ── singleton for module-level convenience ─────────────────────────────────

_instance: Optional[CorpusBridge] = None


def get_corpus(corpus_root: Optional[Union[str, Path]] = None) -> CorpusBridge:
    """Return a module-level singleton CorpusBridge instance.

    Args:
        corpus_root: Optional path override (only used on first call).

    Returns:
        The shared CorpusBridge instance.
    """
    global _instance
    if _instance is None:
        _instance = CorpusBridge(corpus_root)
    return _instance
