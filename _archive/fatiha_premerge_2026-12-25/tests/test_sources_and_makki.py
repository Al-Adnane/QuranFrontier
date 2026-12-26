"""The connector registry, and Makkī's al-Īḍāḥ parsed into naskh rows.

Both were added after reviewing an external package: it asserted a 2:240 determination that
our structured layer had no row for, while our own store held Makkī's discussion of 2:240 as
unparsed prose. These tests pin the parse and the registry.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import naskh_makki as NM
from research.cqrf.core import sources as S


# ---- Makkī ---------------------------------------------------------------
def test_affirming_statement_takes_the_abrogating_verse():
    row = NM.parse_statement("2:240", "وهي منسوخة بقوله تعالى: ﴿والذين يتوفون منكم﴾ [البقرة: 234]")
    assert row and row["stance"] == "affirms"
    assert row["abrogatingVerse"] == "2:234"


def test_muhkam_statement_is_a_denial_not_silence():
    row = NM.parse_statement("2:62", "أكثرُ العلماء على أنها محكمةٌ")
    assert row and row["stance"] == "denies"
    assert row["abrogatingVerse"] is None


def test_statement_reporting_then_correcting_is_marked():
    row = NM.parse_statement(
        "2:62", "وروى علي بن أبي طلحة عن ابن عباس أنه قال: هي منسوخة، والصواب أن تكون محكمة")
    assert row["stance"] == "affirms_then_corrects"
    assert row["attributedTo"]


def test_a_statement_without_abrogation_language_yields_nothing():
    assert NM.parse_statement("2:60", "فيها بيان نعمة الله على بني إسرائيل") is None


def test_the_store_has_rows_and_covers_2_240():
    doc = NM.build(write=False)
    assert doc["rows"] > 300
    keys = {r["verseKey"] for r in doc["data"]}
    assert "2:240" in keys, "2:240 is the verse the external package flagged"


# ---- connector registry --------------------------------------------------
def test_health_lists_every_local_store_with_a_status():
    h = S.health()
    assert set(h["local"]) == set(S.LOCAL)
    for name, v in h["local"].items():
        assert v["status"] in ("present", "empty", "absent"), name


def test_a_populated_nested_store_is_not_reported_empty():
    """A single-level glob reported three populated stores as empty."""
    h = S.health()
    assert h["local"]["tafsir_app_spans"]["status"] == "present"
    assert h["local"]["tafsir_app_spans"]["files"] > 100


def test_unavailable_connectors_carry_the_reason():
    h = S.health()
    qf = h["network"]["quran-foundation"]
    assert qf["status"] == "no credentials"
    assert "register" in qf
    assert "403" in h["network"]["mcp.quran.ai"]["status"]


def test_by_layer_finds_every_source_for_a_layer():
    n = S.by_layer("naskh")
    assert "naskh_makki" in n["local"]
    assert "classical_families" in n["local"]
    assert n["network"], "at least one network source for naskh"
