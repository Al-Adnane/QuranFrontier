"""Amthal adapter — parables and the verses they illustrate.

Ibn al-Qayyim's *al-Amthāl al-Qur'āniyya* takes a parable from the Qur'an and
sets out its exegetical significance. The parable is the row's primary
content; the verse key says which verse it is drawn from.

The adapter keeps the parable's own words separate from the source's
explanation of it. Collapsing the two would replace the source's exegesis
with a paraphrase, which is the thing this framework exists to avoid.
"""

from __future__ import annotations

from typing import Any, Dict, List

from data.quran.corpus_extraction.classical.families.base import (
    AdapterError,
    FamilyAdapter,
    parse_verse_key,
)
from data.quran.corpus_extraction.classical.schema import (
    AmthalEntry,
    FamilyRecord,
)


class AmthalAdapter(FamilyAdapter):
    """Adapter for the ``amthal`` family."""

    family = "amthal"
    payload_class = AmthalEntry

    def build_record(self, row: Dict[str, Any]) -> List[FamilyRecord]:
        """Build one record per parable."""
        verse_key = str(row.get("verse_key") or row.get("verse") or "").strip()
        if parse_verse_key(verse_key) is None:
            raise AdapterError(
                f"amthal row has a malformed verse_key {verse_key!r}"
            )

        parable = row.get("parable") or row.get("text") or row.get("amthal")
        if not str(parable or "").strip():
            raise AdapterError(f"amthal row for {verse_key} carries no parable text")

        heading = row.get("heading") or row.get("chapter") or row.get("title")

        payload = AmthalEntry(
            parable=str(parable),
            verse_key=verse_key,
            heading=heading,
            explanation=row.get("explanation") or row.get("significance"),
            attributed_to=row.get("attributed_to") or row.get("commentator"),
            notes=row.get("notes"),
        )

        citation = self.make_citation(
            row,
            scholar=row.get("attributed_to") or row.get("commentator"),
            work_title=row.get("work_title"),
            note=row.get("citation_note"),
        )

        record_id = str(
            row.get("record_id")
            or self._record_id("amthal", verse_key, payload.heading or "")
        )

        return [
            FamilyRecord(
                record_id=record_id,
                family=self.family,
                payload=payload,
                citations=[citation],
                edition_id=self.edition_id,
                work_id=self.work_id,
                verse_key=verse_key,
                notes=row.get("notes"),
            )
        ]
