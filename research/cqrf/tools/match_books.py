"""Link the Qurʾān quotations in a printed book to verses.

The books are the turath.io page files under ``research/data/turath/`` (not committed).
A quotation is matched on a letter skeleton, so that imlāʾī spelling in a modern edition
and the Uthmānī spelling of the records compare equal. A quotation that fits more than
one verse is returned with every candidate: the caller must not treat any of them as
either attested or silent.

``python3.14 -m research.cqrf.tools.match_books`` measures the matcher against the
references the editors printed themselves.
"""
from __future__ import annotations

import bisect
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Iterator, List, Optional, Set, Tuple

CQRF = Path(__file__).resolve().parents[1]
BOOKS = CQRF.parent / "data" / "turath"
MIN_LETTERS = 7

_FOLD = str.maketrans({"ئ": None, "ؤ": "و", "ى": "ي", "ة": "ه"})
_DROP = set("ااأإآٱء\u0640\u06e5\u06e6")
_QUOTE = re.compile(r"﴿([^﴿﴾]+)﴾")
_FOOTNOTES = re.compile(r"\n_{5,}")
_GAP = re.compile(r"\.{2,}|…|\*|\[[^\]]*\]|\([^)]*\)")
_VERSE_NO = re.compile(r"\(\s*[٠-٩\d]{1,3}\s*\)")
_REF = re.compile(r"\s*[.،:]?\s*\[\s*(?:سورة\s+)?(?P<name>[ء-ي ]{1,20}?)\s*[:/]\s*(?P<n>[٠-٩\d]{1,3})")


#: ya carrying a hamza, and a medial alif maqsura that the mushaf writes for an alif
_SEATS = re.compile("[ىي][\u0654\u0655]|ى\u0670(?=[\u064b-\u065f\u06d6-\u06ed]*[ء-ي])")


def skeleton(text: str) -> str:
    text = _SEATS.sub("", text.replace("و\u0670", "ا"))
    letters = "".join(c for c in text.translate(_FOLD)
                      if "\u0621" <= c <= "\u06d3" and c not in _DROP
                      and unicodedata.category(c)[0] == "L")
    # the mushaf writes one lam where modern spelling writes two (الليل, اللاتي)
    return re.sub("ل{2,}", "ل", letters)


@lru_cache(maxsize=1)
def _index() -> Tuple[dict, dict]:
    """sūrah → its skeleton, and sūrah → (start offset, verse number) per verse."""
    text, starts = {}, {}
    for f in sorted((CQRF / "data").glob("surah_*_cqrf.json")):
        for r in json.loads(f.read_text(encoding="utf-8"))["records"]:
            s, a = (int(x) for x in r["verseKey"].split(":"))
            starts.setdefault(s, []).append((len(text.get(s, "")), a))
            text[s] = text.get(s, "") + skeleton(r["level1_textualFoundation"]["textUthmani"])
    return text, starts


def _name(text: str) -> str:
    """Sūrah names keep their alifs: without them al-Nisāʾ and al-Nās are one word."""
    text = unicodedata.normalize("NFD", text.strip())
    return "".join(c for c in text.translate(_FOLD) if unicodedata.category(c)[0] in "LZ")


@lru_cache(maxsize=1)
def sura_names() -> dict:
    from research.cqrf.core.waqf_tiers import _HEADING_ALIASES

    ch = json.loads((CQRF / "data" / "chapters.json").read_text(encoding="utf-8"))["chapters"]
    names = {_name(v["nameArabic"]): int(k) for k, v in ch.items()}
    names.update({_name(k): v for k, v in _HEADING_ALIASES.items()})
    return names


def sura_of(name: str) -> Optional[int]:
    k = _name(re.sub(r"^\s*(?:سورة\s+)?", "", name))
    names = sura_names()
    return names.get(k) or names.get(k[2:] if k.startswith("ال") else "ال" + k)


def find(quote: str, sura: Optional[int] = None) -> List[Set[str]]:
    """Every place the quotation fits, each as the set of verses that place covers.

    With a ``sura`` hint, places inside that sūrah win when there are any.
    """
    parts = [p for p in (skeleton(x) for x in _GAP.split(_VERSE_NO.sub(" ", quote))) if p]
    if not parts:
        return []
    key = max(parts, key=len)
    if len(key) < MIN_LETTERS:
        return []
    text, starts = _index()
    places: List[Set[str]] = []
    for s, body in text.items():
        i = body.find(key)
        while i >= 0:
            offs = [o for o, _ in starts[s]]
            lo = bisect.bisect_right(offs, i) - 1
            hi = bisect.bisect_right(offs, i + len(key) - 1) - 1
            places.append({f"{s}:{starts[s][j][1]}" for j in range(lo, hi + 1)})
            i = body.find(key, i + 1)
    if sura:
        inside = [p for p in places if next(iter(p)).startswith(f"{sura}:")]
        places = inside or places
    return places


def pages(book_id: int) -> Iterator[Tuple[dict, str]]:
    """Each page with the editor's footnotes removed."""
    book = json.loads((BOOKS / f"{book_id}.json").read_text(encoding="utf-8"))
    for p in book["pages"]:
        yield p, _FOOTNOTES.split(p["text"])[0]


def measure(book_id: int) -> Tuple[int, int, int, int]:
    """Against printed references: (tried, right and unique, wrong and unique, ambiguous)."""
    tried = right = wrong = many = 0
    for _, text in pages(book_id):
        for m in _QUOTE.finditer(text):
            ref = _REF.match(text, m.end())
            if not ref or len(skeleton(m.group(1))) < MIN_LETTERS:
                continue
            s = sura_of(ref.group("name"))
            if not s:
                continue
            truth = f"{s}:{int(ref.group('n'))}"  # the first verse of a longer quotation
            places = find(m.group(1))
            tried += 1
            if len(places) == 1:
                if truth in places[0]:
                    right += 1
                else:
                    wrong += 1
            elif places:
                many += 1
    return tried, right, wrong, many


if __name__ == "__main__":
    for bid in (13073, 18337, 1477, 23600):
        t, r, w, m = measure(bid)
        print(f"{bid}: tried {t} · unique and right {r} · unique and wrong {w} · "
              f"several places {m} · not found {t - r - w - m}")
