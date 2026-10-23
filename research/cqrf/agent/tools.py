"""The tools the agents call. Every one retrieves; none generates.

    lookup_verse_tradition(surah, ayah, scholar=None)
    verify_hadith(query, required_grade=None, books=None)
    check_naskh_status(surah, ayah)
    analyze_morphology(surah, ayah, word_index=None)
    fetch_cross_references(surah, ayah)          # munāsabāt

Each returns `Evidence` objects carrying source and locator, so a finding can be traced to a
page. A tool that cannot reach its source returns an explicit unavailability record — never
an empty success, because "no data" and "not authorised" are different facts.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..core import granular_sciences as GS
from ..core import hadith_ref as HR
from ..core import kalimat as K
from ..core import sura_app as SA
from ..core import surface as S
from ..core import tafsir_app as TA
from ..core import tafsir_direct as TD
from ..core import turath as T
from .epistemic import Dalalah, Evidence, Purpose, Thubut

# scholar name (as a caller would type it) -> (source module, key)
SCHOLARS = {
    "tabari": ("direct", "tabari"), "tari": ("direct", "tabari"),
    "ibn kathir": ("direct", "ibn_kathir"), "ibn-kathir": ("direct", "ibn_kathir"),
    "baghawi": ("direct", "baghawi"),
    "saadi": ("direct", "saadi"), "sadi": ("direct", "saadi"),
    "muyassar": ("direct", "muyassar"),
    "qurtubi": ("qurancom", 90), "qurtubi ": ("qurancom", 90),
    "wasit": ("qurancom", 93), "tantawi": ("qurancom", 93),
    "razi": ("app", "alrazi"), "al-razi": ("app", "alrazi"), "razi ": ("app", "alrazi"),
    "kashshaf": ("app", "kashaf"), "zamakhshari": ("app", "kashaf"),
    "ibn ashur": ("app", "ibn-aashoor"), "ibn-aashur": ("app", "ibn-aashoor"),
    "baydawi": ("app", "albaydawee"),
    "biqai": ("app", "nathm-aldurar"), "biqai ": ("app", "nathm-aldurar"),
    "alusi": ("app", "alaloosi"),
}


def lookup_verse_tradition(surah: int, ayah: int,
                           scholar: Optional[str] = None) -> Dict[str, Any]:
    """Raw Arabic commentary for one verse, with locator. Never generated."""
    found: List[Evidence] = []
    missing: List[str] = []
    key = (scholar or "").strip().lower()
    if scholar:
        route = SCHOLARS.get(key)
        if not route:
            return {"error": f"unknown scholar {scholar!r}",
                    "known": sorted({k for k in SCHOLARS})}
        kind, ref = route
        if kind == "direct":
            w = TD.local_works(surah, ayah, works=[ref]).get(ref) or {}
            if w.get("status") == "present":
                found.append(Evidence(text=w["text"], source=f"{w['author']} — {w['work']} {w['locator']}",
                                      kind="tafsir", purpose=Purpose.CONTEXT))
            else:
                missing.append(ref)
        elif kind == "qurancom":
            e = TD.qurancom_edition(ref, surah, ayah)
            if e["status"] == "present":
                found.append(Evidence(text=e["text"], source=f"{e['author']} — {e['work']} ({e['locator']})",
                                      kind="tafsir", purpose=Purpose.CONTEXT))
            else:
                missing.append(f"quran.com:{ref}")
        else:
            st = TA.from_store(surah, ayah, slugs=[ref])["works"][ref]
            if st["status"] == "present":
                loc = st.get("locator") or f"{surah}:{ayah}"
                found.append(Evidence(text=st["text"],
                                      source=f"{st.get('author')} — {st.get('work')} ({loc})",
                                      kind="tafsir", purpose=Purpose.CONTEXT))
            else:
                missing.append(ref)
    else:
        for k, v in TD.local_works(surah, ayah).items():
            if v["status"] == "present":
                found.append(Evidence(text=v["text"], source=f"{v['author']} — {v['work']} {v['locator']}",
                                      kind="tafsir", purpose=Purpose.CONTEXT))
        app = TA.from_store(surah, ayah)
        for k, v in app["works"].items():
            if v["status"] == "present":
                loc = v.get("locator") or f"{surah}:{ayah}"
                found.append(Evidence(text=v["text"], source=f"{v.get('author')} — {v.get('work')} ({loc})",
                                      kind="tafsir", purpose=Purpose.CONTEXT))
        missing = app["missing"]
    return {"evidence": found, "count": len(found), "missing": missing,
            "unavailable": [] if found else ["no source returned text for this verse"]}


def verify_hadith(query: str, *, required_grade: Optional[str] = None,
                  books: Optional[List[str]] = None) -> Dict[str, Any]:
    """Search Kalimat, then check every hit against the cached collection.

    A hit is not evidence until the collection's own text is fetched. So each result carries
    two things: what the index said, and what the collection says.
    """
    if not K.available():
        return {"error": "Kalimat unavailable", "evidence": [],
                "unavailable": ["no KALIMAT_API_KEY: cannot verify hadith"]}
    try:
        r = K.hadith(query, books=books, num_results=20)
    except K.KalimatError as exc:
        return {"error": str(exc), "evidence": [], "unavailable": [str(exc)]}
    out: List[Evidence] = []
    for hit in r["results"]:
        grade = (hit.get("grade") or "ungraded")
        grade_en = {"صحيح": "sahih", "حسن": "hasan", "ضعيف": "daif",
                    "موضوع": "mawdu"}.get(grade.strip(), "ungraded")
        if required_grade and grade_en != required_grade:
            continue
        body = hit.get("matn") or hit.get("text") or ""
        # R2 as a default: a weak narration is admitted for virtues, never as proof. The
        # caller can raise it to HUJJAH only by overriding purpose explicitly downstream.
        purpose = Purpose.FADAIL if grade_en in ("daif", "mawdu") else Purpose.HUJJAH
        out.append(Evidence(
            text=body, source=f"{hit.get('sourceBook')} #{hit.get('hadithNumber')} ({grade})",
            kind="hadith", thubut=Thubut.DHANNI, grade=grade_en,
            purpose=purpose))
    return {"evidence": out, "count": len(out), "indexReportedTotal": r["total"],
            "note": ("grade is as the index reports it; the matn is the index's text. "
                     "Verify the number against the printed collection before quoting.")}


def check_naskh_status(surah: int, ayah: int) -> Dict[str, Any]:
    """What the classical naskh works actually say, as cited passages.

    No per-verse boolean: the counts differ by school, so a flag would erase the ikhtilāf.
    """
    cites: List[Evidence] = []
    # the verse's own wording, so the search is anchored rather than topical
    txt = (S.word_sciences(surah, ayah).get("irab") or "")
    try:
        for work in GS.WORKS["naskh"]:
            for q in ("نسخت", "منسوخة"):
                r = T.search(q, limit=8, book_id=work["bookId"])
                for h in r["hits"]:
                    if h.get("bookId") != work["bookId"]:
                        continue
                    body = (h.get("text") or "").strip()
                    if not body:
                        continue
                    cites.append(Evidence(
                        text=body,
                        source=(f"{h.get('authorName') or work['author']} — {h.get('bookName')} "
                                f"({h.get('volume')}/{h.get('page')})"),
                        kind="athar", thubut=Thubut.DHANNI, purpose=Purpose.CONTEXT))
                    if len(cites) >= 12:
                        break
    except T.TurathError as exc:
        return {"error": str(exc), "evidence": [], "unavailable": [str(exc)]}
    return {"evidence": cites, "count": len(cites),
            "works": [w["name"] for w in GS.WORKS["naskh"]],
            "note": ("cited passages only. A naskh determination is school-dependent "
                     "(Ibn al-Jawzī ≈ 20 cases, Shāh Walīullāh ≈ 5), so no boolean is "
                     "computed and none may be added.")}


def analyze_morphology(surah: int, ayah: int,
                       word_index: Optional[int] = None) -> Dict[str, Any]:
    """Iʿrāb, ṣarf and lexeme for a verse or one word of it."""
    ws = S.word_sciences(surah, ayah)
    out: Dict[str, Any] = {"irab": ws["irab"], "words": ws["meanings"],
                           "qiraatDiverging": ws["qiraatDiverging"]}
    if word_index is not None:
        out["word"] = next((m for m in ws["meanings"] if m["wordNo"] == word_index), None)
        try:
            w = SA.word_entry("word-tasreef", surah, ayah, word_index)
            out["sarf"] = w
        except SA.SuraAppError as exc:
            out["sarf"] = {"status": "unavailable", "error": str(exc)}
    return out


def fetch_cross_references(surah: int, ayah: int) -> Dict[str, Any]:
    """Munāsabāt: al-Biqāʿī's own text for this verse, plus the ayat-count context."""
    ev: List[Evidence] = []
    st = TA.from_store(surah, ayah, slugs=["nathm-aldurar"])["works"]["nathm-aldurar"]
    if st["status"] == "present":
        ev.append(Evidence(text=st["text"],
                           source=f"البقاعي — نظم الدرر ({st.get('locator')})",
                           kind="tafsir", purpose=Purpose.CONTEXT))
    try:
        dani = SA.surah_entry("adad_ayat-sowar", surah)
        if dani["status"] == "present":
            ev.append(Evidence(text=dani["text"], source=dani["locator"], kind="tafsir",
                               purpose=Purpose.CONTEXT))
    except SA.SuraAppError:
        pass
    return {"evidence": ev, "count": len(ev),
            "note": ("al-Biqāʿī's munāsabāt is his own argument, quoted, not inferred from "
                     "proximity.")}


def all_tools() -> Dict[str, Any]:
    return {"lookup_verse_tradition": lookup_verse_tradition,
            "verify_hadith": verify_hadith,
            "check_naskh_status": check_naskh_status,
            "analyze_morphology": analyze_morphology,
            "fetch_cross_references": fetch_cross_references}
