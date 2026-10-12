"""Root-level concordance across the whole Qur'an, from the retrieved morphology.

Morphology is complete (6,214 of 6,236 verses carry roots), so the framework can now do
what a concordance proper does: index every verse by root. This is descriptive — it
reports where a root occurs and how it distributes, and makes no claim about meaning.

The distinction the rest of the framework draws applies here too: a root with no
occurrences in our index means *we have no morphology for those verses* (22 non-lexical
opening verses), not that the root is absent from the Qur'an.
"""
from __future__ import annotations

import collections
from typing import Any, Dict, Iterable, List, Optional, Sequence


def build_root_index(morphology: Dict[str, Dict[str, Dict]]) -> Dict[str, Any]:
    """root -> verses carrying it. ``morphology`` is {surah: {verseKey: {roots: [...]}}}."""
    index: Dict[str, List[str]] = collections.defaultdict(list)
    verses_with_roots = 0
    for surah, verses in morphology.items():
        for vk, rec in (verses or {}).items():
            roots = rec.get("roots") or []
            if roots:
                verses_with_roots += 1
            for r in set(roots):
                index[r].append(vk)
    return {"index": {r: sorted(v) for r, v in index.items()},
            "versesWithRoots": verses_with_roots}


def _surah_of(vk: str) -> str:
    return vk.split(":")[0]


def summarise(root_index: Dict[str, Any], top: int = 12) -> Dict[str, Any]:
    """Inventory statistics: size, Zipf shape, hapax roots, surah spread."""
    idx = root_index["index"]
    counts = {r: len(v) for r, v in idx.items()}
    n = len(counts) or 1
    hapax = [r for r, c in counts.items() if c == 1]
    total = sum(counts.values())
    # spread: how many distinct surahs does each root appear in?
    spread = {r: len({_surah_of(v) for v in vs}) for r, vs in idx.items()}
    by_source = collections.Counter(_surah_of(v) for vs in idx.values() for v in vs)
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        "distinctRoots": n,
        "verseRootTokens": total,
        "hapaxRoots": len(hapax),
        "hapaxShare": round(len(hapax) / n, 4),
        "topRoots": [{"root": r, "verses": c, "surahs": spread[r]} for r, c in ordered[:top]],
        "rootsBySurahTop": by_source.most_common(8),
        "versesWithRoots": root_index["versesWithRoots"],
        "note": ("Descriptive index only. A root absent from the index means we hold no "
                 "morphology for those verses, not that the root is absent from the "
                 "Qur'an."),
    }


def cooccurrence(root_index: Dict[str, Any], top: int = 20) -> Dict[str, Any]:
    """Which roots share verses most often — a lexical co-occurrence structure.

    Reported as measured counts of shared verse membership; no semantic claim is made
    about why two roots co-occur.
    """
    pairs: collections.Counter = collections.Counter()
    for r, verses in root_index["index"].items():
        if len(verses) > 400:                     # skip near-ubiquitous roots
            continue
        vs = set(verses)
        for r2, verses2 in root_index["index"].items():
            if r2 <= r or len(verses2) > 400:
                continue
            shared = len(vs & set(verses2))
            if shared >= 3:
                pairs[(r, r2)] = shared
    return {"pairs": [{"roots": list(k), "sharedVerses": v} for k, v in pairs.most_common(top)],
            "note": "shared verse membership only; no semantic claim"}
