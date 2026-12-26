"""Tafsir coverage must be measured, and word counts must state their rule.

Two failures this suite exists to prevent, both of which happened in this project:

  1. recording a source as absent because a *search* failed ("al-Dānī is not on Turath" —
     he was, as book 5542), and the mirror of it, claiming coverage without counting;
  2. reporting a word count that was really a token count including ۞ and the waqf marks
     (32 pieces), or a "corrected" count that merged a real word (من) into its neighbour.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import surface as S
from research.cqrf.core import tafsir_direct as TD

TEXT_2_60 = (
    "۞ وَإِذِ ٱسْتَسْقَىٰ مُوسَىٰ لِقَوْمِهِۦ فَقُلْنَا ٱضْرِب بِّعَصَاكَ ٱلْحَجَرَ ۖ فَٱنفَجَرَتْ مِنْهُ "
    "ٱثْنَتَا عَشْرَةَ عَيْنًا ۖ قَدْ عَلِمَ كُلُّ أُنَاسٍ مَّشْرَبَهُمْ ۖ كُلُوا۟ وَٱشْرَبُوا۟ "
    "مِن رِّزْقِ ٱللَّهِ وَلَا تَعْثَوْا۟ فِى ٱلْأَرْضِ مُفْسِدِينَ")


# ---- numbering ------------------------------------------------------------
def test_marks_are_not_words():
    n = S.number_basis(TEXT_2_60)
    assert len(TEXT_2_60.split()) == 32          # raw split counts ۞ and three ۖ
    assert n["tokens"] == 28
    assert "۞" in n["excludedMarks"]


def test_men_is_a_word_here():
    """'من' in إِنَّهَا-مِن رِّزْقِ is a word: sīlat hāʾ al-ḍamīr needs a following vowel."""
    n = S.number_basis(TEXT_2_60)
    assert n["words"] == n["tokens"] == 28
    assert S.ATTACHED_TOKENS == set()


def test_letters_match_the_pinned_convention():
    assert S.number_basis(TEXT_2_60)["lettersSigma28"] == 120


# ---- coverage -------------------------------------------------------------
def test_all_five_local_works_cover_every_verse():
    """Not a sample: the whole corpus, because 'we have the tafsir' was asserted before."""
    import sqlite3
    from research.cqrf.core.tafsir_direct import DB
    if not DB.exists():
        pytest.skip("tafsir database absent")
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        for key, spec in TD.LOCAL_WORKS.items():
            n = con.execute(f"SELECT COUNT(*) FROM {spec['table']} "
                            f"WHERE LENGTH(COALESCE(tafsir,''))>0").fetchone()[0]
            assert n == 6236, (key, n)
    finally:
        con.close()


def test_qurtubi_is_present_for_2_60_with_page_markers():
    if not TD.DB.exists():
        pytest.skip("tafsir database absent")
    q = TD.qurancom_edition(90, 2, 60)
    assert q["status"] == "present"
    assert "القرطبي" in q["author"]
    assert TD.page_segments(q["text"]), "printed pagination must be recoverable"


def test_masail_are_split_and_page_anchored():
    if not TD.DB.exists():
        pytest.skip("tafsir database absent")
    q = TD.qurancom_edition(90, 2, 60)["text"]
    ms = TD.masail(q)
    assert [m["n"] for m in ms] == list(range(1, 9))     # "فيه ثماني مسائل"
    assert all(m["page"] for m in ms)


def test_unlocated_text_is_not_given_a_page():
    """Text before the first page marker is 'before' that page, never 'on' it."""
    hits = TD.find("نص قبل العلامة [ ص: 393 ] نص بعدها", "قبل")
    assert hits[0]["page"] == 393 and hits[0]["side"] == "before"


def test_resource_ids_name_the_right_work():
    """Id 93 was mislabelled as Ibn ʿĀshūr; the resource list says al-Wasit (Tantawi)."""
    assert "طنطاوي" in TD.QURANCOM_EDITIONS[93]["author"]
    assert "القرطبي" in TD.QURANCOM_EDITIONS[90]["author"]
