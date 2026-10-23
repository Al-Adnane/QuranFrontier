"""Naskh adapter — abrogation relations, recorded per school.

The single most important rule in this package lives here: **a naskh
determination belongs to a school, and there is no school-less naskh
determination.**

A relation like 2:240 → 2:234 is affirmed by the Ḥanafīs and debated or
rejected elsewhere; 2:109 → 9:5 is refused outright by several scholars. A
scalar field like ``is_mansukh: true`` would erase exactly the disagreement
that makes the corpus worth having. So a source row may carry several
determinations, and each becomes its own record with its own school and its
own citation.

The adapter also refuses to emit a determination whose school is unknown.
"unattributed naskh" is a real state of the literature — but it must be said
as an explicit attribution (``general``, ``unknown``, or a named scholar), not
as an absence of attribution.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from data.quran.corpus_extraction.classical.families.base import (
    AdapterError,
    FamilyAdapter,
    parse_verse_key,
)
from data.quran.corpus_extraction.classical.schema import (
    NASKH_TYPES,
    FamilyRecord,
    NaskhDetermination,
)


def _slug(text: str) -> str:
    """A short, stable form of a locator, for use in a record id."""
    cleaned = re.sub(r"[^0-9A-Za-z\u0621-\u064A]+", "-", text.strip())
    return cleaned.strip("-") or "nolocator"

#: Stances a school may take on a relation. Open vocabulary — schools coin
#: their own terms — but the four canonical ones are always understood.
CANONICAL_STANCES = ("affirms", "rejects", "unclear", "defers")


class NaskhAdapter(FamilyAdapter):
    """Adapter for the ``naskh`` family."""

    family = "naskh"
    payload_class = NaskhDetermination

    def build_record(self, row: Dict[str, Any]) -> List[FamilyRecord]:
        """Build one record per school-specific determination in the row.

        A row may specify its determinations in either of two shapes:

        * ``determinations: [ {...}, {...} ]`` — one entry per school; or
        * flat school fields (``school``, ``naskh_type``, ``stance``, ...)
          — a single determination.

        The flat form is accepted only when it names a school. A flat row with
        no school is an error, not a convenience.
        """
        determinations = row.get("determinations")
        if determinations is None:
            if not str(row.get("school") or "").strip():
                raise AdapterError(
                    "naskh row must name a school, either as row['school'] or in "
                    "row['determinations'][*]['school']; an unattributed naskh "
                    "determination is not permitted"
                )
            determinations = [row]
        if not isinstance(determinations, list) or not determinations:
            raise AdapterError("row['determinations'] must be a non-empty list")

        records: List[FamilyRecord] = []
        for index, det in enumerate(determinations):
            if not isinstance(det, dict):
                raise AdapterError(f"determination {index} is not a mapping")
            records.append(self._build_one(det, index))
        return records

    def _build_one(self, det: Dict[str, Any], index: int) -> FamilyRecord:
        school = str(det.get("school") or "").strip()
        if not school:
            raise AdapterError(f"determination {index} names no school")

        mansukh = str(det.get("mansukh_verse") or det.get("mansukh") or "").strip()
        nasikh = str(det.get("nasikh_verse") or det.get("nasikh") or "").strip()

        # A determination may name only one side of the relation. The works
        # sometimes identify the abrogating verse by description rather than
        # by number, and that is a real state of the literature. But a side
        # that is named must be a real verse key.
        if mansukh and parse_verse_key(mansukh) is None:
            raise AdapterError(
                f"determination {index} ({school}) has a malformed mansukh_verse "
                f"{mansukh!r}"
            )
        if nasikh and parse_verse_key(nasikh) is None:
            raise AdapterError(
                f"determination {index} ({school}) has a malformed nasikh_verse "
                f"{nasikh!r}"
            )
        if not mansukh and not nasikh:
            raise AdapterError(
                f"determination {index} ({school}) names neither the abrogated "
                "nor the abrogating verse"
            )

        naskh_type = str(det.get("naskh_type") or det.get("type") or "").strip()
        if not naskh_type:
            raise AdapterError(
                f"determination {index} ({school}) names no naskh_type; "
                f"expected one of {sorted(NASKH_TYPES)}"
            )

        stance = str(det.get("stance") or "affirms").strip()
        is_naskh = det.get("is_naskh")
        if is_naskh is None:
            # A determination that rejects the relation is, by definition, not
            # an affirmation of it. Deriving this keeps the two fields
            # consistent without the adapter taking a view.
            is_naskh = stance != "rejects"

        payload = NaskhDetermination(
            school=school,
            mansukh_verse=mansukh,
            nasikh_verse=nasikh,
            naskh_type=naskh_type,
            stance=stance,
            is_naskh=bool(is_naskh),
            wording=det.get("wording") or det.get("quote"),
            topic=det.get("topic"),
            notes=det.get("notes"),
        )

        citation = self.make_citation(
            det,
            scholar=det.get("scholar") or school,
            work_title=det.get("work_title"),
            note=det.get("citation_note"),
        )

        # The record id must be unique. The same relation can be stated
        # more than once in a work — Ibn Hazm returns to a determination
        # in different chapters — so the locator is part of the id. The
        # locator is also what makes the id meaningful: two statements
        # about the same relation on different pages are two statements.
        record_id = str(
            det.get("record_id")
            or self._unique_record_id(
                self._record_id(
                    "naskh",
                    mansukh or "-",
                    nasikh or "-",
                    school,
                    _slug(citation.locator or ""),
                ),
                self._used_ids,
            )
        )

        return FamilyRecord(
            record_id=record_id,
            family=self.family,
            payload=payload,
            citations=[citation],
            edition_id=self.edition_id,
            work_id=self.work_id,
            verse_key=mansukh or nasikh,
            notes=det.get("notes"),
        )
