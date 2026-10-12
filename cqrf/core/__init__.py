"""CQRF core: normalization, Abjad, guardrails, models, indexer, concordance."""
from .abjad import ABJAD_MASHRIQI, calculate_abjad, get_abjad_disclaimer
from .concordance import CQRFCorpus, ConcordanceEngine
from .guardrails import (
    FORBIDDEN_KEYS, EpistemologicalViolationError, assert_epistemologically_safe,
    scan_for_violations, validate_record,
)
from .indexer import CQRFVerseIndexer
from .classical_sources import (
    CORE_TAFSIR_ENGINES, QIRAAT_READERS, TafsirMethod, AsbabReference,
    list_tafsir_engines, list_qiraat_readers, all_riwayat,
)
from .retrieval_agent import ClassicalBundle, ClassicalRetrievalAgent
from . import lexicon
from .models import (
    CANONICAL_READERS, ClassicalTafsirReference, CQRFVerseRecord, QiraatVariant,
    RhetoricalAnalysis,
)
from .normalizer import (
    ARABIC_ALPHABET_28, count_chars_uthmani, count_letters_sigma28,
    normalize_sigma28, tokenize, strip_tashkeel, word_count,
)

__all__ = [
    "ABJAD_MASHRIQI", "calculate_abjad", "get_abjad_disclaimer",
    "CQRFCorpus", "ConcordanceEngine",
    "FORBIDDEN_KEYS", "EpistemologicalViolationError", "assert_epistemologically_safe",
    "scan_for_violations", "validate_record",
    "CQRFVerseIndexer",
    "classical_sources", "retrieval_agent", "lexicon",
    "CANONICAL_READERS", "ClassicalTafsirReference", "CQRFVerseRecord", "QiraatVariant",
    "RhetoricalAnalysis",
    "ARABIC_ALPHABET_28", "count_chars_uthmani", "count_letters_sigma28",
    "normalize_sigma28", "tokenize", "strip_tashkeel", "word_count",
]
