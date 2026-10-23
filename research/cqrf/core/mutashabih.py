"""Mutashābih lafẓī: verses that resemble one another in wording, and how they differ.

Two senses of *mutashābih* must not be confused:

  * **semantic** (Āl ʿImrān 3:7) — verses whose meaning is not plain. That is a judgement,
    and nothing here derives it.
  * **verbal** (mutashābih al-lafẓ — al-Kirmānī's *al-Burhān*, Ibn al-Zubayr's *Milāk
    al-Taʾwīl*) — verses that repeat with small changes. The *pairs* and the *kind of
    change* are structural facts about the text and can be computed exactly.

This module computes the second, and only the second. For every pair of verses whose word
sequences are near-identical it records the difference, classified by the categories the
mutashābih literature uses:

    tikrar           identical wording (exact repetition)
    taqdim_takhir    same words, different order
    ziyada_naqs      a word present in one and absent in the other
    tarif_tankir     the same word with and without the article
    sigha            the same root in a different form (number, person, pattern)
    harf             one particle exchanged for another (و / ف / ثم …)
    ibdal            one word exchanged for a word of a different root

What is NOT here: *why* the wording differs (tawjīh al-mutashābih), which is the content of
those books and is not available as a structured source. Every pair carries
`explanation: None` and `basis: "computed"`.
"""
from __future__ import annotations

import re
import sqlite3
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Tuple

DB = Path(__file__).resolve().parents[3] / "data" / "external" / "quran_tafsircenter.db"

_DIAC = re.compile("[ً-ْٰۖ-ۭ]")
PARTICLES = {"و", "ف", "ثم", "او", "بل", "لكن", "ان", "ان", "لا", "ما", "لم", "لن", "قد",
             "في", "من", "على", "الى", "عن", "ب", "ل"}
MIN_WORDS = 4
MIN_RATIO = 0.75
MIN_RATIO_LONG = 0.6  # long verses can differ in several places and still be one pair

Verse = Tuple[int, int]


def _norm(w: str) -> str:
    w = _DIAC.sub("", w or "")
    return (w.replace("ٱ", "ا").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
             .replace("ى", "ي").replace("ة", "ه"))


@lru_cache(maxsize=1)
def _verses() -> Dict[Verse, List[Tuple[str, str]]]:
    """(surah, ayah) → [(normalised word, root)] in order."""
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT surahNo, ayahNo, wordNo, wordText, coalesce(root,'') "
                           "FROM word_statistics ORDER BY surahNo, ayahNo, wordNo").fetchall()
    finally:
        con.close()
    out: Dict[Verse, List[Tuple[str, str]]] = defaultdict(list)
    for s, a, _, w, r in rows:
        out[(s, a)].append((_norm(w), r))
    return dict(out)


def _strip_article(w: str) -> str:
    return re.sub(r"^([وفبلك]?)ال", r"\1", w)


def classify(a: List[Tuple[str, str]], b: List[Tuple[str, str]]) -> List[Dict[str, Any]]:
    """The differences between two word sequences, in mutashābih categories."""
    wa, wb = [x[0] for x in a], [x[0] for x in b]
    if wa == wb:
        return [{"type": "tikrar"}]
    if sorted(wa) == sorted(wb):
        return [{"type": "taqdim_takhir"}]
    diffs: List[Dict[str, Any]] = []
    for op, i1, i2, j1, j2 in SequenceMatcher(a=wa, b=wb, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        left, right = wa[i1:i2], wb[j1:j2]
        if op in ("insert", "delete"):
            diffs.append({"type": "ziyada_naqs", "a": left, "b": right})
            continue
        diffs.extend(_classify_span(a[i1:i2], b[j1:j2]))
    return diffs


def _stem(w: str) -> str:
    return _strip_article(re.sub(r"^[وف](?=..)", "", w))


def _word_type(x: Tuple[str, str], y: Tuple[str, str]) -> str:
    if _strip_article(x[0]) == _strip_article(y[0]):
        return "tarif_tankir"
    if _stem(x[0]) == _stem(y[0]):
        return "harf"  # the attached conjunction differs: وَقَالُوا / فَقَالُوا
    if x[0] in PARTICLES and y[0] in PARTICLES:
        return "harf"
    if x[1] and x[1] == y[1]:
        return "sigha"
    return "ibdal"


def _classify_span(left: List[Tuple[str, str]], right: List[Tuple[str, str]]) -> List[Dict[str, Any]]:
    """A replaced span, re-aligned on stems so that وكلا/فكلا is a particle, not a new word."""
    out: List[Dict[str, Any]] = []
    sm = SequenceMatcher(a=[_stem(w) for w, _ in left], b=[_stem(w) for w, _ in right],
                         autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        L, R = left[i1:i2], right[j1:j2]
        if op == "equal":
            for x, y in zip(L, R):
                if x[0] != y[0]:
                    out.append({"type": _word_type(x, y), "a": [x[0]], "b": [y[0]]})
        elif op in ("insert", "delete"):
            out.append({"type": "ziyada_naqs", "a": [w for w, _ in L], "b": [w for w, _ in R]})
        elif len(L) == len(R):
            for x, y in zip(L, R):
                out.append({"type": _word_type(x, y), "a": [x[0]], "b": [y[0]]})
        else:
            out.append({"type": "ibdal", "a": [w for w, _ in L], "b": [w for w, _ in R]})
    return out


@lru_cache(maxsize=1)
def pairs() -> List[Dict[str, Any]]:
    """All near-identical verse pairs. Candidates share a rare 3-word shingle."""
    vs = _verses()
    shingles: Dict[Tuple[str, ...], List[Verse]] = defaultdict(list)
    for v, ws in vs.items():
        words = [w for w, _ in ws]
        for i in range(len(words) - 2):
            shingles[tuple(words[i:i + 3])].append(v)
    cand = set()
    for owners in shingles.values():
        uniq = sorted(set(owners))
        if 1 < len(uniq) <= 40:  # a shingle in >40 verses is formulaic, not a resemblance
            cand.update(combinations(uniq, 2))
    out = []
    for x, y in sorted(cand):
        a, b = vs[x], vs[y]
        wa, wb = [w for w, _ in a], [w for w, _ in b]
        if wa == wb or min(len(a), len(b)) < MIN_WORDS:
            continue  # exact repeats are grouped by `repetitions()`, not paired
        r = SequenceMatcher(a=wa, b=wb, autojunk=False).ratio()
        if r < (MIN_RATIO_LONG if min(len(a), len(b)) >= 8 else MIN_RATIO):
            continue
        out.append({"a": f"{x[0]}:{x[1]}", "b": f"{y[0]}:{y[1]}", "ratio": round(r, 3),
                    "differences": classify(a, b), "basis": "computed",
                    "explanation": None})
    return out


@lru_cache(maxsize=1)
def repetitions() -> List[Dict[str, Any]]:
    """Verses repeated word for word (tikrār), grouped: 55:13 and its 30 repeats are one group."""
    by_text: Dict[Tuple[str, ...], List[Verse]] = defaultdict(list)
    for v, ws in _verses().items():
        by_text[tuple(w for w, _ in ws)].append(v)
    return [{"type": "tikrar", "verses": [f"{s}:{a}" for s, a in sorted(vs)],
             "words": len(t), "basis": "computed"}
            for t, vs in sorted(by_text.items(), key=lambda kv: sorted(kv[1])[0])
            if len(vs) > 1]


def for_verse(surah: int, ayah: int) -> Dict[str, Any]:
    v = f"{surah}:{ayah}"
    return {"verse": v, "pairs": [p for p in pairs() if v in (p["a"], p["b"])],
            "repeatedIn": next((g["verses"] for g in repetitions() if v in g["verses"]), [])}


def coverage() -> Dict[str, Any]:
    ps = pairs()
    types = Counter(d["type"] for p in ps for d in p["differences"])
    verses = {p["a"] for p in ps} | {p["b"] for p in ps}
    reps = repetitions()
    return {"pairs": len(ps), "versesInAPair": len(verses),
            "repetitionGroups": len(reps),
            "versesRepeatedVerbatim": sum(len(g["verses"]) for g in reps),
            "crossSurahPairs": sum(1 for p in ps if p["a"].split(":")[0] != p["b"].split(":")[0]),
            "differenceTypes": dict(types), "explanationsDerived": 0,
            "thresholds": {"minWords": MIN_WORDS, "minRatio": MIN_RATIO,
                           "minRatioLong": MIN_RATIO_LONG}}
