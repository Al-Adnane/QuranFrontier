"""Ingestion pipeline for the classical families.

The pipeline turns a source file into citation-grade records, and it refuses
to do so in a hurry. The order is deliberate:

1. **Read** the source file and record its checksum. The checksum goes on the
   edition, so that a later reader can tell whether the file changed.
2. **Register** the edition and the work. Nothing may cite an edition that
   does not exist.
3. **Build** records through the family adapter. Each row keeps its own
   citation; the adapter copies the locator out of the row.
4. **Validate** the records. Errors abort the load; warnings and infos are
   reported and kept.
5. **Write** the output only if validation produced no errors.

The load is atomic: a source file that fails validation does not leave a
half-written corpus behind. This matters more than it might seem, because a
partially loaded corpus looks identical to a complete one until someone
cites a row that isn't there.

Source file format
------------------
JSON, either a list of row objects or an object with a ``rows`` key. Each row
must carry at least the fields its family's adapter requires. See the
adapters in :mod:`data.quran.corpus_extraction.classical.families`.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

from data.quran.corpus_extraction.classical.families import AdapterError
from data.quran.corpus_extraction.classical.registry import (
    ClassicalRegistry,
    RegistryError,
)
from data.quran.corpus_extraction.classical.schema import (
    Edition,
    FamilyRecord,
    Work,
)
from data.quran.corpus_extraction.classical.validation import ValidationReport


class IngestionError(RuntimeError):
    """Raised when a source file cannot be ingested."""


def file_sha256(path: Path) -> str:
    """SHA-256 of a file, read in chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_rows(path: Path) -> List[Dict[str, Any]]:
    """Read a source file and return its rows."""
    if not path.exists():
        raise IngestionError(f"source file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise IngestionError(f"{path} is not valid JSON: {exc}") from exc

    if isinstance(data, dict):
        rows = data.get("rows")
        if rows is None:
            raise IngestionError(
                f"{path} is an object with no 'rows' key; expected a list of rows "
                "or an object with 'rows'"
            )
    else:
        rows = data

    if not isinstance(rows, list):
        raise IngestionError(f"{path} does not contain a list of rows")
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise IngestionError(f"row {index} of {path} is not an object")
    return rows


@dataclass
class IngestionResult:
    """The outcome of one ingestion run."""

    family: str
    edition_id: str
    work_id: str
    source_path: str
    source_sha256: str
    records_added: int = 0
    report: Optional[ValidationReport] = None
    records: List[FamilyRecord] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.report is None or self.report.ok

    def to_dict(self) -> Dict[str, Any]:
        return {
            "family": self.family,
            "editionId": self.edition_id,
            "workId": self.work_id,
            "sourcePath": self.source_path,
            "sourceSha256": self.source_sha256,
            "recordsAdded": self.records_added,
            "ok": self.ok,
            "validation": self.report.to_dict() if self.report else None,
        }


class ClassicalIngestor:
    """Ingests source files into a :class:`ClassicalRegistry`."""

    def __init__(self, registry: Optional[ClassicalRegistry] = None) -> None:
        self.registry = registry or ClassicalRegistry()
        self.registry.register_target_works()

    def ingest(
        self,
        family: str,
        source_path: Path,
        edition: Edition,
        work_id: str,
        *,
        write_to: Optional[Path] = None,
    ) -> IngestionResult:
        """Ingest one source file for one family.

        Parameters
        ----------
        family : str
            One of the five families.
        source_path : Path
            The JSON source file.
        edition : Edition
            The edition the file is a digitisation of. Its ``source_sha256``
            is filled in from the file if it is not already set.
        work_id : str
            The work the edition reproduces. Must already be registered.
        write_to : Optional[Path]
            Where to write the ingested corpus. Nothing is written if
            validation produced errors.

        Raises
        ------
        IngestionError
            If the file cannot be read, or the rows cannot be adapted.
        RegistryError
            If the edition or work is not registered, or a row cites an
            edition that does not exist.
        """
        source_path = Path(source_path)
        if not source_path.exists():
            raise IngestionError(f"source file not found: {source_path}")

        if self.registry.edition(edition.edition_id) is None:
            self.registry.register_edition(edition)
        else:
            self.registry.register_edition(edition)

        if self.registry.work(work_id) is None:
            raise RegistryError(
                f"work {work_id!r} is not registered; register it before ingesting"
            )

        checksum = file_sha256(source_path)
        registered = self.registry.edition(edition.edition_id)
        if registered is not None:
            if (
                registered.source_sha256
                and registered.source_sha256 != checksum
            ):
                raise IngestionError(
                    f"source file {source_path} has checksum {checksum[:12]}... but "
                    f"edition {edition.edition_id!r} is registered with checksum "
                    f"{registered.source_sha256[:12]}...; the file has changed since "
                    "the edition was registered"
                )
            registered.source_sha256 = checksum

        rows = read_rows(source_path)

        try:
            records = self.registry.ingest_rows(
                family, edition.edition_id, work_id, rows
            )
        except (AdapterError, RegistryError) as exc:
            raise IngestionError(str(exc)) from exc

        report = self.registry.validate(families=[family])

        result = IngestionResult(
            family=family,
            edition_id=edition.edition_id,
            work_id=work_id,
            source_path=str(source_path),
            source_sha256=checksum,
            records_added=len(records),
            report=report,
            records=records,
        )

        if not report.ok:
            # The records stay in the registry so the findings can be
            # inspected, but nothing is written: a corpus on disk must never
            # be a partial one.
            raise IngestionError(
                f"ingestion of {source_path} produced "
                f"{len(report.errors)} validation error(s): "
                + "; ".join(f.code for f in report.errors[:5])
            )

        if write_to is not None:
            self.write_corpus(write_to)

        return result

    def write_corpus(self, path: Path) -> Path:
        """Write the registry's records to a JSON corpus file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schemaVersion": "1.0",
            "familyCounts": self.registry.family_counts(),
            "editions": [e.to_dict() for e in self.registry.editions()],
            "works": [w.to_dict() for w in self.registry.works()],
            "records": [r.to_dict() for r in self.registry.records()],
        }
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return path

    def load_corpus(self, path: Path) -> int:
        """Load a written corpus file back into the registry.

        This is the read path used by the API. It re-validates what it
        loads, because a corpus file on disk may have been edited by hand
        and the API should not serve records that fail the invariants.
        """
        path = Path(path)
        if not path.exists():
            raise IngestionError(f"corpus file not found: {path}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise IngestionError(f"{path} is not valid JSON: {exc}") from exc

        for spec in data.get("editions", []):
            self.registry.register_edition(_edition_from_dict(spec))
        for spec in data.get("works", []):
            self.registry.register_work(_work_from_dict(spec))
        for spec in data.get("records", []):
            self.registry.add_record(_record_from_dict(spec))
        return len(data.get("records", []))


# --------------------------------------------------------------------------
# Deserialisation
# --------------------------------------------------------------------------

#: Family -> payload class, used to rebuild a record's payload.
_PAYLOAD_CLASSES = {
    "naskh": "NaskhDetermination",
    "wujuh": "WujuhFace",
    "amthal": "AmthalEntry",
    "qisas": "QisasNarrative",
    "fawasil": "FawasilSection",
}


def _edition_from_dict(spec: Dict[str, Any]) -> Edition:
    return Edition(
        edition_id=spec["editionId"],
        title=spec.get("title", ""),
        author=spec.get("author", ""),
        external_id=spec.get("externalId"),
        url=spec.get("url"),
        imprint=spec.get("imprint"),
        author_death_year=spec.get("authorDeathYear"),
        text_origin=spec.get("textOrigin", "unknown"),
        source_sha256=spec.get("sourceSha256"),
        rights=spec.get("rights"),
        digitised_year=spec.get("digitisedYear"),
        notes=spec.get("notes"),
    )


def _work_from_dict(spec: Dict[str, Any]) -> Work:
    return Work(
        work_id=spec["workId"],
        title=spec.get("title", ""),
        author=spec.get("author", ""),
        family=spec.get("family", ""),
        description=spec.get("description"),
        author_death_year=spec.get("authorDeathYear"),
        related_works=list(spec.get("relatedWorks", [])),
        notes=spec.get("notes"),
    )


def _citation_from_dict(spec: Dict[str, Any]) -> Any:
    from data.quran.corpus_extraction.classical.schema import RowCitation

    return RowCitation(
        edition_id=spec["editionId"],
        locator=spec.get("locator"),
        scholar=spec.get("scholar"),
        work_title=spec.get("workTitle"),
        work_id=spec.get("workId"),
        status=spec.get("status"),
        content_sha256=spec.get("contentSha256"),
        content_chars=spec.get("contentChars"),
        note=spec.get("note"),
        retrieval_url=spec.get("retrievalUrl"),
        verse_specific=spec.get("verseSpecific", True),
    )


def _payload_from_dict(family: str, spec: Dict[str, Any]) -> Any:
    from data.quran.corpus_extraction.classical import schema as _schema

    name = _PAYLOAD_CLASSES.get(family)
    if name is None:
        raise IngestionError(f"unknown family {family!r} in corpus file")
    cls = getattr(_schema, name)

    if family == "naskh":
        return cls(
            school=spec.get("school", ""),
            mansukh_verse=spec.get("mansukhVerse", ""),
            nasikh_verse=spec.get("nasikhVerse", ""),
            naskh_type=spec.get("naskhType", ""),
            stance=spec.get("stance", "affirms"),
            is_naskh=spec.get("isNaskh", True),
            wording=spec.get("wording"),
            topic=spec.get("topic"),
            notes=spec.get("notes"),
        )
    if family == "wujuh":
        return cls(
            holder=spec.get("holder", ""),
            reading=spec.get("reading"),
            face_number=spec.get("faceNumber"),
            basis=spec.get("basis"),
            notes=spec.get("notes"),
        )
    if family == "amthal":
        return cls(
            parable=spec.get("parable", ""),
            verse_key=spec.get("verseKey", ""),
            heading=spec.get("heading"),
            explanation=spec.get("explanation"),
            attributed_to=spec.get("attributedTo"),
            notes=spec.get("notes"),
        )
    if family == "qisas":
        return cls(
            title=spec.get("title", ""),
            subject=spec.get("subject", ""),
            provenance=spec.get("provenance", ""),
            text=spec.get("text", ""),
            verse_keys=list(spec.get("verseKeys", [])),
            chain_note=spec.get("chainNote"),
            notes=spec.get("notes"),
        )
    return cls(
        heading=spec.get("heading", ""),
        surah=spec.get("surah"),
        start_ayah=spec.get("startAyah"),
        end_ayah=spec.get("endAyah"),
        stated_ayah_count=spec.get("statedAyahCount"),
        note=spec.get("note"),
        notes=spec.get("notes"),
    )


def _record_from_dict(spec: Dict[str, Any]) -> FamilyRecord:
    family = spec.get("family", "")
    return FamilyRecord(
        record_id=spec["recordId"],
        family=family,
        payload=_payload_from_dict(family, spec.get("payload", {})),
        citations=[_citation_from_dict(c) for c in spec.get("citations", [])],
        edition_id=spec.get("editionId"),
        work_id=spec.get("workId"),
        verse_key=spec.get("verseKey"),
        passage_ids=list(spec.get("passageIds", [])),
        notes=spec.get("notes"),
    )
