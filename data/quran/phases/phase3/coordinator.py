"""Phase 3 Coordinator — orchestrates parallel verse extraction.

The coordinator:
1. Uses VerseMapper to build 32 balanced batches of verse keys.
2. Spawns a ThreadPoolExecutor with up to *max_workers* threads.
3. Submits one VerseExtractor per batch and collects results.
4. Exposes progress/status information and a merge helper.
"""

from __future__ import annotations

import json
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .verse_mapper import VerseMapper
from .extractor import VerseExtractor

logger = logging.getLogger(__name__)

_DEFAULT_BATCH_SIZE = 195   # ~32 batches for 6,236 verses
_DEFAULT_MAX_WORKERS = 8
_DEFAULT_OUTPUT_DIR = str(
    Path(__file__).resolve().parents[4] / "quran" / "corpus_extraction" / "output"
)


class Phase3Coordinator:
    """Orchestrates parallel extraction of all 6,236 Quranic verses.

    Args:
        batch_size: Verses per batch (default 195 → 32 batches).
        output_dir: Directory where corpus_*.json files are written.
    """

    def __init__(
        self,
        batch_size: int = _DEFAULT_BATCH_SIZE,
        output_dir: str = _DEFAULT_OUTPUT_DIR,
    ) -> None:
        self._mapper = VerseMapper()
        self._batch_size = batch_size
        self._output_dir = output_dir

        # ---- state (thread-safe) ----
        self._lock = threading.Lock()
        self._status: Dict[str, Any] = {
            "state": "idle",
            "total_batches": 0,
            "completed_batches": 0,
            "failed_batches": 0,
            "total_verses_extracted": 0,
            "start_time": None,
            "end_time": None,
        }
        self._all_results: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run_extraction(self, max_workers: int = _DEFAULT_MAX_WORKERS) -> Dict[str, Any]:
        """Run the full parallel extraction pipeline.

        Args:
            max_workers: Maximum number of concurrent threads.

        Returns:
            Summary dictionary with statistics and a ``verses`` key
            containing the merged list of all extracted verse records.
        """
        batches = self._mapper.batch_verses(self._batch_size)
        total_batches = len(batches)

        with self._lock:
            self._status.update(
                {
                    "state": "running",
                    "total_batches": total_batches,
                    "completed_batches": 0,
                    "failed_batches": 0,
                    "total_verses_extracted": 0,
                    "start_time": datetime.now(timezone.utc).isoformat(),
                    "end_time": None,
                }
            )
            self._all_results = []

        logger.info(
            "Phase 3 extraction starting: %d batches, max_workers=%d",
            total_batches,
            max_workers,
        )

        # Build extractors (one per batch).
        extractors = [
            VerseExtractor(batch_id=i + 1, verse_keys=batch)
            for i, batch in enumerate(batches)
        ]

        completed = 0
        failed = 0
        all_verse_results: List[Dict[str, Any]] = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_extractor = {
                executor.submit(self._run_single_batch, extractor): extractor
                for extractor in extractors
            }

            for future in as_completed(future_to_extractor):
                extractor = future_to_extractor[future]
                try:
                    batch_results = future.result()
                    all_verse_results.extend(batch_results)
                    completed += 1
                    logger.info(
                        "Batch %d/%d complete (%d verses).",
                        extractor.batch_id,
                        total_batches,
                        len(batch_results),
                    )
                except Exception as exc:
                    failed += 1
                    logger.error(
                        "Batch %d failed: %s", extractor.batch_id, exc
                    )

                with self._lock:
                    self._status["completed_batches"] = completed
                    self._status["failed_batches"] = failed
                    self._status["total_verses_extracted"] = len(all_verse_results)

        # Sort results by (surah, ayah) to restore canonical order.
        all_verse_results.sort(key=lambda v: (v["surah"], v["ayah"]))

        end_time = datetime.now(timezone.utc).isoformat()

        with self._lock:
            self._all_results = all_verse_results
            self._status.update(
                {
                    "state": "complete",
                    "completed_batches": completed,
                    "failed_batches": failed,
                    "total_verses_extracted": len(all_verse_results),
                    "end_time": end_time,
                }
            )

        # Write merged summary.
        summary = {
            "phase": "phase3",
            "total_batches": total_batches,
            "completed_batches": completed,
            "failed_batches": failed,
            "total_verses_extracted": len(all_verse_results),
            "start_time": self._status["start_time"],
            "end_time": end_time,
        }

        self._save_phase_results(summary)

        logger.info(
            "Phase 3 complete. %d verses extracted across %d batches (%d failed).",
            len(all_verse_results),
            total_batches,
            failed,
        )

        return summary

    def get_status(self) -> Dict[str, Any]:
        """Return a snapshot of the current extraction status.

        Safe to call from any thread at any time.
        """
        with self._lock:
            return dict(self._status)

    def merge_results(self) -> List[Dict[str, Any]]:
        """Return the merged list of all extracted verse records.

        If ``run_extraction`` has not been called yet, an empty list is
        returned.  If individual corpus_*.json files exist in the output
        directory (e.g. from a previous run), they are loaded instead.
        """
        with self._lock:
            if self._all_results:
                return list(self._all_results)

        # Try to load from disk.
        output_path = Path(self._output_dir)
        if not output_path.exists():
            return []

        merged: List[Dict[str, Any]] = []
        for corpus_file in sorted(output_path.glob("corpus_*.json")):
            try:
                with open(corpus_file, encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, list):
                    merged.extend(data)
            except Exception as exc:  # pragma: no cover
                logger.warning("Could not load %s: %s", corpus_file, exc)

        merged.sort(key=lambda v: (v.get("surah", 0), v.get("ayah", 0)))
        return merged

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_single_batch(
        self, extractor: VerseExtractor
    ) -> List[Dict[str, Any]]:
        """Worker function submitted to the thread pool."""
        results = extractor.run_batch()
        extractor.save_results(self._output_dir)
        return results

    def _save_phase_results(self, summary: Dict[str, Any]) -> None:
        """Persist the phase-level summary JSON."""
        out = Path(self._output_dir)
        out.mkdir(parents=True, exist_ok=True)
        dest = out / "phase3_results.json"
        try:
            with open(dest, "w", encoding="utf-8") as fh:
                json.dump(summary, fh, indent=2)
            logger.info("Phase summary written to %s", dest)
        except Exception as exc:  # pragma: no cover
            logger.warning("Could not save phase summary: %s", exc)
