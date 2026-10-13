"""The multi-dimensional rendering: every dimension, with measured coverage."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import dimensions as dm

DATA = Path(__file__).resolve().parents[1] / "data"


def test_dimensions_are_declared_with_a_kind_and_a_source():
    for d, s in dm.DIMENSIONS.items():
        assert s["kind"] in ("measure", "categorical", "ordinal", "boolean", "set", "absent"), d
        assert s["source"], d


def test_absent_dimensions_are_named_not_zero_filled():
    """A zero would read as 'measured, and nothing there' — a different, unsupported claim."""
    absent = [d for d, s in dm.DIMENSIONS.items() if s["kind"] == "absent"]
    assert len(absent) >= 5
    assert "hadith" in absent and "naskh" in absent
    cov = dm.coverage({"1:1": {}})
    for d in absent:
        assert cov["perDimension"][d]["kind"] == "absent"
        assert cov["perDimension"][d]["covered"] == 0
        assert cov["perDimension"][d]["reason"]          # a reason, not a blank


def test_ijaz_is_blocked_by_design_not_by_absence_of_effort():
    """The 'science in the Qur'an' move is a forbidden key, and the dimension says so."""
    assert "forbidden key" in dm.DIMENSIONS["ijaz"]["source"]


def test_shipped_matrix_covers_the_whole_corpus():
    p = DATA / "dimension_matrix.json"
    if not p.exists():
        pytest.skip("run `python3 -m cqrf.tools.render_dimensions` first")
    d = json.loads(p.read_text(encoding="utf-8"))
    cov = d["coverage"]
    assert cov["verses"] == 6236
    # the dimensions with no retrieval requirement must be complete
    for dim in ("letters", "roots", "revelation_place", "revelation_order"):
        assert cov["perDimension"][dim]["share"] == 1.0, dim
    # qira'at is 247, not the 11 an earlier pass reported
    assert cov["perDimension"]["qiraat_divergence"]["covered"] == 247
    assert "247" in d["correction"]
    # citation degrees must come from ALL edges, not a 50-edge sample
    assert cov["perDimension"]["citations_in"]["covered"] > 1000
    assert cov["perDimension"]["citations_out"]["covered"] > 500


def test_structure_discriminates_and_claims_no_significance():
    p = DATA / "dimension_matrix.json"
    if not p.exists():
        pytest.skip("run `python3 -m cqrf.tools.render_dimensions` first")
    s = json.loads(p.read_text(encoding="utf-8"))["structure"]
    assert s["discriminates"] is True
    assert s["distinctRichnessValues"] > 1
    assert "not a null-tested statistic" in s["note"] or "no significance" in s["note"]
