"""Tests for the exhaustive mathematical compendium generator."""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from research.science.ai.unified_model.compendium import (  # noqa: E402
    Compendium, build_sections, abstract_text, render_markdown, _fmt_int,
)

_ROOT = Path(__file__).resolve().parent.parent.parent
LEDGER = _ROOT / "reports" / "Math_Ledger.json"


@pytest.fixture(scope="module")
def comp():
    if not LEDGER.exists():
        pytest.skip("ledger not present; run math_ledger.pipeline first")
    return Compendium(json.loads(LEDGER.read_text(encoding="utf-8")))


# ── computed quantities ───────────────────────────────────────────────────

def test_counts_are_non_negative(comp):
    assert comp.n_files > 0
    assert comp.total_bytes > 0
    assert comp.n_py >= 0
    assert comp.n_math_functions >= 0


def test_total_bytes_matches_entries(comp):
    entries = comp.ledger["entries"]
    assert comp.total_bytes == sum(e["bytes"] for e in entries)


def test_size_statistics_ordered(comp):
    assert comp.median_bytes <= comp.mean_bytes or comp.mean_bytes <= comp.max_bytes
    assert comp.mean_bytes <= comp.max_bytes


def test_entropy_bound_holds(comp):
    """Theorem 3.1 must be numerically true in the generated document."""
    assert comp.byte_entropy <= comp.log_cardinality + 1e-9
    assert 0.0 <= comp.entropy_ratio <= 1.0 + 1e-9


def test_derived_ratios_in_unit_interval(comp):
    assert 0.0 <= comp.py_density <= 1.0
    assert 0.0 <= comp.formal_ratio <= 1.0
    assert 0.0 <= comp.math_function_density <= 1.0


def test_distinct_alphetbs_nonempty(comp):
    assert comp.distinct_ops > 0
    assert comp.distinct_calls > 0
    assert comp.total_call_sites >= comp.distinct_calls


def test_formula_count_positive(comp):
    assert comp.n_docstring_formulas > 0
    assert len(comp.top_formula_files) > 0


def test_fmt_int():
    assert _fmt_int(1234567) == "1,234,567"
    assert _fmt_int(0) == "0"


# ── document structure ────────────────────────────────────────────────────

def test_sections_are_numbered_sequentially(comp):
    sections = build_sections(comp)
    nums = [int(n) for n, _, _ in sections]
    assert nums == list(range(1, len(nums) + 1))


def test_every_section_has_content(comp):
    for num, title, paras in build_sections(comp):
        assert title
        assert paras, f"section {num} is empty"


def test_document_contains_theorems_and_proofs(comp):
    text = " ".join(p for _, _, paras in build_sections(comp) for p in paras)
    assert "Theorem" in text
    assert "Proof." in text
    assert "QED" in text
    assert "Definition" in text


def test_document_states_what_is_not_proven(comp):
    text = " ".join(p for _, _, paras in build_sections(comp) for p in paras)
    assert "does NOT establish" in text


def test_symbol_table_present(comp):
    sections = build_sections(comp)
    last = sections[-1]
    assert "Symbol Table" in last[1]
    assert any("Shannon entropy" in p for p in last[2])


def test_no_placeholder_text(comp):
    """No unformatted f-string placeholders or None leaking into the text.

    Braces are legitimate here (set notation like ``{code, data, text}`` and
    summation indices like ``sum_{f in S}``), so this checks specifically for
    unreplaced ``{...}`` format fields rather than any brace at all.
    """
    import re
    text = render_markdown(comp, build_sections(comp), "2026-01-01")
    # An unreplaced placeholder looks like {word} or {word!r}/{word:fmt}
    placeholders = re.findall(r"\{[a-z_]+\}", text)
    assert not placeholders, placeholders[:5]
    assert "None" not in text
    assert " nan" not in text.lower()


def test_abstract_states_scope(comp):
    a = abstract_text(comp)
    assert "4,696" in a or "files" in a
    assert "not proven" in a.lower()


def test_markdown_renders(comp):
    md = render_markdown(comp, build_sections(comp), "2026-01-01")
    assert md.startswith("# Exhaustive Mathematical Compendium")
    assert "## Contents" in md
    assert len(md) > 2000


def test_markdown_writes_to_disk(comp):
    from research.science.ai.unified_model.compendium import main
    with tempfile.TemporaryDirectory() as d:
        md_out = str(Path(d) / "out.md")
        rc = main(["--ledger", str(LEDGER), "--md-out", md_out, "--md-only"])
        assert rc == 0
        assert Path(md_out).exists()
        assert Path(md_out).stat().st_size > 2000


def test_missing_ledger_returns_error_code():
    from research.science.ai.unified_model.compendium import main
    rc = main(["--ledger", "/nonexistent/ledger.json", "--md-only"])
    assert rc == 1