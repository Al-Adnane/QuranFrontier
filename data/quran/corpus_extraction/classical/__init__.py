"""Citation-grade corpus for five classical Arabic text families.

This package holds the schema, the family adapters, the validator and the
ingestion pipeline for:

* ``naskh``    — abrogation (al-nāsikh wa-l-mansūkh), per school
* ``wujuh``    — al-ashbāḥ: the several legitimate faces of a verse
* ``amthal``   — parables (amthāl al-Qur'ān)
* ``qisas``    — prophetic narrative (qiṣaṣ al-anbiyāʾ)
* ``fawasil``  — tanwīn sections (fawāṣil al-suwar)

See :mod:`data.quran.corpus_extraction.classical.schema` for the data model
and the rules it enforces.
"""

from data.quran.corpus_extraction.classical.schema import (
    CITATION_STATUS,
    FAMILIES,
    NASKH_SCHOOLS,
    NASKH_TYPES,
    QISAS_PROVENANCE,
    TEXT_ORIGIN,
    AmthalEntry,
    Edition,
    FamilyRecord,
    FawasilSection,
    NaskhDetermination,
    Passage,
    QisasNarrative,
    RowCitation,
    SchemaError,
    WujuhFace,
    Work,
    build_target_works,
    content_hash,
    normalize_text,
    strip_diacritics,
)
from data.quran.corpus_extraction.classical.families import (
    ADAPTERS,
    AdapterError,
    FamilyAdapter,
)
from data.quran.corpus_extraction.classical.registry import ClassicalRegistry
from data.quran.corpus_extraction.classical.validation import (
    ClassicalValidator,
    ValidationFinding,
    ValidationReport,
)

__all__ = [
    "ADAPTERS",
    "AdapterError",
    "AmthalEntry",
    "CITATION_STATUS",
    "ClassicalRegistry",
    "ClassicalValidator",
    "Edition",
    "FAMILIES",
    "FamilyAdapter",
    "FamilyRecord",
    "FawasilSection",
    "NASKH_SCHOOLS",
    "NASKH_TYPES",
    "NaskhDetermination",
    "Passage",
    "QISAS_PROVENANCE",
    "QisasNarrative",
    "RowCitation",
    "SchemaError",
    "TEXT_ORIGIN",
    "ValidationFinding",
    "ValidationReport",
    "WujuhFace",
    "Work",
    "build_target_works",
    "content_hash",
    "normalize_text",
    "strip_diacritics",
]
