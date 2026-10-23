"""The five granular sciences: resolve → retrieve → cite, with no per-verse invention.

Ansari (ansari.chat, 2026-10-12) settled the method:

  * Naskh counts **cannot** be a per-verse boolean. Early authorities (Qatādah, al-Zuhrī)
    applied *naskh* broadly — "the removal of the indication entirely, even a specification
    of the general or a qualification of the absolute" — while later jurists narrowed it
    (Ibn al-ʿArabī, Ibn al-Jawzī, al-Suyūṭī ≈ 20; Shāh Walīullāh ≈ 5). A flag would erase
    exactly the ikhtilāf the tradition preserves. A passage with volume and page does not.

  * Wujūh likewise: one word (*hudā*, *ṣalāh*, *fitnah*) carries different senses, and the
    entry itself is the datum.

  * Fawāṣil: al-Dānī's *al-Bayān* is the gold standard, but **al-Itqān carries per-surah
    counts**, and the **Kūfī count (6,236) is our numbering**, so only the other six schools'
    differences need sourcing.

So every record here is a CITED PASSAGE: book, author, volume, page, verbatim text. There is
no `is_mansukh` field, and none may be added.

Sources resolved on Turath (verified 2026-10-12):

    naskh   Abū ʿUbayd, al-Nāsikh wa-l-Mansūkh        book 37834
            al-Zuhrī (attrib.), al-Nāsikh wa-l-Mansūkh book 26887
    wujuh   Yaḥyā b. Sallām, al-Taṣārīf                book 11783
    qisas   Ibn Kathīr, Qiṣaṣ al-Anbiyāʾ               book 932
    amthal  Ibn al-Qayyim, al-Jāmiʿ fī Amthāl al-Qurʾān book 1477
            al-Māwardī, al-Amthāl wa-l-Ḥikam            book 16759
    fawasil al-Dānī, al-Bayān fī ʿAdd Āy al-Qurʾān     book 5542
            al-Suyūṭī, al-Itqān, al-Nawʿ 59 (Fawāṣil)  book 11728 vol 3 p 332
            al-Zanjānī's Darr al-Durar cites the school totals   book 122187 v2 p55

The 2026-10-12 note in this module said al-Dānī was ABSENT from Turath, on five query
variants. That was a search failure, not an absence: the book is there as 5542, and its
chapter "جملة عدد آي القرآن في قول كل واحد من أئمة العادين" begins at vol 1 p 79. Turath's
full-text index returns a page truncated at the match, so the retrieved passage is a
fragment; the page boundaries are cited, the numbers are not invented to fill them.
"""
from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Optional

from . import turath as T

# resolved flagship works per discipline (book_id, name, author)
WORKS: Dict[str, List[Dict[str, Any]]] = {
    "naskh": [
        {"bookId": 37834, "name": "الناسخ والمنسوخ - أبو عبيد",
         "author": "أبو عبيد القاسم بن سلّام (ت 224هـ)", "edition": "ت المديفر، ط الرشد"},
        {"bookId": 26887, "name": "الناسخ والمنسوخ وتنزيل القرآن - المنسوب للزهري",
         "author": "ابن شهاب الزهري", "edition": ""},
    ],
    "wujuh": [
        {"bookId": 11783, "name": "التصاريف لتفسير القرآن مما اشتبهت أسمائه وتصرفت معانيه",
         "author": "يحيى بن سلام (ت 200هـ)", "edition": ""},
    ],
    "qisas": [
        {"bookId": 932, "name": "قصص الأنبياء من البداية والنهاية",
         "author": "ابن كثير (ت 774هـ)", "edition": "ت عبد الواحد"},
    ],
    "amthal": [
        {"bookId": 1477, "name": "الجامع في أمثال القرآن",
         "author": "ابن قيم الجوزية (ت 751هـ)", "edition": ""},
        {"bookId": 16759, "name": "الأمثال والحكم",
         "author": "الماوردي (ت 450هـ)", "edition": ""},
    ],
    "fawasil": [
        {"bookId": 5542, "name": "البيان في عد آي القرآن",
         "author": "أبو عمرو الداني (ت 444هـ)", "edition": "ت الحمد، ط الكويت"},
        {"bookId": 11728, "name": "الإتقان في علوم القرآن",
         "author": "جلال الدين السيوطي (ت 911هـ)", "edition": "النوع 59"},
    ],
}

# Anchor passages: a discipline whose flagship is located at a named chapter can be helped by
# a reader even where the truncated search hit does not carry the whole table. These are
# locators to check, NEVER substituted content.
ANCHORS: Dict[str, List[Dict[str, Any]]] = {
    "fawasil": [
        {"bookId": 5542, "volume": "1", "page": "79",
         "chapter": "باب ذكر جملة عدد آي القرآن في قول كل واحد من أئمة العادين",
         "shows": "each counting imām's total, including the Medinan schools"},
        {"bookId": 11728, "volume": "3", "page": "332",
         "chapter": "النوع التاسع والخمسون: في فواصل الآي",
         "shows": "al-Dānī's and al-Jaʿbarī's definitions of fāṣila and faṣl"},
        {"bookId": 122187, "volume": "2", "page": "55",
         "chapter": "أعداد المصاحف السبعة",
         "shows": "the seven school totals, e.g. al-Baṣrī 6,204"},
    ],
}

SOURCE_GAPS: Dict[str, Dict[str, Any]] = {}

# search terms that retrieve passages ABOUT each discipline from within the corpus
PROBE_QUERIES = {
    "naskh": ["الناسخ والمنسوخ في القرآن", "آية منسوخة"],
    "wujuh": ["الوجوه والنظائر في القرآن"],
    "amthal": ["مثل ضربه الله في القرآن"],
    "qisas": ["قصص الأنبياء في القرآن"],
    "fawasil": ["الفواصل في القرآن", "عد الآي في سورة"],
}

# terms to look for INSIDE each flagship work. Structure differs by genre: a naskh book is
# organised by abrogated verse, so surah names and the act of abrogation are the entry
# points; a wujūh book is organised by word, so the word itself is the entry point.
IN_BOOK_QUERIES: Dict[str, List[str]] = {
    "naskh": ["نسخت", "منسوخة", "لا نسخ", "نسخها"],
    "wujuh": ["هدى", "الضلالة", "نظائر"],
    "qisas": ["يوسف", "موسى", "آدم"],
    "amthal": ["ضرب", "مثل", "أمثال"],
    "fawasil": ["العدد", "جملة", "عادين"],
}


def _hit_to_citation(h: Dict[str, Any], discipline: str) -> Dict[str, Any]:
    return {
        "discipline": discipline,
        "bookId": h.get("bookId"), "bookName": h.get("bookName"),
        "authorName": h.get("authorName"), "volume": h.get("volume"),
        "page": h.get("page"), "pageId": h.get("pageId"),
        "headings": h.get("headings") or [],
        "text": h.get("text"),
        "citation": (f"{h.get('authorName') or ''} — {h.get('bookName') or ''}"
                     f" ({h.get('volume') or ''}/{h.get('page') or ''})").strip(" —"),
        "kind": "cited_passage",
        "note": ("a passage from a published edition with volume and page. It is NOT a "
                 "per-verse determination; the scholar's argument is in the text."),
    }


def retrieve(discipline: str, *, limit_per_query: int = 8,
             max_citations: int = 20) -> Dict[str, Any]:
    """Retrieve cited passages for one discipline from Turath."""
    if discipline not in WORKS:
        raise KeyError(f"unknown discipline {discipline!r}")
    if discipline in SOURCE_GAPS:
        return {"discipline": discipline, "citations": [], **SOURCE_GAPS[discipline]}

    wanted = {w["bookId"] for w in WORKS[discipline]}
    cites: List[Dict[str, Any]] = []
    seen = set()

    # 1. inside the flagship works — this is what a generic query cannot do
    for w in WORKS[discipline]:
        for q in IN_BOOK_QUERIES.get(discipline, [])[:3]:
            try:
                r = T.search(q, limit=limit_per_query, book_id=w["bookId"])
            except T.TurathError:
                continue
            for h in r["hits"]:
                key = (h.get("pageId"), h.get("bookId"))
                if key not in seen:
                    seen.add(key)
                    cites.append(_hit_to_citation(h, discipline))
            time.sleep(0.25)
            if len(cites) >= max_citations:
                break
        if len(cites) >= max_citations:
            break

    # 2. the corpus at large, as a fallback and for cross-checking
    for q in PROBE_QUERIES.get(discipline, []):
        if len(cites) >= max_citations:
            break
        try:
            r = T.search(q, limit=limit_per_query * 3)
        except T.TurathError:
            continue
        for h in r["hits"]:
            key = (h.get("pageId"), h.get("bookId"))
            if h.get("bookId") in wanted and key not in seen:
                seen.add(key)
                cites.append(_hit_to_citation(h, discipline))
                if len(cites) >= max_citations:
                    break
        time.sleep(0.25)
    anchors = ANCHORS.get(discipline) or []
    return {
        "discipline": discipline,
        "works": WORKS[discipline],
        "citations": cites,
        "citationsFound": len(cites),
        "anchors": anchors,
        "anchorCount": len(anchors),
        "source": "api.turath.io/search (Shamela-derived corpus)",
        "attribution": ("Turath.io — digitised classical corpus; every citation carries "
                        "book, author, volume and page"),
        "method": ("cited passages only. No per-verse flag is computed: the counts differ "
                   "by school (Ibn al-Jawzī ≈ 20, Shāh Walīullāh ≈ 5, early lists far more), "
                   "and a boolean would erase that."),
        "truncation": ("search hits are cut at the match point, so a hit is a fragment of a "
                       "page, not the page. Anchors name the chapter a reader should open; "
                       "they are not a substitute for reading it."),
    }


def build_all(*, max_citations: int = 20) -> Dict[str, Any]:
    out = {}
    for d in WORKS:
        try:
            out[d] = retrieve(d, max_citations=max_citations)
        except Exception as exc:                        # noqa: BLE001
            out[d] = {"discipline": d, "error": f"{type(exc).__name__}: {exc}"}
    total = sum(len(v.get("citations") or []) for v in out.values())
    return {"disciplines": out, "totalCitations": total,
            "disciplineCount": sum(1 for v in out.values() if v.get("citations")),
            "gaps": [d for d, v in out.items() if v.get("status") == "source_gap"],
            "note": ("five granular sciences: four resolved to flagship editions, one "
                     "(fawāṣil) declared a source gap rather than filled.")}


def book_catalogue(book_id: int) -> Dict[str, Any]:
    b = T.book(book_id)
    return {"bookId": book_id, **b}
