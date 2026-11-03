"""Balāgha devices, tagged only where a mufassir names them for that verse.

Method settled by Ansari (ansari.chat, 2026-10-24): al-Kashshāf is the primary source and
al-Bayḍāwī the supplement, because both are organised by verse and name devices explicitly;
the balāgha manuals (al-Sakkākī, al-Qazwīnī, al-Jurjānī, al-Hāshimī) are organised by device
and would require reverse-engineering, which is inference rather than citation. Tagging only
what is named, and leaving the rest **unstated**, was called "absolutely sound".

Two conditions must both hold, and both were learned from a failed first attempt:

  1. **word boundary** — a plain substring test matched جِناس inside أجناس and طِباق inside
     إطباقهم, inventing devices the work never claimed. Arabic letters on either side are now
     forbidden.

  2. **proximity to the verse** — al-Kashshāf's entry for a verse quotes and discusses other
     verses, so a device named three pages in may belong elsewhere. A device counts only when
     its sentence also carries at least two of the verse's own words.

A tag is therefore: device, the mufassir, the sentence, and the locator. Nothing is derived.
`status: "not_stated"` is the honest default, and it is not the same as "no device here".
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from . import tafsir_app as TA
from .normalizer import tokenize

#: canonical device -> aliases as the works write them
DEVICES: Dict[str, List[str]] = {
    "istiara":        ["استعارة", "الاستعارة"],
    "majaz":          ["مجاز", "المجاز"],
    "kinaya":         ["كناية", "الكناية"],
    "tashbih":        ["تشبيه", "التشبيه"],
    "qasr":           ["حصر", "الحصر", "قصر", "القصر"],
    "itnab":          ["إطناب", "الإطناب", "اطناب"],
    "ijaz":           ["إيجاز", "الإيجاز", "ايجاز"],
    "iltifat":        ["التفات", "الالتفات"],
    "tibaq":          ["طباق", "الطباق"],
    "jinas":          ["جناس", "الجناس"],
    "muqabala":       ["مقابلة", "المقابلة"],
    "tamthil":        ["تمثيل", "التمثيل"],
    "tahkim":         ["تحكم", "التحكم"],
    "tafsil":         ["تفصيل", "التفصيل"],
    "tawshih":        ["توشيح", "التوشيح"],
    "istitrad":       ["استطراد", "الاستطراد"],
    "iltizam":        ["التزام", "الالتزام"],
    "taqlid":         ["تقليد", "التقليد"],
}

AR = r"\u0621-\u064A"
_PAT = {_d: re.compile(rf"(?<![{AR}])(?:{'|'.join(map(re.escape, _al))})(?![{AR}])")
        for _d, _al in DEVICES.items()}

SOURCES = ("kashaf", "albaydawee")
MIN_VERSE_WORDS = 2


def _content(s: str) -> set:
    from .math_translation import _norm
    return {_norm(w) for w in tokenize(s) if len(_norm(w)) >= 3}


def tag(surah: int, ayah: int) -> Dict[str, Any]:
    """Devices the named works state for this verse, with the sentence that states them."""
    verse_words = _content(_verse_text(surah, ayah))
    found: List[Dict[str, Any]] = []
    per_source: Dict[str, int] = {}

    store = TA.from_store(surah, ayah, slugs=list(SOURCES))
    for slug, w in (store.get("works") or {}).items():
        if w.get("status") != "present" or not w.get("text"):
            continue
        locator = w.get("locator") or f"{surah}:{ayah}"
        per_source[slug] = 0
        sentences = [s for s in re.split(r"(?<=[.؟!])\s+|\n+", w["text"]) if len(s.strip()) > 30]
        for i, sent in enumerate(sentences):
            hits = []
            for d, pat in _PAT.items():
                m = pat.search(sent)
                if m:
                    hits.append((d, m.group(0)))
            if not hits:
                continue
            # proximity: the sentence (or its neighbour) must carry the verse's own words
            window = sent + " " + (sentences[i - 1] if i else "") + " " + \
                (sentences[i + 1] if i + 1 < len(sentences) else "")
            shared = verse_words & _content(window)
            if len(shared) < MIN_VERSE_WORDS:
                continue
            for d, term in hits:
                found.append({
                    "device": d, "term": term,
                    "source": (w.get("author") or slug),
                    "work": (w.get("work") or slug),
                    "locator": locator,
                    "sentence": re.sub(r"\s+", " ", sent).strip()[:400],
                    "verseWordsInWindow": sorted(shared)[:6],
                    "status": "named_in_source",
                })
            per_source[slug] += len(hits)

    devices = sorted({f["device"] for f in found})
    return {
        "verse": f"{surah}:{ayah}",
        "devices": devices,
        "count": len(found),
        "tags": found,
        "perSource": per_source,
        "status": "named_in_source" if found else "not_stated",
        "note": ("a device appears only where a named mufassir names it for this verse, with "
                 "the sentence. 'not_stated' means no work in the library names one here — "
                 "it does NOT mean the verse has no rhetoric."),
    }


def _verse_text(surah: int, ayah: int) -> str:
    import json
    import urllib.request
    url = (f"https://api.quran.com/api/v4/quran/verses/uthmani"
           f"?verse_key={surah}:{ayah}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=25).read().decode())
        return d["verses"][0]["text_uthmani"]
    except Exception:                                    # noqa: BLE001
        return ""

