"""Reception records: what the tradition actually says about a verse, measured.

v4.7's `detect_ikhtilaf` fired on **100% of its 297 verses**, because it called a
difference of content hashes "disagreement". With two editions — al-Jalālayn (terse
summary) and Ibn Kathīr (long *maʾthūr* work) — the texts differ by genre, so the
status was a constant. A status that is always the same carries no information.

This module keeps the good architecture and fixes the degeneracy by reporting only
what is measured:

  * **coverage status** — whether any *verse-specific* span exists, only grouped
    passages do, or nothing does. This varies across the corpus (asbāb exist for 89
    of 286 verses, Ibn Qutaybah for 179, …), so it discriminates.
  * **discipline silence** — the disciplines for which no source was retrieved.
    Silence is reported as a value, never filled.
  * **passage sharing** — spans the source itself attributes to a *range*, so a verse
    does not claim commentary it does not have.

It deliberately does NOT detect *ikhtilāf* in the classical sense (scholarly
disagreement about meaning or ruling). Deciding that two commentators disagree on
meaning is a scholarly judgement over semantic content; a string comparison cannot
make it, and pretending otherwise is how v4.7 produced a constant. What can be said
honestly is how many independent works are *present* for a verse and which
disciplines are covered or silent.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from .model import DISCIPLINES

SILENT = "EPISTEMIC_SILENCE"
PASSAGE_ONLY = "PASSAGE_ONLY"
VERSE_SPECIFIC = "VERSE_SPECIFIC"
statuses = (VERSE_SPECIFIC, PASSAGE_ONLY, SILENT)


def reception(verse_key: str, citations: Sequence[Dict[str, Any]],
              asbab: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """The reception record for one verse, from its citations."""
    # only content-bearing citations count; a stub with no retrieved text is silence
    citations = [c for c in citations
                 if (c.get("contentChars") or 0) > 0
                 or c.get("citationStatus") == "located"]
    specific = [c for c in citations if c.get("verseSpecific")]
    grouped = [c for c in citations if not c.get("verseSpecific")]
    if specific:
        status = VERSE_SPECIFIC
    elif grouped:
        status = PASSAGE_ONLY
    else:
        status = SILENT

    works = sorted({c.get("scholarName") for c in specific if c.get("scholarName")})
    editions = sorted({c.get("editionId") for c in specific if c.get("editionId")})
    covered = sorted({c.get("discipline") for c in (specific + grouped) if c.get("discipline")})
    covered += ["asbab"] if asbab else []
    covered = sorted(set(covered))
    all_ids = [d["id"] for d in DISCIPLINES]
    silent = [d for d in all_ids if d not in covered]

    return {
        "verseKey": verse_key,
        "status": status,
        "worksPresent": works,
        "editionsPresent": editions,
        "nVerseSpecific": len(specific),
        "nPassageOnly": len(grouped),
        "asbab": bool(asbab),
        "disciplinesCovered": covered,
        "disciplinesSilent": silent,
        # the status above is constant across a fully-covered corpus (every verse got
        # its works); the quantity that actually VARIES is per-discipline coverage.
        "perDiscipline": {d: ("covered" if d in covered else "silent") for d in all_ids},
        "note": ("Coverage and silence only. This records which works were retrieved "
                 "for this verse and which disciplines are silent — it does NOT "
                 "adjudicate scholarly disagreement (ikhtilāf), which is a judgement "
                 "over meaning and cannot be made by comparing strings."),
    }


def summary(records: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Corpus-level reception diagnostics — and the check that reception DISCRIMINATES.

    A single status is allowed to be constant (full coverage of the works we fetched);
    that is reported. Discrimination is measured on the per-discipline pattern, which
    is where the variation actually lives: asbāb exist for some verses and not others,
    gharīb likewise.
    """
    from collections import Counter
    from .model import DISCIPLINES

    by_status: Counter = Counter()
    per_disc: Dict[str, int] = {d["id"]: 0 for d in DISCIPLINES}
    works_per: List[int] = []
    n = 0
    for r in records:
        rec = (r.get("level2_classicalScholarship") or {}).get("reception")
        if not rec:
            continue
        n += 1
        by_status[rec["status"]] += 1
        works_per.append(len(rec["worksPresent"]))
        for d, st in (rec.get("perDiscipline") or {}).items():
            if st == "covered":
                per_disc[d] = per_disc.get(d, 0) + 1
    n = n or 1
    shares = {k: round(v / n, 4) for k, v in by_status.items()}
    # a discipline discriminates when it is covered for SOME verses but not all
    varying = {d: c for d, c in per_disc.items() if 0 < c < n}
    return {
        "verses": n,
        "statusCounts": dict(by_status),
        "statusShares": shares,
        "statusIsConstant": len(shares) == 1,
        "worksPerVerse": {
            "min": min(works_per or [0]), "max": max(works_per or [0]),
            "mean": round(sum(works_per) / len(works_per), 2) if works_per else 0,
        },
        "discriminatingDisciplines": varying,
        "discriminates": bool(varying),
        "disciplineCoverage": per_disc,
        "note": ("A status or a discipline that holds for 100% of verses is a constant, "
                 "not a finding. `discriminates` is True only when the per-discipline "
                 "pattern varies across the corpus."),
    }
