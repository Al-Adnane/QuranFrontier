"""Data models — strict Level 1-4 separation, guardrail-checked on serialization."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .abjad import DISCLAIMER as ABJAD_DISCLAIMER
from .classical_sources import BASELINE_READER, BASELINE_TRANSMISSION, QIRAAT_READERS
from .guardrails import validate_record
from . import model as _model

# the TEN canonical readers (transmissions are separate; see classical_sources)
CANONICAL_READERS = tuple(QIRAAT_READERS)
_NASKH = {"Muḥkam", "Mutashābih", "Nāsikh", "Mansūkh", "Unassessed"}


_QIRAAT_STATUS = {"differs", "agrees", "unverified"}


@dataclass
class QiraatVariant:
    """One canonical reading of a verse (Level 1): a reader + its transmission.

    Tri-state. ``status`` is ``"differs"`` or ``"agrees"`` ONLY when a source
    establishes it; otherwise ``"unverified"``. The qirāʾāt differ on a large
    fraction of the text, so treating "no variant recorded here" as agreement
    manufactures a false claim of uniformity. ``differs`` is derived from
    ``status`` (``None`` when unverified) and kept for convenience only.
    """
    reader: str
    transmission: str = ""
    status: str = "unverified"          # differs | agrees | unverified
    differs: Optional[bool] = None      # derived: True / False / None
    type: str = ""
    note: str = ""
    source: Optional[str] = None        # the source that establishes status, if any

    def __post_init__(self) -> None:
        if self.differs is not None and self.status == "unverified":
            self.status = "differs" if self.differs else "agrees"
        if self.status not in _QIRAAT_STATUS:
            raise ValueError(f"qiraat status must be one of {sorted(_QIRAAT_STATUS)}")
        if self.status == "agrees" and not self.source:
            raise ValueError(
                "status 'agrees' requires a source: absence of a recorded variant "
                "is not evidence of agreement (use 'unverified')")
        if self.differs is None:
            self.differs = (True if self.status == "differs"
                            else False if self.status == "agrees" else None)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


_CITATION_STATUS = {"located", "locator_pending", "not_retrieved"}


@dataclass
class ClassicalTafsirReference:
    """Citation container for a classical exegetical work (Level 2).

    A Level-2 entry is a CITATION. It must either carry a citable locator
    (work + volume/page) or declare that the locator is pending. ``summary`` is a
    retrieval-coverage note about the source, never a paraphrase of the source's
    content: generating the latter would be tafsīr, which this framework does not do.
    """
    scholar_name: str
    work_title: str
    tafsir_type: str
    summary: str
    # al-nāsikh wa-l-mansūkh is an ESSENTIAL discipline (Ansari, 2026-10-08). A naskh
    # determination is a claim about abrogation and must not be defaulted: 'Unassessed'
    # until a named source establishes it.
    naskh_status: str = "Unassessed"
    naskh_source: Optional[str] = None
    scholarly_consensus: Optional[str] = None
    volume_page: Optional[str] = None
    locator: Optional[str] = None
    citation_status: str = "locator_pending"
    summary_kind: str = "retrieval_coverage"
    citation_url: Optional[str] = None
    content_sha256: Optional[str] = None
    content_chars: Optional[int] = None
    edition_id: Optional[str] = None
    # which ʿulūm al-Qurʾān discipline this citation serves (model.DISCIPLINES id),
    # so coverage per discipline is measurable from the artifact, not asserted
    discipline: Optional[str] = None
    # the verse the SOURCE attributes the span to, from its own citation URL. For a
    # grouped-commentary work this may precede the requested verse, in which case the
    # span is NOT verse-specific and the locator must say so.
    attributed_to: Optional[str] = None
    verse_specific: bool = True
    # which register of reading this citation belongs to (hermeneutics.REGISTERS).
    # Retrieved tafsīr is ẓāhir by default — the apparent, evidence-bound meaning — and
    # saying so is the point: the framework reads in one register and now declares it.
    register: str = "zahir"

    def __post_init__(self) -> None:
        if self.naskh_status not in _NASKH:
            raise ValueError(f"naskh_status must be one of {sorted(_NASKH)}")
        if self.naskh_status != "Unassessed" and not self.naskh_source:
            raise ValueError(
                f"naskh_status {self.naskh_status!r} asserts a determination about "
                "abrogation and requires naskh_source; use 'Unassessed' otherwise")
        if not (self.scholar_name and self.work_title and self.summary):
            raise ValueError("scholar_name, work_title and summary are required")
        if self.citation_status not in _CITATION_STATUS:
            raise ValueError(f"citation_status must be one of {sorted(_CITATION_STATUS)}")
        if self.citation_status == "located" and not (self.locator or self.volume_page):
            raise ValueError("citation_status 'located' requires a locator or volume_page")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scholarName": self.scholar_name,
            "workTitle": self.work_title,
            "tafsirType": self.tafsir_type,
            "summary": self.summary,
            "summaryKind": self.summary_kind,
            "naskhStatus": self.naskh_status,
            "naskhSource": self.naskh_source,
            "scholarlyConsensus": self.scholarly_consensus,
            "volumePage": self.volume_page,
            "locator": self.locator,
            "citationStatus": self.citation_status,
            "citationUrl": self.citation_url,
            "contentSha256": self.content_sha256,
            "contentChars": self.content_chars,
            "editionId": self.edition_id,
            "discipline": self.discipline,
            "attributedTo": self.attributed_to,
            "verseSpecific": self.verse_specific,
            "register": self.register,
        }


@dataclass
class RhetoricalAnalysis:
    """Balāgha analysis (Level 3). A verse may carry several devices at once."""
    ilm_al_maani: Optional[str] = None
    ilm_al_bayan: List[str] = field(default_factory=list)
    ilm_al_badi: List[str] = field(default_factory=list)
    scholarly_attribution: Optional[str] = None
    note: str = "devices co-occur and are context-dependent; indicative, not exhaustive"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CQRFVerseRecord:
    """A four-level CQRF record. ``to_dict`` runs the guardrails before returning."""
    verse_key: str
    text_uthmani: str
    revelation_type: str
    classical_tafsir: List[ClassicalTafsirReference]
    # Level 2: asbāb al-nuzūl citations (verbatim retrieved spans with locators)
    asbab_citations: List[Dict[str, Any]] = field(default_factory=list)
    # Level 2: measured reception (works present, disciplines covered/silent)
    reception: Optional[Dict[str, Any]] = None
    # Level 1 extra
    canonical_readings: List[QiraatVariant] = field(default_factory=list)
    # Level 3 extra
    rhetorical_analysis: Optional[RhetoricalAnalysis] = None
    speech_act: Optional[Dict[str, Any]] = None
    logic_smt2: Optional[str] = None
    residual_omega: Dict[str, str] = field(default_factory=dict)   # categorical only
    # Ansari (2026-10-08): dalālah is a property of a specific dalīl for a specific
    # ḥukm, NOT of the verse; a blanket per-verse label is overreach. So claims are
    # recorded one at a time, each requiring a school and a source. Empty by default.
    dalalah_claims: List[Dict[str, Any]] = field(default_factory=list)
    ontological_category: Optional[str] = None
    study_quran: Optional[Dict[str, Any]] = None
    # Level 4 metrics (filled by the indexer)
    word_count: int = 0
    letter_count_sigma28: int = 0
    char_count_uthmani: int = 0
    abjad_total: int = 0
    abjad_breakdown: str = ""
    morphological_roots: List[str] = field(default_factory=list)
    vector_embedding: Optional[Dict[str, Any]] = None
    null_baselines: Optional[Dict[str, Any]] = None
    word_profile: Optional[Dict[str, Any]] = None
    quantum_profile: Optional[Dict[str, Any]] = None
    root_profile: Optional[Dict[str, Any]] = None
    cqrf_version: str = "1.1.0"
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not self.verse_key or self.verse_key.count(":") != 1:
            raise ValueError(f"verse_key must be 'S:A', got {self.verse_key!r}")
        if self.revelation_type not in ("Makkan", "Medinan"):
            raise ValueError("revelation_type must be 'Makkan' or 'Medinan'")
        if not self.classical_tafsir:
            raise ValueError("at least one ClassicalTafsirReference is required")

    def to_dict(self) -> Dict[str, Any]:
        # Derived layer: recompute from the definitions so a shipped number can never
        # drift from the map that is supposed to produce it (model.P7).
        st = _model.structural(self.text_uthmani)
        lf = st["letterMonoid"]["letterFunctionals"]
        assert lf["ell"] == self.letter_count_sigma28, (
            f"{self.verse_key}: ℓ=𝟙·π(ν(a))={lf['ell']} disagrees with stored "
            f"letter_count_sigma28={self.letter_count_sigma28}")
        assert lf["alpha"] == self.abjad_total, (
            f"{self.verse_key}: α=A·π(ν(a))={lf['alpha']} disagrees with stored "
            f"abjad_total={self.abjad_total}")
        assert st["wordMonoid"]["wordCount"] == self.word_count, (
            f"{self.verse_key}: W_word disagrees with stored word_count")

        doc = {
            "@id": f"cqrf:verse/{self.verse_key.replace(':', '/')}",
            "@type": "CQRFVerseRecord",
            "verseKey": self.verse_key,
            "cqrfVersion": self.cqrf_version,
            "generatedAt": self.generated_at,
            "disclaimer": ("Auxiliary research tool. NOT tafsir, NOT a religious authority, "
                           "and it does NOT formalize divine meaning."),
            "epistemologicalHierarchy": {
                "primary_sources": ["Qur'an", "Sahih Hadith"],
                "secondary_sources": ["Classical tafsir", "Usul al-fiqh"],
                "tertiary_tools": ["computational analysis", "vector embeddings"],
            },
            "level1_textualFoundation": {
                "textUthmani": self.text_uthmani,
                "revelationType": self.revelation_type,
                "primaryQiraah": "Hafs 'an 'Asim (baseline)",
                "qiraatSummary": ({
                    "differs": sum(1 for v in self.canonical_readings if v.status == "differs"),
                    "agrees": sum(1 for v in self.canonical_readings if v.status == "agrees"),
                    "unverified": sum(1 for v in self.canonical_readings if v.status == "unverified"),
                    "total": len(self.canonical_readings),
                } if self.canonical_readings else None),
                "qiraatNote": ("'unverified' means no source was consulted for that riwāyah "
                               "here — it does NOT mean the reading agrees. Absence of a "
                               "recorded variant is not evidence of agreement."),
                "canonicalReadings": [v.to_dict() for v in self.canonical_readings],
            },
            "level2_classicalScholarship": {
                "classicalTafsir": [t.to_dict() for t in self.classical_tafsir],
                "asbabCitations": self.asbab_citations,
                "reception": self.reception,
                "studyQuran": self.study_quran,
                "note": ("Level 2 is citation material only. Each entry carries a locator, a "
                         "citation URL and a content SHA-256; the verbatim text lives in "
                         "research/science/ops/artifacts/output/tafsir_spans_*.json. No entry paraphrases or generates "
                         "exegesis."),
            },
            "level3_methodology": {
                "rhetoricalFramework": self.rhetorical_analysis.to_dict() if self.rhetorical_analysis else None,
                # Balāgha is CITED from the balāgha works (al-Kashshāf, al-Taḥrīr wa-l-Tanwīr),
                # never generated: an invented device list would be our tafsīr.
                "rhetoricalCitations": [
                    t.to_dict() for t in self.classical_tafsir
                    if (t.tafsir_type or "").lower().startswith(("rhetorical", "bal"))],
                "rhetoricalNote": ("Balāgha observations are citations to the balāgha works, "
                                   "not devices the framework determined for itself."),
                "speechAct": self.speech_act,
                "logicSmt2": self.logic_smt2,
                # Dalālah is per-claim, not per-verse (Ansari, 2026-10-08). Empty
                # until a claim carries a school and a named classical source.
                "dalalahClaims": self.dalalah_claims,
                # THE HERMENEUTIC DECLARATION. The four levels are epistemic, not
                # hermeneutic; the framework reads in the ẓāhir register and says so.
                "hermeneuticRegister": {
                    "readingIn": "zahir",
                    "registerClaims": [],
                    "registersCovered": ["zahir"],
                    "registersAbsent": ["tawil", "ishara", "lataif", "haqaiq", "tafwid"],
                    "declaration": ("This record reads ẓāhir — the apparent, evidence-bound "
                                    "meaning — and cites only works that read there. "
                                    "ishāra/laṭāʾif/ḥaqāʾiq are contested registers and are "
                                    "not represented; taʾwīl requires cited evidence and is "
                                    "recorded only where one is given; tafwīḍ is catalogued "
                                    "in the Ω positions, never resolved."),
                    "blockedConstruct": {
                        "construct": ("each verse has a ẓahr and a baṭn to seven baṭns"),
                        "status": "weak / inauthentic",
                        "why": ("al-Suyūṭī noted the chains; Ibn Taymiyyah rejected the "
                                "numerical claim while affirming the Qur'an's depth. "
                                "Not modelled as structure."),
                    },
                },
                "dalalahNote": ("qat'i/dhanni al-dalalah is a property of a specific "
                                "dalīl for a specific ḥukm, not of a verse as a whole; it "
                                "may differ within one verse. A blanket per-verse label "
                                "would be methodological overreach and requires, at "
                                "minimum, a named school and a classical source."),
                # Ω recorded as a CATALOGUE of classical positions, with no normative
                # default and no level marked maximal (Ansari, 2026-10-08).
                "residualOmega": {
                    "positionsRecorded": (self.residual_omega or {}).get("positions", []),
                    "normativeStance": "none",
                    "scholarsDiffer": bool((self.residual_omega or {}).get("positions")),
                    "basis": ("muqattaʿāt: the classical positions are (a) tafwīḍ — meaning "
                              "known only to God, (b) taʾwīl — symbolic/linguistic "
                              "interpretation, (c) attention-markers with no semantic "
                              "content. The tool records them and takes no side."),
                    "disclaimer": ("Categorical catalogue only. No level is marked maximal "
                                   "and no position is normative; the ghayb is not "
                                   "quantifiable."),
                },
                # AUTHORED, not derived: an editorial assignment about WHO a verse
                # addresses. Lives in Level 3, never in Level 2 as classical scholarship.
                "ontologyAssignment": ({
                    "dataKind": _model.AUTHORED,
                    "label": self.ontological_category,
                    "basis": ("verse-range assignment (2:2–2:5 → M, 2:6–2:7 → K, "
                              "2:8–2:20 → N) declared in research/math/quran/verse_matrix.py"),
                    "classicalBasis": ("the division of al-Baqara's opening into verses on the "
                                       "believers (2–5), the disbelievers (6–7) and the "
                                       "hypocrites (8–20) is reported from Mujāhid and cited by "
                                       "al-Ṭabarī and Ibn Kathīr (confirmed by ansari.chat, "
                                       "2026-10-23, claim O3, 3/3)"),
                    "circularity": ("the embedding centroids are built from the SAME verse "
                                    "ranges, so the cosine can neither corroborate nor "
                                    "disconfirm this label — it is fitted to it"),
                    "boundariesApproximate": True,
                    "boundaryNote": ("boundaries are approximate and some verses have "
                                     "overlapping or debated audiences; the tripartite "
                                     "structure of the surah's opening is the dominant "
                                     "classical reading, not a settled partition"),
                    "purpose": ("descriptive indexing only — NOT definitive tafsir, and it "
                                "settles no exegetical dispute (Ansari, 2026-10-08)"),
                    "disclaimer": ("An authored modelling choice about audience, not a "
                                   "measurement of belief."),
                } if self.ontological_category else None),
                # ontologyFusion (μ_min = min(μ_ghayb, …)) was removed 2026-10-23. It was a rule
                # with no values and no use. Ansari (claim O1, 3/3 "partly") holds numeric
                # degrees on such categories permissible only as a transparent method whose
                # criteria are sourced from the classical works. This index has no such
                # sourced criteria, so it makes no such claim.
            },
            "level4_auxiliaryMetrics": {
                "disclaimer": ("Auxiliary research metrics for indexing/concordance. "
                               "No religious authority; not tafsir."),
                "dataKind": {k: _model.data_kind(k) for k in
                             ("letterFunctionals", "parikh", "ngramProfile", "wordCount",
                              "letterCount_sigma28", "abjadValue", "charCount_uthmani",
                              "morphologicalRoots", "embedding", "nullBaselines",
                              "wordProfile", "quantumProfile", "rootProfile", "reception")},
                "wordCount": self.word_count,
                "wordMonoid": st["wordMonoid"]["definition"],
                "letterCount_sigma28": self.letter_count_sigma28,
                "charCount_uthmani": self.char_count_uthmani,
                "letterFunctionals": lf,
                "parikh": st["letterMonoid"]["parikh"],
                "ngramProfile": st["orderSensitive"],
                "abjadValue": {"total": self.abjad_total, "breakdown": self.abjad_breakdown,
                               "disclaimer": ABJAD_DISCLAIMER},
                "morphologicalRoots": self.morphological_roots,
                "vectorEmbedding": self.vector_embedding,
                "nullBaselines": self.null_baselines,
                "wordProfile": self.word_profile,
                "quantumProfile": self.quantum_profile,
                "rootProfile": self.root_profile,
            },
        }
        validate_record(doc)      # guardrails run on the way out
        _model.assert_ledger_respected(doc["level4_auxiliaryMetrics"])
        # compliance is asserted only AFTER the guardrail has actually passed
        doc["epistemologicalCompliance"] = "VERIFIED_DYNAMIC"
        return doc
