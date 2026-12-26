"""Conformance of the exported math-problem set to the FineEnvs/openai-math schema."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from research.cqrf.core import model as M
from research.cqrf.tools.export_math_problems import COLUMNS, SCHEMA_VERSION, build

JSONL = Path(__file__).resolve().parents[1] / "data" / "math_problems.jsonl"
NAME_RE = re.compile(r"^[a-z0-9-]+/[a-z0-9-]+$")


@pytest.fixture(scope="module")
def rows():
    if JSONL.exists():
        return [json.loads(line) for line in JSONL.read_text(encoding="utf-8").splitlines() if line]
    return build()


def test_columns_match_target_schema(rows):
    for r in rows:
        assert list(r.keys()) == COLUMNS, f"{r.get('name')}: {list(r.keys())}"
    assert COLUMNS == ["name", "instruction", "description", "keywords", "schema_version",
                       "config", "metadata", "files", "location"]


def test_names_follow_hf_convention(rows):
    for r in rows:
        assert NAME_RE.match(r["name"]), r["name"]
        assert r["location"] == "tasks/" + r["name"].split("/", 1)[-1]
    assert len({r["name"] for r in rows}) == len(rows), "names must be unique"


def test_instruction_is_an_unsolved_lean_theorem(rows):
    """The task format is Lean 4 with Mathlib, ending in `by sorry`."""
    for r in rows:
        assert r["instruction"].startswith("import Mathlib"), r["name"]
        assert "theorem " in r["instruction"], r["name"]
        assert "sorry" in r["instruction"], r["name"]


def test_verifier_and_environment_blocks(rows):
    for r in rows:
        c = r["config"]
        assert c["schema_version"] == r["schema_version"] == SCHEMA_VERSION
        v, e, a = c["verifier"], c["environment"], c["agent"]
        assert v["kind"] == "comparator" and v["environment_mode"] == "separate"
        assert v["network_mode"] == a["network_mode"] == "no-network"
        assert v["timeout_sec"] > 0 and e["cpus"] > 0 and e["memory_mb"] > 0
        assert c["difficulty"] in ("easy", "medium", "hard", "research")


def test_every_model_claim_has_a_problem(rows):
    """No proposition may be shipped without its problem row, and vice versa.

    The count is taken from the registry, never hardcoded, so adding a proposition
    cannot silently leave the export behind."""
    claim_slugs = {r["name"].split("/", 1)[-1] for r in rows if "model-proposition" in r["keywords"]}
    assert len(claim_slugs) == len(M.CLAIMS) >= 8
    checks = {r["metadata"]["pythonCheck"].split("::")[-1] for r in rows}
    for c in M.CLAIMS:
        assert c["checkedBy"] in checks, c["id"]


def test_lean_is_flagged_unvalidated(rows):
    """Honesty invariant: no row may claim its Lean was type-checked."""
    for r in rows:
        assert r["metadata"]["leanValidated"] is False
        assert "NOT type-checked" in r["metadata"]["note"]
        assert r["metadata"]["pythonCheck"].startswith("cqrf/tests/")
        assert r["metadata"]["datasetSha256"]
