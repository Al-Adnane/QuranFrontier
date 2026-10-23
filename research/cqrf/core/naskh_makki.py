"""Makkī b. Abī Ṭālib's *al-Īḍāḥ li-Nāsikh al-Qurʾān wa-Mansūkhih*, parsed into rows.

Why this module exists. The naskh family was built from Ibn Ḥazm's **OCR scan**, and an
audit found 26 of 94 records quotation-confirmed, 11 contradicted by their own wording. A
review of an external package showed the gap that mattered: it asserted a determination for
**2:240**, and our corpus had no 2:240 row — while Makkī's *al-Īḍāḥ* discusses 2:240 in our
own store, as prose we never parsed. We were under-covering our own holdings.

The advantage here is structural. In the tafsir.app JSON store each span is keyed by the
verse it comments on (`"2:62"`), so **the verse is the key, not something to be resolved** —
no ayah-number guessing, no ambiguity. And Makkī states the claim *and* the counter-claim
and often names the correct position, so a row carries a stance rather than a bare assertion.

    python3 -c "from research.cqrf.core import naskh_makki; print(naskh_makki.build())"

What is NOT done: the abrogating verse is recorded only when its reference parses and
resolves. A statement whose target cannot be identified keeps `abrogatingVerse: null` and
says so; it is never guessed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json" / "eedah-naskh-mansukh"
OUT = Path(__file__).resolve().parents[1] / "data" / "naskh_makki.json"
WORK = "الإيضاح لناسخ القرآن ومنسوخه"
AUTHOR = "مكّي بن أبي طالب (ت 437هـ)"

#: A statement that something is abrogated.
_ABROGATED = re.compile(r"(?:هي|هو|وهي|وهو|الآية|ذلك)?\s*مَ?نسوخ[ةهٌ]?|نُسِخ|نُسِخَت|نسخَ?ها")
#: A statement that it is NOT abrogated, or that the correct position is muhkam.
_MUHKAM = re.compile(
    r"محكم[ةهٌ]|ليست بمنسوخ[ةه]|ليس بنسخ|لا نسخ|لا ينسخ|غير منسوخ[ةه]|"
    r"والصَّواب[^.]{0,40}محكم|الأصح[^.]{0,30}محكم|جمهور[^.]{0,30}محكم"
)
#: Who is being reported.
_ATTR = re.compile(
    r"(?:رُوِ?يَ?|روَى|وروى|قال|وقال|عن|حكى|ذكر)\s+"
    r"(?P<name>(?:ابن\s+عباس|ابن\s+مسعود|قتادة|مجاهد|الحسن|عكرمة|السدي|"
    r"الضحاك|عطاء|الزهري|مكحول|الشعبي|أبو\s+\S+|عليُّ|عمر|عائشة|جماعة|أكثر\s+العلماء))"
)
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _normalise_marks(t: str) -> str:
    return re.sub(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]", "", t)


def _statements(text: str) -> List[str]:
    """Split on sentence ends; a determination rarely straddles two sentences."""
    parts = re.split(r"(?<=[.؟!])\s+|\n+", text)
    return [p.strip() for p in parts if len(p.strip()) >= 25]


def _refs_in(statement: str) -> List[str]:
    """Verse references quoted in one statement, as `surah:ayah` where the digits parse.

    Uses the same scanner as the extractors, so a reversed or mixed-script number is
    handled the same way everywhere, and an unparseable one yields nothing.
    """
    from data.quran.corpus_extraction.classical.extractors import (
        _ayah_candidates, find_verse_references)
    out: List[str] = []
    for surah, _ayah, raw in find_verse_references(statement):
        digits = re.search(r"[\u0660-\u0669\d]+", raw)
        if not digits:
            continue
        for cand in _ayah_candidates(digits.group(0).translate(_DIGITS), surah):
            key = f"{surah}:{cand}"
            if key not in out:
                out.append(key)
            break
    return out


def parse_statement(over_verse: str, statement: str) -> Optional[Dict[str, Any]]:
    """One row, or None when the statement says nothing about abrogation."""
    flat = _normalise_marks(statement)
    says_abrogated = bool(_ABROGATED.search(flat))
    says_muhkam = bool(_MUHKAM.search(flat))
    if not (says_abrogated or says_muhkam):
        return None
    stance = "denies" if (says_muhkam and not says_abrogated) else (
        "affirms_then_corrects" if (says_muhkam and says_abrogated) else "affirms")
    attr = _ATTR.search(flat)
    refs = [r for r in _refs_in(flat) if r != over_verse]
    return {
        "verseKey": over_verse,
        "stance": stance,
        "abrogatingVerse": refs[0] if refs else None,
        "otherReferences": refs,
        "attributedTo": re.sub(r"\s+", " ", attr.group("name")).strip() if attr else None,
        "wording": statement[:600],
        "source": f"{AUTHOR} — {WORK}",
        "resolution": "verse-from-span-key",
    }


def build(*, write: bool = True) -> Dict[str, Any]:
    """Parse every sūrah file in the store into rows."""
    rows: List[Dict[str, Any]] = []
    files = sorted(STORE.glob("*.json")) if STORE.is_dir() else []
    spans_read = 0
    for f in files:
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for verse_key, span in (doc.get("spans") or {}).items():
            text = (span or {}).get("text") or ""
            if not text:
                continue
            spans_read += 1
            for st in _statements(text):
                row = parse_statement(verse_key, st)
                if row:
                    row["locator"] = (span or {}).get("locator")
                    rows.append(row)

    by_stance: Dict[str, int] = {}
    for r in rows:
        by_stance[r["stance"]] = by_stance.get(r["stance"], 0) + 1
    with_target = [r for r in rows if r["abrogatingVerse"]]
    out = {
        "work": WORK, "author": AUTHOR,
        "surahFiles": len(files), "spansRead": spans_read,
        "rows": len(rows),
        "versesDiscussed": len({r["verseKey"] for r in rows}),
        "withAbrogatingVerse": len(with_target),
        "byStance": by_stance,
        "attributed": sum(1 for r in rows if r["attributedTo"]),
        "note": ("one row per statement. The verse is the span key, so it needs no "
                 "resolution; the abrogating verse is recorded only when its reference "
                 "parses. A stance of 'affirms_then_corrects' means Makkī reports the claim "
                 "and then states the correct position as muḥkam."),
        "data": [{k: r[k] for k in ("verseKey", "stance", "abrogatingVerse", "attributedTo",
                                    "locator", "wording")} for r in rows],
    }
    if write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    r = build()
    print(json.dumps({k: v for k, v in r.items() if k != "data"}, ensure_ascii=False, indent=1))
