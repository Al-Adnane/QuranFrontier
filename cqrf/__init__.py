"""CQRF — Computational Qur'anic Research Framework (v1.1).

Auxiliary research tool for computational indexing, concordance and cross-referencing
of Qur'anic text. It does NOT constitute tafsir, generate rulings, or formalize divine
intent. (Qur'an 18:109; 31:27.)

Levels: 1 source · 2 classical scholarship · 3 methodology/readings · 4 auxiliary tools.
"""
from .core.normalizer import (
    ARABIC_ALPHABET_28, count_chars_uthmani, count_letters_sigma28,
    normalize_sigma28, strip_tashkeel,
)
from .core.abjad import ABJAD_MASHRIQI, calculate_abjad, get_abjad_disclaimer
from .core.guardrails import (
    EpistemologicalViolationError, assert_epistemologically_safe,
    scan_for_violations, validate_record,
)
from .core.models import (
    CQRFVerseRecord, ClassicalTafsirReference, QiraatVariant, RhetoricalAnalysis,
)
from .core.indexer import CQRFVerseIndexer
from .core.concordance import CQRFCorpus, ConcordanceEngine
from .core.classical_sources import (
    CORE_TAFSIR_ENGINES, QIRAAT_READERS, TafsirMethod, AsbabReference,
    all_riwayat, list_tafsir_engines, list_qiraat_readers,
)
from .core.retrieval_agent import ClassicalBundle, ClassicalRetrievalAgent
from .core.qurancom import (
    MCPQuranClient, QuranComClient, UnsafeURLError, validate_url,
)
from .core import lexicon, model

__version__ = "1.1.0"
__all__ = [
    "ARABIC_ALPHABET_28", "count_chars_uthmani", "count_letters_sigma28",
    "normalize_sigma28", "strip_tashkeel",
    "ABJAD_MASHRIQI", "calculate_abjad", "get_abjad_disclaimer",
    "EpistemologicalViolationError", "assert_epistemologically_safe",
    "scan_for_violations", "validate_record",
    "CQRFVerseRecord", "ClassicalTafsirReference", "QiraatVariant", "RhetoricalAnalysis",
    "CQRFVerseIndexer", "CQRFCorpus", "ConcordanceEngine",
    "CORE_TAFSIR_ENGINES", "QIRAAT_READERS", "TafsirMethod", "AsbabReference",
    "all_riwayat", "list_tafsir_engines", "list_qiraat_readers",
    "ClassicalBundle", "ClassicalRetrievalAgent", "lexicon",
    "MCPQuranClient", "QuranComClient", "UnsafeURLError", "validate_url",
    "model",
    "__version__",
]
