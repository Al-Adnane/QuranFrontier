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
from functools import lru_cache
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
        # entries and verses are different units: one verse can carry several labelled
        # pauses, so `resolved` can exceed `versesWithTier`. Report both.
        "tiersPerVerse": round(len(resolved) / len(by_verse), 2) if by_verse else 0,
        "tierCounts": {t: sum(1 for r in resolved if r["tier"] == t) for t in TIERS},
        "rows": resolved,
        "note": ("tiers come from the monograph, with its printed page. A pause whose verse "
                 "is not uniquely identified is reported as ambiguous, never assigned."),
    }


# ═════════════════════════════════════════════════════════════════════════════════════════
# The whole book (added 2026-10-24)
#
# `collect()` above reads search fragments, so it sees only what a query returns: 1,643
# verses from 693 of 1,072 pages. It also had two defects that a full read exposes:
#
#   1. Each line "[n]- ﴿…﴾ كاف، ﴿…﴾ حسن، ﴿…﴾ تمام" lists SEVERAL pauses of verse n. The
#      numbered regex took only the first; the rest came back with no number and were
#      dropped.
#   2. The editor's footnotes give OTHER authorities' tiers ("كاف عند الداني … المكتفى
#      ص ٧٢"). A fragment search cannot tell footnote from text, so some of those could be
#      attributed to al-Sarrāj.
#
# `collect_full()` reads every page of the edition from turath.io's book file (one
# request; stored locally) and fixes both. It strips each page's footnotes
# ("_________" and below) before parsing, and carries the verse number to every quote
# until the next "[n]". It also narrows each page to its sūrah from the edition's own
# headings, so a pause is resolved within one or two sūrahs, not the whole Qurʾān.
# ═════════════════════════════════════════════════════════════════════════════════════════
import urllib.request

BOOK_URL = f"https://files.turath.io/books-v3/{WORK_ID}.json"
STORE = Path(__file__).resolve().parents[2] / "data" / "turath" / f"{WORK_ID}.json"

#: heading spellings in the edition → sūrah number (only where they differ from chapters.json)
_HEADING_ALIASES = {"براءة": 9, "بني إسرائيل": 17, "المؤمنين": 23, "والصافات": 37,
                    "المؤمن": 40, "حم السجدة": 41, "حم عسق": 42, "ن": 68, "عم": 78,
                    "ورة الغاشية": 88, "ألم نشرح": 94, "لم يكن": 98, "أرأيت": 107,
                    "تبت": 111, "الفلق والناس": 113, "والذاريات": 51, "والطور": 52,
                    "والنجم": 53, "والشمس": 91, "والليل": 92, "والضحى": 93, "والتين": 95,
                    "والعاديات": 100, "والعصر": 103}

#: "[١٥٠]-" opens the pauses of verse 150
_VERSE_OPEN = re.compile(r"\[\s*(?P<n>[٠-٩\d]{1,3})\s*\]\s*[-–]")
#: a quoted pause followed directly by a tier word (a footnote marker may intervene)
_PAUSE = re.compile(
    r"[﴿{]\s*(?P<phrase>[^﴾}]{2,80}?)\s*[﴾}]\s*"
    r"(?:\(\^[٠-٩\d]+\)\s*)?"
    r"(?P<tier>(?:" + "|".join(TIERS) + r")(?:يان|ان|ي)?|مثله)(?![ء-ي])"
    r"(?P<tail>[^،.\n(\[﴿]{0,60})")


def _canonical_tier(raw: str) -> str:
    """'كافيان' (kāfī by both authorities), 'كافي', 'حسنان' → the tier itself."""
    for t in TIERS:
        if raw.startswith(t):
            return t
    return raw


SNAPSHOT = Path(__file__).resolve().parents[1] / "data" / "waqf_tiers_snapshot.json"


@lru_cache(maxsize=1)
def by_verse() -> Dict[str, List[Dict[str, Any]]]:
    """Verse key → its resolved pause tiers from al-Sarrāj, with the printed locator.

    Reads the committed snapshot (`data/waqf_tiers_snapshot.json`); never the network.
    Only rows whose pause was matched to exactly one verse are returned.
    """
    if not SNAPSHOT.is_file():
        return {}
    rows = json.loads(SNAPSHOT.read_text(encoding="utf-8")).get("rows") or []
    out: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        vk = r.get("verseKey")
        if vk and r.get("resolution") == "resolved" and r.get("tier"):
            out.setdefault(vk, []).append({
                "phrase": r.get("phrase"), "tier": r.get("tier"),
                "byReference": bool(r.get("byReference")), "locator": r.get("locator")})
    return out
#: words after a tier that attribute it to someone else ("تمام أبي حاتم", "كاف عند الأخفش")
_ATTRIBUTION = re.compile(r"(عند|أبي|أبو|أبوي|ابن|الأخفش|نافع|الكسائي|الفراء|يعقوب|"
                          r"قتيبة|معاذ|القاسم|فيمن|على قول|في قول|لمن|في الفرش|"
                          r"في الإبانة|في كتاب|الرازي|الخزاعي)")
_FOOTNOTE_SPLIT = re.compile(r"\n_{5,}\n")


def fetch_book(force: bool = False) -> Path:
    """The edition as one JSON file (pages with volume and printed page), stored once."""
    if STORE.is_file() and not force:
        return STORE
    STORE.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(BOOK_URL, headers={"User-Agent": T.UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        STORE.write_bytes(r.read())
    return STORE


def _book() -> Dict[str, Any]:
    return json.loads(fetch_book().read_text(encoding="utf-8"))


def _surah_numbers() -> Dict[str, int]:
    ch = json.loads((Path(__file__).resolve().parents[1] / "data" / "chapters.json")
                    .read_text(encoding="utf-8"))["chapters"]
    names = {_norm(v["nameArabic"]): int(k) for k, v in ch.items()}
    names.update({_norm(k): v for k, v in _HEADING_ALIASES.items()})
    return names


def _skeleton(s: str) -> str:
    """Consonantal skeleton: the edition quotes in standard spelling (اختلاق، داوود), the
    corpus is Uthmānic (ٱخْتِلَٰقٌ، دَاوُۥدَ). Matching is confined to one verse number in one
    or two sūrahs, so dropping the long-vowel letters is safe; a collision is refused as
    ambiguous like any other."""
    s = _norm(s)
    return re.sub(r"[اويىءئؤ\s]", "", s.replace("ة", "ه"))


def surah_spans(book: Dict[str, Any]) -> List[Tuple[int, int]]:
    """(first PRINTED page, sūrah) for each sūrah heading of the edition, in page order.

    The heading index gives a page ID (the position in the page list), not the printed
    page: ID 93 is printed page 97. Using the ID as a printed page shifted every sūrah
    boundary by about four pages, so the end of al-Fātiḥa was searched in al-Baqara."""
    printed = [int(pg["page"]) for pg in book["pages"]]
    headings = next(v for v in book["٘"].values()
                    if isinstance(v, list) and v and isinstance(v[0], dict))
    names = _surah_numbers()
    out: List[Tuple[int, int]] = []
    for h in headings:
        if h["level"] != 1 or not (1 <= h["page"] <= len(printed)):
            continue
        t = re.sub(r"^(وقوفهم في )?سورة\s*", "", h["title"])
        t = _norm(re.sub(r"[﵀-﷿ؐ-ؚ]", "", t))
        n = names.get(t) or names.get("ال" + t)
        if n:
            out.append((printed[h["page"] - 1], n))
    return sorted(out)


def _candidates(page: int, spans: List[Tuple[int, int]]) -> List[int]:
    """Sūrahs a page can hold: from the last heading at or before it, to the next heading
    (inclusive) — a heading page also ends the previous sūrah, and sūrahs without their own
    heading (Hūd inside Yūnus's pages) lie between two headings."""
    before = [s for p, s in spans if p <= page]
    after = [s for p, s in spans if p > page]
    lo = before[-1] if before else 1
    hi = after[0] if after else 114
    if spans and any(p == page for p, _ in spans):  # the heading page also closes the previous sūrah
        lo = min([s for p, s in spans if p < page][-1:] or [lo])
    return list(range(lo, hi + 1))


def _verse_index() -> Dict[Tuple[int, int], str]:
    """(sūrah, ayah) → consonantal skeleton of the verse."""
    idx: Dict[Tuple[int, int], str] = {}
    for n, rows in _corpus().items():
        for key, text in rows:
            s, a = map(int, key.split(":"))
            idx[(s, a)] = _skeleton(text)
    return idx


def collect_full() -> Dict[str, Any]:
    """Every tier-labelled pause in al-Sarrāj's main text, resolved to a verse."""
    book = _book()
    spans = surah_spans(book)
    verses = _verse_index()
    rows: List[Dict[str, Any]] = []
    footnote_refs: Dict[str, int] = defaultdict(int)
    ayah: Optional[int] = None
    pages_read = 0
    # the body runs from the first sūrah heading to the page before "الخاتمة"; the
    # introduction and the editor's conclusion carry no pauses
    headings = next(v for v in book["\u0658"].values()
                    if isinstance(v, list) and v and isinstance(v[0], dict))
    end_id = next(h["page"] for h in headings if h["title"].strip() == "الخاتمة")
    first, last = spans[0][0], int(book["pages"][end_id - 2]["page"])
    for pg in book["pages"]:
        page = int(pg["page"])
        if page < first or page > last:
            continue
        pages_read += 1
        parts = _FOOTNOTE_SPLIT.split(pg["text"], maxsplit=1)
        body = parts[0]
        if len(parts) > 1:
            for who in ("الداني", "النحاس", "ابن الأنباري", "الأشموني", "العماني",
                        "الهمذاني", "النكزاوي", "السجاوندي"):
                footnote_refs[who] += parts[1].count(who)
        cands = _candidates(page, spans)
        # walk the body: a "[n]-" sets the verse for every quote until the next one
        cuts = [(m.start(), int(m.group("n").translate(_DIGITS)))
                for m in _VERSE_OPEN.finditer(body)]
        for m in _PAUSE.finditer(body):
            prior = [n for pos, n in cuts if pos < m.start()]
            if prior:
                ayah = prior[-1]
            if ayah is None:
                continue
            raw = m.group("tier")
            # "مثله" — the same tier as the pause before it in the book
            tier = (rows[-1]["tier"] if rows else None) if raw == "مثله" else _canonical_tier(raw)
            if tier is None:
                continue
            p = _skeleton(m.group("phrase"))
            hits = [(s, ayah) for s in cands if len(p) >= 2 and p in verses.get((s, ayah), "")]
            status = ("resolved" if len(hits) == 1 else
                      "ambiguous" if hits else "not_found")
            tail = re.sub(r"\s+", " ", m.group("tail") or "").strip()
            rows.append({
                "verseKey": f"{hits[0][0]}:{ayah}" if len(hits) == 1 else None,
                "ayahInWork": ayah, "phrase": m.group("phrase").strip(),
                "tier": tier, "tierAsWritten": raw, "byReference": raw == "مثله",
                # the tier as the book states it: bare (the author's label) or followed by
                # whom it is attributed to — never presented as one author's verdict
                "qualifier": tail or None,
                "attributed": bool(_ATTRIBUTION.search(tail)),
                "resolution": status,
                "candidates": [f"{s}:{a}" for s, a in hits] if len(hits) > 1 else None,
                "volume": pg["vol"], "page": page,
                "locator": f"{WORK} ({pg['vol']}/{page})",
            })
    resolved = [r for r in rows if r["resolution"] == "resolved"]
    from collections import Counter
    return {
        "work": WORK, "author": AUTHOR, "turathBook": WORK_ID, "pagesRead": pages_read,
        "surahHeadings": len(spans),
        "entriesRead": len(rows), "resolved": len(resolved),
        "ambiguous": sum(1 for r in rows if r["resolution"] == "ambiguous"),
        "notFound": sum(1 for r in rows if r["resolution"] == "not_found"),
        "versesWithTier": len({r["verseKey"] for r in resolved}),
        "surahsWithTier": len({r["verseKey"].split(":")[0] for r in resolved}),
        "tierCounts": dict(Counter(r["tier"] for r in resolved)),
        "attributedToNamedAuthorities": sum(1 for r in resolved if r["attributed"]),
        "byReference": sum(1 for r in resolved if r["byReference"]),
        "bareTier": sum(1 for r in resolved if not r["attributed"]),
        "footnoteAuthorityMentions": dict(footnote_refs),
        "rows": rows,
        "note": ("tiers as al-Sarrāj's main text states them, on every page. A tier followed by "
                 "a name ('تمام أبي حاتم') is his report of that authority and is marked "
                 "attributed. The editor's footnotes (other works' tiers) are excluded and only "
                 "counted. A pause not matched to exactly one verse is reported, never assigned."),
    }
