"""Tawjīh al-qirāʾāt: the reasoning behind a variant reading, from two sources.

1. **Tafsir Center notes** — `qeraat_info.note`, 1,815 word positions. Each note sits on the
   word whose readings `qeraat_info.content` lists, and explains the difference
   ("(مَالِكِ) من المِلْك … و(مَلِكِ) من المُلْك"). The store does not name the work the
   notes come from, so they are attributed to the store, not to an author.
2. **Abū al-ʿAlāʾ al-Kirmānī, *Mafātīḥ al-Aghānī fī al-Qirāʾāt wa-l-Maʿānī*** — fetched per
   verse from tafsir.app by `tools/fetch_tafsir_app_json.py`, where present.

Nothing is generated. A verse with variants but no tawjīh in either source is reported as
`variants_without_tawjih`, which is the honest state of most of the corpus.
"""
from __future__ import annotations

import json
import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

DB = Path(__file__).resolve().parents[3] / "data" / "external" / "quran_tafsircenter.db"
KIRMANI = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json" / "mafateeh-alaghanee"

NO_VARIANT = "لا خلاف بين القراء في هذا الموضع"


def _readers(content: str) -> List[Dict[str, str]]:
    """'@قنبل عن ابن كثير/قرأ بالسين …@باقي الرواة/…' → [{readers, reading}]."""
    head = (content or "").split("---{")[0]
    out = []
    for part in head.split("@")[1:]:
        who, _, what = part.partition("/")
        out.append({"readers": who.strip(), "reading": what.strip()})
    return out


@lru_cache(maxsize=1)
def _notes() -> Dict[str, List[Dict[str, Any]]]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT surahNo, ayahNo, wordNo, content, note FROM qeraat_info "
                           "WHERE length(coalesce(note,''))>0 ORDER BY surahNo, ayahNo, wordNo"
                           ).fetchall()
    finally:
        con.close()
    out: Dict[str, List[Dict[str, Any]]] = {}
    for s, a, w, content, note in rows:
        out.setdefault(f"{s}:{a}", []).append({
            "word": w, "variants": _readers(content), "tawjih": note.strip(),
            "source": "Tafsir Center store · qeraat_info.note (work not named by the store)"})
    return out


@lru_cache(maxsize=1)
def _variant_verses() -> set:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT surahNo, ayahNo, content FROM qeraat_info").fetchall()
    finally:
        con.close()
    return {f"{s}:{a}" for s, a, c in rows
            if c and not (c.split("---{")[0].strip() == NO_VARIANT)}


@lru_cache(maxsize=1)
def _kirmani() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for p in sorted(KIRMANI.glob("*.json")):
        doc = json.loads(p.read_text("utf-8"))
        for v, span in doc.get("spans", {}).items():
            out[v] = {"text": span["text"], "locator": span["locator"],
                      "source": "أبو العلاء الكرماني، مفاتيح الأغاني في القراءات والمعاني"}
    return out


def for_verse(surah: int, ayah: int) -> Dict[str, Any]:
    v = f"{surah}:{ayah}"
    notes, kir = _notes().get(v, []), _kirmani().get(v)
    has_variants = v in _variant_verses()
    status = ("tawjih_present" if notes or kir else
              "variants_without_tawjih" if has_variants else "no_variant")
    return {"verse": v, "status": status, "notes": notes, "kirmani": kir}


def coverage() -> Dict[str, Any]:
    notes, kir, var = _notes(), _kirmani(), _variant_verses()
    with_any = set(notes) | set(kir)
    return {
        "wordPositionsWithNote": sum(len(x) for x in notes.values()),
        "versesWithNote": len(notes),
        "versesWithKirmani": len(kir),
        "kirmaniSurahsFetched": len(list(KIRMANI.glob("*.json"))),
        "versesWithAnyTawjih": len(with_any),
        "versesWithVariants": len(var),
        "variantVersesWithoutTawjih": len(var - with_any),
    }
