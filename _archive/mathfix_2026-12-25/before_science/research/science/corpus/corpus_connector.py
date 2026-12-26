#!/usr/bin/env python3
"""CorpusConnector: Bridge between QSM science modules and real Quranic corpus data.

Provides lazy-loaded, cached access to:
- normalized_quran_searchable.json  (6,236 verses)
- word_corpus.json                  (77,647 word tokens with roots)
- morphological_database.json       (4,106 roots)
- qiraat_corpus.json                (10 reading traditions + variant mappings)
- asbab_corpus.json                 (revelation context entries)

Uses only Python stdlib (json, os, functools).
"""
import json
import os
from typing import Any, Dict, List, Optional

# Resolve corpus directory relative to this file. Walk up from here until the
# repo's data/corpus turns up — this file has moved once already (science/ ->
# science/corpus/) and a fixed parent-depth count silently pointed at the wrong
# tree, loading 0 verses instead of 6,236.
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = _THIS_DIR
while os.path.dirname(_REPO_ROOT) != _REPO_ROOT and not os.path.isdir(
        os.path.join(_REPO_ROOT, "data", "corpus")):
    _REPO_ROOT = os.path.dirname(_REPO_ROOT)
_CORPUS_DIR = os.path.join(_REPO_ROOT, "data", "corpus")


class CorpusConnector:
    """Unified read-only gateway to the Quranic corpus data files.

    All loading is lazy (on first access) and cached for the lifetime of
    the instance.  Every public method returns an empty dict/list on
    missing data — it never raises on lookup failures.
    """

    def __init__(self, corpus_dir: Optional[str] = None) -> None:
        self._corpus_dir = corpus_dir or _CORPUS_DIR
        # Lazy caches — populated on first access
        self._verses: Optional[List[Dict]] = None
        self._verse_index: Optional[Dict[str, Dict]] = None
        self._surah_index: Optional[Dict[int, List[Dict]]] = None
        self._word_corpus: Optional[List[Dict]] = None
        self._root_index: Optional[Dict[str, List[Dict]]] = None
        self._word_text_index: Optional[Dict[str, List[Dict]]] = None
        self._morphological_roots: Optional[List[str]] = None
        self._qiraat_data: Optional[Dict] = None
        self._asbab_data: Optional[Dict] = None

    # ------------------------------------------------------------------
    # Internal loaders (lazy, cached)
    # ------------------------------------------------------------------

    def _load_json(self, filename: str) -> Any:
        """Load a JSON file from the corpus directory.  Returns None on failure."""
        path = os.path.join(self._corpus_dir, filename)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except FileNotFoundError:
            gz = path + ".gz"
            try:
                import gzip
                with gzip.open(gz, "rt", encoding="utf-8") as fh:
                    return json.load(fh)
            except (FileNotFoundError, json.JSONDecodeError, OSError):
                return None
        except (json.JSONDecodeError, OSError):
            return None

    def _ensure_verses(self) -> None:
        """Load and index the normalised Quran searchable data."""
        if self._verses is not None:
            return
        data = self._load_json("normalized_quran_searchable.json")
        if data is None or "verses" not in data:
            self._verses = []
            self._verse_index = {}
            self._surah_index = {}
            return
        self._verses = data["verses"]
        self._verse_index = {}
        self._surah_index = {}
        for v in self._verses:
            key = f"{v.get('surah_number', 0)}:{v.get('ayah_number', 0)}"
            self._verse_index[key] = v
            # Also index by verse_id format (e.g. "1_1")
            vid = v.get("verse_id", "")
            if vid:
                self._verse_index[vid] = v
            snum = v.get("surah_number", 0)
            self._surah_index.setdefault(snum, []).append(v)

    def _ensure_word_corpus(self) -> None:
        """Load and index the word corpus."""
        if self._word_corpus is not None:
            return
        data = self._load_json("word_corpus.json")
        if data is None or not isinstance(data, list):
            self._word_corpus = []
            self._root_index = {}
            self._word_text_index = {}
            return
        self._word_corpus = data
        self._root_index = {}
        self._word_text_index = {}
        for w in self._word_corpus:
            root = w.get("root", "")
            if root:
                self._root_index.setdefault(root, []).append(w)
            stripped = w.get("text_ar_stripped", "")
            if stripped:
                self._word_text_index.setdefault(stripped, []).append(w)
            full = w.get("text_ar_full", "")
            if full and full != stripped:
                self._word_text_index.setdefault(full, []).append(w)

    def _ensure_morphological(self) -> None:
        """Load the morphological database root list."""
        if self._morphological_roots is not None:
            return
        data = self._load_json("morphological_database.json")
        if data is None or "roots" not in data:
            self._morphological_roots = []
            return
        self._morphological_roots = data["roots"]

    def _ensure_qiraat(self) -> None:
        """Load the qiraat corpus."""
        if self._qiraat_data is not None:
            return
        data = self._load_json("qiraat_corpus.json")
        if data is None:
            self._qiraat_data = {"traditions": [], "variants": {}}
            return
        self._qiraat_data = data

    def _ensure_asbab(self) -> None:
        """Load the asbab al-nuzul corpus."""
        if self._asbab_data is not None:
            return
        data = self._load_json("asbab_corpus.json")
        if data is None:
            self._asbab_data = {"entries": {}}
            return
        self._asbab_data = data

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_verse(self, surah: int, ayah: int) -> Dict[str, Any]:
        """Return the verse dict for *surah*:*ayah*.

        Returns an empty dict if the verse is not found.
        """
        self._ensure_verses()
        key = f"{surah}:{ayah}"
        return dict(self._verse_index.get(key, {}))

    def get_root_derivations(self, root: str) -> List[Dict[str, Any]]:
        """Return all word-corpus entries whose root matches *root*.

        Each entry contains word text, verse_key, word_class, etc.
        Returns an empty list if no derivations are found.
        """
        self._ensure_word_corpus()
        entries = self._root_index.get(root, [])
        return [dict(e) for e in entries]

    def get_word_occurrences(self, word: str) -> List[Dict[str, Any]]:
        """Return all verse locations where *word* appears.

        Searches both ``text_ar_full`` and ``text_ar_stripped`` indices.
        Returns an empty list if the word is not found.
        """
        self._ensure_word_corpus()
        entries = self._word_text_index.get(word, [])
        return [dict(e) for e in entries]

    def get_verses_by_surah(self, surah_number: int) -> List[Dict[str, Any]]:
        """Return all verses belonging to *surah_number*.

        Returns an empty list if the surah is not found.
        """
        self._ensure_verses()
        entries = self._surah_index.get(surah_number, [])
        return [dict(e) for e in entries]

    def search_arabic(self, query: str) -> List[Dict[str, Any]]:
        """Search Arabic text across all verses.

        Performs a substring search on both ``text_ar`` and
        ``text_ar_searchable`` fields.  Returns matching verse dicts.
        """
        if not query:
            return []
        self._ensure_verses()
        results: List[Dict[str, Any]] = []
        for v in self._verses:
            text_ar = v.get("text_ar", "")
            text_search = v.get("text_ar_searchable", "")
            if query in text_ar or query in text_search:
                results.append(dict(v))
        return results

    def get_qiraat_variants(self, verse_key: str) -> Dict[str, Any]:
        """Return variant readings for a verse identified by *verse_key*.

        *verse_key* should be in "surah:ayah" format (e.g. "1:4").
        Returns an empty dict if no variants are recorded for the verse.
        """
        self._ensure_qiraat()
        variants = self._qiraat_data.get("variants", {})
        return dict(variants.get(verse_key, {}))

    def get_qiraat_traditions(self) -> List[Dict[str, Any]]:
        """Return the list of reading tradition metadata."""
        self._ensure_qiraat()
        traditions = self._qiraat_data.get("traditions", [])
        return [dict(t) for t in traditions]

    def get_asbab(self, verse_key: str) -> Dict[str, Any]:
        """Return asbab al-nuzul entry for *verse_key*.

        *verse_key* should be in "surah:ayah" format (e.g. "2:158").
        Returns an empty dict if no entry exists.
        """
        self._ensure_asbab()
        entries = self._asbab_data.get("entries", {})
        return dict(entries.get(verse_key, {}))

    def get_all_roots(self) -> List[str]:
        """Return the full list of roots from the morphological database."""
        self._ensure_morphological()
        return list(self._morphological_roots)

    def root_exists(self, root: str) -> bool:
        """Check whether *root* is present in the morphological database."""
        self._ensure_morphological()
        return root in self._morphological_roots

    # ------------------------------------------------------------------
    # Summary / diagnostics
    # ------------------------------------------------------------------

    def corpus_stats(self) -> Dict[str, int]:
        """Return basic counts for each loaded corpus file."""
        self._ensure_verses()
        self._ensure_word_corpus()
        self._ensure_morphological()
        self._ensure_qiraat()
        self._ensure_asbab()
        return {
            "total_verses": len(self._verses),
            "total_words": len(self._word_corpus),
            "total_roots": len(self._morphological_roots),
            "total_qiraat_traditions": len(self._qiraat_data.get("traditions", [])),
            "total_qiraat_variants": len(self._qiraat_data.get("variants", {})),
            "total_asbab_entries": len(self._asbab_data.get("entries", {})),
        }
