"""Phase 3: Parallel Verse Extraction.

This package implements a parallel extraction system capable of processing
all 6,236 Quranic verses using concurrent batch workers.
"""

from .verse_mapper import VerseMapper
from .extractor import VerseExtractor
from .coordinator import Phase3Coordinator

__all__ = ["VerseMapper", "VerseExtractor", "Phase3Coordinator"]
