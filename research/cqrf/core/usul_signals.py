"""Uṣūlī form signals per verse — the ṣīgha, never the dalāla.

The layer was recorded absent as "uṣūlī categories derived per verse". What *can* be
derived honestly is the linguistic form an uṣūlī reads: an imperative, a prohibition, a
condition, an exception, a word of generality. What cannot be derived is the verdict — that
this amr is wujūb rather than nadb, that this ʿāmm is specified by that ḥadīth — because
that is a per-claim judgement with a school (agent rule 4: "dalālah is per-claim with a
school"). So every record here is a **form signal with its word position and the iʿrāb
wording it was read from**, and carries `verdict: None`.

Source of the forms: `word_content_irab.irabMushakkal` (77,432 words), the word-level iʿrāb
already in the corpus. Ḥukm formulas (كُتب عليكم، أُحلّ لكم، لا جناح …) are matched on the
verse text and labelled `lexical`.
"""
from __future__ import annotations

import re
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

DB = Path(__file__).resolve().parents[3] / "data" / "external" / "quran_tafsircenter.db"

_DIAC = re.compile("[ً-ْٰ]")

#: signal → (uṣūlī category it is read under, iʿrāb phrases that mark the form)
FORM_SIGNALS: Dict[str, Dict[str, Any]] = {
    "amr": {"category": "الأمر (صيغة افعل وما في معناها)",
            "irab": ("فعل أمر", "اسم فعل أمر", "لام الأمر")},
    "nahy": {"category": "النهي (لا الناهية)", "irab": ("حرف نهي",)},
    "shart": {"category": "التقييد بالشرط", "irab": ("اسم شرط", "حرف شرط")},
    "istithna": {"category": "التخصيص المتصل بالاستثناء", "irab": ("حرف استثناء",)},
    "ghaya": {"category": "التقييد بالغاية", "irab": ("حرف غاية",)},
}

#: words of generality (ألفاظ العموم) read from the word itself
_UMUM = re.compile(r"^(?:[وف]?)(?:ب|ل|ك)?(كل|كلا|كلها|كلهم|جميع|جميعا|كافة|كافه)$")

#: ḥukm formulas, matched on the unvocalised verse text
HUKM_FORMULAS = {
    "كتب عليكم": "فرض/إيجاب", "فرض": "فرض/إيجاب", "حرم عليكم": "تحريم",
    "حرمت عليكم": "تحريم", "احل لكم": "إباحة", "احلت لكم": "إباحة",
    "لا جناح": "رفع الحرج", "ليس عليكم جناح": "رفع الحرج", "يوصيكم": "وصية/إيجاب",
    "يامركم": "أمر", "ينهاكم": "نهي", "لا يحل": "تحريم",
}

NOTE = ("form signals (ṣiyagh) only: whether an amr is wujūb or nadb, or an ʿāmm is "
        "specified, is a per-claim judgement with a school and is not derived here")


def _norm(t: str) -> str:
    t = _DIAC.sub("", t or "")
    return t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا")


@lru_cache(maxsize=1)
def _index() -> Dict[str, List[Dict[str, Any]]]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        irab = con.execute("SELECT surahNo, ayahNo, wordNo, irabMushakkal "
                           "FROM word_content_irab").fetchall()
        words = {(s, a, w): t for s, a, w, t in con.execute(
            "SELECT surahNo, ayahNo, wordNo, wordText FROM word_statistics")}
        texts = {(s, a): t for s, a, t in con.execute(
            "SELECT surahNo, ayahNo, text_normalized FROM ayah_fts")}
    finally:
        con.close()
    out: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for s, a, w, raw in irab:
        plain = _DIAC.sub("", raw or "")
        for sig, spec in FORM_SIGNALS.items():
            hit = next((p for p in spec["irab"] if p in plain), None)
            if hit:
                out[f"{s}:{a}"].append({"signal": sig, "category": spec["category"],
                                        "word": w, "wordText": words.get((s, a, w)),
                                        "readFrom": hit, "basis": "iʿrāb", "verdict": None})
        wt = _norm(words.get((s, a, w), ""))
        if _UMUM.match(wt):
            out[f"{s}:{a}"].append({"signal": "umum", "category": "ألفاظ العموم",
                                    "word": w, "wordText": words.get((s, a, w)),
                                    "readFrom": "word", "basis": "lexical", "verdict": None})
    for (s, a), t in texts.items():
        nt = _norm(t)
        for f, kind in HUKM_FORMULAS.items():
            if re.search(rf"(^|\s)[وف]?{f}(\s|$)", nt):
                out[f"{s}:{a}"].append({"signal": "hukm_formula", "category": kind,
                                        "formula": f, "basis": "lexical", "verdict": None})
    return dict(out)


def for_verse(surah: int, ayah: int) -> Dict[str, Any]:
    sigs = _index().get(f"{surah}:{ayah}", [])
    return {"verse": f"{surah}:{ayah}", "signals": sigs, "note": NOTE}


def coverage() -> Dict[str, Any]:
    idx = _index()
    per = Counter(sig["signal"] for v in idx.values() for sig in v)
    verses_per = {k: sum(1 for v in idx.values() if any(x["signal"] == k for x in v))
                  for k in per}
    return {"versesWithAnySignal": len(idx), "signalCounts": dict(per),
            "versesPerSignal": verses_per, "verdictsDerived": 0, "note": NOTE}
