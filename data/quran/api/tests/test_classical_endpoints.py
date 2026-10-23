"""Tests for the classical families API endpoints."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from data.quran.api import classical_router
from data.quran.corpus_extraction.classical.ingestion import ClassicalIngestor
from data.quran.corpus_extraction.classical.schema import Edition

NASKH_WORK = "naskh.umm_al_barahin"


@pytest.fixture
def corpus_file(tmp_path: Path) -> Path:
    """A small ingested corpus, on disk."""
    source = tmp_path / "naskh.json"
    source.write_text(
        json.dumps(
            [
                {
                    "determinations": [
                        {
                            "school": "hanafi",
                            "mansukh_verse": "2:240",
                            "nasikh_verse": "2:234",
                            "naskh_type": "sarih",
                            "locator": "vol. 1, p. 30",
                        },
                        {
                            "school": "maliki",
                            "mansukh_verse": "2:240",
                            "nasikh_verse": "2:234",
                            "naskh_type": "sarih",
                            "stance": "rejects",
                            "locator": "vol. 1, p. 31",
                        },
                    ]
                }
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    ingestor = ClassicalIngestor()
    out = tmp_path / "corpus.json"
    ingestor.ingest(
        "naskh",
        source,
        Edition(
            edition_id="ed.naskh.1",
            title="al-Nasikh wa-l-Mansukh",
            author="Ibn Hazm",
            url="https://example.org/naskh",
            text_origin="typeset",
        ),
        NASKH_WORK,
        write_to=out,
    )
    return out


@pytest.fixture
def client(corpus_file: Path, monkeypatch) -> TestClient:
    monkeypatch.setenv("CLASSICAL_CORPUS_PATH", str(corpus_file))
    app = FastAPI()
    app.include_router(classical_router.router, prefix="/api/v1")
    return TestClient(app)


class TestFamilies:
    def test_lists_all_five_families(self, client: TestClient):
        response = client.get("/api/v1/classical/families")
        assert response.status_code == 200
        families = response.json()["families"]
        assert [f["family"] for f in families] == [
            "naskh", "wujuh", "amthal", "qisas", "fawasil"
        ]

    def test_reports_record_counts(self, client: TestClient):
        families = client.get("/api/v1/classical/families").json()["families"]
        counts = {f["family"]: f["record_count"] for f in families}
        assert counts["naskh"] == 2
        assert counts["fawasil"] == 0

    def test_each_family_has_a_description(self, client: TestClient):
        families = client.get("/api/v1/classical/families").json()["families"]
        assert all(f["description"] for f in families)


class TestWorks:
    def test_lists_the_target_works(self, client: TestClient):
        response = client.get("/api/v1/classical/works")
        assert response.status_code == 200
        assert response.json()["total"] == 5

    def test_filters_by_family(self, client: TestClient):
        response = client.get("/api/v1/classical/works?family=fawasil")
        works = response.json()["works"]
        assert all(w["family"] == "fawasil" for w in works)

    def test_rejects_an_unknown_family(self, client: TestClient):
        response = client.get("/api/v1/classical/works?family=tafsir")
        assert response.status_code == 400


class TestEditions:
    def test_lists_registered_editions(self, client: TestClient):
        response = client.get("/api/v1/classical/editions")
        assert response.status_code == 200
        editions = response.json()["editions"]
        assert len(editions) == 1
        assert editions[0]["edition_id"] == "ed.naskh.1"

    def test_exposes_the_checksum(self, client: TestClient):
        editions = client.get("/api/v1/classical/editions").json()["editions"]
        assert editions[0]["source_sha256"]


class TestRecords:
    def test_lists_records_with_citations(self, client: TestClient):
        response = client.get("/api/v1/classical/records")
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 2
        for record in body["records"]:
            assert record["citations"], "every record must carry a citation"
            assert record["citation_status"] == "located"

    def test_keeps_school_disagreement_visible(self, client: TestClient):
        records = client.get("/api/v1/classical/records").json()["records"]
        schools = {r["payload"]["school"] for r in records}
        assert schools == {"hanafi", "maliki"}

        by_school = {r["payload"]["school"]: r["payload"] for r in records}
        assert by_school["hanafi"]["is_naskh"] is True
        assert by_school["maliki"]["is_naskh"] is False

    def test_each_record_has_its_own_locator(self, client: TestClient):
        records = client.get("/api/v1/classical/records").json()["records"]
        locators = {r["citations"][0]["locator"] for r in records}
        assert locators == {"vol. 1, p. 30", "vol. 1, p. 31"}

    def test_filters_by_family(self, client: TestClient):
        response = client.get("/api/v1/classical/records?family=naskh")
        assert response.json()["total"] == 2
        response = client.get("/api/v1/classical/records?family=fawasil")
        assert response.json()["total"] == 0

    def test_filters_by_verse(self, client: TestClient):
        response = client.get("/api/v1/classical/records?family=naskh&verse_key=2:240")
        assert response.json()["total"] == 2
        response = client.get("/api/v1/classical/records?family=naskh&verse_key=2:241")
        assert response.json()["total"] == 0

    def test_paginates(self, client: TestClient):
        first = client.get("/api/v1/classical/records?limit=1&offset=0").json()
        assert first["total"] == 2
        assert len(first["records"]) == 1
        second = client.get("/api/v1/classical/records?limit=1&offset=1").json()
        assert len(second["records"]) == 1
        assert first["records"][0]["record_id"] != second["records"][0]["record_id"]

    def test_rejects_an_unknown_family(self, client: TestClient):
        assert client.get("/api/v1/classical/records?family=bogus").status_code == 400

    def test_gets_one_record(self, client: TestClient):
        records = client.get("/api/v1/classical/records").json()["records"]
        record_id = records[0]["record_id"]
        response = client.get(f"/api/v1/classical/records/{record_id}")
        assert response.status_code == 200
        assert response.json()["record_id"] == record_id

    def test_missing_record_is_404(self, client: TestClient):
        assert client.get("/api/v1/classical/records/nope").status_code == 404


class TestValidate:
    def test_reports_ok(self, client: TestClient):
        response = client.get("/api/v1/classical/validate")
        assert response.status_code == 200
        body = response.json()
        assert body["ok"] is True
        assert body["records_checked"] == 2
        assert body["error_count"] == 0

    def test_reports_school_disagreement_as_info(self, client: TestClient):
        body = client.get("/api/v1/classical/validate").json()
        codes = [f["code"] for f in body["findings"]]
        assert "naskh.schools_disagree" in codes
        assert body["ok"] is True

    def test_restricts_to_one_family(self, client: TestClient):
        body = client.get("/api/v1/classical/validate?family=naskh").json()
        assert body["families_checked"] == ["naskh"]

    def test_rejects_an_unknown_family(self, client: TestClient):
        assert client.get("/api/v1/classical/validate?family=bogus").status_code == 400


class TestNoCorpusConfigured:
    def test_serves_an_empty_corpus(self, monkeypatch):
        monkeypatch.delenv("CLASSICAL_CORPUS_PATH", raising=False)
        app = FastAPI()
        app.include_router(classical_router.router, prefix="/api/v1")
        client = TestClient(app)
        response = client.get("/api/v1/classical/records")
        assert response.status_code == 200
        assert response.json()["total"] == 0
