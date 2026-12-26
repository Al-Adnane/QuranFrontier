"""Ansari's LIVE retrieval over MCP — what it returns, and what that is worth.

Measured 2026-10-21 (probe transcript: `out/ansari_probe/`). Two layers, two answers.

  THE SERVER LAYER (statement-level). `mcp.ansari.chat` is stateless and exposes exactly
  ONE tool, `answer_islamic_question`, with ZERO resources and ZERO prompts. Whatever the
  model writes is prose; nothing in the reply identifies a retrieval hit.

  THE TOOL LAYER (passage-level, reachable only through that one tool). Ansari's internal
  tools route to real indexes — `search_hadith` over Kalimat (`sunnah_lk`, with `grade_en`),
  `search_quran` over Quran.com — and per-verse prompts do return collection + number +
  grade. So the retrieval is real and verse-specific in practice, even though Ansari
  denied it when asked in the abstract (it also had a different tool set in that session).

What this module is, and is not. It RECORDS consultations. A consultation is
`generatedBy: model` no matter how many hadith numbers appear in it: the model chooses
which retrieved rows to place in its prose, and a pipeline that treated that prose as a
retrieved row would be laundering generation as retrieval. So:

  * text and locators are stored verbatim, with the prompt that produced them;
  * locators are extracted as POINTERS (collection, number, grade);
  * a pointer is `unverified` until checked against the collection itself — at which
    point the *collection*, not Ansari, becomes the Level-2 source;
  * a consultation can never stand in for a manuscript.

Refused: filling a Level-2 tafsir field from an Ansari reply, and any "this is what
al-Ṭabarī said" construction built from paraphrase.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ..tools import ansari_probe as probe
from ..tools.ansari_probe import AnsariProbeError  # re-exported for callers
from . import ansari as A
from . import hadith_ref as _HR

# ---- collections Ansari's hadith index covers, as named in its replies -------------
COLLECTIONS: Dict[str, str] = {
    "bukhari": "Sahih al-Bukhari", "sahih al-bukhari": "Sahih al-Bukhari",
    "muslim": "Sahih Muslim", "sahih muslim": "Sahih Muslim",
    "abu dawud": "Sunan Abi Dawud", "abu daud": "Sunan Abi Dawud",
    "abi dawud": "Sunan Abi Dawud", "abudaud": "Sunan Abi Dawud",
    "tirmidhi": "Jamiʿ al-Tirmidhi", "tirmizi": "Jamiʿ al-Tirmidhi",
    "at-tirmidhi": "Jamiʿ al-Tirmidhi",
    "nasai": "Sunan al-Nasa'i", "nasa'i": "Sunan al-Nasa'i", "nasāʾī": "Sunan al-Nasa'i",
    "nasaa": "Sunan al-Nasa'i", "nisa'i": "Sunan al-Nasa'i",
    "ibn maja": "Sunan Ibn Majah",
    "ibnmaja": "Sunan Ibn Majah", "ahmad": "Musnad Ahmad",
    "malik": "Muwatta Malik", "bukhari_adab": "al-Adab al-Mufrad",
}
# longest alias first, so "sahih al-bukhari" wins over "bukhari" and the grade scan does
# not see a stray "sahih" left behind by the shorter match
_ALIASES_LONGEST_FIRST = sorted(COLLECTIONS.items(), key=lambda kv: -len(kv[0]))

_GRADE_RE = re.compile(r"\b(sahih[- ]?authentic|sahih|hasan[- ]?good|hasan|daif[- ]?weak|daif)\b",
                       re.IGNORECASE)
# "Bukhari 2311", "Sahih Muslim 1234", "Hadith 5010". The number must follow a word, not a
# list marker: in "1. **Bukhari 1916**" the "1" is the bullet, and reading it as a hadith
# number yields a textbook of wrong pointers.
_NUM_RE = re.compile(r"[A-Za-zʿʾ'][\s*_]*(\d{1,5})(?![\d:])")


# The reference list that closes a reply carries the narration itself:
#   [1] AbuDaud - Chapter 14: Fasting, Hadith 2179 (Grade: Hasan Sahih) (LK id 3_14_767_2179)
#       Arabic: ...
#       English: ...
_CITATION_RE = re.compile(
    r"^[ \t]*\[\d+\][ \t]*(?P<name>[^\n]+?)[ \t]+-[ \t]+[^\n]*?\bHadith[ \t]+(?P<num>\d{1,5})\b(?P<rest>[^\n]*)"
    r"(?:\n[ \t]*Arabic:[ \t]*(?P<ar>[^\n]*))?(?:\n[ \t]*English:[ \t]*(?P<en>[^\n]*))?", re.MULTILINE)


def _norm_grade(g: str) -> str:
    g = g.lower()
    if "sahih" in g:
        return "sahih"
    if "hasan" in g:
        return "hasan"
    return "daif"


def _arabic_part(line: str) -> str:
    """The Arabic run inside a mixed claim line, or '' when the line has none.

    Used before any translation: when the reply already carries the matn's own words, the
    comparison is Arabic-to-Arabic and no model call is needed.
    """
    runs = re.findall(r"[\u0600-\u06FF][\u0600-\u06FF\s\u064B-\u065F\u0670]*", line)
    runs = [r.strip() for r in runs]
    runs = [r for r in runs if len(r) >= 8]
    return max(runs, key=len) if runs else ""


def extract_locators(answer: str) -> List[Dict[str, Any]]:
    """Pull (collection, number, grade) pointers out of a consultation.

    These are POINTERS to be verified against the collection, not citations. A reply that
    names a collection without a number, or a number without a collection, yields nothing —
    half a locator cannot be checked, so it is not recorded as one.

    The collection may be named on the bullet line itself ("**Bukhari 2311** (Sahih)") or
    on a heading line just above it ("**1. Sahih al-Bukhari:**"), so a recent heading is
    carried forward for a few lines before it goes stale.
    """
    out: List[Dict[str, Any]] = []
    seen = set()

    def add(coll: str, num: str, grade, raw: str, claim_ar: str) -> None:
        if (coll, num) in seen:
            return
        seen.add((coll, num))
        out.append({
            "collection": coll,
            "number": num,
            "grade": _norm_grade(grade.group(1)) if grade else "ungraded",
            "rawLine": raw,
            # Arabic first: this is the language of every collection and every matn, so
            # a pointer that carries Arabic is scored without any translation step.
            "claimArabic": claim_ar,
            "claimIsArabic": bool(claim_ar),
            "status": "unverified",
            "verification": ("pointer only. Check the number and grade against the collection "
                             "before citing; the collection then becomes the source, not Ansari."),
        })

    # The reference list first: it quotes the narration, so its pointers are the most checkable.
    def citation(m) -> str:
        name = m["name"].lower()
        coll = next((c for a, c in _ALIASES_LONGEST_FIRST if a in name), None)
        if coll:
            add(coll, m["num"], _GRADE_RE.search(m["rest"]),
                (m["en"] or m["ar"] or m[0]).strip(), (m["ar"] or "").strip())
        return ""
    answer = _CITATION_RE.sub(citation, answer)

    heading: Optional[str] = None
    gap = 0
    for line in answer.splitlines():
        low = line.lower()
        found = [(low.find(a), a, canon) for a, canon in _ALIASES_LONGEST_FIRST if a in low]
        # "Bukhari 2311 (Sahih) and Muslim 1091 (Sahih)" carries two pointers on one line;
        # keep only the leftmost match per collection, in the order they appear.
        names = []
        for pos, a, canon in sorted(found):
            if a not in [x[1] for x in names]:
                names.append((pos, a, canon))
        # "Sahih al-Bukhari" contains "sahih": strip the collection name before grading,
        # or every heading reads as a grade and no heading is ever recognised as one.
        rest = low
        for _pos, a, _c in names:
            rest = rest.replace(a, " ")
        grade = _GRADE_RE.search(rest)
        nums = _NUM_RE.findall(line)

        named = names[0][2] if names else None
        if named and not grade:
            heading, gap = named, 0          # "Sahih al-Bukhari:" heading with no number
            continue
        if not nums:
            gap += 1                         # heading decays after three missed lines
            if gap > 3:
                heading = None
            continue

        if names:
            # pair each number with the collection named IMMEDIATELY before it. A line like
            # "Nasa'i 2168 (Sahih): Similar to Tirmidhi 3119" names two collections, and
            # taking the first would file a Nasa'i hadith under Tirmidhi. Further numbers
            # after the last collection name belong to that same collection (Muslim's own
            # cross-references), unless another collection is named in between.
            pairs = []
            for m in _NUM_RE.finditer(line):
                before = [(pos, c) for pos, _a, c in names if pos < m.start(1)]
                if before:
                    pairs.append((max(before)[1], m.group(1)))
        else:
            coll = heading if gap <= 3 else None
            if not coll:
                gap += 1
                continue
            pairs = [(coll, n) for n in nums]

        for coll, num in pairs:
            add(coll, num, grade, line.strip(), _arabic_part(line))
        if named:
            heading, gap = named, 0
    return out


def per_verse(surah: int, ayah: int, question: Optional[str] = None,
              *, timeout: float = 180.0) -> Dict[str, Any]:
    """One per-verse consultation, recorded with its pointers and its limits."""
    q = question or (
        f"For Quran {surah}:{ayah} only: list authentic hadith specifically about this verse "
        f"with collection, number and grade, each with a one-line content. Then, separately, "
        f"say whether you have any located mufassir passage (work, volume, page) for it; "
        f"if not, write NO_LOCATED_TAFSIR_PASSAGE.")
    rec = probe.ask(q, timeout=timeout)
    locs = extract_locators(rec["answer"])
    return {
        "surah": surah, "ayah": ayah,
        "consultation": rec,
        "hadithPointers": locs,
        "pointerCount": len(locs),
        "noLocatedTafsir": "NO_LOCATED_TAFSIR_PASSAGE" in rec["answer"],
        "entersLevel2": False,
        "reason": ("Ansari is consulted, never cited as transmitted text. Pointers become "
                   "citations only after the collection itself is checked."),
    }


def status() -> Dict[str, Any]:
    return {
        "endpoint": "https://mcp.ansari.chat/mcp",
        "transport": "streamable HTTP, stateless (no session id issued)",
        "tools": ["answer_islamic_question"],
        "resources": 0, "prompts": 0,
        "internalToolsObserved": ["search_quran", "search_hadith"],
        "generatedBy": "model",
        "role": A.SOURCE,
        "note": A.NOTE,
        "measured": "2026-10-21",
    }


# ---------------------------------------------------------------------------
# The pipeline: ask → extract pointers → verify → keep only what the collection says.
def evidence_for_verse(surah: int, ayah: int, *, timeout: float = 180.0,
                       verify: bool = True) -> Dict[str, Any]:
    """Build a verse's `level4_evidence` block.

    Three outcomes per pointer, and they are not interchangeable:

      verified      the collection's text was fetched and it matches the pointer's claim.
                    The COLLECTION'S text is what goes into `verifiedHadith`.
      mismatch /
      not_found     the pointer names a hadith that says something else. Kept in
                    `unverifiedPointers` so the error is visible, never quoted.
      unverifiable  no edition is available for that collection (e.g. Musnad Ahmad).
    """
    from . import hadith_ref as HR

    rec = per_verse(surah, ayah, timeout=timeout)
    pointers = rec["hadithPointers"]
    checked: List[Dict[str, Any]] = []
    if verify and pointers:
        checked = HR.verify_all(pointers)["results"]
    verified = []
    recovered = []
    rejected = []
    for c in checked:
        if c["status"] == "verified":
            verified.append({
                "collection": c["collection"],
                "number": c["number"],
                "gradeInCollection": c.get("collectionGrade"),
                "text": c.get("collectionText"),
                "matchScore": c.get("matchScore"),
                "source": (f"{c['collection']} via " + ("Kalimat, the index Ansari itself searches"
                           if c.get("numbering") == "kalimat" else "fawazahmed0/hadith-api")),
                "numbering": c.get("numbering"),
                "trail": "Ansari supplied the pointer; the collection supplied the text.",
            })
            continue
        rejected.append(c)
        if verify and c["status"] in ("mismatch", "not_found"):
            # the number is wrong, but the narration may still exist here
            for r in _HR.find_in_collection(c["collection"], c.get("rawLine", "")):
                recovered.append({**r,
                                  "pointerGiven": f"{c['collection']} {c['number']}",
                                  "trail": ("pointer missed; narration located by content "
                                            "search inside the same collection")})
    # a recovered narration may also sit in a collection no pointer named
    seen_text = {v["text"][:120] for v in verified}
    deduped = []
    low_confidence = []
    for r in recovered:
        key = r["text"][:120]
        if key in seen_text:
            continue
        seen_text.add(key)
        (deduped if r.get("confidence") == "high" else low_confidence).append(r)

    return {
        "surah": surah, "ayah": ayah,
        "verifiedHadith": verified,
        "recoveredHadith": deduped,
        "lowConfidenceRecoveries": low_confidence,
        "unverifiedPointers": rejected,
        "consultation": {"question": rec["consultation"]["question"],
                         "latencySec": rec["consultation"]["latencySec"],
                         "noLocatedTafsir": rec["noLocatedTafsir"],
                         "rawAnswer": rec["consultation"]["answer"]},
        "note": ("Yields hadith, never tafsīr. Measured 2026-10-21: Ansari returns "
                 "NO_LOCATED_TAFSIR_PASSAGE for every classical-work request, so this "
                 "module cannot fill a Level-2 field and does not try."),
    }
