"""The merged verse record: one call, every layer.

`discipline_map.measured_state()` answers "does this layer have evidence anywhere?".
This file pins the different question: "does the per-verse record actually carry it?" —
and that a thin layer is reported as thin rather than hidden behind a tick.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import layers as L
from research.cqrf.tests._gates import requires_corpus

pytestmark = requires_corpus      # every test here assembles a verse from the corpus DB


def test_record_carries_all_three_sections_in_order():
    v = L.verse(2, 60, include_text=False)
    assert v["order"] == ["1_text", "2_tradition", "3_disciplines"]
    assert set(v) >= {"1_text", "2_tradition", "3_disciplines"}


def test_tradition_includes_asbab_and_the_json_works():
    v = L.verse(2, 60, include_text=False)
    tr = v["2_tradition"]
    assert "asbab" in tr
    assert "tafsirAppJson" in tr
    assert tr["local"], "the five local works must be present"


def test_disciplines_include_the_cited_families_and_waqf_tiers():
    d = L.verse(2, 60, include_text=False)["3_disciplines"]
    cs = d["citedSciences"]
    for fam in ("naskh", "wujuh", "amthal", "qisas", "waqfTiers"):
        assert fam in cs
    assert cs["waqfTiers"]["count"] >= 1, "2:60 has labelled pauses in the monograph"
    assert d["waqfMarks"]["marks"], "2:60 is a mu'anaqa example per the printed sources"


def test_waqf_tier_rows_keep_their_locator():
    tiers = L.verse(1, 1, include_text=False)["3_disciplines"]["citedSciences"]["waqfTiers"]
    assert tiers["count"] >= 1
    row = tiers["tiers"][0]
    assert row["tier"] and row["locator"].startswith("منازل القرآن")


def test_coverage_matrix_separates_units():
    c = L.coverage()
    a = c["aspects"]
    assert a["tafsir"]["verses"] == 6236
    # fawasil is counted per surah, lexicons per root: neither may masquerade as per-verse
    assert a["fawasil"]["unit"] == "surah"
    assert a["lexicons"]["unit"] == "root"


def test_coverage_matrix_names_the_thin_layers():
    a = L.coverage()["aspects"]
    assert a["amthal"]["verses"] < 50
    assert a["qisas"]["verses"] < 50
    assert "thin layer" in L.coverage()["note"]
