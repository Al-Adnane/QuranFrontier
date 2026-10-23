"""Tests for the registry and the ingestion pipeline."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from data.quran.corpus_extraction.classical.ingestion import (
    ClassicalIngestor,
    IngestionError,
    file_sha256,
    read_rows,
)
from data.quran.corpus_extraction.classical.registry import (
    ClassicalRegistry,
    RegistryError,
)
from data.quran.corpus_extraction.classical.schema import Edition

NASKH_WORK = "naskh.umm_al_barahin"


class TestRegistry:
    def test_target_works_are_registered(self, registry):
        assert len(registry.works()) == 5

    def test_family_counts_include_empty_families(self, registry):
        counts = registry.family_counts()
        assert set(counts) == {"naskh", "wujuh", "amthal", "qisas", "fawasil"}
        assert counts["naskh"] == 0

    def test_record_citing_an_unregistered_edition_is_refused(self, registry):
        with pytest.raises(RegistryError, match="not registered"):
            registry.adapter_for("naskh", "not.registered", NASKH_WORK)

    def test_adapter_for_an_unregistered_work_is_refused(self, registry):
        with pytest.raises(RegistryError, match="work .* is not registered"):
            registry.adapter_for("naskh", registry.editions()[0].edition_id, "nope")

    def test_replacing_an_edition_with_a_different_checksum_is_refused(self, registry):
        original = registry.editions()[0]
        # Give the registered edition a checksum to protect.
        registry.register_edition(
            Edition(
                edition_id=original.edition_id,
                title=original.title,
                author=original.author,
                source_sha256="a" * 64,
            )
        )
        with pytest.raises(RegistryError, match="cannot be replaced"):
            registry.register_edition(
                Edition(
                    edition_id=original.edition_id,
                    title=original.title,
                    author=original.author,
                    source_sha256="b" * 64,
                )
            )

    def test_re_registering_the_same_edition_is_allowed(self, registry):
        original = registry.editions()[0]
        registry.register_edition(original)
        assert len(registry.editions()) == 1


class TestIngestion:
    def test_ingest_produces_records_with_citations(
        self, source_file: Path, edition: Edition
    ):
        ingestor = ClassicalIngestor()
        result = ingestor.ingest("naskh", source_file, edition, NASKH_WORK)
        assert result.records_added == 2
        assert result.ok
        for record in result.records:
            assert record.citations
            assert record.citations[0].locator

    def test_ingest_records_the_source_checksum(
        self, source_file: Path, edition: Edition
    ):
        ingestor = ClassicalIngestor()
        result = ingestor.ingest("naskh", source_file, edition, NASKH_WORK)
        assert result.source_sha256 == file_sha256(source_file)

    def test_ingest_writes_a_corpus_that_round_trips(
        self, source_file: Path, edition: Edition, tmp_path: Path
    ):
        ingestor = ClassicalIngestor()
        out = tmp_path / "corpus.json"
        ingestor.ingest(
            "naskh", source_file, edition, NASKH_WORK, write_to=out
        )
        assert out.exists()

        reloaded = ClassicalIngestor()
        count = reloaded.load_corpus(out)
        assert count == 2
        report = reloaded.registry.validate()
        assert report.ok
        assert reloaded.registry.family_counts()["naskh"] == 2

    def test_ingest_refuses_an_unregistered_work(
        self, source_file: Path, edition: Edition
    ):
        ingestor = ClassicalIngestor()
        with pytest.raises(RegistryError, match="work .* is not registered"):
            ingestor.ingest("naskh", source_file, edition, "nope")

    def test_missing_source_file_is_an_error(self, edition: Edition, tmp_path: Path):
        ingestor = ClassicalIngestor()
        with pytest.raises(IngestionError, match="not found"):
            ingestor.ingest(
                "naskh", tmp_path / "absent.json", edition, NASKH_WORK
            )

    def test_invalid_json_is_an_error(self, edition: Edition, tmp_path: Path):
        bad = tmp_path / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        ingestor = ClassicalIngestor()
        with pytest.raises(IngestionError, match="not valid JSON"):
            ingestor.ingest("naskh", bad, edition, NASKH_WORK)

    def test_a_failing_file_is_not_written(
        self, edition: Edition, tmp_path: Path
    ):
        # A row with no school cannot be adapted, so the load must abort and
        # leave nothing behind.
        bad = tmp_path / "bad.json"
        bad.write_text(
            json.dumps(
                [{"mansukh_verse": "2:240", "nasikh_verse": "2:234",
                  "naskh_type": "sarih"}]
            ),
            encoding="utf-8",
        )
        out = tmp_path / "corpus.json"
        ingestor = ClassicalIngestor()
        with pytest.raises(IngestionError):
            ingestor.ingest("naskh", bad, edition, NASKH_WORK, write_to=out)
        assert not out.exists()

    def test_a_changed_source_file_is_refused(
        self, source_file: Path, edition: Edition
    ):
        ingestor = ClassicalIngestor()
        ingestor.ingest("naskh", source_file, edition, NASKH_WORK)
        # Change the file after the edition was registered.
        source_file.write_text("[]", encoding="utf-8")
        with pytest.raises(IngestionError, match="has changed"):
            ingestor.ingest("naskh", source_file, edition, NASKH_WORK)


class TestReadRows:
    def test_reads_a_bare_list(self, tmp_path: Path):
        path = tmp_path / "rows.json"
        path.write_text(json.dumps([{"a": 1}]), encoding="utf-8")
        assert read_rows(path) == [{"a": 1}]

    def test_reads_an_object_with_rows(self, tmp_path: Path):
        path = tmp_path / "rows.json"
        path.write_text(json.dumps({"rows": [{"a": 1}]}), encoding="utf-8")
        assert read_rows(path) == [{"a": 1}]

    def test_object_without_rows_is_an_error(self, tmp_path: Path):
        path = tmp_path / "rows.json"
        path.write_text(json.dumps({"nope": []}), encoding="utf-8")
        with pytest.raises(IngestionError, match="no 'rows' key"):
            read_rows(path)

    def test_non_object_row_is_an_error(self, tmp_path: Path):
        path = tmp_path / "rows.json"
        path.write_text(json.dumps([1, 2]), encoding="utf-8")
        with pytest.raises(IngestionError, match="is not an object"):
            read_rows(path)
