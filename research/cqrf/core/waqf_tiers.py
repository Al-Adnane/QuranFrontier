"""Waqf tiers from a real monograph — closing an item I wrongly called unfixable.

On 2026-10-23 I reported that no stop-and-start monograph was available. That was a search
failure, not an absence. Turath carries **book 30187, _Manāzil al-Qurʾān fī al-Wuqūf_**,
which does exactly this:

    p. 64   "باب معرفة أصول الوقوف: اعلم أن وقوف القرآن على خمسة أقسام"
    p. 347  "[١٥٠]- ﴿حَرَّمَ هَذَا﴾ كاف … ﴿يَعْدِلُونَ﴾ تمام"
    p. 178  "[٢٤١]- ﴿بِالْمَعْرُوفِ﴾ كاف … ﴿عَلَى الْمُتَّقِينَ﴾ سنة"

So each pause carries a tier, and the printed page is the locator.

**The attribution problem, and how it is solved.** Turath serves fragments, not pages, and
the fragments carry no sūrah name — only a bracketed number and the quoted words. The number
is the AYAH number, and the quotation is a pause point *inside* that verse. So a tier is
resolved by matching (ayah number, quoted phrase) against the local Qur'anic text:

    [150] "حرم هذا"      -> 6:150      unique
    [241] "بالمعروف"     -> 2:241      unique
    [10]  "الذين آمنوا"  -> 5 candidates, REFUSED as ambiguous

A phrase common to several verses at the same ayah number cannot be resolved from the data
available, so it is reported as ambiguous rather than guessed — the same rule as everywhere
else in this project.

**What this changes.** `waqf.coverage()` reported `withTier: 24` of 1,032 from the tajwīd
notes. This module reaches the tiers from the monograph itself, with a page locator.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import turath as T

WORK_ID = 30187
WORK = "منازل القرآن في الوقوف"
AUTHOR = "أبو الفضل إسماعيل بن الفضل السَّرَّاج"

#: Tiers the work uses, longest first so "تمام" is not read as "تام".
TIERS = ("تمام", "تام", "كاف", "حسن", "قبيح", "سنة", "مفهوم", "صالح", "جائز")

#: "[١٥٠]- ﴿حَرَّمَ هَذَا﴾ كاف" — bracketed ayah number, quoted phrase, tier.
_ENTRY_NUM = re.compile(
    r"\[\s*(?P<n>[\u0660-\u0669\d]{1,3})\s*\]\s*[-–]?\s*"
    r"[\uFd3F{]\s*(?P<phrase>[^\uFd3E}]{2,80}?)\s*[\uFd3E}]\s*"
    r"(?P<tier>" + "|".join(TIERS) + r")?"
)
#: "﴿حَرَّمَ هَذَا﴾ كاف" with no number — resolvable only if the phrase is unique.
_ENTRY = re.compile(
    r"[\uFd3F{]\s*(?P<phrase>[^\uFd3E}]{2,80}?)\s*[\uFd3E}]\s*"
    r"(?P<tier>" + "|".join(TIERS) + r")\b"
)

_DIGITS = str.maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669",
                        "0123456789")


def _norm(s: str) -> str:
    s = re.sub(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]", "", s)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"),
                 ("ة", "ه"), ("ى", "ي"), ("ء", "")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def _corpus() -> Dict[int, List[Tuple[str, str]]]:
    """{ayah number: [(verse_key, normalised text)]} from the local records."""
    # parents[1] = research/cqrf, which is where the per-surah records live.
    # parents[2] pointed at research/ and matched nothing, so every entry came back
    # notFound and the run looked like a source problem rather than a path bug.
    root = Path(__file__).resolve().parents[1]
    out: Dict[int, List[Tuple[str, str]]] = defaultdict(list)
    for f in sorted((root / "data").glob("surah_*_cqrf.json")):
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for r in doc.get("records") or []:
            key = r.get("verseKey") or ""
            if ":" not in key:
                continue
            text = (r.get("level1_textualFoundation") or {}).get("textUthmani") or ""
            out[int(key.split(":")[1])].append((key, _norm(text)))
    return out


_CACHE: Optional[Dict[int, List[Tuple[str, str]]]] = None


def resolve(ayah: int, phrase: str,
            index: Optional[Dict[int, List[Tuple[str, str]]]] = None) -> Dict[str, Any]:
    """The verse a pause belongs to, or a refusal with the reason."""
    global _CACHE
    if index is None:
        if _CACHE is None:
            _CACHE = _corpus()
        index = _CACHE
    p = _norm(phrase)
    if len(p) < 3:
        return {"status": "phrase_too_short"}
    hits = [k for k, t in index.get(ayah, []) if p in t]
    if len(hits) == 1:
        return {"status": "resolved", "verseKey": hits[0]}
    if not hits:
        return {"status": "not_found"}
    return {"status": "ambiguous", "candidates": hits}


def parse_fragment(text: str) -> List[Dict[str, Any]]:
    """Every tier-labelled pause in one Turath fragment."""
    out: List[Dict[str, Any]] = []
    for m in _ENTRY_NUM.finditer(text):
        tier = m.group("tier")
        if not tier:
            continue
        out.append({"ayah": int(m.group("n").translate(_DIGITS)),
                    "phrase": m.group("phrase").strip(), "tier": tier})
    seen = {(e["ayah"], e["phrase"]) for e in out}
    for m in _ENTRY.finditer(text):
        tier = m.group("tier")
        if not tier:
            continue
        phrase = m.group("phrase").strip()
        if any(phrase == e["phrase"] for e in out):
            continue
        out.append({"ayah": None, "phrase": phrase, "tier": tier})
    return out


def collect(*, queries: Optional[List[str]] = None, per_query: int = 40,
            max_pages: int = 6) -> Dict[str, Any]:
    """Read tier-labelled pauses from the work and resolve them to verses."""
    queries = queries or ["كاف", "حسن", "تمام", "سنة"]
    rows: List[Dict[str, Any]] = []
    seen = set()
    index = _corpus()
    for q in queries:
        for page in range(1, max_pages + 1):
            try:
                r = T.search(q, limit=per_query, page=page, book_id=WORK_ID)
            except T.TurathError:
                break
            if not r["hits"]:
                break
            for h in r["hits"]:
                body = re.sub(r"<[^>]+>", "", h.get("text") or "")
                locator = f"{WORK} ({h.get('volume')}/{h.get('page')})"
                for e in parse_fragment(body):
                    if e["ayah"] is None:
                        continue
                    res = resolve(e["ayah"], e["phrase"], index)
                    key = (res.get("verseKey"), e["phrase"], e["tier"])
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append({
                        "verseKey": res.get("verseKey"),
                        "ayahInWork": e["ayah"],
                        "phrase": e["phrase"],
                        "tier": e["tier"],
                        "resolution": res["status"],
                        "candidates": res.get("candidates"),
                        "locator": locator,
                        "source": f"{AUTHOR} — {WORK}",
                    })
    resolved = [r for r in rows if r["resolution"] == "resolved"]
    by_verse = defaultdict(set)
    for r in resolved:
        by_verse[r["verseKey"]].add(r["tier"])
    return {
        "entriesRead": len(rows),
        "resolved": len(resolved),
        "ambiguous": sum(1 for r in rows if r["resolution"] == "ambiguous"),
        "notFound": sum(1 for r in rows if r["resolution"] == "not_found"),
        "versesWithTier": len(by_verse),
        "tierCounts": {t: sum(1 for r in resolved if r["tier"] == t) for t in TIERS},
        "rows": resolved,
        "note": ("tiers come from the monograph, with its printed page. A pause whose verse "
                 "is not uniquely identified is reported as ambiguous, never assigned."),
    }
