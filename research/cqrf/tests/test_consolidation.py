"""Consolidation layer: catalogue classification, drift check, safe --fix, CLI surface.

The catalogue is deterministic given a data directory, so the tests run on a temporary
fixture (monkeypatched module paths) and never touch the real corpus.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.tools import catalogue as C
from research.cqrf.tools import cqrf_cli as CLI


@pytest.fixture()
def tree(tmp_path, monkeypatch):
    data = tmp_path / "research" / "cqrf" / "data"
    data.mkdir(parents=True)
    (data / "chapters.json").write_text(json.dumps(
        {"chapters": {"1": {"versesCount": 7}, "2": {"versesCount": 286}}}), "utf-8")
    (data / "STORES.json").write_text("{}", "utf-8")
    (data / "surah_001_1_7_cqrf.json").write_text("{}", "utf-8")
    (data / "problem_PNP.json").write_text("{}", "utf-8")
    (data / "rh_evidence_2026-12-26.json").write_text("{\"x\":1}", "utf-8")
    (data / "mystery.bin").write_bytes(b"123")
    (data / "cache").mkdir()
    (data / "cache" / "ignored.txt").write_text("skip me", "utf-8")
    monkeypatch.setattr(C, "ROOT", tmp_path)
    monkeypatch.setattr(C, "DATA", data)
    monkeypatch.setattr(C, "CATALOG_MD", data / "CATALOG.md")
    monkeypatch.setattr(C, "CATALOG_JSON", data / "CATALOG.json")
    monkeypatch.setattr(C, "STRAY", {"rh_evidence_2026-12-26.json": ("archive/rh.json", "one-off")})
    return data


def test_scan_classifies_and_hashes(tree):
    doc = C.scan()
    assert doc["schemaVersion"] == C.SCHEMA_VERSION and len(doc["digest"]) == 64
    kinds = {e["path"]: e["kind"] for k in ("inputs", "receipts", "stray", "unclassified")
             for e in doc[k]}
    assert kinds["STORES.json"] == "input" and kinds["chapters.json"] == "input"
    assert kinds["surah_001_1_7_cqrf.json"] == "receipt"
    assert kinds["problem_PNP.json"] == "receipt"
    assert kinds["rh_evidence_2026-12-26.json"] == "stray"
    assert kinds["mystery.bin"] == "unclassified"
    assert not any("cache" in p for p in kinds), "cache/ must be excluded"
    for k in ("inputs", "receipts", "stray", "unclassified"):
        for e in doc[k]:
            assert len(e["sha256"]) == 64 and e["bytes"] >= 0
    # sūra 2 is expected (chapters.json) and absent
    assert [m["path"] for m in doc["missing"]] == ["surah_002_1_286_cqrf.json"]


def test_check_reports_and_fix_moves_only_strays(tree):
    C.write()
    r = C.check()
    assert r["ok"] is False
    assert any("stray" in i for i in r["issues"])
    assert any("unclassified" in i for i in r["issues"])
    assert any("missing receipt" in i for i in r["issues"])
    out = C.fix()
    assert out["actions"] == [{"file": "rh_evidence_2026-12-26.json", "movedTo": "archive/rh.json"}]
    assert (tree.parents[2] / "archive" / "rh.json").is_file()
    assert not (tree / "rh_evidence_2026-12-26.json").exists()
    # --fix does not delete unclassified files and does not rebuild missing receipts
    assert (tree / "mystery.bin").is_file()
    assert any("missing receipt" in i for i in out["remaining"])
    # resolving the rest makes the check ok
    (tree / "mystery.bin").unlink()
    (tree / "surah_002_1_286_cqrf.json").write_text("{}", "utf-8")
    C.write()
    assert C.check()["ok"] is True


def test_catalogue_markdown_lists_every_class(tree):
    doc = C.write()
    md = C.CATALOG_MD.read_text("utf-8")
    assert "CQRF Data Catalogue" in md and doc["digest"] in md
    for heading in ("## Inputs", "## Receipts", "## Stray", "## Unclassified",
                    "## Missing expected receipts"):
        assert heading in md
    assert "rh_evidence_2026-12-26.json" in md and "mystery.bin" in md


def test_check_returns_not_ok_when_catalogue_absent(tree):
    r = C.check()
    assert r["ok"] is False and "CATALOG.json missing" in r["issues"][0]


def test_cli_catalog_and_coverage_are_wired():
    assert CLI.main(["catalog"]) == 0
    assert CLI.main(["coverage"]) == 0
    assert CLI.main(["rebuild", "2", "1", "286"]) == 2   # refused without --force
    with pytest.raises(SystemExit):
        CLI.main(["agent"])                                # required arguments missing
