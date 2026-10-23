"""Fawāṣil adapter — tanwīn section headings.

al-Dānī's *Fawāṣil al-Suwar* sets out the titled groupings under which each
sūrah's ayat are arranged. Its unit is the **section**, not the verse: one
heading may span several ayat.

The adapter therefore does not derive a verse count from the heading, and it
does not treat a section's span as a claim about the sūrah's structure beyond
what the source states. When the source gives a count, it is kept in
``stated_ayah_count``; when it does not, the field stays ``None`` rather than
being filled in from the span.

Where a source's total counts disagree — and for Fawāṣil they famously do —
the disagreement is a fact about the sources, not a defect to be reconciled
away. :mod:`data.quran.corpus_extraction.classical.validation` reports the
conflict; it does not pick a winner.
"""

from __future__ import annotations

from typing import Any, Dict, List

from data.quran.corpus_extraction.classical.families.base import (
    AdapterError,
    FamilyAdapter,
)
from data.quran.corpus_extraction.classical.schema import (
    FamilyRecord,
    FawasilSection,
)

#: Maximum ayat in a sūrah — used to bound a section's span.
_MAX_AYAH = 286


class FawasilAdapter(FamilyAdapter):
    """Adapter for the ``fawasil`` family."""

    family = "fawasil"
    payload_class = FawasilSection

    def build_record(self, row: Dict[str, Any]) -> List[FamilyRecord]:
        """Build one record per section heading."""
        heading = str(row.get("heading") or row.get("title") or "").strip()
        if not heading:
            raise AdapterError("fawasil row carries no heading")

        surah = row.get("surah")
        try:
            surah = int(surah)
        except (TypeError, ValueError):
            raise AdapterError(
                f"fawasil row {heading!r} has a non-numeric surah {surah!r}"
            )
        if not (1 <= surah <= 114):
            raise AdapterError(
                f"fawasil row {heading!r} has surah {surah}, outside 1-114"
            )

        start_ayah = row.get("start_ayah") or row.get("start")
        end_ayah = row.get("end_ayah") or row.get("end")
        try:
            start_ayah = int(start_ayah)
            end_ayah = int(end_ayah)
        except (TypeError, ValueError):
            raise AdapterError(
                f"fawasil row {heading!r} has a non-numeric ayah range "
                f"{start_ayah!r}-{end_ayah!r}"
            )
        if not (1 <= start_ayah <= end_ayah <= _MAX_AYAH):
            raise AdapterError(
                f"fawasil row {heading!r} has an invalid ayah range "
                f"{start_ayah}-{end_ayah}"
            )

        stated = row.get("stated_ayah_count") or row.get("ayah_count")
        if stated is not None:
            try:
                stated = int(stated)
            except (TypeError, ValueError):
                raise AdapterError(
                    f"fawasil row {heading!r} has a non-numeric "
                    f"stated_ayah_count {stated!r}"
                )
            if stated < 1:
                raise AdapterError(
                    f"fawasil row {heading!r} has a stated_ayah_count of {stated}"
                )

        payload = FawasilSection(
            heading=heading,
            surah=surah,
            start_ayah=start_ayah,
            end_ayah=end_ayah,
            stated_ayah_count=stated,
            note=row.get("note"),
            notes=row.get("notes"),
        )

        citation = self.make_citation(
            row,
            scholar=row.get("scholar"),
            work_title=row.get("work_title"),
            note=row.get("citation_note"),
        )

        record_id = str(
            row.get("record_id")
            or self._record_id(
                "fawasil", payload.surah, payload.start_ayah, payload.end_ayah
            )
        )

        return [
            FamilyRecord(
                record_id=record_id,
                family=self.family,
                payload=payload,
                citations=[citation],
                edition_id=self.edition_id,
                work_id=self.work_id,
                verse_key=None,
                notes=row.get("notes"),
            )
        ]
