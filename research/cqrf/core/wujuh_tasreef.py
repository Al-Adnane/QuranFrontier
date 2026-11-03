"""Wujūh wa-naẓāʾir from Yaḥyā b. Sallām's *al-Taṣārīf*, keyed by lemma.

Why this source and not the OCR. The wujūh family was built from al-Dāmghānī's **scan**, and
three attempts to key it by word failed: the chapter heading went stale across pages
("مناقب" for 4:1, 11:4 and 11:22), the record id carried the chapter but not the word, and a
regex for the glossed word captured numerals. The OCR is the wrong instrument for a lexicon.

Yaḥyā b. Sallām's work is clean text with the structure the science needs, and Turath serves
the whole edition in one request:

    «تفسير الفتنة على أحد عشر وجها»
    «الوجه الأول: الفتنة يعني الشرك. وذلك قوله في سورة البقرة: ﴿وَقَاتِلُوهُمْ…﴾»

So each face yields: the lemma, its ordinal, the gloss (after «يعني»), the sūrah named, and
the verse quoted. The quoted verse is resolved against our own Qur'anic text, not trusted
from the OCR — the quotation is the key.

**The stated total is a check, not decoration.** A section says «على أحد عشر وجها» (eleven
faces); if we parse fewer, the section is reported short rather than silently truncated.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BOOK_ID = 11783
WORK = "التصاريف لتفسير القرآن مما اشتبهت أسمائه وتصرفت معانيه"
AUTHOR = "يحيى بن سلام (ت 200هـ)"
CACHE = Path(__file__).resolve().parents[3] / "data" / "turath" / f"{BOOK_ID}.json"
OUT = Path(__file__).resolve().parents[1] / "data" / "wujuh_tasreef.json"
ALLOWED_HOST = "files.turath.io"

_ORDINALS = ["الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع",
             "الثامن", "التاسع", "العاشر", "الحادي عشر", "الثاني عشر", "الثالث عشر",
             "الرابع عشر", "الخامس عشر", "السادس عشر", "السابع عشر", "الثامن عشر"]
_ORD = {o: i + 1 for i, o in enumerate(_ORDINALS)}

#: «تفسير الفتنة على أحد عشر وجها» / «تفسير الصلاة على ثلاثة وجوه»
_SECTION = re.compile(
    r"تفسير\s+(?P<lemma>[\u0621-\u064A]{2,25})\s+على\s+(?P<n>[^\n]{0,40}?)\s*وجوه?ا?")
#: «الوجه الأول: الفتنة يعني الشرك»
_FACE = re.compile(
    r"الوجه\s+(?P<ord>" + "|".join(_ORDINALS) + r")\s*[:：]\s*"
    r"(?P<rest>[^\n]{4,400})")
_SURA = re.compile(r"سورة\s+(?P<name>[\u0621-\u064A]{3,25})")
_QUOTE = re.compile(r"[\uFd3F{]\s*(?P<q>[^\uFd3E}]{4,200}?)\s*[\uFd3E}]")
_GLOSS = re.compile(r"(?:يعني|أي)\s*[:：]?\s*(?P<g>[^.;۔\n]{2,120})")


def _norm(s: str) -> str:
    s = re.sub(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED\uFd3E\uFd3F]", "", s or "")
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"), ("ة", "ه"), ("ى", "ي")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def load() -> Dict[str, Any]:
    """The whole edition, cached. Downloaded once from turath.io."""
    if CACHE.is_file():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    import urllib.request
    url = f"https://{ALLOWED_HOST}/books-v3/{BOOK_ID}.json"
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise RuntimeError(f"refusing non-allowlisted URL: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read().decode("utf-8", "replace")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def _corpus_index() -> Dict[str, List[Tuple[str, str]]]:
    """{normalised trailing fragment: [(verse_key, surah_name)]} for quote resolution."""
    root = Path(__file__).resolve().parents[1] / "data"
    out: Dict[str, List[Tuple[str, str]]] = {}
    for f in sorted(root.glob("surah_*_cqrf.json")):
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for r in doc.get("records") or []:
            key = r.get("verseKey") or ""
            text = _norm((r.get("level1_textualFoundation") or {}).get("textUthmani") or "")
            if not key or not text:
                continue
            words = text.split()
            for n in (6, 5, 4):
                if len(words) >= n:
                    out.setdefault(" ".join(words[-n:]), []).append((key, ""))
    return out


def _resolve_quote(quote: str, index: Dict[str, List[Tuple[str, str]]]) -> Optional[str]:
    q = _norm(quote).split()
    for n in (6, 5, 4):
        if len(q) >= n:
            hits = index.get(" ".join(q[-n:]))
            if hits and len({k for k, _ in hits}) == 1:
                return hits[0][0]
    return None


def build(*, write: bool = True) -> Dict[str, Any]:
    doc = load()
    pages = doc.get("pages") or []
    index = _corpus_index()

    lemmas: Dict[str, Dict[str, Any]] = {}
    current: Optional[str] = None
    stated: Optional[int] = None
    rows: List[Dict[str, Any]] = []
    unresolved = 0

    for p in pages:
        raw = p.get("text") or ""
        text = re.sub(r"<[^>]+>", " ", raw)          # the edition carries inline markup
        locator = f"{WORK} ({p.get('vol')}/{p.get('page')})"

        # sections and faces interleave, and a face's quotation runs onto later lines, so
        # the page is walked as an ordered event stream rather than line by line.
        events = []
        for m in _SECTION.finditer(text):
            events.append(("sec", m.start(), m))
        for m in _FACE.finditer(text):
            events.append(("face", m.start(), m))
        events.sort(key=lambda e: e[1])

        for idx, (kind, pos, m) in enumerate(events):
            nxt = events[idx + 1][1] if idx + 1 < len(events) else len(text)
            if kind == "sec":
                current = m.group("lemma").strip()
                stated = _ARABIC_NUM.get(_norm(m.group("n")))
                lemmas.setdefault(current, {"lemma": current, "statedFaces": stated,
                                            "faces": []})
                if stated:
                    lemmas[current]["statedFaces"] = stated
                continue
            if current is None:
                continue
            ordinal = _ORD.get(m.group("ord"))
            block = (m.group("rest") + " " + text[m.end():nxt])[:900]
            gloss = _GLOSS.search(block)
            quote = _QUOTE.search(block)
            sura = _SURA.search(block)
            verse = _resolve_quote(quote.group("q"), index) if quote else None
            if quote and not verse:
                unresolved += 1
            row = {
                "lemma": current, "face": ordinal,
                "gloss": (gloss.group("g").strip() if gloss else None),
                "surah": (sura.group("name") if sura else None),
                "verseKey": verse, "locator": locator,
                "wording": re.sub(r"\s+", " ", block)[:300],
            }
            rows.append(row)
            lemmas[current]["faces"].append(row)

    short = [{"lemma": k, "stated": v["statedFaces"], "parsed": len(v["faces"])}
             for k, v in lemmas.items()
             if v["statedFaces"] and len(v["faces"]) < v["statedFaces"]]
    out = {
        "work": WORK, "author": AUTHOR, "turathBook": BOOK_ID,
        "pages": len(pages),
        "sections": len(lemmas), "faces": len(rows),
        "versesResolved": sum(1 for r in rows if r["verseKey"]),
        "quotesUnresolved": unresolved,
        "lemmas": {k: {"statedFaces": v["statedFaces"],
                       "faces": [{kk: f[kk] for kk in ("face", "gloss", "verseKey", "locator")}
                                 for f in v["faces"]]}
                   for k, v in lemmas.items()},
        "shortSections": short[:20],
        "note": ("lemmas keyed by the section heading; every face carries gloss, verse (when "
                 "the quotation resolves against our text) and printed page. A section whose "
                 "stated total exceeds the faces parsed is reported in `shortSections`."),
    }
    if write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


_ARABIC_NUM = {
    "احد عشر": 11, "اثنا عشر": 12, "اثني عشر": 12, "ثلاثة": 3, "اربعة": 4,
    "خمسة": 5, "سته": 6, "سبعة": 7, "ثمانية": 8, "تسعة": 9, "عشرة": 10,
    "ثلاثة عشر": 13, "اربعة عشر": 14, "خمسة عشر": 15, "ستة عشر": 16,
    "سبعة عشر": 17, "ثمانية عشر": 18, "تسعة عشر": 19, "عشرون": 20,
    "اثنان": 2, "اثنين": 2, "ثلاث": 3, "اربع": 4, "خمس": 5, "ست": 6, "سبع": 7,
    "ثمان": 8, "تسع": 9, "عشر": 10,
}


if __name__ == "__main__":
    r = build()
    print(json.dumps({k: v for k, v in r.items() if k not in ("lemmas", "shortSections")},
                     ensure_ascii=False, indent=1))
