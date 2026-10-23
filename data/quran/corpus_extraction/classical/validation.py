"""Validation for the five classical families.

Validation here is not a quality score. It checks the invariants that make a
record citable, and it reports *where* a problem is:

1. Every record carries at least one row-level citation, and every citation
   either has a locator or declares its status honestly.
2. Every record's edition is a known edition - a row may not cite an edition
   that was never registered.
3. Naskh records name a school, and the schools that disagree about a
   relation stay visible as disagreement rather than being averaged away.
4. Fawasil sections are internally consistent, and their counts are checked
   against the surah's actual length.
5. Qisas narratives declare their provenance, and Israelite material is
   either identified or excluded.

Findings are returned as :class:`ValidationFinding` objects with a severity,
a code, and the record they concern - never as a pass/fail boolean alone, so
a consumer can decide what a given severity means for its use.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from data.quran.corpus_extraction.classical.families.base import parse_verse_key
from data.quran.corpus_extraction.classical.schema import (
    CITATION_STATUS,
    FAMILIES,
    NASKH_TYPES,
    QISAS_PROVENANCE,
    Edition,
    FamilyRecord,
)

#: Severities, most severe first.
SEVERITIES: Tuple[str, ...] = ("error", "warning", "info")

#: Ayah count per surah, used to bound fawasil spans. Indexed from 0.
AYAH_COUNTS: Tuple[int, ...] = (
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128,
    111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73,
    54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60,
    49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52,
    44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19,
    26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3,
    6, 3, 5, 4, 5, 6,
)


@dataclass
class ValidationFinding:
    """One problem found in the corpus.

    Attributes
    ----------
    severity : str
        ``error`` / ``warning`` / ``info``.
    code : str
        Stable machine-readable code, e.g. ``naskh.missing_school``.
    message : str
        Human-readable explanation.
    record_id : Optional[str]
        The record the finding concerns, when it concerns one.
    family : Optional[str]
        The family the finding concerns.
    """

    severity: str
    code: str
    message: str
    record_id: Optional[str] = None
    family: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "message": self.message,
            "recordId": self.record_id,
            "family": self.family,
        }


@dataclass
class ValidationReport:
    """The result of validating a set of records."""

    findings: List[ValidationFinding] = field(default_factory=list)
    records_checked: int = 0
    families_checked: Tuple[str, ...] = ()

    @property
    def errors(self) -> List[ValidationFinding]:
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self) -> List[ValidationFinding]:
        return [f for f in self.findings if f.severity == "warning"]

    @property
    def infos(self) -> List[ValidationFinding]:
        return [f for f in self.findings if f.severity == "info"]

    @property
    def ok(self) -> bool:
        """True when nothing at ``error`` severity was found."""
        return not self.errors

    @property
    def codes(self) -> Set[str]:
        return {f.code for f in self.findings}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "recordsChecked": self.records_checked,
            "familiesChecked": list(self.families_checked),
            "errorCount": len(self.errors),
            "warningCount": len(self.warnings),
            "infoCount": len(self.infos),
            "findings": [f.to_dict() for f in self.findings],
        }


class ClassicalValidator:
    """Validates records against the citation-grade invariants."""

    def __init__(self, editions: Optional[Iterable[Edition]] = None) -> None:
        self._editions: Dict[str, Edition] = {}
        for edition in editions or ():
            self._editions[edition.edition_id] = edition

    # -- public API ------------------------------------------------------

    def validate(
        self,
        records: Sequence[FamilyRecord],
        families: Optional[Sequence[str]] = None,
    ) -> ValidationReport:
        """Validate ``records``, optionally restricted to certain families."""
        report = ValidationReport()
        selected = [r for r in records if families is None or r.family in families]
        report.records_checked = len(selected)
        report.families_checked = tuple(
            sorted({r.family for r in selected}) if families is None else tuple(families)
        )

        seen_ids: Dict[str, FamilyRecord] = {}
        for record in selected:
            report.findings.extend(self.validate_record(record))

            if record.record_id in seen_ids:
                report.findings.append(
                    ValidationFinding(
                        severity="error",
                        code="record.duplicate_id",
                        message=(
                            f"record id {record.record_id!r} appears more than once; "
                            "record ids must be unique"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )
            else:
                seen_ids[record.record_id] = record

        report.findings.extend(self._cross_record_checks(selected))
        report.findings.sort(
            key=lambda f: (SEVERITIES.index(f.severity), f.code, f.record_id or "")
        )
        return report

    def validate_record(self, record: FamilyRecord) -> List[ValidationFinding]:
        """Validate a single record and return its findings."""
        findings: List[ValidationFinding] = []

        if record.family not in FAMILIES:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="record.unknown_family",
                    message=(
                        f"family {record.family!r} is not one of {sorted(FAMILIES)}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )
            return findings

        findings.extend(self._check_citations(record))
        findings.extend(self._check_family(record))

        if record.verse_key is not None and parse_verse_key(record.verse_key) is None:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="record.malformed_verse_key",
                    message=f"verse_key {record.verse_key!r} is malformed",
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        return findings

    # -- citations --------------------------------------------------------

    def _check_citations(self, record: FamilyRecord) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []

        if not record.citations:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="citation.missing",
                    message=(
                        f"record {record.record_id!r} carries no citation; every row "
                        "must name the edition and locator it came from"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )
            return findings

        for index, citation in enumerate(record.citations):
            if citation.status not in CITATION_STATUS:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="citation.bad_status",
                        message=(
                            f"citation {index} of {record.record_id!r} has status "
                            f"{citation.status!r}, expected one of {sorted(CITATION_STATUS)}"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )
                continue

            if citation.status == "located" and not (citation.locator or "").strip():
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="citation.locator_missing",
                        message=(
                            f"citation {index} of {record.record_id!r} claims "
                            "'located' but carries no locator"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

            if citation.status == "locator_pending" and not (
                citation.note or ""
            ).strip():
                findings.append(
                    ValidationFinding(
                        severity="warning",
                        code="citation.pending_without_note",
                        message=(
                            f"citation {index} of {record.record_id!r} has a pending "
                            "locator but no note explaining why"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

            if citation.edition_id not in self._editions:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="citation.unknown_edition",
                        message=(
                            f"citation {index} of {record.record_id!r} names edition "
                            f"{citation.edition_id!r}, which is not a registered edition"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

        if record.edition_id and record.edition_id not in self._editions:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="record.unknown_edition",
                    message=(
                        f"record {record.record_id!r} claims edition "
                        f"{record.edition_id!r}, which is not a registered edition"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        return findings

    # -- family-specific --------------------------------------------------

    def _check_family(self, record: FamilyRecord) -> List[ValidationFinding]:
        checker = {
            "naskh": self._check_naskh,
            "wujuh": self._check_wujuh,
            "amthal": self._check_amthal,
            "qisas": self._check_qisas,
            "fawasil": self._check_fawasil,
        }.get(record.family)
        if checker is None:
            return []
        return checker(record)

    def _check_naskh(self, record: FamilyRecord) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []
        payload = record.payload

        school = getattr(payload, "school", "") or ""
        if not str(school).strip():
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="naskh.missing_school",
                    message=(
                        f"naskh record {record.record_id!r} names no school; a naskh "
                        "determination is always somebody's determination"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        naskh_type = getattr(payload, "naskh_type", "")
        if naskh_type not in NASKH_TYPES:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="naskh.bad_type",
                    message=(
                        f"naskh record {record.record_id!r} has naskh_type "
                        f"{naskh_type!r}, expected one of {sorted(NASKH_TYPES)}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        # A determination may name only one side of the relation. A side
        # that is named must be a real verse key; a side that is absent is
        # not an error, because the work may identify the other verse by
        # description instead.
        for attr, label in (("mansukh_verse", "mansukh"), ("nasikh_verse", "nasikh")):
            value = (getattr(payload, attr, "") or "").strip()
            if not value:
                continue
            if parse_verse_key(value) is None:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="naskh.malformed_verse_key",
                        message=(
                            f"naskh record {record.record_id!r} has a malformed "
                            f"{label} verse {value!r}"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

        mansukh = (getattr(payload, "mansukh_verse", "") or "").strip()
        nasikh = (getattr(payload, "nasikh_verse", "") or "").strip()
        if not mansukh and not nasikh:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="naskh.no_verse_named",
                    message=(
                        f"naskh record {record.record_id!r} names neither the "
                        "abrogated nor the abrogating verse"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        stance = getattr(payload, "stance", "")
        is_naskh = getattr(payload, "is_naskh", None)
        if stance == "rejects" and is_naskh:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="naskh.inconsistent_stance",
                    message=(
                        f"naskh record {record.record_id!r} has stance 'rejects' but "
                        "is_naskh is True"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        return findings

    def _check_wujuh(self, record: FamilyRecord) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []
        payload = record.payload

        if not str(getattr(payload, "holder", "") or "").strip():
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="wujuh.missing_holder",
                    message=(
                        f"wujuh record {record.record_id!r} names no holder; a face "
                        "must be attributed to the commentator it belongs to"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        if record.verse_key and parse_verse_key(record.verse_key) is None:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="wujuh.malformed_verse_key",
                    message=(
                        f"wujuh record {record.record_id!r} has a malformed verse_key "
                        f"{record.verse_key!r}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        return findings

    def _check_amthal(self, record: FamilyRecord) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []
        payload = record.payload

        if not str(getattr(payload, "parable", "") or "").strip():
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="amthal.missing_parable",
                    message=(
                        f"amthal record {record.record_id!r} carries no parable text"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        verse_key = getattr(payload, "verse_key", "") or ""
        if parse_verse_key(verse_key) is None:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="amthal.malformed_verse_key",
                    message=(
                        f"amthal record {record.record_id!r} has a malformed verse_key "
                        f"{verse_key!r}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        return findings

    def _check_qisas(self, record: FamilyRecord) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []
        payload = record.payload

        provenance = getattr(payload, "provenance", "")
        if provenance not in QISAS_PROVENANCE:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="qisas.bad_provenance",
                    message=(
                        f"qisas record {record.record_id!r} has provenance "
                        f"{provenance!r}, expected one of {sorted(QISAS_PROVENANCE)}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )
        elif provenance == "israeli":
            notes = (getattr(payload, "notes", "") or "").strip()
            chain_note = (getattr(payload, "chain_note", "") or "").strip()
            if not notes and not chain_note:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="qisas.unidentified_israelite_material",
                        message=(
                            f"qisas record {record.record_id!r} is marked 'israeli' but "
                            "does not identify where the material came from; it must "
                            "be identified or excluded"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

        for key in getattr(payload, "verse_keys", []) or []:
            if parse_verse_key(key) is None:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="qisas.malformed_verse_key",
                        message=(
                            f"qisas record {record.record_id!r} has a malformed verse "
                            f"key {key!r}"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

        return findings

    def _check_fawasil(self, record: FamilyRecord) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []
        payload = record.payload

        surah = getattr(payload, "surah", None)
        start_ayah = getattr(payload, "start_ayah", None)
        end_ayah = getattr(payload, "end_ayah", None)

        if not isinstance(surah, int) or not (1 <= surah <= 114):
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="fawasil.bad_surah",
                    message=(
                        f"fawasil record {record.record_id!r} has surah {surah!r}, "
                        "outside 1-114"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )
            return findings

        if not isinstance(start_ayah, int) or not isinstance(end_ayah, int):
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="fawasil.bad_span",
                    message=(
                        f"fawasil record {record.record_id!r} has a non-integer ayah "
                        f"range {start_ayah!r}-{end_ayah!r}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )
            return findings

        if not (1 <= start_ayah <= end_ayah):
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="fawasil.bad_span",
                    message=(
                        f"fawasil record {record.record_id!r} has an invalid ayah "
                        f"range {start_ayah}-{end_ayah}"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        max_ayah = AYAH_COUNTS[surah - 1]
        if end_ayah > max_ayah:
            findings.append(
                ValidationFinding(
                    severity="error",
                    code="fawasil.span_exceeds_surah",
                    message=(
                        f"fawasil record {record.record_id!r} ends at ayah "
                        f"{end_ayah}, but surah {surah} has {max_ayah} ayat"
                    ),
                    record_id=record.record_id,
                    family=record.family,
                )
            )

        stated = getattr(payload, "stated_ayah_count", None)
        if stated is not None:
            if not isinstance(stated, int) or stated < 1:
                findings.append(
                    ValidationFinding(
                        severity="error",
                        code="fawasil.bad_stated_count",
                        message=(
                            f"fawasil record {record.record_id!r} has an invalid "
                            f"stated_ayah_count {stated!r}"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )
            elif stated != end_ayah - start_ayah + 1:
                # The source's own count disagrees with its own range. That is a
                # fact about the source, not an error to be silently corrected -
                # but it must be surfaced, because downstream totals built on
                # either number will differ.
                findings.append(
                    ValidationFinding(
                        severity="warning",
                        code="fawasil.stated_count_mismatch",
                        message=(
                            f"fawasil record {record.record_id!r} states {stated} "
                            f"ayat but spans {end_ayah - start_ayah + 1} "
                            f"({start_ayah}-{end_ayah})"
                        ),
                        record_id=record.record_id,
                        family=record.family,
                    )
                )

        return findings

    # -- cross-record checks ---------------------------------------------

    def _cross_record_checks(
        self, records: Sequence[FamilyRecord]
    ) -> List[ValidationFinding]:
        findings: List[ValidationFinding] = []
        findings.extend(self._check_naskh_disagreement(records))
        findings.extend(self._check_fawasil_coverage(records))
        return findings

    def _check_naskh_disagreement(
        self, records: Sequence[FamilyRecord]
    ) -> List[ValidationFinding]:
        """Report where the schools disagree about the same relation.

        This is reported at ``info`` severity on purpose. Disagreement is not
        a defect in the corpus - it is the finding. A consumer that wants a
        single verdict has to make that choice themselves, explicitly, and
        this framework will not make it for them.
        """
        by_relation: Dict[Tuple[str, str], List[FamilyRecord]] = {}
        for record in records:
            if record.family != "naskh":
                continue
            payload = record.payload
            key = (
                str(getattr(payload, "mansukh_verse", "")),
                str(getattr(payload, "nasikh_verse", "")),
            )
            by_relation.setdefault(key, []).append(record)

        findings: List[ValidationFinding] = []
        for (mansukh, nasikh), group in by_relation.items():
            if len(group) < 2:
                continue
            schools = sorted(
                {str(getattr(r.payload, "school", "")) for r in group}
            )
            if len(schools) < 2:
                continue
            findings.append(
                ValidationFinding(
                    severity="info",
                    code="naskh.schools_disagree",
                    message=(
                        f"{mansukh} -> {nasikh} is determined differently by "
                        f"{len(schools)} schools ({', '.join(schools)}); the "
                        "disagreement is retained, not averaged"
                    ),
                    record_id=group[0].record_id,
                    family="naskh",
                )
            )
        return findings

    def _check_fawasil_coverage(
        self, records: Sequence[FamilyRecord]
    ) -> List[ValidationFinding]:
        """Report overlapping fawasil sections.

        Overlap means two headings claim the same ayat. That can be legitimate
        - different editions segment differently - so it is a warning that
        names both records rather than an error that discards one.
        """
        by_surah: Dict[int, List[FamilyRecord]] = {}
        for record in records:
            if record.family != "fawasil":
                continue
            surah = getattr(record.payload, "surah", None)
            if isinstance(surah, int):
                by_surah.setdefault(surah, []).append(record)

        findings: List[ValidationFinding] = []
        for surah, group in by_surah.items():
            spans = []
            for record in group:
                start = getattr(record.payload, "start_ayah", None)
                end = getattr(record.payload, "end_ayah", None)
                if isinstance(start, int) and isinstance(end, int):
                    spans.append((start, end, record.record_id))

            spans.sort()
            for i in range(len(spans) - 1):
                start_a, end_a, id_a = spans[i]
                start_b, end_b, id_b = spans[i + 1]
                if start_b <= end_a:
                    findings.append(
                        ValidationFinding(
                            severity="warning",
                            code="fawasil.overlapping_sections",
                            message=(
                                f"surah {surah} sections {id_a!r} "
                                f"({start_a}-{end_a}) and {id_b!r} "
                                f"({start_b}-{end_b}) overlap"
                            ),
                            record_id=id_b,
                            family="fawasil",
                        )
                    )
        return findings
