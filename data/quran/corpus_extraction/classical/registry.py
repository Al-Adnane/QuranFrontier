"""The classical registry - the catalogue of editions, works and records.

The registry is the only place that knows what exists. It holds:

* **editions** - the digitised artefacts that citations point at;
* **works** - the intellectual objects those editions reproduce;
* **records** - the extracted rows, each with its own citation.

Two invariants the registry enforces:

1. A record may only cite a registered edition. Registering an edition is a
   deliberate act with a checksum and a URL behind it; a citation to an
   edition nobody registered is a fabricated provenance.
2. A record's ``edition_id`` and its citation's ``edition_id`` must agree.
   A row that says "from edition A" while citing edition B is internally
   inconsistent, and the difference matters - the two point at different page
   layouts.

The registry is in-memory and deliberately simple. Persistence is the
ingestion pipeline's job; the registry is what the API reads.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence

from data.quran.corpus_extraction.classical.families import (
    ADAPTERS,
    AdapterError,
    FamilyAdapter,
)
from data.quran.corpus_extraction.classical.schema import (
    FAMILIES,
    Edition,
    FamilyRecord,
    Work,
    build_target_works,
)
from data.quran.corpus_extraction.classical.validation import (
    ClassicalValidator,
    ValidationReport,
)


class RegistryError(ValueError):
    """Raised when the registry is asked to do something inconsistent."""


class ClassicalRegistry:
    """Catalogue of the five classical families' editions, works and records."""

    def __init__(self) -> None:
        self._editions: Dict[str, Edition] = {}
        self._works: Dict[str, Work] = {}
        self._records: Dict[str, FamilyRecord] = {}
        self._records_by_family: Dict[str, List[str]] = {f: [] for f in FAMILIES}

    # -- registration -----------------------------------------------------

    def register_edition(self, edition: Edition) -> Edition:
        """Register an edition. Re-registering the same id replaces it."""
        if edition.edition_id in self._editions:
            existing = self._editions[edition.edition_id]
            if existing.source_sha256 and edition.source_sha256:
                if existing.source_sha256 != edition.source_sha256:
                    raise RegistryError(
                        f"edition {edition.edition_id!r} is already registered with "
                        f"checksum {existing.source_sha256[:12]}... and cannot be "
                        f"replaced by one with checksum {edition.source_sha256[:12]}..."
                    )
        self._editions[edition.edition_id] = edition
        return edition

    def register_editions(self, editions: Iterable[Edition]) -> None:
        for edition in editions:
            self.register_edition(edition)

    def register_work(self, work: Work) -> Work:
        """Register a work."""
        self._works[work.work_id] = work
        return work

    def register_works(self, works: Iterable[Work]) -> None:
        for work in works:
            self.register_work(work)

    def register_target_works(self) -> None:
        """Register the five target works."""
        self.register_works(build_target_works())

    def add_record(self, record: FamilyRecord) -> FamilyRecord:
        """Add a record, checking it against the registered catalogue.

        The record is added even if it fails validation - the findings are
        the point, not a reason to lose the row. Use
        :meth:`ClassicalValidator.validate` to see them.
        """
        if record.record_id in self._records:
            raise RegistryError(
                f"record id {record.record_id!r} is already registered"
            )
        if record.edition_id and record.edition_id not in self._editions:
            raise RegistryError(
                f"record {record.record_id!r} claims edition "
                f"{record.edition_id!r}, which is not registered"
            )
        for citation in record.citations:
            if citation.edition_id not in self._editions:
                raise RegistryError(
                    f"record {record.record_id!r} cites edition "
                    f"{citation.edition_id!r}, which is not registered"
                )
            if record.edition_id and citation.edition_id != record.edition_id:
                raise RegistryError(
                    f"record {record.record_id!r} claims edition "
                    f"{record.edition_id!r} but cites edition "
                    f"{citation.edition_id!r}"
                )

        self._records[record.record_id] = record
        self._records_by_family.setdefault(record.family, []).append(record.record_id)
        return record

    def add_records(self, records: Iterable[FamilyRecord]) -> int:
        count = 0
        for record in records:
            self.add_record(record)
            count += 1
        return count

    # -- accessors --------------------------------------------------------

    def editions(self) -> List[Edition]:
        return sorted(self._editions.values(), key=lambda e: e.edition_id)

    def works(self) -> List[Work]:
        return sorted(self._works.values(), key=lambda w: w.work_id)

    def edition(self, edition_id: str) -> Optional[Edition]:
        return self._editions.get(edition_id)

    def work(self, work_id: str) -> Optional[Work]:
        return self._works.get(work_id)

    def record(self, record_id: str) -> Optional[FamilyRecord]:
        return self._records.get(record_id)

    def records(
        self,
        family: Optional[str] = None,
        verse_key: Optional[str] = None,
        edition_id: Optional[str] = None,
    ) -> List[FamilyRecord]:
        """Return records, filtered by family / verse / edition."""
        if family is not None:
            if family not in FAMILIES:
                raise RegistryError(
                    f"family {family!r} is not one of {sorted(FAMILIES)}"
                )
            ids = self._records_by_family.get(family, [])
            selected = [self._records[i] for i in ids]
        else:
            selected = list(self._records.values())

        if verse_key is not None:
            selected = [r for r in selected if r.verse_key == verse_key]
        if edition_id is not None:
            selected = [r for r in selected if r.edition_id == edition_id]
        return selected

    def count(self, family: Optional[str] = None) -> int:
        return len(self.records(family=family))

    def family_counts(self) -> Dict[str, int]:
        """Record count per family - including families with no records."""
        return {f: len(self._records_by_family.get(f, [])) for f in FAMILIES}

    # -- validation -------------------------------------------------------

    def validate(
        self, families: Optional[Sequence[str]] = None
    ) -> ValidationReport:
        """Validate the registered records against the registered editions."""
        validator = ClassicalValidator(self._editions.values())
        return validator.validate(self.records(), families=families)

    # -- adapters ---------------------------------------------------------

    def adapter_for(
        self, family: str, edition_id: str, work_id: str
    ) -> FamilyAdapter:
        """Build the adapter for a family, bound to an edition and work."""
        adapter_class = ADAPTERS.get(family)
        if adapter_class is None:
            raise RegistryError(
                f"family {family!r} is not one of {sorted(FAMILIES)}"
            )
        if edition_id not in self._editions:
            raise RegistryError(
                f"edition {edition_id!r} is not registered; a row may not cite an "
                "edition that was never registered"
            )
        if work_id not in self._works:
            raise RegistryError(f"work {work_id!r} is not registered")
        return adapter_class(edition_id=edition_id, work_id=work_id)

    def ingest_rows(
        self,
        family: str,
        edition_id: str,
        work_id: str,
        rows: Iterable[Dict[str, Any]],
    ) -> List[FamilyRecord]:
        """Build records from source rows and add them to the registry."""
        adapter = self.adapter_for(family, edition_id, work_id)
        try:
            records = adapter.build_records(rows)
        except AdapterError as exc:
            raise RegistryError(str(exc)) from exc
        self.add_records(records)
        return records

    # -- serialisation ----------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "editions": [e.to_dict() for e in self.editions()],
            "works": [w.to_dict() for w in self.works()],
            "records": [r.to_dict() for r in self.records()],
            "familyCounts": self.family_counts(),
        }
