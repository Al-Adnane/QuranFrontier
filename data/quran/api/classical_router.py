"""FastAPI router for the five classical families.

Endpoints
---------
GET /classical/families
    The five families and their current coverage.

GET /classical/works
    The registered works.

GET /classical/editions
    The registered editions - the digitised artefacts citations point at.

GET /classical/records
    Records, filtered by family / verse / edition, with pagination.

GET /classical/records/{record_id}
    One record, with its citations.

GET /classical/validate
    Re-run the citation-grade invariants over the loaded corpus.

Every record carries its own citations, and the response says so explicitly:
``citation_status`` tells a reader whether the row's locator is confirmed or
still pending. There is no score and no ranking anywhere in this API.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query

from data.quran.api.classical_models import (
    CitationModel,
    EditionListResponse,
    EditionModel,
    FamilyInfo,
    FamilyListResponse,
    RecordListResponse,
    RecordModel,
    ValidationFindingModel,
    ValidationResponse,
    WorkListResponse,
    WorkModel,
)
from data.quran.corpus_extraction.classical.ingestion import (
    ClassicalIngestor,
    IngestionError,
)
from data.quran.corpus_extraction.classical.schema import FAMILIES

router = APIRouter(tags=["classical"])

#: Human-readable descriptions of each family, for the families endpoint.
FAMILY_DESCRIPTIONS: Dict[str, str] = {
    "naskh": (
        "Abrogation relations (al-nasikh wa-l-mansukh), recorded per school so "
        "that disagreement between the schools stays visible."
    ),
    "wujuh": (
        "The several legitimate faces (wujuh) of a verse, each attributed to the "
        "commentator it belongs to."
    ),
    "amthal": (
        "Parables drawn from the Qur'an and their exegetical significance."
    ),
    "qisas": (
        "Prophetic narratives, with each narrative's provenance stated so that "
        "Israelite material is labelled rather than passed on."
    ),
    "fawasil": (
        "Tanwin section headings: the titled groupings under which each surah's "
        "ayat are set out."
    ),
}


def _corpus_path() -> Optional[Path]:
    """The corpus file to serve, if one is configured and present."""
    raw = os.environ.get("CLASSICAL_CORPUS_PATH")
    if not raw:
        return None
    path = Path(raw)
    return path if path.exists() else None


def _registry() -> Any:
    """Build a registry, loading the corpus file when one is configured.

    The registry is rebuilt per request rather than cached, so that a corpus
    reloaded on disk is picked up without restarting the service. For a
    production deployment, set ``CLASSICAL_CORPUS_PATH`` and let the file be
    the single source of truth.
    """
    ingestor = ClassicalIngestor()
    path = _corpus_path()
    if path is not None:
        try:
            ingestor.load_corpus(path)
        except IngestionError as exc:
            raise HTTPException(
                status_code=500, detail=f"corpus file could not be loaded: {exc}"
            ) from exc
    return ingestor.registry


def _camel_to_snake(name: str) -> str:
    """``mansukhVerse`` -> ``mansukh_verse``."""
    out: List[str] = []
    for char in name:
        if char.isupper():
            out.append("_")
            out.append(char.lower())
        else:
            out.append(char)
    return "".join(out)


def _snake_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a payload's keys to snake_case.

    The schema serialises to camelCase so that records round-trip into CQRF
    Level-2 payloads unchanged. The API's wire format is snake_case
    throughout, matching the existing extractor endpoints, so the payload is
    converted here at the boundary.
    """
    return {_camel_to_snake(key): value for key, value in payload.items()}


def _record_to_model(record: Any) -> RecordModel:
    return RecordModel(
        record_id=record.record_id,
        family=record.family,
        payload=_snake_payload(record.payload.to_dict()),
        citations=[CitationModel(**c.to_dict()) for c in record.citations],
        citation_status=record.citation_status,
        edition_id=record.edition_id,
        work_id=record.work_id,
        verse_key=record.verse_key,
        passage_ids=list(record.passage_ids),
        notes=record.notes,
    )


@router.get(
    "/classical/families",
    response_model=FamilyListResponse,
    response_model_by_alias=False,
)
async def list_families() -> FamilyListResponse:
    """The five families and how much of each is currently loaded."""
    registry = _registry()
    counts = registry.family_counts()
    work_ids: Dict[str, List[str]] = {f: [] for f in FAMILIES}
    for work in registry.works():
        if work.family in work_ids:
            work_ids[work.family].append(work.work_id)

    families = [
        FamilyInfo(
            family=family,
            record_count=counts.get(family, 0),
            work_ids=sorted(work_ids.get(family, [])),
            description=FAMILY_DESCRIPTIONS.get(family, ""),
        )
        for family in FAMILIES
    ]
    return FamilyListResponse(families=families, total=len(families))


@router.get(
    "/classical/works",
    response_model=WorkListResponse,
    response_model_by_alias=False,
)
async def list_works(family: Optional[str] = Query(None, description="Filter by family")):
    """The registered works — the intellectual objects the editions reproduce."""
    registry = _registry()
    works = registry.works()
    if family is not None:
        if family not in FAMILIES:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Invalid family {family!r}. Available: {', '.join(FAMILIES)}"
                ),
            )
        works = [w for w in works if w.family == family]
    return WorkListResponse(
        works=[WorkModel(**w.to_dict()) for w in works],
        total=len(works),
    )


@router.get(
    "/classical/editions",
    response_model=EditionListResponse,
    response_model_by_alias=False,
)
async def list_editions(
    family: Optional[str] = Query(None, description="Filter by the work's family"),
) -> EditionListResponse:
    """The registered editions — the digitised artefacts that citations point at."""
    registry = _registry()
    editions = registry.editions()
    if family is not None:
        if family not in FAMILIES:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Invalid family {family!r}. Available: {', '.join(FAMILIES)}"
                ),
            )
        allowed = {w.work_id for w in registry.works() if w.family == family}
        editions = [
            e
            for e in editions
            if any(
                (record.work_id in allowed)
                for record in registry.records(edition_id=e.edition_id)
            )
        ]
    return EditionListResponse(
        editions=[EditionModel(**e.to_dict()) for e in editions],
        total=len(editions),
    )


@router.get(
    "/classical/records",
    response_model=RecordListResponse,
    response_model_by_alias=False,
)
async def list_records(
    family: Optional[str] = Query(None, description="Filter by family"),
    verse_key: Optional[str] = Query(
        None, description="Filter by verse, e.g. '2:240'"
    ),
    edition_id: Optional[str] = Query(None, description="Filter by edition"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(50, ge=1, le=500, description="Page size"),
) -> RecordListResponse:
    """Records, with their own row-level citations."""
    registry = _registry()
    if family is not None and family not in FAMILIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid family {family!r}. Available: {', '.join(FAMILIES)}",
        )
    try:
        matched = registry.records(
            family=family, verse_key=verse_key, edition_id=edition_id
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    page = matched[offset : offset + limit]
    return RecordListResponse(
        records=[_record_to_model(r) for r in page],
        total=len(matched),
        family_counts=registry.family_counts(),
        offset=offset,
        limit=limit,
    )


@router.get(
    "/classical/records/{record_id}",
    response_model=RecordModel,
    response_model_by_alias=False,
)
async def get_record(record_id: str) -> RecordModel:
    """One record, with its citations."""
    registry = _registry()
    record = registry.record(record_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Record not found: {record_id}")
    return _record_to_model(record)


@router.get(
    "/classical/validate",
    response_model=ValidationResponse,
    response_model_by_alias=False,
)
async def validate_corpus(
    family: Optional[str] = Query(None, description="Restrict to one family"),
) -> ValidationResponse:
    """Re-run the citation-grade invariants over the loaded corpus."""
    registry = _registry()
    if family is not None and family not in FAMILIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid family {family!r}. Available: {', '.join(FAMILIES)}",
        )
    report = registry.validate(families=[family] if family else None)
    return ValidationResponse(
        ok=report.ok,
        records_checked=report.records_checked,
        families_checked=list(report.families_checked),
        error_count=len(report.errors),
        warning_count=len(report.warnings),
        info_count=len(report.infos),
        findings=[ValidationFindingModel(**f.to_dict()) for f in report.findings],
    )
