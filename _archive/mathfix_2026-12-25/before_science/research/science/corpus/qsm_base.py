#!/usr/bin/env python3
"""Base class for QSM (Quranic Scientific Models).

Provides a common foundation for all QSM modules with integrated
corpus access.  Subclasses get automatic corpus data enrichment
through the ``compute_with_corpus`` convenience method while keeping
the standard ``compute(inputs)`` interface intact.

Usage:
    from research.science.corpus.qsm_base import QSMBaseModel

    class MyQSMModel(QSMBaseModel):
        def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
            # Pure computation — no I/O.
            return {"result": inputs.get("value", 0) * 2}

        def compute_with_corpus(self, inputs):
            # Auto-enrich with verse data, then compute.
            enriched = self.enrich_with_corpus(inputs)
            return self.compute(enriched)

    model = MyQSMModel()
    result = model.compute({"value": 42})
    rich   = model.compute_with_corpus({"surah": 2, "ayah": 255})
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union
from pathlib import Path

from research.science.corpus.corpus_bridge import CorpusBridge, get_corpus


class QSMBaseModel:
    """Abstract base for QSM modules with corpus integration.

    Subclasses should override:
        - ``compute(inputs)`` for pure computation.
        - ``compute_with_corpus(inputs)`` for corpus-enriched computation.

    The ``corpus`` property returns a shared CorpusBridge instance
    that lazy-loads data only when accessed.

    Attributes:
        name: Human-readable model name.
        description: Short description of the model's purpose.
    """

    name: str = "Unnamed QSM Model"
    description: str = ""

    def __init__(self, corpus_root: Optional[Union[str, Path]] = None) -> None:
        """Initialize the base model.

        Args:
            corpus_root: Optional override for corpus data directory.
        """
        self._corpus_root = corpus_root
        self._corpus: Optional[CorpusBridge] = None

    # ── corpus access ─────────────────────────────────────────────────────

    @property
    def corpus(self) -> CorpusBridge:
        """Lazy-loaded CorpusBridge singleton.

        Returns:
            The shared CorpusBridge instance.
        """
        if self._corpus is None:
            if self._corpus_root is not None:
                self._corpus = CorpusBridge(self._corpus_root)
            else:
                self._corpus = get_corpus()
        return self._corpus

    # ── data loading helpers ──────────────────────────────────────────────

    def load_verse_data(
        self, surah: int, ayah: int
    ) -> Optional[Dict[str, Any]]:
        """Convenience method to load full verse data.

        Args:
            surah: Surah number (1-114).
            ayah: Ayah number.

        Returns:
            Verse dict or None.
        """
        return self.corpus.get_verse(surah, ayah)

    def load_root_data(self, root: str) -> Dict[str, Any]:
        """Convenience method to load morphological data for a root.

        Args:
            root: Arabic root string.

        Returns:
            Morphological info dict.
        """
        return self.corpus.get_morphological_data(root)

    def load_verse_words(self, surah: int, ayah: int) -> List[Dict[str, Any]]:
        """Convenience method to load word-level data for a verse.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            List of word dicts.
        """
        return self.corpus.get_verse_words(surah, ayah)

    def load_verse_tafsir(self, surah: int, ayah: int) -> List[Dict[str, Any]]:
        """Convenience method to load tafsir for a verse.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            List of tafsir dicts.
        """
        return self.corpus.get_tafsir(surah, ayah)

    def load_verse_asbab(self, surah: int, ayah: int) -> Optional[Dict[str, Any]]:
        """Convenience method to load asbab al-nuzul for a verse.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            Asbab dict or None.
        """
        return self.corpus.get_asbab(surah, ayah)

    def load_verse_qiraat(self, surah: int, ayah: int) -> Optional[Dict[str, Any]]:
        """Convenience method to load qiraat variants for a verse.

        Args:
            surah: Surah number.
            ayah: Ayah number.

        Returns:
            Qiraat dict or None.
        """
        return self.corpus.get_qiraat(surah, ayah)

    # ── enrichment helpers ────────────────────────────────────────────────

    def enrich_with_corpus(
        self, inputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enrich input dict with corpus data where keys indicate interest.

        Recognised keys in ``inputs``:
            - ``surah`` + ``ayah``: attach verse, words, tafsir, asbab, qiraat
            - ``root``: attach morphological data and root occurrences
            - ``word``: attach semantic fields

        Returns a new dict — does not mutate ``inputs``.
        """
        enriched = dict(inputs)

        # Verse enrichment.
        surah = inputs.get("surah")
        ayah = inputs.get("ayah")
        if surah is not None and ayah is not None:
            verse = self.load_verse_data(surah, ayah)
            if verse:
                enriched["verse"] = verse
                enriched["verse_arabic"] = verse.get("text_ar")
                enriched["verse_english"] = verse.get("text_en")
                enriched["verse_words"] = self.load_verse_words(surah, ayah)
                enriched["verse_tafsir"] = self.load_verse_tafsir(surah, ayah)
                enriched["verse_asbab"] = self.load_verse_asbab(surah, ayah)
                enriched["verse_qiraat"] = self.load_verse_qiraat(surah, ayah)

        # Root enrichment.
        root = inputs.get("root")
        if root:
            enriched["morphological_data"] = self.load_root_data(root)
            enriched["root_occurrences"] = self.corpus.search_roots(root)

        # Word enrichment.
        word = inputs.get("word")
        if word:
            enriched["semantic_fields"] = self.corpus.get_semantic_fields(word)

        return enriched

    # ── compute interface ─────────────────────────────────────────────────

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Pure computation without corpus access.

        Subclasses MUST override this method.

        Args:
            inputs: Model-specific input dict.

        Returns:
            Model-specific output dict.
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement compute()"
        )

    def compute_with_corpus(
        self, inputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compute with automatic corpus data enrichment.

        Default implementation enriches inputs then delegates to
        ``compute()``.  Subclasses may override for custom behaviour.

        Args:
            inputs: Model input dict (may include surah, ayah, root, word).

        Returns:
            Model output dict.
        """
        enriched = self.enrich_with_corpus(inputs)
        return self.compute(enriched)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}: {self.name}>"
