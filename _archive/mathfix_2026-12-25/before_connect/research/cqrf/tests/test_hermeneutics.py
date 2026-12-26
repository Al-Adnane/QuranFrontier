"""The tradition's hermeneutic registers — the layers of reading CQRF was missing.

Four things are enforced here, and the fourth is the one that matters most:
  1. the registers exist and are classified (consensus / contested / consigned);
  2. ta'wīl without cited evidence is refused;
  3. ishāra/lataif/haqaiq need a named exegete and may never displace zahir;
  4. the "seven batns" report is a BLOCKED construct, not a schema.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from research.cqrf.core import hermeneutics as h
from research.cqrf.core.guardrails import (
    EpistemologicalViolationError, assert_epistemologically_safe,
)

DATA = Path(__file__).resolve().parents[1] / "data"


def test_six_registers_are_classified():
    assert h.REGISTERS == ("zahir", "tawil", "ishara", "lataif", "haqaiq", "tafwid")
    assert h.ZAHIR in h.CONSENSUS
    assert h.CONTESTED == {h.ISHARA, h.LATAIF, h.HAQAIQ}
    assert h.TAFWID in h.CONSIGNED
    assert set(h.REGISTER_SPEC) == set(h.REGISTERS)


def test_tawil_requires_evidence():
    with pytest.raises(h.HermeneuticViolation):
        h.register_claim(h.TAWIL, claim="the verse means X")
    ok = h.register_claim(h.TAWIL, claim="the verse means X", evidence="Sibawayh 3/112")
    assert ok["register"] == "tawil"


def test_contested_registers_require_an_exegete():
    for reg in (h.ISHARA, h.LATAIF, h.HAQAIQ):
        with pytest.raises(h.HermeneuticViolation):
            h.register_claim(reg, claim="a hint")
        ok = h.register_claim(reg, claim="a hint", exegete="al-Qushayri")
        assert ok["subordinateToZahir"] is True


def test_subordinate_registers_may_not_displace_zahir():
    """The tradition's own constraint: a deeper reading that contradicts the apparent
    meaning is a different text, not a deeper reading of this one."""
    with pytest.raises(h.HermeneuticViolation):
        h.register_claim(h.ISHARA, claim="opposite of the plain sense",
                         exegete="al-Sulami", contradicts_apparent=True)


def test_unknown_register_refused():
    with pytest.raises(h.HermeneuticViolation):
        h.register_claim("batin", claim="x")


def test_seven_layers_report_is_blocked_not_modelled():
    """Ansari: al-Suyuti flagged the chains, Ibn Taymiyyah rejected the number."""
    rep = h.SEVEN_LAYERS_REPORT
    assert rep["status"] == "weak / inauthentic"
    assert "NOT modelled" in rep["consequence"]
    for bad in ({"sevenBatinLevels": 7}, {"seven_batin_levels": [1]},
                {"batin_levels": 3}, {"hidden_meaning_score": 0.4},
                {"esoteric_level": "deep"}, {"batn_count": 7},
                {"secret_batin_map": {}}):
        with pytest.raises(EpistemologicalViolationError):
            assert_epistemologically_safe(bad)
    # benign keys are untouched
    assert assert_epistemologically_safe({"showsTheWay": 1, "rahmaHeuristic": 2}) is True


def test_no_register_names_are_forbidden_by_accident():
    """The register FIELD must be serialisable: `hermeneuticRegister` and the register
    names are legitimate, and only the seven-layer CONSTRUCT is blocked."""
    assert assert_epistemologically_safe({"hermeneuticRegister": {"readingIn": "zahir"}}) is True


def test_shipped_records_declare_their_register():
    p = DATA / "surah_002_1_286_cqrf.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    for r in d["records"]:
        hr = r["level3_methodology"]["hermeneuticRegister"]
        assert hr["readingIn"] == "zahir"
        assert hr["registersCovered"] == ["zahir"]
        assert "blockedConstruct" in hr
        for c in r["level2_classicalScholarship"]["classicalTafsir"]:
            assert c["register"] == "zahir"


def test_coverage_reports_what_is_absent_rather_than_implying_breadth():
    cov = h.register_coverage([
        {"level2_classicalScholarship": {"registerClaims": [{"register": "zahir"}]}}])
    assert cov["registersPresent"] == ["zahir"]
    assert h.ISHARA in cov["registersAbsent"]
    assert "single register" in cov["note"]
