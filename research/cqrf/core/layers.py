"""One verse, every layer on disk, no network — the record the API, CLI and JSON-LD share.

`tools/verse_report.build` fetches the text and three quran.com editions live (≈20 s a
verse), which is right for a report and wrong for a service. This module assembles the same
order of authority from the local stores only:

    1 text          word_statistics.wordText, joined (Uthmānic, Ḥafṣ)
    2 tradition     the 5 local works + the tafsir.app store (per-verse and JSON works)
    3 disciplines   iʿrāb, meanings, qirāʾāt + tawjīh, fawāṣil, waqf positions,
                    mutashābih lafẓī, uṣūlī form signals, lexicon entries for the roots
    4 auxiliary     nothing interpretive; Level-4 concordance stays in its own endpoint

`include_text=False` returns locators and character counts instead of the commentary text,
so a caller can list what exists without moving 100 kB per verse.
"""
from __future__ import annotations

import json
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from research.cqrf.core import fawasil, mutashabih, tawjih, usul_signals, waqf, waqf_marks
from research.cqrf.core import surface as S
from research.cqrf.core import tafsir_app as TA
from research.cqrf.core import tafsir_direct as TD

DB = TD.DB
JSON_STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json"
JSON_WORKS = ("aljasas", "ahkam-ibn-alarabee", "eedah-naskh-mansukh")
DISCLAIMER = ("Auxiliary research index. NOT tafsir, NOT a religious authority; every text "
              "is a citation of its named work, and computed layers carry no verdict.")


def _con() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


def verse_exists(surah: int, ayah: int) -> bool:
    con = _con()
    try:
        return con.execute("SELECT 1 FROM surah_stats WHERE surahNo=? AND ayahCount>=?",
                           (surah, ayah)).fetchone() is not None and ayah >= 1
    finally:
        con.close()


def text(surah: int, ayah: int) -> Dict[str, Any]:
    con = _con()
    try:
        rows = con.execute("SELECT wordText, coalesce(root,'') FROM word_statistics "
                           "WHERE surahNo=? AND ayahNo=? ORDER BY wordNo", (surah, ayah)).fetchall()
    finally:
        con.close()
    t = " ".join(w for w, _ in rows)
    return {"textUthmani": t, "source": "quran_tafsircenter.db · word_statistics (Ḥafṣ)",
            "roots": [r for _, r in rows], "numbers": S.number_basis(t) if t else None}


def _clip(entry: Dict[str, Any], include_text: bool) -> Dict[str, Any]:
    if include_text:
        return entry
    return {k: v for k, v in entry.items() if k != "text"}


@lru_cache(maxsize=8)
def _json_surah(slug: str, surah: int) -> Dict[str, Any]:
    p = JSON_STORE / slug / f"{surah:03d}.json"
    return json.loads(p.read_text("utf-8")) if p.is_file() else {}


@lru_cache(maxsize=4)
def _lexicon(slug: str) -> Dict[str, Any]:
    p = JSON_STORE / "lexicons" / f"{slug}.json"
    return json.loads(p.read_text("utf-8")) if p.is_file() else {}


def tradition(surah: int, ayah: int, include_text: bool = True) -> Dict[str, Any]:
    local = {k: _clip({"author": v["author"], "chars": v["chars"], "text": v["text"]},
                      include_text)
             for k, v in TD.local_works(surah, ayah).items() if v["status"] == "present"}
    app = TA.from_store(surah, ayah)
    store = {k: _clip({"author": v.get("author"), "work": v.get("work"),
                       "discipline": v.get("discipline"), "chars": v.get("chars"),
                       "printedPage": v.get("printedPage"), "locator": v.get("locator"),
                       "text": v.get("text")}, include_text)
             for k, v in app["works"].items() if v["status"] == "present"}
    jw: Dict[str, Any] = {}
    for slug in JSON_WORKS:
        doc = _json_surah(slug, surah)
        span = (doc.get("spans") or {}).get(f"{surah}:{ayah}")
        if not doc:
            jw[slug] = {"status": "not_fetched"}
        elif span:
            jw[slug] = _clip({"status": "present", "author": doc.get("author"),
                              "work": doc.get("work"), "discipline": doc.get("discipline"),
                              **span}, include_text)
        else:
            jw[slug] = {"status": "absent", "author": doc.get("author"), "work": doc.get("work"),
                        "note": "the work does not comment on this verse"}
    return {"local": local, "tafsirApp": store, "tafsirAppJson": jw,
            "tafsirAppMissing": app["missing"]}


def lexicon_entries(roots: List[str], include_text: bool = False) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for slug in ("mufradat-ragheb", "maqayees", "lisan", "qamoos"):
        lex = _lexicon(slug)
        if not lex:
            out[slug] = {"status": "not_fetched"}
            continue
        ents = {}
        for r in dict.fromkeys(x for x in roots if x):
            e = lex["entries"].get(r)
            if e is None:
                ents[r] = {"status": "not_fetched"}
            elif e.get("headword"):
                ents[r] = _clip({"headword": e["headword"], "matchedAs": e["matchedAs"],
                                 "chars": e["chars"], "locator": e["locator"],
                                 "text": e["text"]}, include_text)
            else:
                ents[r] = {"status": "absent", "tried": e.get("tried")}
        out[slug] = {"work": lex.get("work"), "author": lex.get("author"), "roots": ents}
    return out


def disciplines(surah: int, ayah: int, roots: List[str], include_text: bool = True) -> Dict[str, Any]:
    ws = S.word_sciences(surah, ayah)
    fs = fawasil.surah(surah)
    return {
        "irab": ws["irab"], "wordMeanings": ws["meanings"],
        "qiraatDiverging": ws["qiraatDiverging"],
        "tawjih": tawjih.for_verse(surah, ayah),
        "fawasil": {"verse": fawasil.build_verse(surah, ayah),
                    "surahCounting": {k: fs[k] for k in ("statedTotals", "checks")},
                    "disputedHere": [d for d in fs["disputed"] if d["ayah"] == ayah],
                    "source": fawasil.SOURCE["work"]},
        "waqf": waqf.pauses(surah, ayah),
        "waqfMarks": {"system": waqf_marks.SYSTEM, "marks": waqf_marks.marks(surah, ayah),
                      "sources": waqf_marks.SOURCES},
        "mutashabihLafzi": mutashabih.for_verse(surah, ayah),
        "usulFormSignals": usul_signals.for_verse(surah, ayah),
        "lexicons": lexicon_entries(roots, include_text=include_text),
    }


def verse(surah: int, ayah: int, *, include_text: bool = True) -> Optional[Dict[str, Any]]:
    if not verse_exists(surah, ayah):
        return None
    t = text(surah, ayah)
    return {
        "verseKey": f"{surah}:{ayah}",
        "disclaimer": DISCLAIMER,
        "order": ["1_text", "2_tradition", "3_disciplines"],
        "1_text": t,
        "2_tradition": tradition(surah, ayah, include_text),
        "3_disciplines": disciplines(surah, ayah, t["roots"], include_text),
    }
