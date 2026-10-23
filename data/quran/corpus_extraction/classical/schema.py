"""Citation-grade schema for five classical Arabic text families.

Families
--------
``naskh``    — abrogation (al-nāsikh wa-l-mansūkh). Requires school-specific
               records; a single scalar verdict is epistemologically wrong.
``wujuh``    — al-ashbāḥ: several legitimate readings/faces of one verse.
``amthal``   — parables (amthāl al-Qurʾān) and their exegetical mapping.
``qisas``    — prophetic narrative (qiṣaṣ al-anbiyāʾ).
``fawasil``  — tanwīn sections (fawāṣil al-suwar): headings over verse groups.

Design rules (enforced in ``validation``):

1. Every row carries its own :class:`RowCitation`. A work-level bibliography is
   never sufficient — each row must name the edition and locator it came from.
2. A citation is either *located* (it has a locator) or it declares that the
   locator is pending. A row may never claim a locator it does not have.
3. Naskh determinations are per-school. Disagreement between schools is data,
   not noise: it is recorded as parallel records, never averaged into a score.
4. Nothing here interprets, ranks, or quantifies. The records are citations of
   what a source says, with the source named.

The citation vocabulary follows ``research.cqrf.core.models``
(``located`` / ``locator_pending`` / ``not_retrieved``) so records round-trip
into CQRF Level-2 payloads without renaming.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

# --------------------------------------------------------------------------
# Controlled vocabularies
# --------------------------------------------------------------------------

#: The five supported families, in canonical listing order.
FAMILIES: Tuple[str, ...] = ("naskh", "wujuh", "amthal", "qisas", "fawasil")

#: Citation status, aligned with ``research.cqrf.core.models._CITATION_STATUS``.
CITATION_STATUS: Tuple[str, ...] = ("located", "locator_pending", "not_retrieved")

#: How a row's text was obtained. Distinguishes a typeset edition from an OCR
#: derivative, which changes how much the checksum means.
TEXT_ORIGIN: Tuple[str, ...] = ("typeset", "ocr", "transcribed", "unknown")

#: Jurisprudential schools a naskh determination may be attributed to.
#: Open vocabulary by design: schools branch, and this list is not closed.
NASKH_SCHOOLS: Tuple[str, ...] = (
    "hanafi",
    "maliki",
    "shafi'i",
    "hanbali",
    "dhahiri",
    "ibn_hazm",
    "ibn_taymiyya",
    "general",
)

#: Abrogation taxonomy used by the classical works.
#:
#: ``sarih``  — explicit textual abrogation (naskh ṣarīḥ)
#: ``dimni``  — abrogation by contradiction (naskh dimnī)
#: ``juzui``  — partial abrogation (naskh juzʾī)
#: ``mawquf`` — suspended, neither abrogating nor abrogated (muwaqquf)
#: ``mujmal`` — the work reports the case without resolving it (mujmal)
#:
#: ``unclassified`` — the work states the abrogation without saying which
#: kind it is. This is by far the commonest case in the works, and it is
#: recorded as such rather than being assigned a kind the source does not
#: state. A determination whose kind is ``unclassified`` is a real
#: determination; it simply does not classify itself.
NASKH_TYPES: Tuple[str, ...] = (
    "sarih",
    "dimni",
    "juzui",
    "mawquf",
    "mujmal",
    "unclassified",
)

#: Provenance class of a qiṣaṣ narrative, used to enforce the authenticity
#: boundary against al-Thaʿlabī's *isrāʾīliyyāt*.
QISAS_PROVENANCE: Tuple[str, ...] = (
    "quranic",     # stated in the Qurʾān itself
    "thaqifi",     # transmitted by the Prophet's household / companions
    "israeli",     # Israelite lore (isrāʾīliyyāt) — not authoritative
    "disputed",    # scholars disagree about the chain
    # Added 2026-10-22. Without this state the enum forced a false choice: an
    # extractor reading a page could only call a narrative "thaqifi" or
    # "disputed", and the first draft labelled 300 sections thaqifi on the
    # strength of a passing "رواه" anywhere on the page. A corpus that must
    # pick a provenance it cannot establish will pick a wrong one. This is the
    # same defect as a naskh boolean, and it is fixed the same way: record the
    # absence of a determination.
    "unassessed",  # provenance not established — the tool declines to claim it
)


class SchemaError(ValueError):
    """Raised when a record violates the citation-grade invariants."""


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------

_TASHKEEL = re.compile(r"[\u064b-\u065f\u0670\u06d6-\u06ed]")
_TATWEEL = re.compile(r"\u0640+")


def strip_diacritics(text: str) -> str:
    """Remove harakat and tatweel, leaving letters."""
    return _TATWEEL.sub("", _TASHKEEL.sub("", text))


def normalize_text(text: str) -> str:
    """NFC-normalise and collapse whitespace.

    Normalisation is limited to Unicode form and whitespace. It never rewrites
    letters, because doing so would silently alter a citation's evidence.
    """
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def content_hash(text: str) -> str:
    """SHA-256 of the *normalised* text — the checksum stored on citations."""
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SchemaError(message)



# --------------------------------------------------------------------------
# Edition / work
# --------------------------------------------------------------------------


@dataclass
class Edition:
    """A digitised instance of a classical work.

    An *edition* is the material artefact a citation points at: the edition,
    the printing, the digitisation and its provenance. Two editions of the same
    work have different page numbers, so a locator is meaningless without one.
    """

    edition_id: str
    title: str
    author: str
    #: Stable identifier for the digitised artefact, e.g. an archive.org id.
    external_id: Optional[str] = None
    #: Where the digitised artefact can be retrieved.
    url: Optional[str] = None
    #: Editor / publisher / print year, as free text (editions vary).
    imprint: Optional[str] = None
    #: Year of death of the author, used for chronological ordering.
    author_death_year: Optional[int] = None
    #: How the text in this edition was obtained.
    text_origin: str = "unknown"
    #: Checksum of the edition's source file, when one exists.
    source_sha256: Optional[str] = None
    #: Licence or public-domain determination for reuse.
    rights: Optional[str] = None
    #: Year of digitisation.
    digitised_year: Optional[int] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.edition_id.strip()), "edition_id is required")
        _require(bool(self.title.strip()), "edition title is required")
        _require(bool(self.author.strip()), "edition author is required")
        _require(self.text_origin in TEXT_ORIGIN,
                 f"text_origin must be one of {sorted(TEXT_ORIGIN)}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "editionId": self.edition_id,
            "title": self.title,
            "author": self.author,
            "externalId": self.external_id,
            "url": self.url,
            "imprint": self.imprint,
            "authorDeathYear": self.author_death_year,
            "textOrigin": self.text_origin,
            "sourceSha256": self.source_sha256,
            "rights": self.rights,
            "digitisedYear": self.digitised_year,
            "notes": self.notes,
        }


@dataclass
class Work:
    """A classical work as an intellectual object.

    Distinct from :class:`Edition`: the work survives across editions, the
    edition is one materialisation of it.
    """

    work_id: str
    title: str
    author: str
    family: str
    #: Short description of the work's scope and genre.
    description: Optional[str] = None
    author_death_year: Optional[int] = None
    #: The works this one depends on or quotes, by work id.
    related_works: List[str] = field(default_factory=list)
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.work_id.strip()), "work_id is required")
        _require(bool(self.title.strip()), "work title is required")
        _require(bool(self.author.strip()), "work author is required")
        _require(self.family in FAMILIES,
                 f"family must be one of {sorted(FAMILIES)}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "workId": self.work_id,
            "title": self.title,
            "author": self.author,
            "family": self.family,
            "description": self.description,
            "authorDeathYear": self.author_death_year,
            "relatedWorks": list(self.related_works),
            "notes": self.notes,
        }



# --------------------------------------------------------------------------
# Passage
# --------------------------------------------------------------------------


@dataclass
class Passage:
    """A located span of text within an edition.

    The passage is the *evidence*. A record cites a passage; the passage knows
    where in the edition it came from and what its text hashes to.
    """

    passage_id: str
    edition_id: str
    #: Where in the edition this passage sits. Non-empty by construction —
    #: e.g. "vol. 2, p. 141", "ḥadīth 2718", "kitāb 3, ḥabba 2",
    #: "sūrah 2, ṭāʿifa 12".
    locator: str
    text: str
    #: Short label, e.g. the ḥadīth number or the section heading.
    label: Optional[str] = None
    #: The verse key this passage is about, where the work is verse-indexed.
    verse_key: Optional[str] = None
    #: SHA-256 of the normalised passage text.
    text_sha256: Optional[str] = None
    #: Character count of the passage, as a retrieval-coverage measure.
    content_chars: Optional[int] = None
    #: Other locator forms, e.g. {"volume": "2", "page": "141"}.
    locator_parts: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require(bool(self.passage_id.strip()), "passage_id is required")
        _require(bool(self.edition_id.strip()), "passage edition_id is required")
        _require(bool(self.locator.strip()), "passage locator is required")
        _require(bool(self.text.strip()), "passage text is required")
        if self.text_sha256 is None:
            self.text_sha256 = content_hash(self.text)
        if self.content_chars is None:
            self.content_chars = len(self.text)

    @property
    def citation_status(self) -> str:
        """``located`` — a passage always has a locator by construction."""
        return "located"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "passageId": self.passage_id,
            "editionId": self.edition_id,
            "locator": self.locator,
            "label": self.label,
            "verseKey": self.verse_key,
            "text": self.text,
            "textSha256": self.text_sha256,
            "contentChars": self.content_chars,
            "locatorParts": dict(self.locator_parts),
        }


# --------------------------------------------------------------------------
# Row-level citation
# --------------------------------------------------------------------------


@dataclass
class RowCitation:
    """A row's own citation — the unit of provenance in this schema.

    Every record in every family carries at least one of these. A work-level
    bibliography does not substitute for it: it tells you what the book is, not
    where this row came from.
    """

    #: Identifier of the cited edition.
    edition_id: str
    #: Where in the edition. Required for ``located``.
    locator: Optional[str] = None
    #: Who is being cited (the author, or a commentator quoting them).
    scholar: Optional[str] = None
    #: The work being cited.
    work_title: Optional[str] = None
    #: Stable id of the cited edition's work, when known.
    work_id: Optional[str] = None
    #: One of ``located`` / ``locator_pending`` / ``not_retrieved``.
    #: When omitted it is inferred: a citation that carries a locator is
    #: ``located``; one without is ``locator_pending``.
    status: Optional[str] = None
    #: Checksum of the cited text, for the exact span that was read.
    content_sha256: Optional[str] = None
    #: Character count of the cited span.
    content_chars: Optional[int] = None
    #: Free-text note: edition used, ambiguity, why the locator is pending.
    note: Optional[str] = None
    #: Where the passage was retrieved from (file path or URL).
    retrieval_url: Optional[str] = None
    #: Whether the citation is verse-specific, or spans a wider passage.
    verse_specific: bool = True

    def __post_init__(self) -> None:
        _require(bool(self.edition_id.strip()), "citation edition_id is required")
        if self.status is None:
            self.status = "located" if (self.locator or "").strip() else "locator_pending"
        _require(self.status in CITATION_STATUS,
                 f"citation status must be one of {sorted(CITATION_STATUS)}")
        if self.status == "located":
            _require(bool((self.locator or "").strip()),
                     "a 'located' citation requires a locator")
        if self.status == "not_retrieved":
            _require(not self.locator,
                     "a 'not_retrieved' citation must not carry a locator")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "editionId": self.edition_id,
            "locator": self.locator,
            "scholar": self.scholar,
            "workTitle": self.work_title,
            "workId": self.work_id,
            "status": self.status,
            "contentSha256": self.content_sha256,
            "contentChars": self.content_chars,
            "note": self.note,
            "retrievalUrl": self.retrieval_url,
            "verseSpecific": self.verse_specific,
        }



# --------------------------------------------------------------------------
# Family payloads
# --------------------------------------------------------------------------


@dataclass
class NaskhDetermination:
    """One school's determination about one abrogation relation.

    Naskh is recorded as a set of these, one per school, on the same relation.
    A single verdict would misrepresent a literature in which the schools
    differ — including on whether the relation is a naskh at all.
    """

    school: str
    #: The abrogated (mansūkh) verse, e.g. "2:240".
    mansukh_verse: Optional[str]
    #: The abrogating (nāsikh) verse, e.g. "2:234".
    #:
    #: May be absent. The works sometimes identify the abrogating verse by
    #: description rather than by number — "the verse of the sword" — and
    #: that is a real state of the literature. A determination that names
    #: only one side of the relation is still a determination; one that
    #: names neither is not, and is refused.
    nasikh_verse: Optional[str]
    #: One of :data:`NASKH_TYPES`.
    naskh_type: str
    #: The school's stance: "affirms", "rejects", "unclear", "defers".
    stance: str = "affirms"
    #: Whether the school agrees this is abrogation at all.
    is_naskh: bool = True
    #: What the school says, in the source's own terms (quoted, not paraphrased
    #: into an evaluation).
    wording: Optional[str] = None
    #: The topic label the source uses, e.g. "iddah", "qiblah".
    topic: Optional[str] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.school.strip()),
                 "naskh determination requires a school")
        _require(self.naskh_type in NASKH_TYPES,
                 f"naskh_type must be one of {sorted(NASKH_TYPES)}")
        _require(bool((self.mansukh_verse or "").strip())
                 or bool((self.nasikh_verse or "").strip()),
                 "a naskh determination must name at least one side of the "
                 "abrogation relation")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "school": self.school,
            "mansukhVerse": self.mansukh_verse,
            "nasikhVerse": self.nasikh_verse,
            "naskhType": self.naskh_type,
            "stance": self.stance,
            "isNaskh": self.is_naskh,
            "wording": self.wording,
            "topic": self.topic,
            "notes": self.notes,
        }


@dataclass
class WujuhFace:
    """One legitimate face (wujūh) of a verse.

    al-Ashbaḥ wal-Nuzā'ir collects, for a given verse, the several ways the
    commentators read it. Each face is recorded separately with its own
    attribution — the faces are not ranked against one another.
    """

    #: The commentator or school the face belongs to.
    holder: str
    #: The reading itself (the wording or sense the face attributes).
    reading: Optional[str] = None
    #: The face's label in the source, e.g. "wujūh 1".
    face_number: Optional[int] = None
    #: The grammatical or semantic device the face turns on, e.g. "ishtirāk".
    basis: Optional[str] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.holder.strip()), "wujuh face requires a holder")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "holder": self.holder,
            "reading": self.reading,
            "faceNumber": self.face_number,
            "basis": self.basis,
            "notes": self.notes,
        }


@dataclass
class AmthalEntry:
    """One parable and the verse it is drawn from."""

    #: The parable's text as the source gives it.
    parable: str
    #: The verse the parable is said to illustrate, e.g. "2:26".
    verse_key: str
    #: The source's own heading for the parable, when it has one.
    heading: Optional[str] = None
    #: The source's explanation of the parable, quoted.
    explanation: Optional[str] = None
    #: The school of thought or commentator the entry is attributed to.
    attributed_to: Optional[str] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.parable.strip()), "amthal entry requires a parable")
        _require(bool(self.verse_key.strip()),
                 "amthal entry requires a verse_key")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "parable": self.parable,
            "verseKey": self.verse_key,
            "heading": self.heading,
            "explanation": self.explanation,
            "attributedTo": self.attributed_to,
            "notes": self.notes,
        }


@dataclass
class QisasNarrative:
    """One prophetic narrative, with its provenance class.

    The provenance field is what keeps al-Thaʿlabī's *isrāʾīliyyāt* out of the
    corpus as though it were Ibn Kathīr: an ``israeli`` narrative is recorded
    and labelled, never silently promoted to an authoritative retelling.
    """

    #: The narrative's title, in the source's words.
    title: str
    #: The prophet or figure the narrative concerns.
    subject: str
    #: One of :data:`QISAS_PROVENANCE`.
    provenance: str
    #: The narrative text as the source gives it.
    text: str = ""
    #: Verses of the Qurʾān the narrative is anchored to, e.g. ["7:69"].
    verse_keys: List[str] = field(default_factory=list)
    #: The source's note on the chain, quoted.
    chain_note: Optional[str] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.title.strip()), "qisas narrative requires a title")
        _require(bool(self.subject.strip()), "qisas narrative requires a subject")
        _require(self.provenance in QISAS_PROVENANCE,
                 f"provenance must be one of {sorted(QISAS_PROVENANCE)}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "subject": self.subject,
            "provenance": self.provenance,
            "text": self.text,
            "verseKeys": list(self.verse_keys),
            "chainNote": self.chain_note,
            "notes": self.notes,
        }


@dataclass
class FawasilSection:
    """One tanwīn section: a heading over a group of verses.

    Fawāṣil al-suwar is a work of *section headings*. Its unit is the section,
    not the verse, so a section may span several ayat — and each section needs
    its own citation, because aggregate counts alone do not say where any
    particular heading came from.
    """

    #: The heading, in the source's words.
    heading: str
    #: The sūrah the section belongs to.
    surah: int
    #: The verse range the section covers, inclusive.
    start_ayah: int
    end_ayah: int
    #: The number of ayat the source says the section contains, where stated.
    stated_ayah_count: Optional[int] = None
    #: The source's own note on the section, quoted.
    note: Optional[str] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.heading.strip()),
                 "fawasil section requires a heading")
        _require(1 <= self.surah <= 114, "surah must be between 1 and 114")
        _require(1 <= self.start_ayah <= self.end_ayah,
                 "fawasil section requires 1 <= start_ayah <= end_ayah")

    @property
    def ayah_span(self) -> int:
        """Number of ayat the section covers."""
        return self.end_ayah - self.start_ayah + 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "heading": self.heading,
            "surah": self.surah,
            "startAyah": self.start_ayah,
            "endAyah": self.end_ayah,
            "statedAyahCount": self.stated_ayah_count,
            "note": self.note,
            "notes": self.notes,
        }


# --------------------------------------------------------------------------
# Top-level record
# --------------------------------------------------------------------------


@dataclass
class FamilyRecord:
    """One extracted row: a family payload plus its own citations.

    This is the unit the API serves and the unit validation runs against. It
    deliberately has no aggregate score: a record reports what a source says
    and where it said it. Anything that looks like a ranking would be a
    tafsīr judgement, and this framework does not make those.
    """

    #: Stable id, e.g. "naskh:2:240:hanafi".
    record_id: str
    #: Which family this row belongs to.
    family: str
    #: The family-specific payload.
    payload: Any
    #: This row's own citations. Never empty.
    citations: List[RowCitation] = field(default_factory=list)
    #: The edition the row was extracted from.
    edition_id: Optional[str] = None
    #: The work the row was extracted from.
    work_id: Optional[str] = None
    #: The verse the row concerns, where the family is verse-indexed.
    verse_key: Optional[str] = None
    #: Passage ids backing this row.
    passage_ids: List[str] = field(default_factory=list)
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        _require(bool(self.record_id.strip()), "record_id is required")
        _require(self.family in FAMILIES,
                 f"family must be one of {sorted(FAMILIES)}")
        _require(self.payload is not None, "record payload is required")
        _require(bool(self.citations),
                 "every record must carry at least one row-level citation")
        for citation in self.citations:
            _require(isinstance(citation, RowCitation),
                     "citations must be RowCitation instances")

    @property
    def citation_status(self) -> str:
        """The row's strongest citation status.

        ``located`` only if *every* citation is located. A single pending
        locator degrades the whole row, because a reader cannot confirm a row
        whose evidence is half-missing.
        """
        if all(c.status == "located" for c in self.citations):
            return "located"
        if any(c.status == "located" for c in self.citations):
            return "locator_pending"
        return "not_retrieved"

    def to_dict(self) -> Dict[str, Any]:
        payload = self.payload
        return {
            "recordId": self.record_id,
            "family": self.family,
            "payload": payload.to_dict() if hasattr(payload, "to_dict") else payload,
            "citations": [c.to_dict() for c in self.citations],
            "editionId": self.edition_id,
            "workId": self.work_id,
            "verseKey": self.verse_key,
            "passageIds": list(self.passage_ids),
            "citationStatus": self.citation_status,
            "notes": self.notes,
        }


# --------------------------------------------------------------------------
# Work catalogue
# --------------------------------------------------------------------------

#: The target works for the five families.
#:
#: These are the *intellectual* works; the digitised editions are registered
#: separately because a work may be digitised in several editions. Editions
#: are added by the ingestion pipeline once a verified source file exists —
#: until then a work may legitimately have no edition, and no record may
#: claim one that has not been verified.
TARGET_WORKS: Tuple[Dict[str, Any], ...] = (
    {
        "work_id": "wujuh.damghani.ashbah",
        "title": "al-Ashbāḥ wal-Nuzā'ir",
        "author": "al-Dāmghānī",
        "family": "wujuh",
        "description": (
            "Collection of the several legitimate faces (wujūh) of Qur'anic "
            "verses, with the commentators each face belongs to."
        ),
    },
    {
        "work_id": "amthal.ibn_al_qayyim",
        "title": "al-Amthāl al-Qur'āniyya",
        "author": "Ibn al-Qayyim",
        "family": "amthal",
        "description": (
            "Parables drawn from the Qur'an and their exegetical "
            "significance, arranged by chapter."
        ),
    },
    {
        "work_id": "qisas.ibn_kathir",
        "title": "Qiṣaṣ al-Anbiyā'",
        "author": "Ibn Kathīr",
        "family": "qisas",
        "description": (
            "Prophetic narratives, with each narrative's provenance class "
            "stated so that Israelite lore is labelled rather than passed on."
        ),
    },
    {
        "work_id": "fawasil.al_dani",
        "title": "Fawāṣil al-Suwar",
        "author": "al-Dānī",
        "family": "fawasil",
        "description": (
            "Tanwīn section headings: the titled groupings under which each "
            "sūrah's ayat are set out."
        ),
    },
    {
        "work_id": "naskh.umm_al_barahin",
        "title": "al-Nāsikh wa-l-Mansūkh",
        "author": "various (school-specific determinations)",
        "family": "naskh",
        "description": (
            "Abrogation relations, recorded per school so that disagreement "
            "between the schools remains visible."
        ),
    },
)


def build_target_works() -> List[Work]:
    """Instantiate the target works as :class:`Work` objects."""
    works: List[Work] = []
    for spec in TARGET_WORKS:
        works.append(
            Work(
                work_id=spec["work_id"],
                title=spec["title"],
                author=spec["author"],
                family=spec["family"],
                description=spec.get("description"),
            )
        )
    return works

