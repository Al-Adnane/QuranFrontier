"""Phase 3 orchestration coordinator.

Phase3Coordinator manages the full 6236-verse extraction pipeline:
- Splitting the corpus into balanced batches
- Tracking per-batch and overall status
- Emitting structured status reports
"""

from __future__ import annotations

import math
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .verse_mapping import verse_key_to_index, index_to_verse_key, VERSE_COUNTS
from .verse_extractor import VerseExtractor

logger = logging.getLogger(__name__)

TOTAL_VERSES = 6236


class Phase3Coordinator:
    """Orchestrate Phase 3 verse extraction across the full Quran corpus.

    Args:
        extractor: Optional :class:`VerseExtractor` instance.  A default
            stub-mode extractor is created when *None* is supplied.
        n_batches: Default number of batches used by :meth:`split_into_batches`.
    """

    def __init__(
        self,
        extractor: Optional[VerseExtractor] = None,
        n_batches: int = 32,
    ):
        self._extractor = extractor or VerseExtractor()
        self._default_n_batches = n_batches
        self._batches: List[List[str]] = []
        self._results: List[Dict[str, Any]] = []
        self._started_at: Optional[datetime] = None
        self._finished_at: Optional[datetime] = None
        self._status: str = "idle"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def split_into_batches(self, n_batches: int = 32) -> List[List[str]]:
        """Partition all 6236 verse keys into *n_batches* roughly equal groups.

        Verse keys are in ``"surah:ayah"`` format and are ordered by their
        sequential index (Al-Fatiha 1:1 first, An-Nas 114:6 last).

        Args:
            n_batches: Number of batches to create (default 32).

        Returns:
            List of *n_batches* lists, each containing verse key strings.
            The last batch absorbs any remainder so no verse is dropped.
        """
        if n_batches < 1:
            raise ValueError(f"n_batches must be >= 1, got {n_batches}")

        all_keys: List[str] = []
        for surah in range(1, 115):
            for ayah in range(1, VERSE_COUNTS[surah - 1] + 1):
                all_keys.append(f"{surah}:{ayah}")

        batch_size = math.ceil(len(all_keys) / n_batches)
        self._batches = [
            all_keys[i : i + batch_size]
            for i in range(0, len(all_keys), batch_size)
        ]
        return self._batches

    def run_phase3(self) -> Dict[str, Any]:
        """Execute the full Phase 3 extraction pipeline.

        Splits the corpus into :attr:`_default_n_batches` batches, extracts
        every verse, and records results.

        Returns:
            A status report dict (same schema as :meth:`status_report`).
        """
        self._status = "running"
        self._started_at = datetime.now(timezone.utc)
        self._results = []

        batches = self.split_into_batches(self._default_n_batches)
        logger.info(
            "Phase 3 extraction started: %d batches, %d verses total",
            len(batches),
            TOTAL_VERSES,
        )

        for batch_index, batch in enumerate(batches):
            logger.debug("Processing batch %d/%d (%d verses)", batch_index + 1, len(batches), len(batch))
            extracted = self._extractor.extract_batch(batch)
            self._results.extend(extracted)

        self._finished_at = datetime.now(timezone.utc)
        self._status = "complete"

        report = self.status_report()
        logger.info(
            "Phase 3 extraction complete: %d/%d verses extracted",
            report["extracted_count"],
            TOTAL_VERSES,
        )
        return report

    def status_report(self) -> Dict[str, Any]:
        """Return a structured status report for the current Phase 3 run.

        Returns:
            Dict containing:
                - ``status`` (str): one of ``"idle"``, ``"running"``, ``"complete"``
                - ``total_verses`` (int): 6236
                - ``extracted_count`` (int): number of verses extracted so far
                - ``batch_count`` (int): number of batches created
                - ``default_n_batches`` (int): configured default batch count
                - ``started_at`` (str or None): ISO-8601 UTC timestamp
                - ``finished_at`` (str or None): ISO-8601 UTC timestamp
                - ``elapsed_seconds`` (float or None): wall-clock extraction time
        """
        elapsed: Optional[float] = None
        if self._started_at and self._finished_at:
            elapsed = (self._finished_at - self._started_at).total_seconds()

        return {
            "status": self._status,
            "total_verses": TOTAL_VERSES,
            "extracted_count": len(self._results),
            "batch_count": len(self._batches),
            "default_n_batches": self._default_n_batches,
            "started_at": self._started_at.isoformat() if self._started_at else None,
            "finished_at": self._finished_at.isoformat() if self._finished_at else None,
            "elapsed_seconds": elapsed,
        }
