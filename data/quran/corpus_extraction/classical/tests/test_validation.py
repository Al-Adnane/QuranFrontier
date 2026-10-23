"""Tests for the citation-grade validation invariants."""

from __future__ import annotations

import pytest

from data.quran.corpus_extraction.classical.families import (
    FawasilAdapter,
    NaskhAdapter,
    QisasAdapter,
    WujuhAdapter,
)
from data.quran.corpus_extraction.classical.schema import (
    FamilyRecord,
    FawasilSection,
    NaskhDetermination,
    QisasNarrative,
    RowCitation,
    SchemaError,
    WujuhFace,
)
from data.quran.corpus_extraction.classical.validation import (
    AYAH_COUNTS,
    ClassicalValidator,
)

EDITION = "ed.1"
WORK = "w.1"


def _record_with_payload(payload, family: str = "naskh") -> FamilyRecord:
    """A record with a valid citation, for corruption tests."""
    return FamilyRecord(
        record_id="r1",
        family=family,
        payload=payload,
        citations=[RowCitation(edition_id=EDITION, locator="p. 5")],
        edition_id=EDITION,
    )


@pytest.fixture
def validator():
    from data.quran.corpus_extraction.classical.schema import Edition

    return ClassicalValidator(
        [Edition(edition_id=EDITION, title="t", author="a")]
    )


class TestAyahCounts:
    def test_all_114_surahs_present(self):
        assert len(AYAH_COUNTS) == 114

    def test_total_matches_the_quran(self):
        assert sum(AYAH_COUNTS) == 6236

    def test_al_fatihah(self):
        assert AYAH_COUNTS[0] == 7

    def test_al_baqarah(self):
        assert AYAH_COUNTS[1] == 286


class TestCitationChecks:
    def test_missing_citation_is_refused_by_the_schema(self, validator):
        # The schema is the first line of defence: a record with no citation
        # cannot be constructed at all.
        with pytest.raises(SchemaError, match="at least one row-level citation"):
            FamilyRecord(
                record_id="r1",
                family="fawasil",
                payload=FawasilSection(
                    heading="h", surah=1, start_ayah=1, end_ayah=2
                ),
                citations=[],
            )

    def test_unknown_edition_is_an_error(self, validator):
        record = FamilyRecord(
            record_id="r1",
            family="fawasil",
            payload=FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2),
            citations=[RowCitation(edition_id="not.registered", locator="p. 5")],
            edition_id=EDITION,
        )
        codes = {f.code for f in validator.validate_record(record)}
        assert "citation.unknown_edition" in codes

    def test_pending_citation_without_note_is_a_warning(self, validator):
        record = FamilyRecord(
            record_id="r1",
            family="fawasil",
            payload=FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2),
            citations=[RowCitation(edition_id=EDITION, status="locator_pending")],
            edition_id=EDITION,
        )
        report = validator.validate([record])
        assert "citation.pending_without_note" in report.codes
        assert report.ok  # a warning is not an error

    def test_duplicate_record_ids_are_an_error(self, validator):
        payload = FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2)
        citation = RowCitation(edition_id=EDITION, locator="p. 5")
        records = [
            FamilyRecord(
                record_id="same",
                family="fawasil",
                payload=payload,
                citations=[citation],
                edition_id=EDITION,
            )
            for _ in range(2)
        ]
        report = validator.validate(records)
        assert "record.duplicate_id" in report.codes
        assert not report.ok


class TestNaskhChecks:
    def test_school_is_required(self, validator):
        # The schema refuses a school-less determination at construction; the
        # validator is the second line of defence for a record that was
        # corrupted after the fact.
        with pytest.raises(SchemaError, match="requires a school"):
            NaskhDetermination(
                school="  ",
                mansukh_verse="2:240",
                nasikh_verse="2:234",
                naskh_type="sarih",
            )

        record = _record_with_payload(
            NaskhDetermination(
                school="hanafi",
                mansukh_verse="2:240",
                nasikh_verse="2:234",
                naskh_type="sarih",
            )
        )
        record.payload.school = "  "
        assert "naskh.missing_school" in {
            f.code for f in validator.validate_record(record)
        }

    def test_rejects_with_is_naskh_true_is_inconsistent(self, validator):
        record = FamilyRecord(
            record_id="r1",
            family="naskh",
            payload=NaskhDetermination(
                school="maliki",
                mansukh_verse="2:240",
                nasikh_verse="2:234",
                naskh_type="sarih",
                stance="rejects",
                is_naskh=True,
            ),
            citations=[RowCitation(edition_id=EDITION, locator="p. 5")],
            edition_id=EDITION,
        )
        assert "naskh.inconsistent_stance" in {
            f.code for f in validator.validate_record(record)
        }

    def test_school_disagreement_is_reported_as_info(self, validator):
        adapter = NaskhAdapter(edition_id=EDITION, work_id=WORK)
        records = adapter.build_record(
            {
                "determinations": [
                    {
                        "school": "hanafi",
                        "mansukh_verse": "2:240",
                        "nasikh_verse": "2:234",
                        "naskh_type": "sarih",
                        "locator": "p. 30",
                    },
                    {
                        "school": "maliki",
                        "mansukh_verse": "2:240",
                        "nasikh_verse": "2:234",
                        "naskh_type": "sarih",
                        "stance": "rejects",
                        "locator": "p. 31",
                    },
                ]
            }
        )
        report = validator.validate(records)
        assert "naskh.schools_disagree" in report.codes
        assert report.ok  # disagreement is a finding, not a defect
        assert len(report.infos) == 1

    def test_single_school_is_not_reported_as_disagreement(self, validator):
        adapter = NaskhAdapter(edition_id=EDITION, work_id=WORK)
        records = adapter.build_record(
            {
                "school": "hanafi",
                "mansukh_verse": "2:240",
                "nasikh_verse": "2:234",
                "naskh_type": "sarih",
                "locator": "p. 30",
            }
        )
        report = validator.validate(records)
        assert "naskh.schools_disagree" not in report.codes


class TestQisasChecks:
    def test_unidentified_israelite_material_is_an_error(self, validator):
        record = FamilyRecord(
            record_id="r1",
            family="qisas",
            payload=QisasNarrative(
                title="t", subject="s", provenance="israeli"
            ),
            citations=[RowCitation(edition_id=EDITION, locator="p. 5")],
            edition_id=EDITION,
        )
        codes = {f.code for f in validator.validate_record(record)}
        assert "qisas.unidentified_israelite_material" in codes

    def test_identified_israelite_material_passes(self, validator):
        adapter = QisasAdapter(edition_id=EDITION, work_id=WORK)
        records = adapter.build_record(
            {
                "title": "t",
                "subject": "s",
                "provenance": "israeli",
                "borrowed_from": "al-Tha'labi",
            }
        )
        report = validator.validate(records)
        assert report.ok
        assert "qisas.unidentified_israelite_material" not in report.codes


class TestFawasilChecks:
    def test_span_beyond_the_surah_is_an_error(self, validator):
        adapter = FawasilAdapter(edition_id=EDITION, work_id=WORK)
        # sūrah 1 has 7 ayat, so a span to ayah 20 is impossible.
        records = adapter.build_record(
            {"heading": "h", "surah": 1, "start_ayah": 1, "end_ayah": 20}
        )
        report = validator.validate(records)
        assert "fawasil.span_exceeds_surah" in report.codes
        assert not report.ok

    def test_stated_count_mismatch_is_a_warning(self, validator):
        adapter = FawasilAdapter(edition_id=EDITION, work_id=WORK)
        records = adapter.build_record(
            {
                "heading": "h",
                "surah": 1,
                "start_ayah": 1,
                "end_ayah": 7,
                "stated_ayah_count": 6,
            }
        )
        report = validator.validate(records)
        assert "fawasil.stated_count_mismatch" in report.codes
        assert report.ok

    def test_overlapping_sections_are_a_warning(self, validator):
        adapter = FawasilAdapter(edition_id=EDITION, work_id=WORK)
        records = adapter.build_records(
            [
                {"heading": "a", "surah": 1, "start_ayah": 1, "end_ayah": 4},
                {"heading": "b", "surah": 1, "start_ayah": 3, "end_ayah": 7},
            ]
        )
        report = validator.validate(records)
        assert "fawasil.overlapping_sections" in report.codes
        assert report.ok


class TestWujuhChecks:
    def test_holder_is_required(self, validator):
        with pytest.raises(SchemaError, match="requires a holder"):
            WujuhFace(holder="  ")

        record = _record_with_payload(
            WujuhFace(holder="al-Zamakhshari"), family="wujuh"
        )
        record.payload.holder = "  "
        assert "wujuh.missing_holder" in {
            f.code for f in validator.validate_record(record)
        }


# -- leading-zero regression (2026-10-22) ------------------------------------
def test_ayah_candidates_are_canonical():
    """OCR writes ayah numbers with leading zeros. The candidate was returned
    verbatim ("07"), so it never matched the verse key "7" and the referenced
    row was silently dropped. Candidates must be canonical digits."""
    from data.quran.corpus_extraction.classical.extractors import _ayah_candidates
    assert _ayah_candidates("7", 2)[0] == "7"
    assert _ayah_candidates("07", 2)[0] == "7"
    assert _ayah_candidates("٠٧", 2)[0] == "7"
    assert _ayah_candidates("078", 2) == ["78"]
    assert _ayah_candidates("0018", 2) == ["18"]
    for cand in (_ayah_candidates("07", 2) + _ayah_candidates("078", 2)):
        assert not cand.startswith("0"), cand


def test_verse_reference_with_leading_zero_resolves_to_the_verse():
    """End to end: a reference the OCR wrote as a zero-padded number must come
    back as the same ayah the unpadded one does."""
    from data.quran.corpus_extraction.classical.extractors import find_verse_references
    plain = find_verse_references("البقرة: 7")
    padded = find_verse_references("البقرة: ٠٧")
    assert plain and plain[0][:2] == (2, "7")
    assert padded and padded[0][:2] == (2, "7")
