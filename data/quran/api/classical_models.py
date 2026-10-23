"""Pydantic models for the classical families API.

These mirror the dataclasses in
:mod:`data.quran.corpus_extraction.classical.schema`. The schema serialises
to camelCase (``editionId``); these models accept that camelCase via field
aliases and serve snake_case on the wire, matching the house style of the
existing extractor API.

Nothing here is a score. The response models expose what a source says and
where it said it - including the citation status, so a consumer can tell a
located record from one whose locator is still pending.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CitationModel(BaseModel):
    """A row-level citation.

    Attributes
    ----------
    edition_id : str
        The edition this row was taken from.
    locator : Optional[str]
        Where in the edition. Present for ``located`` citations.
    status : str
        ``located`` / ``locator_pending`` / ``not_retrieved``.
    scholar : Optional[str]
        Who is being cited.
    work_title : Optional[str]
        The work being cited.
    content_sha256 : Optional[str]
        Checksum of the cited span.
    content_chars : Optional[int]
        Character count of the cited span.
    note : Optional[str]
        Free-text note about the citation.
    """

    model_config = ConfigDict(populate_by_name=True)

    edition_id: str = Field(
        ..., alias="editionId", description="Edition the row was taken from"
    )
    locator: Optional[str] = Field(None, description="Locator within the edition")
    status: str = Field(
        ..., description="located | locator_pending | not_retrieved"
    )
    scholar: Optional[str] = None
    work_title: Optional[str] = Field(None, alias="workTitle")
    work_id: Optional[str] = Field(None, alias="workId")
    content_sha256: Optional[str] = Field(None, alias="contentSha256")
    content_chars: Optional[int] = Field(None, alias="contentChars")
    note: Optional[str] = None
    retrieval_url: Optional[str] = Field(None, alias="retrievalUrl")
    verse_specific: bool = Field(True, alias="verseSpecific")


class RecordModel(BaseModel):
    """One extracted row, with its own citations.

    Attributes
    ----------
    record_id : str
        Stable identifier for the row.
    family : str
        One of naskh / wujuh / amthal / qisas / fawasil.
    payload : Dict[str, Any]
        The family-specific content.
    citations : List[CitationModel]
        The row's own citations. Never empty.
    citation_status : str
        The row's strongest citation status.
    verse_key : Optional[str]
        The verse the row concerns, where the family is verse-indexed.
    """

    model_config = ConfigDict(populate_by_name=True)

    record_id: str = Field(..., alias="recordId")
    family: str
    payload: Dict[str, Any]
    citations: List[CitationModel] = Field(
        ..., description="Row-level citations; never empty"
    )
    citation_status: str = Field(
        ..., alias="citationStatus",
        description="located | locator_pending | not_retrieved",
    )
    edition_id: Optional[str] = Field(None, alias="editionId")
    work_id: Optional[str] = Field(None, alias="workId")
    verse_key: Optional[str] = Field(None, alias="verseKey")
    passage_ids: List[str] = Field(default_factory=list, alias="passageIds")
    notes: Optional[str] = None


class RecordListResponse(BaseModel):
    """A page of records.

    Attributes
    ----------
    records : List[RecordModel]
        The records in this page.
    total : int
        Total matching records, before pagination.
    family_counts : Dict[str, int]
        Record count per family across the whole corpus.
    offset : int
        Offset of this page.
    limit : int
        Page size.
    """

    model_config = ConfigDict(populate_by_name=True)

    records: List[RecordModel]
    total: int
    family_counts: Dict[str, int] = Field(..., alias="familyCounts")
    offset: int
    limit: int


class EditionModel(BaseModel):
    """A digitised edition of a classical work.

    Attributes
    ----------
    edition_id : str
        Stable identifier.
    title : str
        The work's title.
    author : str
        The author.
    url : Optional[str]
        Where the digitised artefact can be retrieved.
    text_origin : str
        How the text was obtained: typeset / ocr / transcribed / unknown.
    source_sha256 : Optional[str]
        Checksum of the source file.
    """

    model_config = ConfigDict(populate_by_name=True)

    edition_id: str = Field(..., alias="editionId")
    title: str
    author: str
    external_id: Optional[str] = Field(None, alias="externalId")
    url: Optional[str] = None
    imprint: Optional[str] = None
    author_death_year: Optional[int] = Field(None, alias="authorDeathYear")
    text_origin: str = Field("unknown", alias="textOrigin")
    source_sha256: Optional[str] = Field(None, alias="sourceSha256")
    rights: Optional[str] = None
    digitised_year: Optional[int] = Field(None, alias="digitisedYear")
    notes: Optional[str] = None


class WorkModel(BaseModel):
    """A classical work as an intellectual object.

    Attributes
    ----------
    work_id : str
        Stable identifier.
    title : str
        The work's title.
    author : str
        The author.
    family : str
        The family the work belongs to.
    description : Optional[str]
        Scope and genre of the work.
    """

    model_config = ConfigDict(populate_by_name=True)

    work_id: str = Field(..., alias="workId")
    title: str
    author: str
    family: str
    description: Optional[str] = None
    author_death_year: Optional[int] = Field(None, alias="authorDeathYear")
    related_works: List[str] = Field(default_factory=list, alias="relatedWorks")
    notes: Optional[str] = None


class EditionListResponse(BaseModel):
    """All registered editions."""

    model_config = ConfigDict(populate_by_name=True)

    editions: List[EditionModel]
    total: int


class WorkListResponse(BaseModel):
    """All registered works."""

    model_config = ConfigDict(populate_by_name=True)

    works: List[WorkModel]
    total: int


class FamilyInfo(BaseModel):
    """What is known about one family.

    Attributes
    ----------
    family : str
        The family's name.
    record_count : int
        How many records it holds.
    work_ids : List[str]
        The works that contribute to it.
    description : str
        What the family is.
    """

    model_config = ConfigDict(populate_by_name=True)

    family: str
    record_count: int = Field(..., alias="recordCount")
    work_ids: List[str] = Field(..., alias="workIds")
    description: str


class FamilyListResponse(BaseModel):
    """The five families and their current coverage."""

    model_config = ConfigDict(populate_by_name=True)

    families: List[FamilyInfo]
    total: int


class ValidationFindingModel(BaseModel):
    """One validation finding.

    Attributes
    ----------
    severity : str
        error / warning / info.
    code : str
        Stable machine-readable code.
    message : str
        Human-readable explanation.
    record_id : Optional[str]
        The record concerned.
    """

    model_config = ConfigDict(populate_by_name=True)

    severity: str
    code: str
    message: str
    record_id: Optional[str] = Field(None, alias="recordId")
    family: Optional[str] = None


class ValidationResponse(BaseModel):
    """The result of validating the corpus.

    Attributes
    ----------
    ok : bool
        True when no finding is at ``error`` severity.
    records_checked : int
        How many records were checked.
    findings : List[ValidationFindingModel]
        The findings, most severe first.
    """

    model_config = ConfigDict(populate_by_name=True)

    ok: bool
    records_checked: int = Field(..., alias="recordsChecked")
    families_checked: List[str] = Field(..., alias="familiesChecked")
    error_count: int = Field(..., alias="errorCount")
    warning_count: int = Field(..., alias="warningCount")
    info_count: int = Field(..., alias="infoCount")
    findings: List[ValidationFindingModel]
