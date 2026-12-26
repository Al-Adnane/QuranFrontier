"""The classical maps, the Ansari review ledger, Arabic-first output, and the store manifest."""
import json
from pathlib import Path

import pytest

from research.cqrf.core import arabic, frameworks
from research.cqrf.core.model import DISCIPLINES
from research.cqrf.core.store_paths import TAFSIR_DB

DATA = Path(__file__).resolve().parents[1] / "data"


# ---- al-Itqān and al-Burhān, read from the editions ------------------------------------
def test_itqan_has_all_eighty_anwa_with_locators():
    c = frameworks.catalogue()
    assert c["itqanFound"] == 80 and c["itqanMissing"] == []
    assert all(n["volume"] and n["page"] for n in c["itqan"])
    assert c["itqan"][0]["titleAr"].endswith("معرفة المكي والمدني")


def test_burhan_has_all_forty_seven():
    c = frameworks.catalogue()
    assert c["burhanFound"] == 47 and c["burhanMissing"] == []


def test_every_nawʿ_has_a_status_and_none_is_unmapped():
    c = frameworks.catalogue()
    assert "unmapped" not in c["itqanStatus"]
    assert c["itqanStatus"].get("not_indexable", 0) >= 1, "some anwāʿ are practices, not data"


def test_compound_ordinals():
    assert frameworks.ordinals("النوع السابع والأربعون: في ناسخه") == [47]
    assert frameworks.ordinals("النوع الثاني والثالث والرابع والخامس والسادس والسابع "
                               "والعشرون: …") == [22, 23, 24, 25, 26, 27]
    assert frameworks.ordinals("النوع الثاث عشر: …") == [13]          # the edition's typo


# ---- the Ansari review ledger -------------------------------------------------------------
def _ledger():
    claims = json.loads((DATA / "ansari_claims.json").read_text("utf-8"))
    review = json.loads((DATA / "ansari_review.json").read_text("utf-8"))["reviews"]
    return claims, review


def test_every_claim_was_asked_three_times():
    claims, review = _ledger()
    for c in claims["claims"]:
        ok = [s for s in review[c["id"]]["samples"] if s["verdict"] != "error"]
        assert len(ok) >= 3, c["id"]


def test_every_non_correct_verdict_has_a_recorded_decision():
    """A reviewer's 'incorrect' or 'partly' must end in an adopted correction or an
    adjudication against named evidence — never in silence."""
    claims, review = _ledger()
    for c in claims["claims"]:
        if review[c["id"]]["verdict"] != "correct":
            assert c.get("action"), c["id"]


def test_framing_finding_is_recorded():
    claims, _ = _ledger()
    assert "contrarian" in claims["protocol"]
    probe = json.loads((DATA / "ansari_framing_probe.json").read_text("utf-8"))
    assert all(a.startswith("6204") for a in probe["neutral_basri"])


# ---- Arabic first -------------------------------------------------------------------------
def test_every_discipline_has_an_arabic_name():
    assert all(d.get("nameAr") for d in DISCIPLINES)
    assert arabic.label("nasikh") == "الناسخ والمنسوخ"


@pytest.mark.skipif(not TAFSIR_DB.is_file(), reason="store absent")
def test_arabic_page_is_rtl_and_carries_the_disclaimer():
    from research.cqrf.core import layers, render_ar
    page = render_ar.render_html(layers.verse(6, 36, include_text=False))
    assert 'dir="rtl"' in page and 'lang="ar"' in page
    assert arabic.DISCLAIMER_AR[:20] in page
    assert "الوقف اللازم" in page                      # the printed muṣḥaf's mark at يسمعون


# ---- the pipeline states both orders ------------------------------------------------------
def test_pipeline_separates_analysis_from_authority():
    from research.cqrf.agent import pipeline
    assert pipeline.AUTHORITY_ORDER[0][0] == "quran_by_quran"
    assert pipeline.STAGES[0] == "1_linguistic"      # analysis begins with the words


# ---- store manifest -----------------------------------------------------------------------
def test_store_manifest_names_how_to_obtain_every_store():
    """Every store says how to obtain it and carries a digest of what it should contain.

    `present` was removed from the schema: presence is a property of the machine, not of the
    record, and storing it let the manifest claim `present: true` for a file that was gone.
    `store_manifest --verify` computes it instead.
    """
    m = json.loads((DATA / "STORES.json").read_text("utf-8"))
    ids = {s["id"] for s in m["stores"]}
    assert {"tafsircenter_db", "tafsir_app", "tafsir_app_json"} <= ids
    for s in m["stores"]:
        assert s["obtain"] and s["digest"] and s["fileCount"], s["id"]
        assert "present" not in s, s["id"]


# ---- the waqf layer is described one way everywhere ----------------------------------------
def test_waqf_layer_is_described_consistently():
    """The tiers come from al-Sarrāj's monograph and the marks from the printed muṣḥaf.
    No document or module may still call the tiers unheld, and the figures they quote
    must be the snapshot's."""
    snap = json.loads((DATA / "waqf_tiers_snapshot.json").read_text("utf-8"))
    n = f"{snap['resolved']:,}"
    root = DATA.parent
    itqan = {x["n"]: x for x in frameworks.catalogue()["itqan"]}
    assert "waqf_tiers" in itqan[28]["by"] and n in itqan[28]["by"]
    for doc in ("STATE_OF_THE_ART.md", "FRAMEWORKS.md"):
        text = (root / doc).read_text("utf-8")
        assert n in text, doc
        assert "four tiers are still unheld" not in text, doc
        assert "the one layer that remains underivable." not in text.replace("\n", " ") \
            or "search failure" in text, doc
    assert "remain unheld (core/waqf.py)" not in (root / "core" / "waqf_marks.py").read_text("utf-8")
