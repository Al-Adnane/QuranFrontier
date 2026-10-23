"""Tafsīr by verse, from sources that are actually complete.

Measured 2026-10-22, because "we have the tafsir" is a claim that has to be checked rather
than assumed:

    data/external/quran_tafsircenter.db   — 5 works, 6,236/6,236 verses EACH
        al-Ṭabarī, Ibn Kathīr, al-Baghawī, al-Saʿdī, al-Muyassar
        (median lengths 1,604 / 882 / 638 / 465 / 190 chars — real text, not stubs)

    quran.com REST — 20 editions, including works the DB does not hold at all:
        ar-tafseer-al-qurtubi (90)   al-Qurṭubī, *al-Jāmiʿ li-Aḥkām al-Qurʾān*
        ar-tafsir-al-wasit     (93)  al-Ṭāhir b. ʿĀshūr is listed separately; 93 is al-Wasīṭ,
                                     so the map below names only ids that were checked.

So per-verse tafsīr has no coverage gap in the five core works, and a second source adds
cross-checking plus al-Qurṭubī. What this module refuses to do:

  * it does not merge works into one "tafsir" — each is reported separately under its own
    author, because Ibn Kathīr and al-Qurṭubī disagree and a merged text hides that;
  * it does not treat a short entry as a stub without checking (median vs min);
  * it records which source produced the text, so a verse can be re-checked.

The MCP endpoint (`mcp.quran.ai`) answers 403 from this pipeline; the REST API does not
require a key and is used instead.
"""
from __future__ import annotations

import html
import json
import re
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

QURAN_API = "https://api.quran.com/api/v4"
ALLOWED_HOST = "api.quran.com"
DB = Path(__file__).resolve().parents[3] / "data" / "external" / "quran_tafsircenter.db"

# the five works that are complete in the local DB, keyed to their table
LOCAL_WORKS: Dict[str, Dict[str, str]] = {
    "tabari": {"table": "tafsir_tabary", "author": "أبو جعفر الطبري (ت 310هـ)",
               "work": "جامع البيان عن تأويل آي القرآن"},
    "ibn_kathir": {"table": "tafsir_katheer", "author": "ابن كثير (ت 774هـ)",
                   "work": "تفسير القرآن العظيم"},
    "baghawi": {"table": "tafsir_baghawy", "author": "البغوي (ت 516هـ)",
                "work": "معالم التنزيل"},
    "saadi": {"table": "tafsir_saadi", "author": "عبد الرحمن السعدي (ت 1376هـ)",
              "work": "تيسير الكريم الرحمن"},
    "muyassar": {"table": "tafsir_moyassar", "author": "مجمع الملك فهد",
                 "work": "التفسير الميسر"},
}

# quran.com editions worth pulling, by resource id.
#
# Verified 2026-10-22 against /resources/tafsirs. Two entries written from memory were
# wrong and are now keyed to the API's own author_name: id 93 is al-Wasit (Tantawi), not
# Ibn Ashur, and id 91 is al-Sadi, not al-Kashshaf.
QURANCOM_EDITIONS: Dict[int, Dict[str, str]] = {
    90: {"author": "القرطبي (ت 671هـ)", "work": "الجامع لأحكام القرآن", "lang": "ar"},
    15: {"author": "أبو جعفر الطبري (ت 310هـ)", "work": "جامع البيان", "lang": "ar"},
    14: {"author": "ابن كثير (ت 774هـ)", "work": "تفسير القرآن العظيم", "lang": "ar"},
    94: {"author": "البغوي (ت 516هـ)", "work": "معالم التنزيل", "lang": "ar"},
    91: {"author": "عبد الرحمن السعدي", "work": "تيسير الكريم الرحمن", "lang": "ar"},
    16: {"author": "مجمع الملك فهد", "work": "التفسير الميسر", "lang": "ar"},
    93: {"author": "محمد سيد طنطاوي", "work": "التفسير الوسيط للقرآن الكريم", "lang": "ar"},
    168: {"author": "محمد شفيع العثماني", "work": "معارف القرآن", "lang": "en"},
    157: {"author": "سيد قطب", "work": "في ظلال القرآن", "lang": "ar"},
    169: {"author": "Ibn Kathir", "work": "Ibn Kathir (Abridged)", "lang": "en"},
}

_TAG = re.compile(r"<[^>]+>")


class TafsirError(RuntimeError):
    pass


def _clean(t: str) -> str:
    t = _TAG.sub("\n", t or "")
    t = html.unescape(t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def _validate(url: str) -> None:
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise TafsirError(f"refusing non-allowlisted URL: {url}")


def _get(url: str, timeout: float = 40.0) -> Any:
    _validate(url)
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0",
                                               "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raise TafsirError(f"HTTP {exc.code} for {url}") from exc


# ---------------------------------------------------------------------------
def local_works(surah: int, ayah: int, *, works: Optional[List[str]] = None,
                db: Path = DB) -> Dict[str, Dict[str, Any]]:
    """Every local work's entry for one verse, each under its own name."""
    if not db.exists():
        raise TafsirError(f"tafsir database not found: {db}")
    keys = works or list(LOCAL_WORKS)
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        out: Dict[str, Dict[str, Any]] = {}
        for k in keys:
            spec = LOCAL_WORKS[k]
            row = con.execute(
                f"SELECT tafsir FROM {spec['table']} WHERE sura=? AND aya=?",
                (surah, ayah)).fetchone()
            text = _clean(row[0]) if row and row[0] else ""
            out[k] = {
                "key": k, "author": spec["author"], "work": spec["work"],
                "locator": f"{surah}:{ayah}",
                "source": "tafsir-center database (CC BY 4.0)",
                "chars": len(text),
                "text": text,
                "status": "present" if text else "absent",
            }
        return out
    finally:
        con.close()


def qurancom_edition(resource_id: int, surah: int, ayah: int) -> Dict[str, Any]:
    """One quran.com tafsir edition for one verse."""
    spec = QURANCOM_EDITIONS.get(resource_id, {})
    url = (f"{QURAN_API}/tafsirs/{resource_id}/by_ayah/"
           f"{urllib.parse.quote(f'{surah}:{ayah}')}")
    d = _get(url)
    t = d.get("tafsir") or {}
    text = _clean(t.get("text") or "")
    return {
        "key": f"qurancom:{resource_id}",
        "author": spec.get("author"), "work": spec.get("work"),
        "lang": spec.get("lang", "ar"),
        "locator": f"{surah}:{ayah}",
        "source": f"quran.com REST (resource_id {resource_id})",
        "chars": len(text),
        "text": text,
        "status": "present" if text else "absent",
    }


def verse(surah: int, ayah: int, *, include_qurancom: bool = True,
          qurancom_ids: Optional[List[int]] = None) -> Dict[str, Any]:
    """All tafsīr for one verse, by source, with an explicit gap list."""
    local = local_works(surah, ayah)
    remote: Dict[str, Dict[str, Any]] = {}
    failed: List[Dict[str, Any]] = []
    if include_qurancom:
        for rid in (qurancom_ids or [90]):          # al-Qurṭubī by default: not in the DB
            try:
                e = qurancom_edition(rid, surah, ayah)
                remote[e["key"]] = e
            except TafsirError as exc:
                failed.append({"resourceId": rid, "error": str(exc)})
    works = {**local, **remote}
    present = [k for k, v in works.items() if v["status"] == "present"]
    return {
        "surah": surah, "ayah": ayah,
        "works": works,
        "present": present,
        "absent": [k for k in works if k not in present],
        "failed": failed,
        "note": ("Each work is kept separate and attributed. Disagreement between them is "
                 "data, not noise to be merged away."),
    }


# ---------------------------------------------------------------------------
# Printed page markers. quran.com's al-Qurṭubī text carries the edition's own pagination
# inline ("[ ص: 393 ]"), which is what makes a citation checkable against a printed copy.
_PAGE_MARK = re.compile(r"\[\s*ص\s*:\s*(\d+)\s*\]")


def page_segments(text: str) -> List[Dict[str, Any]]:
    """Split a work's text at its printed page markers, keeping each page's span."""
    marks = list(_PAGE_MARK.finditer(text))
    if not marks:
        return []
    segs = []
    for i, m in enumerate(marks):
        start = m.end()
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        segs.append({"page": m.group(1), "chars": end - start,
                     "text": text[start:end].strip()})
    return segs


def find(text: str, needle: str, *, context: int = 400) -> List[Dict[str, Any]]:
    """Locate a string inside a work and say which printed page it falls on.

    Text before the first page marker is on the page preceding it, which quran.com does not
    mark. That is reported as ``anchor``/``side`` rather than guessed into a number.
    """
    first = _PAGE_MARK.search(text)
    out = []
    start = 0
    while True:
        i = text.find(needle, start)
        if i < 0:
            return out
        prior = [int(m.group(1)) for m in _PAGE_MARK.finditer(text, 0, i)]
        if prior:
            loc = {"page": prior[-1], "anchor": "printed page marker", "side": "exact"}
        elif first is not None:
            loc = {"page": int(first.group(1)), "anchor": "page marker", "side": "before"}
        else:
            loc = {"page": None, "anchor": None, "side": "unlocated"}
        out.append({**loc, "excerpt": text[max(0, i - 60):i + context].strip()})
        start = i + len(needle)


def masail(text: str, ordered: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Split a work organised as numbered masaʾil (al-Qurtubi's "fihi thamani masaʾil").

    The ordinal must be followed by " :" - bare "al-thamina" also occurs inside running
    sentences ("al-thamina ʿashra"), which produced a false hit on the first attempt.
    """
    ordered = ordered or ["الأولى", "الثانية", "الثالثة", "الرابعة", "الخامسة", "السادسة",
                          "السابعة", "الثامنة", "التاسعة", "العاشرة", "الحادية عشرة",
                          "الثانية عشرة"]
    hits = []
    for n, ordn in enumerate(ordered, start=1):
        for h in find(text, ordn + " :"):
            hits.append({"n": n, "ordinal": ordn, **h})
    return hits
