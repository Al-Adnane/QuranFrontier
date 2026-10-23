"""Base class for the five classical family adapters."""

from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set

from data.quran.corpus_extraction.classical.schema import (
    FAMILIES,
    FamilyRecord,
    RowCitation,
    SchemaError,
    content_hash,
)


class AdapterError(ValueError):
    """Raised when a source row cannot be turned into a citation-grade record."""


_VERSE_KEY_RE = re.compile(r"^(\d{1,3}):(\d{1,3})$")


def parse_verse_key(verse_key: str) -> Optional[tuple]:
    """Parse ``"2:240"`` into ``(2, 240)``; return ``None`` if malformed.

    A verse key that does not parse is not silently repaired. The caller
    decides whether the row belongs in the corpus at all.
    """
    match = _VERSE_KEY_RE.match((verse_key or "").strip())
    if not match:
        return None
    surah, ayah = int(match.group(1)), int(match.group(2))
    if not (1 <= surah <= 114) or ayah < 1:
        return None
    return surah, ayah


class FamilyAdapter:
    """Base adapter: converts source rows into citation-grade records.

    Subclasses must set :attr:`family` and implement :meth:`build_record`.

    The adapter's job is bookkeeping, not interpretation. It copies what the
    source says, attaches the row's citation, and refuses to invent a locator
    that the source file does not supply.
    """

    #: The family this adapter serves. Must be one of :data:`FAMILIES`.
    family: str = ""

    #: The payload class this adapter produces.
    payload_class: Any = None

    def __init__(self, edition_id: str, work_id: str) -> None:
        if self.family not in FAMILIES:
            raise AdapterError(
                f"{type(self).__name__} declares family {self.family!r}, "
                f"which is not one of {sorted(FAMILIES)}"
            )
        if not edition_id.strip():
            raise AdapterError("edition_id is required")
        if not work_id.strip():
            raise AdapterError("work_id is required")
        self.edition_id = edition_id
        self.work_id = work_id
        #: The record ids this adapter has produced, for uniqueness.
        self._used_ids: Set[str] = set()

    # -- citation ------------------------------------------------------

    def make_citation(
        self,
        row: Dict[str, Any],
        *,
        scholar: Optional[str] = None,
        work_title: Optional[str] = None,
        note: Optional[str] = None,
    ) -> RowCitation:
        """Build the row's own citation from the source row.

        The locator comes from the source row. When the row carries no
        locator, the citation is marked ``locator_pending`` — it is *not*
        dropped and *not* given an invented one.
        """
        locator = row.get("locator") or row.get("page") or row.get("volume_page")
        locator = str(locator).strip() if locator else None

        status = row.get("citation_status")
        if status is None:
            status = "located" if locator else "locator_pending"
        status = str(status).strip()

        passage_text = row.get("text") or row.get("excerpt") or row.get("body")
        sha = row.get("content_sha256")
        if sha is None and passage_text:
            sha = content_hash(str(passage_text))

        chars = row.get("content_chars")
        if chars is None and passage_text:
            chars = len(str(passage_text))

        return RowCitation(
            edition_id=self.edition_id,
            locator=locator,
            scholar=scholar or row.get("scholar") or row.get("attributed_to"),
            work_title=work_title or row.get("work_title"),
            work_id=self.work_id,
            status=status,
            content_sha256=sha,
            content_chars=chars,
            note=note or row.get("citation_note"),
            retrieval_url=row.get("url") or row.get("retrieval_url"),
            verse_specific=bool(row.get("verse_specific", True)),
        )

    # -- record construction --------------------------------------------

    def build_record(self, row: Dict[str, Any]) -> List[FamilyRecord]:
        """Build the records for one source row.

        Returns a list because naskh may yield several parallel records — one
        per school — from a single source row.
        """
        raise NotImplementedError

    def build_records(self, rows: Iterable[Dict[str, Any]]) -> List[FamilyRecord]:
        """Build records for many source rows, skipping unparseable ones."""
        records: List[FamilyRecord] = []
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                raise AdapterError(f"row {index} is not a mapping")
            try:
                records.extend(self.build_record(row))
            except SchemaError as exc:
                raise AdapterError(f"row {index}: {exc}") from exc
        return records

    # -- helpers ---------------------------------------------------------

    def _require_verse_key(self, verse_key: str, row: Dict[str, Any]) -> str:
        """Validate a verse key, naming the offending row on failure."""
        if parse_verse_key(verse_key) is None:
            raise AdapterError(
                f"record {row.get('record_id') or '<unnamed>'} has a malformed "
                f"verse_key {verse_key!r}"
            )
        return verse_key

    def _record_id(self, *parts: str) -> str:
        """Build a stable record id from its parts."""
        return ":".join(str(p) for p in parts if p not in (None, ""))

    def _unique_record_id(self, base: str, used: Set[str]) -> str:
        """A record id that is unique within this build.

        The same relation can be stated more than once on one page — a work
        may return to a determination, or two scholars' opinions about the
        same verse may sit side by side. The id gets a sequence suffix so
        that the second statement is a distinct record rather than an
        overwrite of the first.
        """
        if base not in used:
            used.add(base)
            return base
        index = 2
        while f"{base}#{index}" in used:
            index += 1
        candidate = f"{base}#{index}"
        used.add(candidate)
        return candidate

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (
            f"{type(self).__name__}(family={self.family!r}, "
            f"edition_id={self.edition_id!r}, work_id={self.work_id!r})"
        )
