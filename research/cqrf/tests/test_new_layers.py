"""The four layers closed 2026-10-23: fawāṣil, tawjīh, mutashābih lafẓī, uṣūlī signals."""
import pytest

from research.cqrf.core import fawasil, mutashabih, tawjih, usul_signals

pytestmark = pytest.mark.skipif(not fawasil.DB.is_file(), reason="tafsircenter store absent")


# ---- fawāṣil / ʿadd al-āy (al-Dānī, al-Bayān) ---------------------------------------
def test_every_surah_has_six_school_totals_and_kufi_equals_the_corpus():
    s = fawasil.coverage()
    assert s["allSchoolsStated"] == 114
    assert s["kufiEqualsCorpus"] == 114


def test_school_grand_totals_match_the_classical_figures():
    """Kūfī 6,236 and Baṣrī 6,204 are the figures every ʿadd work gives."""
    t = fawasil.coverage()["schoolGrandTotals"]
    assert t["kufi"] == 6236
    assert t["basri"] == 6204


def test_unreconciled_surahs_are_exactly_those_with_reported_khilaf():
    s = fawasil.coverage()
    assert s["unreconciled"] == s["unreconciledWithKhilafReported"]
    assert s["totalsReconcile"] >= 109


def test_al_fatiha_basmala_dispute():
    r = fawasil.surah(1)
    assert r["statedTotals"] == {k: 7 for k in fawasil.SCHOOLS}
    basmala = r["disputed"][0]
    assert set(basmala["countedBy"]) == {"makki", "kufi"}


def test_number_inheritance():
    """'مئة وعشر … وتسع' is 110 then 109, not 119."""
    assert fawasil.surah(10)["statedTotals"]["kufi"] == 109
    assert fawasil.surah(10)["statedTotals"]["shami"] == 110
    assert fawasil.surah(9)["statedTotals"]["basri"] == 130


# ---- tawjīh ---------------------------------------------------------------------------
def test_tawjih_for_malik_maalik():
    r = tawjih.for_verse(1, 4)
    assert r["status"] == "tawjih_present"
    assert "المُلْك" in r["notes"][0]["tawjih"]


def test_tawjih_never_claims_coverage_it_lacks():
    c = tawjih.coverage()
    assert c["wordPositionsWithNote"] == 1815
    assert c["variantVersesWithoutTawjih"] > 0


# ---- mutashābih lafẓī -----------------------------------------------------------------
def test_textbook_pair_2_49_and_7_141():
    pair = next(p for p in mutashabih.for_verse(2, 49)["pairs"] if p["b"] == "7:141")
    types = {d["type"] for d in pair["differences"]}
    assert {"sigha", "ibdal"} <= types          # نجيناكم/أنجيناكم · يذبحون/يقتلون
    assert pair["explanation"] is None


def test_verbatim_repeats_are_grouped():
    g = mutashabih.for_verse(55, 13)["repeatedIn"]
    assert len(g) == 31


# ---- uṣūlī form signals -----------------------------------------------------------------
def test_usul_signals_read_forms_not_verdicts():
    sig = usul_signals.for_verse(2, 43)["signals"]
    assert sum(1 for x in sig if x["signal"] == "amr") == 3   # أقيموا · آتوا · اركعوا
    assert all(x["verdict"] is None for x in sig)


def test_usul_prohibition_and_formula():
    assert any(x["signal"] == "nahy" for x in usul_signals.for_verse(2, 188)["signals"])
    assert any(x.get("formula") == "كتب عليكم" for x in usul_signals.for_verse(2, 183)["signals"])


# ---- naskh audit ------------------------------------------------------------------------
from research.cqrf.core import naskh_audit  # noqa: E402


@pytest.mark.skipif(not naskh_audit.CORPUS.is_file(), reason="classical corpus absent")
def test_the_no_naskh_chapter_is_not_counted_as_naskh():
    """Record 11:111→12:111 was read from 'وعدد آياتها (111)' in the chapter listing the
    sūrahs with NO naskh. It must grade as contradicted, never as evidence."""
    a = naskh_audit.audit()
    first = next(g for g in a["graded"] if g["mansukh"] == "11:111")
    assert first["grade"] == "contradicted"
    assert a["supported"] == a["byGrade"]["confirmed"] < a["records"]


def test_measured_naskh_counts_verses_once_across_works():
    """A verse counts once if either work supplies a determination.

    This assertion used to read `confirmed + makkiIdahVerses` — adding rows to spans, two
    different units, and double-counting the verses both works discuss. Makkī's rows are
    now parsed (core/naskh_makki.py), so the figure is the union of verse keys.
    """
    from research.cqrf.core import discipline_map as dm
    s = dm.measured_state()
    d = s["detail"]["naskh"]
    counted = s["evidence"]["naskh"]
    assert counted > d["ibnHazmByGrade"]["confirmed"], "Makki must add verses"
    assert counted <= d["ibnHazmByGrade"]["confirmed"] + d["makkiIdahVerses"], \
        "the union can never exceed the sum"


# ---- waqf marks of the printed muṣḥaf -------------------------------------------------
from research.cqrf.core import waqf_marks  # noqa: E402


@pytest.mark.skipif(not waqf_marks.VERSES.is_file(), reason="verse corpus absent")
def test_waqf_marks_match_the_printed_sources_examples():
    """The examples the printed sources give for each mark must come out of the text."""
    import unicodedata

    def nfc(x):  # the corpus orders shadda and kasra differently from typed text
        return unicodedata.normalize("NFC", x)

    def at(s, a):
        return [(nfc(m["afterWord"]), m["id"]) for m in waqf_marks.marks(s, a)]
    assert (nfc("يَسْمَعُونَ"), "lazim") in at(6, 36)       # al-Jarmī, Muʿjam ʿUlūm al-Qurʾān
    assert (nfc("قَوْلُهُمْ"), "lazim") in at(36, 76)
    assert (nfc("طَيِّبِينَ"), "mamnu") in at(16, 32)
    assert at(2, 2) == [(nfc("رَيْبَ"), "muanaqa"), (nfc("فِيهِ"), "muanaqa")]


def test_lazim_is_an_obligatory_stop_not_a_preference():
    """ansari.chat glossed م as 'continuation is preferable'; the printed sources say
    الوقف اللازم. The sources are followed."""
    assert waqf_marks.MARKS["ۘ"]["ar"] == "الوقف اللازم"
