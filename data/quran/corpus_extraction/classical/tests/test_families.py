"""Tests for the five family adapters."""

from __future__ import annotations

import pytest

from data.quran.corpus_extraction.classical.families import (
    ADAPTERS,
    AmthalAdapter,
    FawasilAdapter,
    NaskhAdapter,
    QisasAdapter,
    WujuhAdapter,
)
from data.quran.corpus_extraction.classical.families.base import (
    AdapterError,
    parse_verse_key,
)

EDITION = "ed.1"
WORK = "w.1"


class TestRegistry:
    def test_all_five_families_have_an_adapter(self):
        assert set(ADAPTERS) == {"naskh", "wujuh", "amthal", "qisas", "fawasil"}


class TestParseVerseKey:
    def test_parses(self):
        assert parse_verse_key("2:240") == (2, 240)

    def test_rejects_malformed(self):
        assert parse_verse_key("2-240") is None
        assert parse_verse_key("240") is None
        assert parse_verse_key("") is None

    def test_rejects_out_of_range_surah(self):
        assert parse_verse_key("115:1") is None

    def test_rejects_zero_ayah(self):
        assert parse_verse_key("2:0") is None


class TestNaskhAdapter:
    def adapter(self):
        return NaskhAdapter(edition_id=EDITION, work_id=WORK)

    def test_one_row_yields_one_record_per_school(self):
        records = self.adapter().build_record(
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
        assert len(records) == 2
        assert {r.payload.school for r in records} == {"hanafi", "maliki"}

    def test_disagreement_is_preserved_not_averaged(self):
        records = self.adapter().build_record(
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
        by_school = {r.payload.school: r.payload for r in records}
        assert by_school["hanafi"].is_naskh is True
        assert by_school["maliki"].is_naskh is False
        assert by_school["maliki"].stance == "rejects"

    def test_each_record_keeps_its_own_citation(self):
        records = self.adapter().build_record(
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
                        "locator": "p. 31",
                    },
                ]
            }
        )
        assert [r.citations[0].locator for r in records] == ["p. 30", "p. 31"]

    def test_school_less_determination_is_refused(self):
        with pytest.raises(AdapterError, match="must name a school"):
            self.adapter().build_record(
                {
                    "mansukh_verse": "2:240",
                    "nasikh_verse": "2:234",
                    "naskh_type": "sarih",
                }
            )

    def test_missing_school_in_determination_is_refused(self):
        with pytest.raises(AdapterError, match="names no school"):
            self.adapter().build_record(
                {
                    "determinations": [
                        {
                            "mansukh_verse": "2:240",
                            "nasikh_verse": "2:234",
                            "naskh_type": "sarih",
                        }
                    ]
                }
            )

    def test_malformed_verse_is_refused(self):
        with pytest.raises(AdapterError, match="malformed mansukh_verse"):
            self.adapter().build_record(
                {
                    "school": "hanafi",
                    "mansukh_verse": "2-x",
                    "nasikh_verse": "2:234",
                    "naskh_type": "sarih",
                }
            )

    def test_missing_naskh_type_is_refused(self):
        with pytest.raises(AdapterError, match="names no naskh_type"):
            self.adapter().build_record(
                {
                    "school": "hanafi",
                    "mansukh_verse": "2:240",
                    "nasikh_verse": "2:234",
                }
            )

    def test_row_without_locator_yields_pending_citation(self):
        records = self.adapter().build_record(
            {
                "school": "hanafi",
                "mansukh_verse": "2:240",
                "nasikh_verse": "2:234",
                "naskh_type": "sarih",
            }
        )
        assert records[0].citations[0].status == "locator_pending"

    def test_flat_row_with_school_is_accepted(self):
        records = self.adapter().build_record(
            {
                "school": "ibn_hazm",
                "mansukh_verse": "2:240",
                "nasikh_verse": "2:234",
                "naskh_type": "sarih",
                "locator": "p. 12",
            }
        )
        assert len(records) == 1
        assert records[0].payload.school == "ibn_hazm"


class TestWujuhAdapter:
    def adapter(self):
        return WujuhAdapter(edition_id=EDITION, work_id=WORK)

    def test_faces_become_separate_records(self):
        records = self.adapter().build_record(
            {
                "verse_key": "3:5",
                "faces": [
                    {"holder": "al-Zamakhshari", "reading": "وَالضُّحَىٰ"},
                    {"holder": "al-Rāzi", "reading": "وَالضُّحَىٰ"},
                ],
            }
        )
        assert len(records) == 2
        assert {r.payload.holder for r in records} == {"al-Zamakhshari", "al-Rāzi"}

    def test_holder_is_required(self):
        with pytest.raises(AdapterError, match="names no holder"):
            self.adapter().build_record(
                {"verse_key": "3:5", "faces": [{"reading": "x"}]}
            )

    def test_malformed_verse_key_is_refused(self):
        with pytest.raises(AdapterError, match="malformed verse_key"):
            self.adapter().build_record(
                {"verse_key": "3/5", "faces": [{"holder": "a"}]}
            )

    def test_no_primary_face_is_recorded(self):
        records = self.adapter().build_record(
            {
                "verse_key": "3:5",
                "faces": [{"holder": "a"}, {"holder": "b"}],
            }
        )
        for record in records:
            assert not hasattr(record.payload, "primary_face")
            assert not hasattr(record.payload, "is_preferred")


class TestAmthalAdapter:
    def adapter(self):
        return AmthalAdapter(edition_id=EDITION, work_id=WORK)

    def test_parable_is_kept_separate_from_explanation(self):
        records = self.adapter().build_record(
            {
                "parable": "إنما الأمثال للناس",
                "verse_key": "2:26",
                "explanation": "the explanation",
                "locator": "p. 7",
            }
        )
        payload = records[0].payload
        assert payload.parable == "إنما الأمثال للناس"
        assert payload.explanation == "the explanation"
        assert payload.parable != payload.explanation

    def test_parable_is_required(self):
        with pytest.raises(AdapterError, match="carries no parable text"):
            self.adapter().build_record({"verse_key": "2:26"})

    def test_verse_key_is_required(self):
        with pytest.raises(AdapterError, match="malformed verse_key"):
            self.adapter().build_record({"parable": "p", "verse_key": "2-26"})


class TestQisasAdapter:
    def adapter(self):
        return QisasAdapter(edition_id=EDITION, work_id=WORK)

    def test_provenance_is_required(self):
        with pytest.raises(AdapterError, match="states no provenance"):
            self.adapter().build_record({"title": "t", "subject": "s"})

    def test_israelite_material_must_be_identified(self):
        with pytest.raises(AdapterError, match="identifies neither where"):
            self.adapter().build_record(
                {"title": "t", "subject": "s", "provenance": "israeli"}
            )

    def test_israelite_material_with_source_is_accepted(self):
        records = self.adapter().build_record(
            {
                "title": "t",
                "subject": "s",
                "provenance": "israeli",
                "borrowed_from": "al-Tha'labi, 'Ara'is al-Majalis",
            }
        )
        assert "al-Tha'labi" in records[0].payload.notes

    def test_israelite_material_with_chain_note_is_accepted(self):
        records = self.adapter().build_record(
            {
                "title": "t",
                "subject": "s",
                "provenance": "israeli",
                "chain_note": "reported without a chain",
            }
        )
        assert records[0].payload.provenance == "israeli"

    def test_thaqifi_material_needs_no_borrowed_from(self):
        records = self.adapter().build_record(
            {"title": "t", "subject": "s", "provenance": "thaqifi"}
        )
        assert records[0].payload.provenance == "thaqifi"

    def test_bad_provenance_is_refused(self):
        with pytest.raises(AdapterError, match="expected one of"):
            self.adapter().build_record(
                {"title": "t", "subject": "s", "provenance": "folklore"}
            )

    def test_malformed_verse_key_is_refused(self):
        with pytest.raises(AdapterError, match="malformed verse key"):
            self.adapter().build_record(
                {
                    "title": "t",
                    "subject": "s",
                    "provenance": "quranic",
                    "verse_keys": ["7:69x"],
                }
            )


class TestFawasilAdapter:
    def adapter(self):
        return FawasilAdapter(edition_id=EDITION, work_id=WORK)

    def test_section_becomes_a_record(self):
        records = self.adapter().build_record(
            {
                "heading": "الحمد لله رب العالمين",
                "surah": 1,
                "start_ayah": 1,
                "end_ayah": 7,
                "locator": "p. 3",
            }
        )
        assert records[0].payload.ayah_span == 7

    def test_stated_count_is_kept_separate_from_the_span(self):
        records = self.adapter().build_record(
            {
                "heading": "h",
                "surah": 1,
                "start_ayah": 1,
                "end_ayah": 7,
                "stated_ayah_count": 6,
            }
        )
        assert records[0].payload.stated_ayah_count == 6
        assert records[0].payload.ayah_span == 7

    def test_absent_stated_count_stays_none(self):
        records = self.adapter().build_record(
            {"heading": "h", "surah": 1, "start_ayah": 1, "end_ayah": 7}
        )
        assert records[0].payload.stated_ayah_count is None

    def test_surah_is_bounded(self):
        with pytest.raises(AdapterError, match="outside 1-114"):
            self.adapter().build_record(
                {"heading": "h", "surah": 115, "start_ayah": 1, "end_ayah": 2}
            )

    def test_inverted_range_is_refused(self):
        with pytest.raises(AdapterError, match="invalid ayah range"):
            self.adapter().build_record(
                {"heading": "h", "surah": 1, "start_ayah": 7, "end_ayah": 1}
            )
