"""Wujuh adapter — the several legitimate faces of one verse.

al-Ashbāḥ wal-Nuzā'ir gathers, for a given verse, the different ways the
commentators read it. Each face belongs to a holder (a commentator or a
school) and is recorded separately.

Two things the adapter refuses to do:

* It does not pick a face. There is no ``primary_face`` here, because
  "the correct reading" is a tafsīr judgement and this framework does not
  make those.
* It does not merge faces that happen to share a reading. Two commentators
  arriving at the same wording are two attributions, and the record keeps
  both.
"""

from __future__ import annotations

from typing import Any, Dict, List

from data.quran.corpus_extraction.classical.families.base import (
    AdapterError,
    FamilyAdapter,
    parse_verse_key,
)
from data.quran.corpus_extraction.classical.schema import (
    FamilyRecord,
    WujuhFace,
)


class WujuhAdapter(FamilyAdapter):
    """Adapter for the ``wujuh`` family."""

    family = "wujuh"
    payload_class = WujuhFace

    def build_record(self, row: Dict[str, Any]) -> List[FamilyRecord]:
        """Build one record per face.

        A row names a verse and carries ``faces: [...]``. A row with no
        ``faces`` list is treated as a single face described by flat fields,
        which keeps hand-curated single-face rows workable.
        """
        verse_key = str(row.get("verse_key") or row.get("verse") or "").strip()
        if parse_verse_key(verse_key) is None:
            raise AdapterError(
                f"wujuh row has a malformed verse_key {verse_key!r}"
            )

        faces = row.get("faces")
        if faces is None:
            faces = [row]
        if not isinstance(faces, list) or not faces:
            raise AdapterError("row['faces'] must be a non-empty list")

        records: List[FamilyRecord] = []
        for index, face in enumerate(faces):
            if not isinstance(face, dict):
                raise AdapterError(f"face {index} is not a mapping")
            records.append(self._build_one(face, verse_key, index))
        return records

    def _build_one(
        self, face: Dict[str, Any], verse_key: str, index: int
    ) -> FamilyRecord:
        holder = str(face.get("holder") or face.get("commentator") or "").strip()
        if not holder:
            raise AdapterError(
                f"face {index} of {verse_key} names no holder; every face must "
                "be attributed to the commentator or school it belongs to"
            )

        reading = face.get("reading") or face.get("wording") or face.get("text")

        payload = WujuhFace(
            holder=holder,
            reading=reading,
            face_number=face.get("face_number") or face.get("number"),
            basis=face.get("basis") or face.get("device"),
            notes=face.get("notes"),
        )

        citation = self.make_citation(
            face,
            scholar=holder,
            work_title=face.get("work_title"),
            note=face.get("citation_note"),
        )

        record_id = str(
            face.get("record_id")
            or self._record_id(
                "wujuh", verse_key, holder, payload.face_number or index
            )
        )

        return FamilyRecord(
            record_id=record_id,
            family=self.family,
            payload=payload,
            citations=[citation],
            edition_id=self.edition_id,
            work_id=self.work_id,
            verse_key=verse_key,
            notes=face.get("notes"),
        )
