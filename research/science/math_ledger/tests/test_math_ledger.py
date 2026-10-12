"""Tests for the exhaustive math-extraction ledger.

Covers all three extractors (python / data / text) and the aggregation +
markdown writers.  Uses small in-memory fixtures so the tests are fast and do
not depend on the large corpus.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from research.science.math_ledger.extract_python import (  # noqa: E402
    extract_python_file,
    _looks_like_formula,
    _strip_comment,
)
from research.science.math_ledger.extract_data import extract_data_file, byte_entropy  # noqa: E402
from research.science.math_ledger.extract_corpus import extract_text_file, _zipf_slope  # noqa: E402
from research.science.math_ledger.pipeline import (  # noqa: E402
    LedgerEntry,
    summarize,
    _md_entry,
    write_markdown,
    _file_list,
)


# ── python extractor ──────────────────────────────────────────────────────

def test_extract_python_basic():
    src = ("import math\n"
           "X = 3.5\n"
           "def f(x, y):\n"
           "    return x * y + math.sqrt(x)\n")
    rec = extract_python_file("t.py", src, len(src))
    assert rec.parse_error is None
    assert rec.numeric_constants == [
        {"name": "X", "value": 3.5, "lineno": 2}]
    assert "math" in rec.imports_math
    assert any(fn["name"] == "f" and fn["is_math"] for fn in rec.functions)
    assert rec.n_expressions >= 1


def test_extract_python_parses_syntax_error():
    rec = extract_python_file("bad.py", "def (:\n", 6)
    assert rec.parse_error is not None
    assert rec.parse_error.startswith("SyntaxError")


def test_formula_filter_rejects_string_assignment():
    assert _looks_like_formula('DEDUCTION = "deduction"') is False
    # a bare numeric constant is captured separately as numeric_constants,
    # so it is not treated as a formula line here
    assert _looks_like_formula('X = 0.025') is False
    assert _looks_like_formula('r = a * b / c') is True
    assert _looks_like_formula('y = f(x) * 2') is True


def test_formula_filter_accepts_unicode_math():
    assert _looks_like_formula(
        "P(X) = \u03a0_i P(X_i | Parents(X_i))") is True


def test_strip_comment_respects_strings():
    assert _strip_comment("x = 1  # note") == "x = 1"
    assert _strip_comment("color = '#fff'") == "color = '#fff'"


def test_extract_python_unicode_formula_found():
    src = ('"""\nP(R | E) \u221d P(E | R) \u00b7 P(R)\n"""\n'
           "def compute(self):\n    return 1\n")
    rec = extract_python_file("b.py", src, len(src))
    assert any("\u221d" in f for f in rec.docstring_formulas)


# ── data extractor ────────────────────────────────────────────────────────

def test_byte_entropy_bounds():
    assert byte_entropy(b"") == 0.0
    assert byte_entropy(b"\x00") == 0.0
    assert byte_entropy(b"abab") == pytest.approx(1.0)


def test_extract_json_structure():
    raw = json.dumps({"a": 1, "b": [1, 2, 3], "c": {"d": "x"}}).encode()
    rec = extract_data_file("x.json", raw)
    assert rec.kind == "json"
    assert rec.n_nodes > 0
    assert rec.max_depth >= 2
    assert rec.numeric_count == 4  # 1,1,2,3
    assert rec.numeric_min == 1 and rec.numeric_max == 3


def test_extract_json_invalid():
    rec = extract_data_file("x.json", b"{not json")
    assert rec.parse_error is not None


def test_extract_sqlite_header():
    rec = extract_data_file("x.db", b"SQLite format 3\x00" + b"\x00" * 32)
    assert rec.kind == "sqlite"
    assert rec.parse_error is None


# ── text extractor ────────────────────────────────────────────────────────

def test_extract_text_statistics():
    raw = b"the cat sat on the mat the cat ran away quickly"
    rec = extract_text_file("t.txt", raw)
    assert rec.kind == "text"
    assert rec.n_tokens == 11          # 11 words
    assert rec.vocab_size == 8         # 8 distinct
    assert 0 < rec.type_token_ratio <= 1
    assert rec.char_entropy_bits > 0


def test_zipf_slope_present_for_repetitive_text():
    from collections import Counter
    counts = Counter(["a"] * 50 + ["b"] * 25 + ["c"] * 10 + ["d"] * 5 +
                     ["e"] * 3 + ["f"] * 2 + ["g"] * 2 + ["h"] * 1)
    slope = _zipf_slope(counts)
    assert slope is not None and slope < 0


def test_extract_text_binary_detected():
    rec = extract_text_file("b.bin", b"\x00\x01\x02\x00" * 100)
    assert rec.kind == "binary"


# ── aggregation / markdown ────────────────────────────────────────────────

def _sample_entries():
    return [
        LedgerEntry(path="a.py", bytes=100, category="code", subkind="python",
                    record={"classes": ["C"], "functions": [
                        {"name": "f", "args": ["x"], "lineno": 1,
                         "n_statements": 2, "is_math": True,
                         "operators": ["mul"], "math_calls": ["sqrt"]}],
                        "imports_math": ["math"],
                        "docstring_formulas": ["x = 2 * y"],
                        "numeric_constants": [], "n_math_functions": 1,
                        "n_expressions": 3,
                        "operator_histogram": {"mul": 3},
                        "math_call_histogram": {"sqrt": 1}}),
        LedgerEntry(path="b.txt", bytes=50, category="text", subkind="text",
                    record={"kind": "text", "n_tokens": 10, "vocab_size": 5,
                            "type_token_ratio": 0.5, "char_entropy_bits": 4.0,
                            "token_entropy_bits": 2.0, "zipf_slope": -1.0,
                            "graph_nodes": 5, "graph_edges": 4,
                            "mean_degree": 1.6, "graph_density": 0.2,
                            "top_tokens": [["a", 5]]}),
        LedgerEntry(path="gone.py", bytes=0, category="gone",
                    subkind="missing", record={"os_error": "missing"}),
    ]


def test_summarize_counts():
    s = summarize(_sample_entries())
    assert s["n_files"] == 3
    assert s["n_gone"] == 1
    assert s["n_errors"] == 0
    assert s["n_math_functions"] == 1
    assert s["n_math_expressions"] == 3


def test_md_entry_renders_all_categories():
    for e in _sample_entries():
        lines = _md_entry(e)
        assert lines and lines[0].startswith("### `")
        assert len(lines) > 1


def test_write_markdown_creates_file():
    entries = _sample_entries()
    s = summarize(entries)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "M.md"
        write_markdown(entries, s, out, per_file=True)
        text = out.read_text(encoding="utf-8")
    assert "Math Ledger" in text
    assert "a.py" in text


def test_file_list_finds_repo_python():
    root = Path(__file__).resolve().parent.parent
    paths = _file_list(root, limit=50)
    assert len(paths) <= 50
    assert any(p.endswith(".py") for p in paths)