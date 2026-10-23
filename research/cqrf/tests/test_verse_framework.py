"""The final verse framework: order of authority, and what Level 4 may not contain."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import verse_framework as VF

DATA = Path(__file__).resolve().parents[1] / "data"
SPANS = Path(__file__).resolve().parents[2] / "science" / "ops" / "artifacts" / "output"


def _rec():
    d = json.loads((DATA / "surah_002_1_286_cqrf.json").read_text(encoding="utf-8"))
    return next(r for r in d["records"] if r["verseKey"] == "2:2")


def test_order_is_fixed_and_tradition_comes_before_mathematics():
    """Ansari: 'Show Level 4 AFTER classical tafsir... this reinforces the hierarchy.'"""
    v = VF.build_verse("2:2", record=_rec())
    assert v["order"] == ("1_text", "2_tradition", "3_disciplines", "4_evidence",
                          "5_mathematics")
    keys = [k for k in v if k[0].isdigit()]
    assert keys == ["1_text", "2_tradition", "3_disciplines", "4_evidence", "5_mathematics"]
    # hadith are dalil, not tafsir: they follow the tradition, not lead it
    assert keys.index("4_evidence") < keys.index("5_mathematics")


def test_level4_is_auxiliary_and_labels_itself_so():
    v = VF.build_verse("2:2", record=_rec())
    h = v["5_mathematics"]["header"]
    assert "AUXILIARY" in h
    assert "no interpretive authority" in h


def test_verses_do_not_carry_meaningless_magnitudes():
    """The excluded quantities are the ones that made earlier views invert the hierarchy."""
    v = VF.build_verse("2:2", record=_rec())
    ex = v["5_mathematics"]["excludedFromVerseView"]
    for k in ("normSquared", "deckKernelSize", "chsh", "ijazAny"):
        assert k in ex, k
    # and they must not appear as values anywhere in the Level-4 block
    flat = json.dumps(v["5_mathematics"])
    assert "normSquared" in flat          # named as excluded ...
    assert "4938083" not in flat          # ... but no such value is presented


def test_tradition_is_carried_verbatim_not_counted():
    p = SPANS / "tafsir_spans_002.json.gz"
    if not p.exists():
        pytest.skip("span store absent")
    import gzip
    spans = json.loads(gzip.open(p, "rt").read())["spans"]
    v = VF.build_verse("2:2", record=_rec(), spans=spans)
    works = v["2_tradition"]["works"]
    assert len(works) >= 6, works
    # the text is present, not a count
    assert all(w.get("text") for w in works), "verbatim text must be carried"
    assert sum(w.get("chars") or 0 for w in works) > 40000


def test_silent_disciplines_are_not_reported_as_tradition_silence():
    v = VF.build_verse("2:2", record=_rec())
    assert "never that the tradition is silent" in v["3_disciplines"]["silentIsNotAbsence"]


def test_qiraat_absence_is_not_agreement():
    v = VF.build_verse("2:2", record=_rec())
    assert "NOT 'agrees'" in v["2_tradition"]["qiraat"]["status"]
