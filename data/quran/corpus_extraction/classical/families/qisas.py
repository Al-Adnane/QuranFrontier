"""Qiṣaṣ adapter — prophetic narratives, with their provenance stated.

Ibn Kathīr's *Qiṣaṣ al-Anbiyā'* draws on many sources, and a substantial part
of what it reports about the prophets before Muhammad traces back to Israelite
lore. In the popular consciousness the whole book is read as Ibn Kathīr's own
authoritative retelling. It is not.

The adapter therefore makes provenance a **required** field, not an optional
one:

``quranic``
    The narrative is stated in the Qur'an itself.
``thaqifi``
    It comes from the Prophet's household or the companions.
``israeli``
    It is Israelite lore. Recorded and labelled, never presented as
    authoritative.
``disputed``
    The scholars disagree about the chain.

Where a narrative is Israelite material that Ibn Kathīr took from another
book — in practice most often al-Thaʿlabī's *'Arā'is al-Majālis*, popularly
called *isrā'īliyyāt* — the adapter requires the source to be named in
``borrowed_from``. A row that says "Israelite material" without saying where
it came from has not been identified, and unidentified Israelite material is
exactly what lets it pass for something else.
"""

from __future__ import annotations

from typing import Any, Dict, List

from data.quran.corpus_extraction.classical.families.base import (
    AdapterError,
    FamilyAdapter,
    parse_verse_key,
)
from data.quran.corpus_extraction.classical.schema import (
    QISAS_PROVENANCE,
    FamilyRecord,
    QisasNarrative,
)


class QisasAdapter(FamilyAdapter):
    """Adapter for the ``qisas`` family."""

    family = "qisas"
    payload_class = QisasNarrative

    def build_record(self, row: Dict[str, Any]) -> List[FamilyRecord]:
        """Build one record per narrative."""
        title = str(row.get("title") or "").strip()
        if not title:
            raise AdapterError("qisas row carries no title")

        subject = str(row.get("subject") or row.get("prophet") or "").strip()
        if not subject:
            raise AdapterError(f"qisas row {title!r} names no subject")

        provenance = str(row.get("provenance") or "").strip()
        if not provenance:
            raise AdapterError(
                f"qisas row {title!r} states no provenance; every narrative must "
                f"declare one of {sorted(QISAS_PROVENANCE)}"
            )
        if provenance not in QISAS_PROVENANCE:
            raise AdapterError(
                f"qisas row {title!r} has provenance {provenance!r}, "
                f"expected one of {sorted(QISAS_PROVENANCE)}"
            )

        verse_keys = row.get("verse_keys") or row.get("verse_key") or []
        if isinstance(verse_keys, str):
            verse_keys = [verse_keys]
        cleaned: List[str] = []
        for key in verse_keys:
            key = str(key).strip()
            if not key:
                continue
            if parse_verse_key(key) is None:
                raise AdapterError(
                    f"qisas row {title!r} has a malformed verse key {key!r}"
                )
            cleaned.append(key)

        borrowed_from = row.get("borrowed_from")
        chain_note = row.get("chain_note") or row.get("chain")

        if provenance == "israeli":
            # Israelite material that is not identified is not usable: the
            # reader cannot tell Ibn Kathīr's own report from material he
            # reproduced from al-Thaʿlabī.
            if not (borrowed_from or chain_note):
                raise AdapterError(
                    f"qisas row {title!r} is marked 'israeli' but identifies "
                    "neither where the material came from ('borrowed_from') "
                    "nor why it is being reported ('chain_note'); Israelite "
                    "material must be identified or excluded"
                )

        payload = QisasNarrative(
            title=title,
            subject=subject,
            provenance=provenance,
            text=row.get("text") or row.get("narrative") or "",
            verse_keys=cleaned,
            chain_note=chain_note,
            notes=row.get("notes"),
        )
        if borrowed_from:
            payload.notes = (
                f"borrowed from: {borrowed_from}"
                + (f" | {payload.notes}" if payload.notes else "")
            )

        citation = self.make_citation(
            row,
            scholar=row.get("scholar") or "Ibn Kathīr",
            work_title=row.get("work_title"),
            note=row.get("citation_note"),
        )

        record_id = str(
            row.get("record_id")
            or self._record_id("qisas", payload.subject, title)
        )

        return [
            FamilyRecord(
                record_id=record_id,
                family=self.family,
                payload=payload,
                citations=[citation],
                edition_id=self.edition_id,
                work_id=self.work_id,
                verse_key=cleaned[0] if cleaned else None,
                notes=row.get("notes"),
            )
        ]
