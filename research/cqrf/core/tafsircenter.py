"""The tafsircenter database: the per-word sciences we were missing.

The wide scan found one source that closes four gaps at once. `tafsircenter/tafsir-mcp-data`
(CC BY 4.0, Tafsir Center for Quranic Studies) is a 214 MB SQLite with, per word
(77,432 words across 6,236 āyāt):

    word_content_irab   iʿrāb, vocalised, per word
    word_content_sarf   ṣarf — gender, number, definiteness, root class, derivational form
    word_content_rasm   the ʿUthmānī rasm of the word
    qeraat_info         qirāʾāt divergence per word, with وَصل/وقف context

and per āyah:

    ayah_content_tajweed   tajwīd observation
    ayah_content_nozool    asbāb al-nuzūl where it exists (201 āyāt)

Against our recorded state before this: iʿrāb `applicable` on every verse, ṣarf
`declared_only`, tajwīd `declared_only`, qirāʾāt 247/6,236. Those were **retrieval gaps**,
and the earlier framing — that these disciplines were `not_retrievable` — was wrong.

Licence: CC BY 4.0. Attribution to the Tafsir Center for Quranic Studies is required, and
is carried in every record's provenance. Queries use parameter binding only.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB = Path(__file__).resolve().parents[3] / "data" / "external" / "quran_tafsircenter.db"

ATTRIBUTION = ("Tafsir Center for Quranic Studies — tafsircenter/tafsir-mcp-data, CC BY 4.0")


def available() -> bool:
    return DB.exists()


def _conn() -> sqlite3.Connection:
    if not DB.exists():
        raise FileNotFoundError(f"tafsircenter database absent at {DB}")
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


# --------------------------------------------------------------------------
def word_sciences(surah: int, ayah: int) -> Dict[str, Any]:
    """iʿrāb, ṣarf, rasm and qirāʾāt for every word of one āyah."""
    con = _conn()
    try:
        irab = {r[0]: r[1] for r in con.execute(
            "SELECT wordNo, irabMushakkal FROM word_content_irab "
            "WHERE surahNo = ? AND ayahNo = ?", (surah, ayah))}
        sarf = {r[0]: r[1] for r in con.execute(
            "SELECT wordNo, sarf FROM word_content_sarf "
            "WHERE surahNo = ? AND ayahNo = ?", (surah, ayah))}
        rasm = {r[0]: r[1] for r in con.execute(
            "SELECT wordNo, rasm FROM word_content_rasm "
            "WHERE surahNo = ? AND ayahNo = ? ORDER BY wordNo", (surah, ayah))}
        qeraat = [{"wordNo": r[0], "content": r[1], "note": r[2]} for r in con.execute(
            "SELECT wordNo, content, note FROM qeraat_info "
            "WHERE surahNo = ? AND ayahNo = ? ORDER BY wordNo", (surah, ayah))]
    finally:
        con.close()

    # The content is `@reader/reading` pairs BEFORE the `---{عند الوصل}---` marker, then
    # waṣl context AFTER it. A substring test for "لا خلاف" spanned both sections and so
    # reported word 4 of 2:9 as agreeing when it diverges (Warsh: تثليث مد البدل). Parse
    # the structure instead of searching the string.
    def split_sections(content: str):
        text = str(content or "")
        head, sep, tail = text.partition("---{عند الوصل}---")
        return head, (tail if sep else "")

    def divergence_pairs(content: str):
        head, _ = split_sections(content)
        out = []
        for chunk in head.split("@"):
            chunk = chunk.strip()
            if "/" in chunk:
                rd, _, reading = chunk.partition("/")
                if rd.strip() and "لا خلاف" not in rd:
                    out.append((rd.strip(), reading.strip()))
        return out

    divergent = []
    checked = []
    for q in qeraat:
        pairs = divergence_pairs(q.get("content"))
        if pairs:
            q["pairs"] = pairs
            divergent.append(q)
        if q.get("content"):
            checked.append(q)
    return {
        "surah": surah, "ayah": ayah,
        "words": sorted(set(irab) | set(sarf) | set(rasm)),
        "irab": irab, "sarf": sarf, "rasm": rasm,
        "qiraat": qeraat,
        "qiraatDivergentWords": [q["wordNo"] for q in divergent],
        "qiraatSummary": {"checked": len(checked), "divergent": len(divergent),
                          "readersDiverging": sorted({rd for q in divergent
                                                      for rd, _r in q.get("pairs") or []}),
                          "agreesWhereChecked": len(checked) - len(divergent),
                          "note": "a word with 'لا خلاف' is CHECKED and agrees — different "
                                  "from a word with no row, which is unverified"},
        "attribution": ATTRIBUTION,
    }


def ayah_sciences(surah: int, ayah: int) -> Dict[str, Any]:
    """tajwīd and asbāb for one āyah, each returned only where it exists."""
    con = _conn()
    try:
        tw = con.execute("SELECT tajweed FROM ayah_content_tajweed "
                         "WHERE surahNo = ? AND ayahNo = ?", (surah, ayah)).fetchone()
        nz = con.execute("SELECT nozoolInfo FROM ayah_content_nozool "
                         "WHERE surahNo = ? AND ayahNo = ?", (surah, ayah)).fetchone()
    finally:
        con.close()
    return {
        "tajweed": tw[0] if tw and tw[0] else None,
        "asbab": nz[0] if nz and nz[0] else None,
        "asbabPresent": bool(nz and nz[0]),
        "attribution": ATTRIBUTION,
    }


def coverage() -> Dict[str, Any]:
    """Rows per table — the measured scope of the source."""
    con = _conn()
    try:
        out = {}
        for t in ("word_content_irab", "word_content_sarf", "word_content_rasm",
                  "qeraat_info", "ayah_content_tajweed", "ayah_content_nozool"):
            out[t] = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    finally:
        con.close()
    return {"tables": out, "attribution": ATTRIBUTION,
            "licence": "CC BY 4.0 — attribution required"}
