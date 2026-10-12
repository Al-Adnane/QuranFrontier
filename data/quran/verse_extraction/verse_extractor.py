"""Verse extraction coordinator.

Provides VerseExtractor, which is responsible for extracting structured
verse data from the raw corpus and validating the extracted records.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from .verse_mapping import verse_key_to_index, index_to_verse_key, VERSE_COUNTS

logger = logging.getLogger(__name__)

# Required fields that every extracted verse record must contain.
_REQUIRED_FIELDS = {"surah", "ayah", "index", "text_arabic"}


class VerseExtractor:
    """Coordinate extraction of verse data from the corpus.

    This class acts as an orchestration layer: it resolves verse keys to
    sequential indices, delegates to a corpus reader, and validates the
    resulting records.  A corpus_reader callable (or None for stub mode)
    is injected at construction time so the extractor can be tested
    without a live database.

    Args:
        corpus_reader: Optional callable ``(surah, ayah) -> dict`` that
            returns raw verse data.  When *None* the extractor operates in
            stub mode and returns synthetic placeholder records.
    """

    def __init__(self, corpus_reader=None):
        self._reader = corpus_reader
        self._extracted: Dict[str, Dict] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract_verse(self, verse_key: str) -> Optional[Dict[str, Any]]:
        """Extract a single verse by its Surah:Ayah key.

        Args:
            verse_key: String in ``"surah:ayah"`` format, e.g. ``"2:255"``.

        Returns:
            Extracted verse record, or *None* if the key is invalid.
        """
        parsed = self._parse_key(verse_key)
        if parsed is None:
            logger.warning("Invalid verse key: %s", verse_key)
            return None

        surah, ayah = parsed
        try:
            index = verse_key_to_index(surah, ayah)
        except ValueError as exc:
            logger.warning("Out-of-range verse key %s: %s", verse_key, exc)
            return None

        if self._reader is not None:
            raw = self._reader(surah, ayah)
        else:
            raw = self._stub_record(surah, ayah, index)

        raw.setdefault("surah", surah)
        raw.setdefault("ayah", ayah)
        raw.setdefault("index", index)

        validation = self.validate_extraction(raw)
        if not validation["is_valid"]:
            logger.warning(
                "Verse %s failed validation: %s", verse_key, validation["errors"]
            )

        self._extracted[verse_key] = raw
        return raw

    def extract_batch(self, verse_keys: List[str]) -> List[Dict[str, Any]]:
        """Extract multiple verses in a single call.

        Args:
            verse_keys: List of ``"surah:ayah"`` strings.

        Returns:
            List of extracted verse records.  Records for invalid keys are
            omitted from the result.
        """
        results = []
        for key in verse_keys:
            record = self.extract_verse(key)
            if record is not None:
                results.append(record)
        return results

    def validate_extraction(self, verse_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate an extracted verse record.

        Checks that all required fields are present and that the surah/ayah
        values are within canonical Quran bounds.

        Args:
            verse_data: Dictionary representing an extracted verse.

        Returns:
            Dict with keys:
                - ``is_valid`` (bool)
                - ``errors`` (list of str describing each problem)
        """
        errors: List[str] = []

        # Required field presence
        for field in _REQUIRED_FIELDS:
            if field not in verse_data:
                errors.append(f"Missing required field: '{field}'")

        # Range checks when the fields are present
        surah = verse_data.get("surah")
        ayah = verse_data.get("ayah")

        if surah is not None:
            if not isinstance(surah, int) or not (1 <= surah <= 114):
                errors.append(f"surah must be an integer 1-114, got {surah!r}")
            elif ayah is not None:
                if not isinstance(ayah, int) or not (1 <= ayah <= VERSE_COUNTS[surah - 1]):
                    errors.append(
                        f"ayah must be 1-{VERSE_COUNTS[surah - 1]} for surah {surah}, "
                        f"got {ayah!r}"
                    )

        index = verse_data.get("index")
        if index is not None and (not isinstance(index, int) or not (1 <= index <= 6236)):
            errors.append(f"index must be an integer 1-6236, got {index!r}")

        return {"is_valid": len(errors) == 0, "errors": errors}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_key(verse_key: str):
        """Parse ``"surah:ayah"`` into ``(int, int)`` or return *None*."""
        try:
            parts = verse_key.split(":")
            if len(parts) != 2:
                return None
            return int(parts[0]), int(parts[1])
        except (ValueError, AttributeError):
            return None

    @staticmethod
    def _stub_record(surah: int, ayah: int, index: int) -> Dict[str, Any]:
        """Return a synthetic placeholder record for stub/test mode."""
        return {
            "surah": surah,
            "ayah": ayah,
            "index": index,
            "text_arabic": f"[STUB Arabic text for {surah}:{ayah}]",
            "text_transliteration": f"[STUB transliteration for {surah}:{ayah}]",
            "text_translation_en": f"[STUB English translation for {surah}:{ayah}]",
            "source": "stub",
        }
