"""Shared fixtures for the classical families tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from data.quran.corpus_extraction.classical.ingestion import ClassicalIngestor
from data.quran.corpus_extraction.classical.registry import ClassicalRegistry
from data.quran.corpus_extraction.classical.schema import Edition


@pytest.fixture
def edition() -> Edition:
    """A registered edition with a checksum and a URL."""
    return Edition(
        edition_id="test.edition.naskh.1",
        title="al-Nasikh wa-l-Mansukh",
        author="Ibn Hazm",
        url="https://example.org/editions/naskh-1",
        text_origin="typeset",
        rights="public domain",
    )


@pytest.fixture
def registry(edition: Edition) -> ClassicalRegistry:
    """A registry with the target works and one edition registered."""
    reg = ClassicalRegistry()
    reg.register_target_works()
    reg.register_edition(edition)
    return reg


@pytest.fixture
def naskh_rows() -> list:
    """Two schools' determinations of the same abrogation relation."""
    return [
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
    ]


@pytest.fixture
def source_file(tmp_path: Path, naskh_rows: list) -> Path:
    """A naskh source file on disk."""
    path = tmp_path / "naskh.json"
    path.write_text(json.dumps(naskh_rows, ensure_ascii=False), encoding="utf-8")
    return path
