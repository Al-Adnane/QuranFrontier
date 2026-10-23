"""Waqf: what the corpus can and cannot say about stopping.

Measured 2026-10-22 against `ayah_content_tajweed` (6,236 verses):

    1,356 verses carry some statement about stopping
    1,032 contain a parseable PAUSE POSITION   ("يقف القارئ على {سَمْعِهِمْ}")
       19 of those name a tier (حسن)
        5 prohibit the stop (لا يقف ... على {فَانْفَجَرَتْ})
    1,008 name no tier at all — 97.7%

So the two halves of this science are in very different condition:

  * **the pause position** is retrievable and quotable — the work names the word to
    stop on, and that word is the datum;
  * **the four-tier taxonomy** (تام، كافي، حسن، قبيح) is NOT derivable. Only nineteen
    statements in the whole corpus name a tier, and even those need checking against a
    dedicated waqf monograph, because "حسن" is also an ordinary adjective.

An earlier plan was to map the 1,356 verses onto the four tiers. That would have meant
inventing 97.7% of the labels. This module therefore records:

    position     the word to stop on, quoted
    polarity     stop / do-not-stop
    tier         the tier IF the source states one, else "unspecified"

and never infers a tier from the position. Ansari (2026-10-23, claim W1) notes that al-Dānī
sets out grammatical and semantic criteria by which a qualified reader determines the tier,
so a tier is not only transmitted. Applying those criteria is that reader's judgement, and
this index does not make it. It records a tier where a source states one.

The tiers now come from a monograph (corrected 2026-10-23; see `core/waqf_tiers.py`):
al-Sarrāj al-Iṣbahānī (d. 524), *Manāzil al-Qurʾān fī al-Wuqūf*, turath.io book 30187. Read
in full on 2026-10-24, it resolves **6,315 pauses at 3,739 verses**, each with its printed
page (`data/waqf_tiers_snapshot.json`). The work's tiers are تمام · تام · كاف · حسن · سنة,
which is the monograph's own taxonomy, not al-Dānī's. Al-Naḥḥās and al-Ushmūnī remain
unheld.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB = Path(__file__).resolve().parents[3] / "data" / "external" / "quran_tafsircenter.db"

#: A statement about stopping that names the word it applies to.
_PAUSE = re.compile(
    r"(?P<qualifier>لا|يجب|ينبغي|حسن|تام|كافي|قبيح|جائز)?\s*"
    r"(?:يقف|الوقف|الوقوف|يوقف)\b[^.{}\uFD3E\uFD3F]{0,40}?"
    r"[\{\uFD3F]\s*(?P<word>[^\}\uFD3E\uFD3F]{1,40})\s*[\}\uFD3F]"
)

TIERS = ("تام", "كافي", "حسن", "قبيح")


def _tier(qualifier: Optional[str], sentence: str) -> str:
    """The tier only where the source states one. No inference from position."""
    for t in TIERS:
        # the tier must appear as a qualifier on this statement, or explicitly as
        # "الوقف التام" / "وقف حسن" in the same sentence
        if qualifier == t or f"الوقف ال{t}" in sentence or f"وقف {t}" in sentence:
            return t
    return "unspecified"


def pauses(surah: int, ayah: int, db: Path = DB) -> List[Dict[str, Any]]:
    """Every pause statement the tajwīd entry makes for one verse."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        row = con.execute("SELECT tajweed FROM ayah_content_tajweed "
                          "WHERE surahNo=? AND ayahNo=?", (surah, ayah)).fetchone()
    finally:
        con.close()
    text = (row[0] if row else "") or ""
    out: List[Dict[str, Any]] = []
    for m in _PAUSE.finditer(text):
        word = re.sub(r"\s+", " ", m.group("word")).strip()
        if not word:
            continue
        q = (m.group("qualifier") or "").strip() or None
        out.append({
            "verse": f"{surah}:{ayah}",
            "position": word,
            "polarity": "do_not_stop" if q == "لا" else "stop",
            "tier": _tier(q, text[max(0, m.start() - 20): m.end() + 60]),
            "qualifierRaw": q,
            "wording": text[max(0, m.start() - 60): m.end() + 80].strip(),
            "source": "ayah_content_tajweed (tafsir-centre, CC BY 4.0)",
            "note": ("position and polarity are the source's. The tier is recorded only "
                     "where the source states one; 'unspecified' means the corpus does "
                     "not know, not that the stop is unclassified by the science."),
        })
    return out


def coverage(db: Path = DB, *, include_monograph: bool = False) -> Dict[str, Any]:
    """How much of the waqf science this corpus can actually support."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = list(con.execute("SELECT surahNo, ayahNo, tajweed FROM ayah_content_tajweed"))
    finally:
        con.close()
    verses_with_statement = 0
    statements = 0
    tiered = 0
    tiers: Dict[str, int] = {}
    for s, a, t in rows:
        t = t or ""
        if "يقف" in t or "الوقف" in t or "الوقوف" in t:
            verses_with_statement += 1
        for m in _PAUSE.finditer(t):
            statements += 1
            q = (m.group("qualifier") or "").strip() or None
            tier = _tier(q, t)
            tiers[tier] = tiers.get(tier, 0) + 1
            if tier != "unspecified":
                tiered += 1
    out = {
        "versesTotal": len(rows),
        "versesWithStopStatement": verses_with_statement,
        "pauseStatements": statements,
        "withTier": tiered,
        "tierCounts": tiers,
        "tierDerivable": False,
        "reason": ("97.7% of pause statements name no tier; mapping all verses onto the "
                   "four tiers would require inventing the labels."),
        "closer": "al-Naḥḥās, al-Qashʿ wa-l-Iʾtināf — or al-Ushmūnī, Manār al-Hudā",
    }
    if include_monograph:
        # Read the SNAPSHOT, not the search. `waqf_tiers.collect()` queries Turath and
        # returned 903, 347 and 6,315 distinct verses on three consecutive runs — the
        # same query, different subsets, because the search endpoint varies and its
        # `page` parameter does not paginate. `collect_full` reads the whole edition in
        # one request and writes data/waqf_tiers_snapshot.json, so the figure is stable
        # and reproducible. Corrected 2026-10-24.
        import json
        from pathlib import Path
        snap = Path(__file__).resolve().parents[1] / "data" / "waqf_tiers_snapshot.json"
        if snap.is_file():
            d = json.loads(snap.read_text(encoding="utf-8"))
            out["monograph"] = {
                "work": d.get("work"), "author": d.get("author"),
                "bookPages": d.get("bookPages"),
                "resolvedEntries": d["resolved"],
                "ambiguous": d["ambiguous"], "notFound": d["notFound"],
                "entriesRead": d.get("entriesRead"),
                "tierCounts": d.get("tierCounts"),
                "distinctVerses": d.get("versesWithTier"),
                "surahs": d.get("surahsWithTier"),
                "attributedToNamedAuthorities": d.get("attributedToNamedAuthorities"),
                "snapshot": snap.name,
                "collectedAt": d.get("collectedAt"),
            }
            out["tierDerivable"] = True
            out["tierRetrievalIsDeterministic"] = True
            out["reason"] = ("tiers read from the whole edition and pinned in "
                             "waqf_tiers_snapshot.json; reproducible, unlike the search "
                             "reader, which returned a different subset each run")
        else:
            out["monograph"] = {"status": "snapshot_missing",
                               "command": "python3 -m research.cqrf.tools.waqf_tiers"}
            out["tierDerivable"] = False
    return out
