"""Tests for the mathematical-content extractor and document builder."""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from research.science.math_content.extract import (  # noqa: E402
    MathContent, DISCIPLINES, extract_math_content, _disciplines_for,
)
from research.science.math_content.build import build_markdown, _clean_eq  # noqa: E402


# ── extraction ────────────────────────────────────────────────────────────

def test_extract_framework_from_self_assignment():
    src = (
        "class M:\n"
        "    def __init__(self):\n"
        "        self.framework = 'Kuramoto Coupled Oscillator Model'\n"
    )
    mc = extract_math_content("m.py", src)
    assert mc.framework == "Kuramoto Coupled Oscillator Model"


def test_extract_structures():
    src = (
        "class M:\n"
        "    def get_mathematical_structures(self):\n"
        "        return [\n"
        "            'Simplicial complex K closed under faces',\n"
        "            'Chain groups C_n(K; Z_2)',\n"
        "        ]\n"
    )
    mc = extract_math_content("m.py", src)
    assert any("Simplicial complex" in s for s in mc.structures)
    assert any("Chain groups" in s for s in mc.structures)


def test_extract_rejects_constant_assignments_as_equations():
    src = 'SOURCE = "Quran 4:11-12"\nflag = True\n'
    mc = extract_math_content("m.py", src)
    assert mc.equations == []


def test_extract_real_equation():
    src = "# K_c = 2 / (pi * g(0)) where g is the frequency distribution\n"
    mc = extract_math_content("m.py", src)
    assert any("K_c" in lhs for lhs, _ in mc.equations)


def test_extract_invariants():
    src = "betti = 0\neuler_characteristic = 1\nspectral_gap = 2\n"
    mc = extract_math_content("m.py", src)
    assert "Betti numbers" in mc.invariants
    assert "Euler characteristic" in mc.invariants


def test_extract_disciplines():
    d = _disciplines_for("simplicial complex homology betti number sheaf")
    assert "topology" in d
    d2 = _disciplines_for("bayesian posterior prior entropy")
    assert "probability" in d2


def test_extract_syntax_error_is_safe():
    mc = extract_math_content("bad.py", "def (:\n")
    assert mc is not None
    assert mc.equations == []


def test_math_content_empty_predicate():
    assert MathContent(path="x.py").is_empty()


def test_discplines_vocabulary_is_populated():
    assert len(DISCIPLINES) >= 10
    assert all(isinstance(v, list) and v for v in DISCIPLINES.values())


def test_clean_eq_truncates():
    long = "x" + " y" * 200
    out = _clean_eq(long, limit=50)
    assert len(out) <= 53
    assert out.endswith("...")


# ── paper rendering ───────────────────────────────────────────────────────

@pytest.fixture
def paper_state():
    return {
        "n_python": 100, "n_models": 40, "n_frameworks": 12,
        "n_equations": 300, "by_disc": {"analysis": 10, "topology": 5},
        "members": {}, "top_eq": [("a.py", 7)],
        "invariants": [("Shannon entropy", 5)],
        "objects": [("graph", 3)], "structures": ["Chain groups C_n over Z_2"],
    }


def test_paper_has_all_conventions(paper_state):
    from research.science.math_content.paper import render_markdown
    md = render_markdown(paper_state)
    assert "## Abstract" in md
    assert "## Contents" in md
    assert "**Definition" in md
    assert "**Theorem" in md
    assert "**Proposition" in md
    assert "**Remark" in md
    assert "QED" in md
    assert "What Is NOT Proven" in md
    assert "## 22 Symbol Table" in md
    assert "## References" in md


def test_paper_has_numbered_equations(paper_state):
    from research.science.math_content.paper import render_markdown
    md = render_markdown(paper_state)
    for n in range(1, 21):
        assert f"[{n}]" in md, f"equation {n} missing"


def test_paper_has_tables(paper_state):
    from research.science.math_content.paper import render_markdown
    md = render_markdown(paper_state)
    assert "Table 3.1" in md
    assert "| Discipline | Models |" in md
    assert "| Pass | Core operation | Cost |" in md


def test_paper_has_not_proven_items(paper_state):
    from research.science.math_content.paper import render_markdown
    md = render_markdown(paper_state)
    # split on the section heading, not the earlier table-of-contents entry
    seg = md.split("## 21 What Is NOT Proven")[1]
    assert "1. " in seg and "2. " in seg and "7. " in seg
    assert "does NOT establish" in seg


def test_equation_strips_latex(paper_state):
    from research.science.math_content.paper import _eq
    e = _eq(1, r"\delta(m) = \{\, d \in \mathcal{D} \;:\; T_d \cap W(m) \neq \varnothing \,\}")
    assert "delta(m)" in e
    assert "\\" not in e
    assert "!=" in e


def test_real_structures_filter_noise():
    from research.science.math_content.paper import _real_structures
    data = {"structures": [
        ("Test that mathematical structures are defined", 99),
        ("Return the mathematical framework and its description", 90),
        ("Simplicial complex K closed under faces with chain groups C_n", 5),
    ]}
    out = _real_structures(data)
    assert len(out) == 1
    assert "Simplicial complex" in out[0]


# ── document builder ──────────────────────────────────────────────────────

@pytest.fixture
def sample_map():
    return {
        "n_models": 2,
        "n_equations": 3,
        "n_distinct_frameworks": 1,
        "frameworks": [("Kuramoto", 1)],
        "invariants": [("Shannon entropy", 2)],
        "objects": [("graph", 1)],
        "structures": [("Chain groups C_n", 1)],
        "by_discipline": {"analysis": 1, "topology": 1},
        "discipline_members": {
            "analysis": [{"framework": "Kuramoto", "path": "a.py",
                          "structures": [], "equations": [["K_c", "2/pi"]]}],
            "topology": [{"framework": "", "path": "b.py",
                          "structures": ["Chain groups C_n"],
                          "equations": [["chi", "V - E + F"]]}],
        },
        "equations": [],
        "models": [],
    }


def test_markdown_contains_sections(sample_map):
    md = build_markdown(sample_map)
    assert "The Mathematical Content" in md
    assert "## analysis" in md
    assert "## topology" in md
    assert "K_c = 2/pi" in md
    assert "Chain groups C_n" in md


def test_markdown_is_organised_by_discipline(sample_map):
    md = build_markdown(sample_map)
    # discipline headings, not folder headings
    assert "## analysis" in md and "## topology" in md
    assert "corpus/" not in md.split("## analysis")[0]


def test_markdown_reports_counts(sample_map):
    md = build_markdown(sample_map)
    assert "2 files" in md
    assert "3 equations" in md or "3 equations" in md.replace(",", "")


def test_markdown_empty_map_does_not_crash():
    md = build_markdown({"by_discipline": {}, "discipline_members": {},
                         "invariants": [], "n_models": 0,
                         "n_equations": 0, "n_distinct_frameworks": 0})
    assert isinstance(md, str)