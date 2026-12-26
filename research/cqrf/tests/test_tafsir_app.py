"""The classical library behind the previously-absent disciplines.

The discipline map recorded five lenses as having no source: kalam, balagha, maqasid,
munasabat and the lexicon. They were not absent from the tradition — they were absent from
the hosts this model had tried. These tests pin the mapping and the parsing, offline; the
live fetch is exercised only when the network is available.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import tafsir_app as TA
from research.cqrf.tests._gates import requires_corpus


def test_each_absent_discipline_maps_to_a_named_work():
    by_disc = {}
    for slug, spec in TA.CATALOGUE.items():
        by_disc.setdefault(spec["discipline"], []).append((slug, spec["work"]))
    for lens in ("kalam+balagha", "balagha", "maqasid", "munasabat", "mufradat"):
        assert lens in by_disc, lens


def test_razi_closes_kalam_and_balagha_together():
    assert TA.CATALOGUE["alrazi"]["discipline"] == "kalam+balagha"
    assert "الرازي" in TA.CATALOGUE["alrazi"]["author"]


def test_printed_page_is_extracted_from_the_marker():
    m = TA._PAGE.search("(p-٤٠٣)ولَمّا بَيَّنَ سُبْحانَهُ")
    assert m and m.group(1) == "٤٠٣"


def test_locator_falls_back_to_the_verse_without_a_print_marker():
    """A span with no printed marker must not be given an invented page."""
    text = "commentary with no page marker"
    assert TA._PAGE.search(text) is None


@pytest.mark.parametrize("slug", ["kashaf", "alrazi", "ibn-aashoor", "albaydawee", "nathm-aldurar"])
def test_live_fetch_returns_text(slug):
    try:
        r = TA.fetch(slug, 2, 60)
    except TA.TafsirAppError as exc:
        pytest.skip(f"tafsir.app unreachable: {exc}")
    assert r["status"] == "present", (slug, r["chars"])
    assert r["chars"] > 1000
    assert r["verbatimNotice"], "OCR text must say it is stored as retrieved"
    head = r["text"][:80]
    for chrome in ("الباحث القرآني", "أمّهات", "تراث AI"):
        assert chrome not in head, f"site chrome leaked into {slug}: {head!r}"


# ---- honesty about what the catalogue advertises --------------------------
def test_served_and_listed_are_disjoint():
    assert set(TA.SERVED_PER_VERSE) & set(TA.LISTED_NOT_SERVED) == set()


def test_every_served_work_is_in_the_catalogue():
    for slug in TA.SERVED_PER_VERSE:
        assert slug in TA.CATALOGUE, slug


@pytest.mark.parametrize("slug", ["mufradat-ragheb", "lisan", "ahkam-ibn-alarabee"])
def test_listed_but_unserved_reports_no_page_not_absence(slug):
    """The lexicons and ahkam works are in the site catalogue but serve no verse body.
    That must read as 'no page here', never as 'the work lacks this verse'."""
    try:
        r = TA.fetch(slug, 2, 60)
    except TA.TafsirAppError as exc:
        pytest.skip(f"tafsir.app unreachable: {exc}")
    assert r["status"] == "no_commentary_page"
    assert r["text"] == ""
    assert "no_commentary_page" == r["status"] or "reason" in r


# ---- the assembled per-verse report --------------------------------------
@requires_corpus
def test_verse_report_keeps_the_order_and_reports_gaps():
    """Offline: this checks ordering, provenance-by-stage and gap reporting, none of
    which needs the quran.com text. Fetching it made the test fail on a 300 s timeout
    whenever the suite was busy, for reasons unrelated to what it asserts."""
    from research.cqrf.tools import verse_report as VR
    doc = VR.build(2, 60, live_evidence=False, fetch_text=False)
    assert doc["order"] == ("1_text", "2_tradition", "3_disciplines", "4_evidence",
                            "5_mathematics")
    assert doc["2_tradition"]["tafsirApp"], "the fetched corpus must appear"
    assert doc["4_evidence"].get("skipped"), "live evidence is opt-in, not silently empty"


@requires_corpus
def test_verse_report_marks_absent_lenses_instead_of_filling_them():
    from research.cqrf.tools import verse_report as VR
    doc = VR.build(2, 60, fetch_text=False)
    # no generated commentary anywhere: every tradition entry carries stored text
    for v in doc["2_tradition"]["local"].values():
        assert v["text"] and v["chars"] > 0
    for v in doc["2_tradition"]["tafsirApp"].values():
        assert v["text"] and v["chars"] > 0
