"""The verse framework: one verse, presented in the correct order of authority.

Ansari (ansari.chat, 2026-10-12) confirmed the four-level architecture is sound, and named
the condition this module exists to satisfy:

    "Show Level 4 AFTER classical tafsir. This reinforces the hierarchy of knowledge
     sources and prevents computational tools from appearing authoritative."

    "Numerical or statistical analysis appears nowhere in this hierarchy, because it was
     never considered a valid interpretive tool."

So the order is fixed and not a presentation choice:

    1  THE TEXT          the Uthmani verse, alone
    2  THE TRADITION     every retrieved classical work, VERBATIM, in full
       — asbab al-nuzul
       — the registers: what each work reads in (ẓāhir, taʾwīl, …)
    3  THE DISCIPLINES   which ʿulūm al-Qurʾān this verse is served by, and which are silent
    4  THE MATHEMATICS   auxiliary measurements, LAST, labelled, and narrowed to what a
                         concordance may legitimately do

**What Level 4 may not contain any more.** The earlier verse views led with ‖A‖², deck
kerdels of ~10¹⁵ and CHSH values. Ansari: numerical patterns "may be observed as curiosities
but cannot establish ḥukm or override established interpretations", and their prominence
"inverts the proper relationship". So:

  * ‖A‖² is DROPPED — a magnitude with no meaning;
  * the n-gram deck kernel is DROPPED — it says nothing about a verse;
  * CHSH is DROPPED from verse views — it is a negative control for the instrumentation,
    not an observation about the Qur'an;
  * what remains is what a classical concordance used: letter counts, a root index, and a
    word list — for **indexing and retrieval**, never for meaning.

The Lean-proved facts (the Abjad image law, the top-boundary theorem) are filed as
mathematics about the weighting, not as findings about the Qur'an, and do not appear here.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

ORDER = ("1_text", "2_tradition", "3_disciplines", "4_evidence", "5_mathematics")

# the four functions of Level 4 that Ansari permits: manuscript comparison, concordance,
# search indexing, academic linguistic analysis. Anything else is out.
L4_PERMITTED_PURPOSE = ("concordance and retrieval indexing",)
L4_EXCLUDED = {
    "normSquared": "a magnitude with no interpretable meaning",
    "deckKernelSize": "the number of words sharing a bigram multiset says nothing about a verse",
    "chsh": "a negative control for the instrumentation, not an observation about the Qur'an",
    "ijazAny": "miracle scoring is forbidden by design",
}


def build_verse(verse_key: str, *, record: Dict[str, Any],
                spans: Optional[Dict[str, Dict[str, Any]]] = None,
                qiraat: Optional[Dict[str, Any]] = None,
                words: Optional[List[Dict[str, Any]]] = None,
                asbab_entry: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """The verse, assembled in the order of authority."""
    from .discipline_map import TAXONOMY

    l1 = record.get("level1_textualFoundation") or {}
    l2 = record.get("level2_classicalScholarship") or {}
    l3 = record.get("level3_methodology") or {}
    l4 = record.get("level4_auxiliaryMetrics") or {}
    rec = l2.get("reception") or {}

    # ---------------- 1 THE TEXT -------------------------------------------
    from .model import nu
    text = l1.get("textUthmani") or ""
    section1 = {
        "textUthmani": text.strip(),
        "revelationType": l1.get("revelationType"),
        "revelationOrder": l1.get("revelationOrder"),
        "canonicalStatus": "mutawātir (transmission)",
        "note": ("the Uthmani text alone. Nothing in this section is interpretive."),
    }

    # ---------------- 2 THE TRADITION --------------------------------------
    # every work, verbatim, in full — not a count
    works: List[Dict[str, Any]] = []
    for ed, byv in (spans or {}).items():
        sp = (byv or {}).get(verse_key)
        if not sp or not sp.get("chars"):
            continue
        scholar = None
        for c in l2.get("classicalTafsir") or []:
            if c.get("editionId") == ed:
                scholar = c
                break
        if not scholar:
            # a span in the store with no matching citation in the record: keep it, but say
            # so. It is still retrieved text with a locator, and dropping it silently would
            # be the reverse of this module's purpose.
            works.append({
                "editionId": ed, "scholar": None, "work": None, "discipline": None,
                "register": None, "locator": sp.get("locator"),
                "citationUrl": sp.get("citationUrl"), "sha256": sp.get("sha256"),
                "chars": sp.get("chars"), "text": sp.get("text"),
                "unmatchedCitation": True,
            })
            continue
        works.append({
            "editionId": ed,
            "scholar": (scholar or {}).get("scholarName"),
            "work": (scholar or {}).get("workTitle"),
            "discipline": (scholar or {}).get("discipline"),
            "register": (scholar or {}).get("register", "zahir"),
            "locator": sp.get("locator"),
            "citationUrl": sp.get("citationUrl"),
            "sha256": sp.get("sha256"),
            "chars": sp.get("chars"),
            "text": sp.get("text"),
        })
    # retained even when the span text is not loaded: the citation still stands
    cited_but_unloaded = [
        c for c in (l2.get("classicalTafsir") or [])
        if c.get("editionId") not in {w["editionId"] for w in works}
    ]
    asbab = []
    if asbab_entry:
        asbab.append({"work": asbab_entry.get("theme"), "sabab": asbab_entry})
    for a in l2.get("asbabCitations") or []:
        asbab.append({"sourceWork": a.get("sourceWork"), "locator": a.get("locator"),
                      "citationUrl": a.get("citationUrl"), "sha256": a.get("contentSha256"),
                      "text": a.get("text")})

    qv = (qiraat or {}).get("variants") or {}
    # per-verse tafsir assembled from complete sources (tafsir_direct), when supplied.
    # These are marked `source_tafsir_direct` so a reader can tell them from span-store
    # works; both are transmitted text with a locator, so both belong here.
    direct = record.get("tafsirDirect") or {}
    direct_works = [
        {"editionId": k, "scholar": v.get("author"), "work": v.get("work"),
         "discipline": "tafsir", "register": "zahir", "locator": v.get("locator"),
         "chars": v.get("chars"), "text": v.get("text"),
         "provenance": v.get("source"), "origin": "source_tafsir_direct"}
        for k, v in (direct.get("works") or {}).items() if v.get("status") == "present"
    ]
    # the classical library from tafsir.app: al-Kashshaf, al-Razi, Ibn Ashur, al-Baydawi,
    # al-Biqa'i, lexicons and qira'at works — one entry per work, each with its own locator.
    app = record.get("tafsirApp") or {}
    store = record.get("tafsirAppStore") or {}
    app_works = [
        {"editionId": f"tafsirapp:{k}", "scholar": v.get("author"), "work": v.get("work"),
         "discipline": v.get("discipline"), "register": "zahir", "locator": v.get("locator"),
         "printedPage": v.get("printedPage"), "chars": v.get("chars"), "text": v.get("text"),
         "provenance": v.get("source") or "tafsir.app", "origin": "source_tafsir_app",
         "verbatimNotice": v.get("verbatimNotice")}
        for k, v in {**(app.get("works") or {}), **(store.get("works") or {})}.items()
        if v.get("status") == "present"
    ]
    section2 = {
        "works": works,
        "directWorks": direct_works,
        "tafsirAppWorks": app_works,
        "citedButTextNotLoaded": cited_but_unloaded,
        "asbab": asbab,
        "qiraat": ({
            "differing": sorted(qv),
            "types": sorted({d.get("type") for d in qv.values() if d.get("type")}),
            "status": "divergence recorded",
        } if qv else {"status": "no source consulted for this verse — NOT 'agrees'"}),
        "registers": {
            "readingIn": ((l3.get("hermeneuticRegister") or {}).get("readingIn")),
            "covered": ((l3.get("hermeneuticRegister") or {}).get("registersCovered")),
            "absent": ((l3.get("hermeneuticRegister") or {}).get("registersAbsent")),
        },
        "note": ("The tradition speaks first and in full. A work listed under "
                 "`citedButTextNotLoaded` is cited and locatable but its text was not "
                 "loaded into this view — the citation stands regardless."),
    }

    # ---------------- 3 THE DISCIPLINES ------------------------------------
    per = rec.get("perDiscipline") or {}
    served = sorted(d for d, v in per.items() if v == "covered")
    silent = sorted(d for d, v in per.items() if v != "covered")
    # word/verse-level science entries from dev.surahapp.com: tajwid, sarf, i'rab, asbab
    # and the two ayah-counting works (al-Dani, al-Ja'bari) that the fawasil gap needed.
    app = record.get("surahApp") or {}
    app_present = app.get("present") or []
    section3 = {
        "served": served,
        "silent": silent,
        "surahApp": {k: {"locator": v.get("locator"), "contributes": v.get("contributes"),
                         "status": v.get("status"), "text": v.get("text")}
                     for k, v in (app.get("projects") or {}).items()
                     if v.get("status") == "present"},
        "surahAppPresent": app_present,
        "silentIsNotAbsence": ("a silent discipline means no work was retrieved for this "
                               "corpus — never that the tradition is silent"),
    }

    # ---------------- 4 THE EVIDENCE (verified, after the tradition) --------
    # A hadith is dalīl, not tafsīr: it follows the exegetical tradition rather than
    # heading it, and only the part whose TEXT was fetched from the collection appears.
    ev = record.get("level4_evidence") or {}
    verified = ev.get("verifiedHadith") or []
    recovered = ev.get("recoveredHadith") or []
    pointers = ev.get("unverifiedPointers") or []
    section_evidence = {
        "verifiedHadith": verified,
        "verifiedCount": len(verified),
        "recoveredByContent": recovered,
        "recoveredCount": len(recovered),
        "pointersRejected": [p for p in pointers if p.get("status") in ("mismatch", "not_found")],
        "pointersUnverifiable": [p for p in pointers if p.get("status") == "unverifiable"],
        "note": ("Only hadith whose text was retrieved from the collection appear under "
                 "`verifiedHadith`. `recoveredByContent` is a narration located by searching "
                 "the collection after a pointer missed — the number there is the "
                 "collection's, not the model's. Pointers whose number resolves to a "
                 "different narration are listed as rejected, not quoted. Absence here means "
                 "'not verified', never 'no hadith exists on this verse'."),
    }

    # ---------------- 5 THE MATHEMATICS (last, narrowed) --------------------
    lf = l4.get("letterFunctionals") or {}
    roots = (l4.get("rootProfile") or {}).get("sequence") or []
    section4 = {
        "header": ("AUXILIARY. Concordance measurements for indexing and retrieval only. "
                   "They carry no interpretive authority and cannot establish ḥukm or "
                   "override the tradition above."),
        "purpose": L4_PERMITTED_PURPOSE[0],
        # what a classical concordance used: a letter index and a root index
        "letterIndex": {
            "count": lf.get("ell"),
            "parikh": (l4.get("parikh") or {}).get("nonzero"),
            "digest": (l4.get("parikh") or {}).get("digest"),
        },
        "rootIndex": {"sequence": roots, "count": len(roots),
                      "note": "for concordance retrieval; the roots are retrieved, not derived"},
        "wordIndex": {
            "count": l4.get("wordCount"),
            "note": "whitespace tokens carrying at least one Σ₂₈ letter",
        },
        "excludedFromVerseView": L4_EXCLUDED,
    }

    return {
        "verseKey": verse_key,
        "order": ORDER,
        "1_text": section1,
        "2_tradition": section2,
        "3_disciplines": section3,
        "4_evidence": section_evidence,
        "5_mathematics": section4,
        "traceableOverlap": sum(c.get("chars") or 0 for c in cited_but_unloaded),
        "note": ("The order is not a presentation choice; it is the hierarchy Ansari "
                 "confirmed (transmitted tafsīr, then language, then auxiliary tools). "
                 "Level 4 is last and narrowed to what a concordance may do."),
    }
