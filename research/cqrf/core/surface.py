"""Compact tafsīr surface: the reference evidence for one verse, assembled and checked.

Why this exists. The repo has, measured 2026-10-22:

  * five complete tafsīr works, 6,236/6,236 verses each (tafsir_direct.LOCAL_WORKS);
  * al-Qurṭubī and al-Wasīṭ and others by quran.com REST, with the edition's own printed
    pagination inline, so a citation can be pointed at a page;
  * word sciences, iʿrāb, qirāʾāt and asbāb for every verse (quran_tafsircenter.db);
  * a verified hadith pipeline (ansari_live / hadith_ref) that refuses unverified numbers.

Assembling those by hand produced a wrong statement of fact in this project, in three
stages, each caught by checking rather than by rereading:

  1. a word count (28) was quoted from a database column without saying what it counted;
  2. the same prose counted ۞ and the waqf marks as words to reach 28 — the raw split of
     2:60 is 32 pieces;
  3. a fix then said "24 words after merging من and the section sign", which is doubly
     wrong: the section sign is already excluded, and من is a word here (sīlat hāʾ
     al-ḍamīr attaches only before a vowel; before a consonant the hāʾ is silent).

The verse has **28 tokens and 28 words** once muṣḥaf marks are excluded. So this module
never reports a count without naming the rule that produced it.
"""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List, Optional

from .tafsir_direct import DB, local_works, qurancom_edition

# Opening text, section signs, sajda markers and the small high/low marks. These are part
# of the muṣḥaf but are not words.
NON_WORD_MARKS = {"۞", "ۖ", "ۗ", "ۘ", "ۙ", "ۚ", "ۛ", "ۜ", "۝", "ۣ", "ۤ", "ﹰ", "ﹱ"}

# Tokens that quran.com splits off but that DO NOT stand alone in the printed rasm.
#
# Verified empty for 2:60 on purpose. The first version of this module merged "من" in
# إِنَّهَا ۖ مِن رِّزْقِ ٱللَّهِ into the preceding word, on the reasoning that it carries the
# hijāʾ sīla. That is wrong: sīlat hāʾ al-ḍamīr attaches before a vowel (فِيهِ ٱلْهُدَىٰ),
# and before a consonant the hāʾ is silent (فِيهِ مِن in 2:2), leaving مِن its own word.
# The rule below applies only where the join is certain.
ATTACHED_TOKENS: set = set()


def number_basis(text_uthmani: str) -> Dict[str, Any]:
    """Word/letter counts for a verse, with the convention named for each."""
    toks = text_uthmani.split()
    marks = [t for t in toks if t in NON_WORD_MARKS]
    lexical = [t for t in toks if t not in NON_WORD_MARKS]
    attached = [t for t in lexical if t in ATTACHED_TOKENS]
    words = [t for t in lexical if t not in ATTACHED_TOKENS]
    letters = 0
    try:
        from .normalizer import count_letters_sigma28
        letters = count_letters_sigma28(text_uthmani)
    except Exception:                                  # noqa: BLE001
        letters = None
    return {
        "lettersSigma28": letters,
        "tokens": len(lexical),
        "words": len(words),
        "excludedMarks": marks,
        "excludedAttached": attached,
        "convention": ("`tokens` = whitespace tokens minus opening/waqf marks: the raw split "
                       "of 2:60 is 32 pieces because ۞ and three ۖ are separate, and those "
                       "are muṣḥaf marks, not words. `words` additionally applies "
                       "ATTACHED_TOKENS, currently empty until a join can be shown to be "
                       "certain. Neither number is presented without its rule."),
    }


def word_sciences(surah: int, ayah: int, db: Any = DB) -> Dict[str, Any]:
    _absent = {"meanings": [], "irab": None, "qiraatDiverging": [], "qiraatWordsTotal": 0}
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    except Exception:
        return _absent
    try:
        q = "SELECT wordNo, meaning FROM word_content_meaning WHERE surahNo=? AND ayahNo=? ORDER BY wordNo"
        meanings = [{"wordNo": n, "meaning": m} for n, m in con.execute(q, (surah, ayah))]
        irab = con.execute(
            "SELECT irabAyah1 FROM ayah_content_irab WHERE surahNo=? AND ayahNo=?",
            (surah, ayah)).fetchone()
        qir = con.execute(
            "SELECT wordNo, content FROM qeraat_info WHERE surahNo=? AND ayahNo=? ORDER BY wordNo",
            (surah, ayah)).fetchall()
        diverging = []
        for n, content in qir:
            c = (content or "").split("---")
            head = c[0] if c else ""
            if "لا خلاف بين القراء" not in head:
                diverging.append({"wordNo": n, "raw": (content or "")[:600]})
        return {"meanings": meanings, "irab": irab[0] if irab else None,
                "qiraatDiverging": diverging,
                "qiraatWordsTotal": len(qir)}
    except Exception:
        return _absent
    finally:
        con.close()


def surface(surah: int, ayah: int, *, text_uthmani: str,
            qurancom_ids: Optional[List[int]] = None,
            with_meaning: bool = True, with_irab: bool = True) -> Dict[str, Any]:
    """Everything needed to write a tafsīr for one verse, from cited sources."""
    e = (text_uthmani or "").strip()
    out: Dict[str, Any] = {
        "surah": surah, "ayah": ayah,
        "textUthmani": e,
        "numbers": number_basis(e),
    }
    if with_meaning or with_irab:
        ws = word_sciences(surah, ayah)
        if with_meaning:
            out["wordMeanings"] = ws["meanings"]
        if with_irab:
            out["irab"] = ws["irab"]
        out["qiraat"] = {"divergingWords": ws["qiraatDiverging"],
                         "wordsTotal": ws["qiraatWordsTotal"]}
    out["tafsir"] = local_works(surah, ayah)
    remote = {}
    for rid in (qurancom_ids or []):
        try:
            remote[f"qurancom:{rid}"] = qurancom_edition(rid, surah, ayah)
        except Exception as exc:                       # noqa: BLE001
            remote[f"qurancom:{rid}"] = {"status": "failed", "error": str(exc)}
    if remote:
        out["tafsirRemote"] = remote
    present = [k for k, v in out["tafsir"].items() if v["status"] == "present"]
    out["tafsirCoverage"] = {
        "localPresent": present,
        "localAbsent": [k for k in out["tafsir"] if k not in present],
        "remote": {k: v.get("status") for k, v in (out.get("tafsirRemote") or {}).items()},
    }
    out["missing"] = []
    if len(present) < len(out["tafsir"]):
        out["missing"].append("a local tafsīr entry is absent for this verse")
    if not out.get("irab"):
        out["missing"].append("no iʿrāb entry")
    return out
