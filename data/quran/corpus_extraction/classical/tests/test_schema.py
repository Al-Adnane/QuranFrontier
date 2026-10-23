"""Tests for the citation-grade schema's invariants."""

from __future__ import annotations

import pytest

from data.quran.corpus_extraction.classical.schema import (
    CITATION_STATUS,
    FAMILIES,
    AmthalEntry,
    Edition,
    FamilyRecord,
    FawasilSection,
    NaskhDetermination,
    Passage,
    QisasNarrative,
    RowCitation,
    SchemaError,
    WujuhFace,
    Work,
    build_target_works,
    content_hash,
    normalize_text,
    strip_diacritics,
)


class TestVocabularies:
    def test_five_families(self):
        assert FAMILIES == ("naskh", "wujuh", "amthal", "qisas", "fawasil")

    def test_citation_status_matches_cqrf(self):
        # research.cqrf.core.models._CITATION_STATUS
        assert set(CITATION_STATUS) == {"located", "locator_pending", "not_retrieved"}

    def test_target_works_cover_every_family(self):
        works = build_target_works()
        assert {w.family for w in works} == set(FAMILIES)
        assert len({w.work_id for w in works}) == len(works)


class TestTextHelpers:
    def test_strip_diacritics_removes_harakat(self):
        assert strip_diacritics("بِسْمِ") == "بسم"

    def test_strip_diacritics_removes_tatweel(self):
        assert strip_diacritics("كــتــاب") == "كتاب"

    def test_normalize_collapses_whitespace(self):
        assert normalize_text("  a \n\t b  ") == "a b"

    def test_normalize_does_not_rewrite_letters(self):
        # Normalisation must not change the evidence a citation points at.
        assert normalize_text("أَحمد") == "أَحمد"

    def test_content_hash_is_stable_under_whitespace(self):
        assert content_hash("a  b") == content_hash("a b")

    def test_content_hash_differs_for_different_text(self):
        assert content_hash("a") != content_hash("b")


class TestRowCitation:
    def test_status_inferred_from_locator(self):
        assert RowCitation(edition_id="e", locator="p. 5").status == "located"

    def test_status_defaults_to_pending_without_locator(self):
        assert RowCitation(edition_id="e").status == "locator_pending"

    def test_located_requires_locator(self):
        with pytest.raises(SchemaError, match="requires a locator"):
            RowCitation(edition_id="e", status="located")

    def test_not_retrieved_forbids_locator(self):
        with pytest.raises(SchemaError, match="must not carry a locator"):
            RowCitation(edition_id="e", status="not_retrieved", locator="p. 5")

    def test_unknown_status_rejected(self):
        with pytest.raises(SchemaError, match="status must be one of"):
            RowCitation(edition_id="e", status="probably")

    def test_edition_id_required(self):
        with pytest.raises(SchemaError, match="edition_id is required"):
            RowCitation(edition_id="  ")


class TestPassage:
    def test_hash_and_count_are_computed(self):
        passage = Passage(
            passage_id="p1", edition_id="e", locator="p. 5", text="نص"
        )
        assert passage.text_sha256 == content_hash("نص")
        assert passage.content_chars == len("نص")

    def test_locator_required(self):
        with pytest.raises(SchemaError, match="locator is required"):
            Passage(passage_id="p1", edition_id="e", locator=" ", text="x")


class TestFamilyRecord:
    def _citation(self):
        return RowCitation(edition_id="e", locator="p. 5")

    def test_citations_required(self):
        with pytest.raises(SchemaError, match="at least one row-level citation"):
            FamilyRecord(
                record_id="r1",
                family="fawasil",
                payload=FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2),
                citations=[],
            )

    def test_status_is_located_only_when_all_citations_are(self):
        payload = FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2)
        record = FamilyRecord(
            record_id="r1",
            family="fawasil",
            payload=payload,
            citations=[
                RowCitation(edition_id="e", locator="p. 5"),
                RowCitation(edition_id="e", status="locator_pending", note="pending"),
            ],
        )
        assert record.citation_status == "locator_pending"

    def test_status_is_not_retrieved_when_none_are_located(self):
        payload = FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2)
        record = FamilyRecord(
            record_id="r1",
            family="fawasil",
            payload=payload,
            citations=[RowCitation(edition_id="e", status="not_retrieved")],
        )
        assert record.citation_status == "not_retrieved"

    def test_unknown_family_rejected(self):
        with pytest.raises(SchemaError, match="family must be one of"):
            FamilyRecord(
                record_id="r1",
                family="tafsir",
                payload=FawasilSection(heading="h", surah=1, start_ayah=1, end_ayah=2),
                citations=[self._citation()],
            )


class TestFamilyPayloads:
    def test_naskh_type_validated(self):
        with pytest.raises(SchemaError, match="naskh_type must be one of"):
            NaskhDetermination(
                school="hanafi",
                mansukh_verse="2:240",
                nasikh_verse="2:234",
                naskh_type="vibes",
            )

    def test_wujuh_requires_holder(self):
        with pytest.raises(SchemaError, match="requires a holder"):
            WujuhFace(holder=" ")

    def test_amthal_requires_verse_key(self):
        with pytest.raises(SchemaError, match="requires a verse_key"):
            AmthalEntry(parable="p", verse_key="")

    def test_qisas_provenance_validated(self):
        with pytest.raises(SchemaError, match="provenance must be one of"):
            QisasNarrative(title="t", subject="s", provenance="folklore")

    def test_fawasil_span_validated(self):
        with pytest.raises(SchemaError, match="start_ayah <= end_ayah"):
            FawasilSection(heading="h", surah=2, start_ayah=10, end_ayah=5)

    def test_fawasil_surah_bounded(self):
        with pytest.raises(SchemaError, match="surah must be between"):
            FawasilSection(heading="h", surah=115, start_ayah=1, end_ayah=2)

    def test_fawasil_ayah_span(self):
        section = FawasilSection(
            heading="h", surah=1, start_ayah=1, end_ayah=7
        )
        assert section.ayah_span == 7


class TestEditionAndWork:
    def test_edition_requires_title_and_author(self):
        with pytest.raises(SchemaError, match="title is required"):
            Edition(edition_id="e", title=" ", author="a")

    def test_edition_text_origin_validated(self):
        with pytest.raises(SchemaError, match="text_origin must be one of"):
            Edition(edition_id="e", title="t", author="a", text_origin="telepathy")

    def test_work_family_validated(self):
        with pytest.raises(SchemaError, match="family must be one of"):
            Work(work_id="w", title="t", author="a", family="tafsir")
