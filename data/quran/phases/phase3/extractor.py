"""Core extraction coordinator for Phase 3 parallel verse extraction.

Each VerseExtractor instance is responsible for one batch of verse keys.
It is designed to be run inside a ThreadPoolExecutor worker so that many
batches can be processed concurrently.

Data source:
    The extractor first tries to load actual Arabic/English text from the
    project's ``quran/normalized_quran.json`` file.  If that file is absent
    or a verse is missing from it, mock/placeholder values are used so that
    the pipeline can always produce a structurally valid output.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Verse data loader (shared across all extractor instances)
# ---------------------------------------------------------------------------

_VERSE_DATA_LOCK = threading.Lock()
_VERSE_DATA_CACHE: Optional[Dict[str, Dict[str, Any]]] = None  # key → verse row

# Path to the normalised Quran JSON relative to this file's location.
_NORMALIZED_QURAN_PATH = (
    Path(__file__).resolve().parents[3] / "quran" / "normalized_quran.json"
)


def _load_verse_data() -> Dict[str, Dict[str, Any]]:
    """Load and cache the normalised Quran data.

    Returns a dict keyed by "surah:ayah" strings.  Thread-safe.
    """
    global _VERSE_DATA_CACHE

    with _VERSE_DATA_LOCK:
        if _VERSE_DATA_CACHE is not None:
            return _VERSE_DATA_CACHE

        cache: Dict[str, Dict[str, Any]] = {}

        if _NORMALIZED_QURAN_PATH.exists():
            try:
                with open(_NORMALIZED_QURAN_PATH, encoding="utf-8") as fh:
                    raw = json.load(fh)

                verses = raw.get("verses", [])
                for verse in verses:
                    surah = verse.get("surah_number")
                    ayah = verse.get("ayah_number")
                    if surah is not None and ayah is not None:
                        key = f"{surah}:{ayah}"
                        cache[key] = verse

                logger.info(
                    "Loaded %d verses from %s", len(cache), _NORMALIZED_QURAN_PATH
                )
            except Exception as exc:  # pragma: no cover
                logger.warning(
                    "Could not load normalised Quran data (%s): %s",
                    _NORMALIZED_QURAN_PATH,
                    exc,
                )
        else:
            logger.info(
                "Normalised Quran file not found at %s; using mock data.",
                _NORMALIZED_QURAN_PATH,
            )

        _VERSE_DATA_CACHE = cache
        return _VERSE_DATA_CACHE


# ---------------------------------------------------------------------------
# VerseExtractor
# ---------------------------------------------------------------------------

class VerseExtractor:
    """Extracts structured data for a batch of verses.

    Args:
        batch_id:   Integer identifier for this batch (1-based by convention).
        verse_keys: List of verse key strings to process, e.g. ["1:1", "1:2"].
    """

    def __init__(self, batch_id: int, verse_keys: List[str]) -> None:
        self.batch_id = batch_id
        self.verse_keys = list(verse_keys)
        self._results: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        # Lazily populated when the first extraction runs.
        self._verse_data: Optional[Dict[str, Dict[str, Any]]] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract_verse(self, verse_key: str) -> Dict[str, Any]:
        """Extract structured data for a single verse.

        Args:
            verse_key: Verse key string, e.g. "2:255".

        Returns:
            Dictionary with verse metadata, text, concepts, scientific
            domains, and an ISO-8601 extraction timestamp.
        """
        if self._verse_data is None:
            self._verse_data = _load_verse_data()

        surah_str, ayah_str = verse_key.split(":")
        surah = int(surah_str)
        ayah = int(ayah_str)

        raw = self._verse_data.get(verse_key, {})

        text_arabic = raw.get("text_ar", "")
        text_english = raw.get("text_en", "")

        # Placeholder concept / domain analysis.  In a full implementation
        # these would come from the Phase 2 domain-analysis pipeline.
        concepts: List[str] = []
        scientific_domains: List[str] = []

        return {
            "verse_key": verse_key,
            "surah": surah,
            "ayah": ayah,
            "text_arabic": text_arabic,
            "text_english": text_english,
            "concepts": concepts,
            "scientific_domains": scientific_domains,
            "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
        }

    def run_batch(self) -> List[Dict[str, Any]]:
        """Process all verse keys assigned to this extractor.

        Returns:
            List of extracted verse dictionaries in the same order as
            *verse_keys*.
        """
        results: List[Dict[str, Any]] = []

        for verse_key in self.verse_keys:
            try:
                record = self.extract_verse(verse_key)
            except Exception as exc:  # pragma: no cover
                logger.error(
                    "Batch %d: failed to extract %s: %s",
                    self.batch_id,
                    verse_key,
                    exc,
                )
                # Still emit a skeleton record so downstream merges don't
                # silently drop verses.
                surah_str, ayah_str = verse_key.split(":")
                record = {
                    "verse_key": verse_key,
                    "surah": int(surah_str),
                    "ayah": int(ayah_str),
                    "text_arabic": "",
                    "text_english": "",
                    "concepts": [],
                    "scientific_domains": [],
                    "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
                    "error": str(exc),
                }

            results.append(record)

        with self._lock:
            self._results = results

        logger.info(
            "Batch %d complete: %d/%d verses extracted.",
            self.batch_id,
            len(results),
            len(self.verse_keys),
        )
        return results

    def save_results(self, output_dir: str) -> Path:
        """Serialise results to a JSON file inside *output_dir*.

        The file is named ``corpus_<batch_id>.json``.

        Args:
            output_dir: Directory path (will be created if absent).

        Returns:
            Path to the written file.
        """
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        dest = out / f"corpus_{self.batch_id}.json"

        with self._lock:
            data = list(self._results)

        with open(dest, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)

        logger.info("Batch %d: results saved to %s", self.batch_id, dest)
        return dest

    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def verse_count(self) -> int:
        """Number of verse keys assigned to this extractor."""
        return len(self.verse_keys)

    @property
    def results(self) -> List[Dict[str, Any]]:
        """Read-only snapshot of extracted results (empty until run_batch called)."""
        with self._lock:
            return list(self._results)
