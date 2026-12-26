"""Reconcile the LK Hadith Corpus against our reference edition, number by number.

Why this exists. LK is the only public corpus that splits isnād from matn and aligns Arabic with
English, but it is scraped from sunnah.com — the same textual family as our reference edition
(fawazahmed0, also sunnah.com-derived). So it is **not an independent witness**: agreement proves
neither text is right, only that they are the same lineage, re-segmented. What a reconciliation can
establish is structural: which hadith numbers exist on each side, whether the matn LK isolates is
found in the reference text, and where the gaps are.

That distinction is the receipt's `doesNotEstablish`, and it is the reason this is a measurement
and not a validation.

    python3.14 -m research.cqrf.core.lk_hadith --write
    python3.14 -m research.cqrf.core.lk_hadith --check
"""
from __future__ import annotations

import csv
import glob
import hashlib
import json
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[3]
LK_DIR = ROOT / "data" / "external" / "lk_hadith" / "Bukhari"
LK_COMMIT = "c45fa64aa40bf1d4a34b9b35359640a583b02881"
REFERENCE = ROOT / "research" / "data" / "hadith_cache" / "ara-bukhari.1.json"
OUT = ROOT / "research" / "cqrf" / "data" / "lk_bukhari_reconciliation.json"

_HARAKAT = re.compile(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]")
# Arabic punctuation lives inside the Arabic block, so it needs its own pass
_AR_PUNCT = re.compile(r"[\u060C\u061B\u061F\u06D4\u066A-\u066D\u00AB\u00BB"
                       r"\u2018\u2019\u201C\u201D]")
_PUNCT = re.compile(r"[^\w\u0600-\u06FF\s]", re.UNICODE)
_ALEF = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه"})


def normalize_arabic(s: str) -> str:
    """Strip diacritics and tatweel, unify alef/ya/ta-marbuta, drop punctuation, collapse space.

    Conservative on purpose: no stemming, no letter transposition. Two matns that differ only in
    vocalisation must compare equal; two that differ in wording must not.
    """
    s = _HARAKAT.sub("", s or "")
    s = s.translate(_ALEF)
    s = _AR_PUNCT.sub(" ", s)
    s = _PUNCT.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def _number(v: str) -> int | None:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def load_lk(directory: Path = LK_DIR) -> Dict[int, Dict[str, Any]]:
    """{hadith number: record} from the per-chapter CSVs; first occurrence wins."""
    idx: Dict[int, Dict[str, Any]] = {}
    duplicates = 0
    total = 0
    unnumbered = 0
    files = sorted(glob.glob(str(directory / "*.csv")))
    for f in files:
        with open(f, encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                total += 1
                n = _number(row.get("Hadith_number", ""))
                if n is None:
                    unnumbered += 1
                    continue
                if n in idx:
                    duplicates += 1
                    continue
                idx[n] = {
                    "number": n,
                    "arabic_matn": row.get("Arabic_Matn") or "",
                    "arabic_isnad": row.get("Arabic_Isnad") or "",
                    "english_matn": row.get("English_Matn") or "",
                    "grade": (row.get("English_Grade") or "").strip(),
                    "chapter": row.get("Chapter_English") or "",
                    "section": row.get("Section_English") or "",
                    "file": Path(f).name,
                }
    idx["__duplicates__"] = duplicates          # type: ignore[assignment]
    idx["__files__"] = len(files)               # type: ignore[assignment]
    idx["__total__"] = total                    # type: ignore[assignment]
    idx["__unnumbered__"] = unnumbered          # type: ignore[assignment]
    return idx


def load_reference() -> Dict[int, str]:
    """{hadith number: full Arabic text} from the cached reference edition."""
    d = json.loads(REFERENCE.read_text(encoding="utf-8"))
    out: Dict[int, str] = {}
    for h in d.get("hadiths") or []:
        n = _number(str(h.get("hadithnumber")))
        if n is not None:
            out[n] = h.get("text") or ""
    return out


def _tokens(s: str) -> set[str]:
    return set(normalize_arabic(s).split())


def containment(matn: str, reference: str) -> float:
    """Share of the matn's tokens that appear in the reference text.

    LK isolates the matn; the reference carries isnād + matn. Containment asks the right
    question — is the isolated matn present in the full text? — and is robust to the extra chain.
    """
    a, b = _tokens(matn), _tokens(reference)
    return len(a & b) / len(a) if a else 0.0


# tokens present in almost every hadith: useless for locating a narration
_COMMON = _tokens(
    "قال حدثنا اخبرنا عن بن ابي رسول الله صلي عليه وسلم النبي انه كان هذا هذه الذي "
    "من في ثم عن ان لا ما هو هي به عليه قالوا فقالت فقال رضي عنهما"
)


def _index(reference: Dict[int, str]) -> Dict[str, set[int]]:
    post: Dict[str, set[int]] = {}
    for n, text in reference.items():
        for t in _tokens(text):
            post.setdefault(t, set()).add(n)
    return post


def best_match(matn: str, post: Dict[str, set[int]], ref_tokens: Dict[int, set[str]]
               ) -> Tuple[float, int | None]:
    """The reference entry that best contains this matn, anywhere in the collection.

    Numbering differs between editions — measured here: LK 400 is the reference's 401 — so a
    same-number comparison alone understates agreement and hides the drift.
    """
    a = _tokens(matn) - _COMMON
    if not a:
        return 0.0, None
    rare = sorted(a, key=lambda t: len(post.get(t, ())))
    candidates: set[int] | None = None
    for t in rare[:3]:
        hits = post.get(t, set())
        candidates = hits if candidates is None else (candidates & hits)
        if not candidates:
            break
    if not candidates:
        candidates = set().union(*(post.get(t, set()) for t in rare[:3]))
    best, best_n = 0.0, None
    for n in candidates:
        b = ref_tokens[n]
        c = len(a & b) / len(a) if a else 0.0
        if c > best:
            best, best_n = c, n
    return best, best_n


def build() -> Dict[str, Any]:
    lk = load_lk()
    ref = load_reference()
    duplicates = int(lk.pop("__duplicates__"))
    files = int(lk.pop("__files__"))
    total = int(lk.pop("__total__"))
    unnumbered = int(lk.pop("__unnumbered__"))
    lk_numbers = set(int(k) for k in lk)
    ref_numbers = set(ref)

    common = sorted(lk_numbers & ref_numbers)
    lk_only = sorted(lk_numbers - ref_numbers)
    ref_only = sorted(ref_numbers - lk_numbers)

    scores: List[Tuple[int, float]] = [
        (n, containment(lk[n]["arabic_matn"], ref[n])) for n in common
    ]
    values = [s for _, s in scores]
    exact = sum(1 for s in values if s >= 0.999)
    ge90 = sum(1 for s in values if 0.9 <= s < 0.999)
    mid = sum(1 for s in values if 0.7 <= s < 0.9)
    low = [(n, round(s, 3)) for n, s in scores if s < 0.7]
    low.sort(key=lambda x: x[1])

    # Best match anywhere: measures numbering drift rather than textual disagreement.
    post = _index(ref)
    ref_tokens = {n: _tokens(t) for n, t in ref.items()}
    best_scores: List[Tuple[int, float, int | None]] = []
    for n in sorted(lk_numbers):
        b, bn = best_match(lk[n]["arabic_matn"], post, ref_tokens)
        best_scores.append((n, b, bn))
    bvalues = [b for _, b, _ in best_scores]
    best90 = sum(1 for b in bvalues if b >= 0.9)
    offsets = [bn - n for n, b, bn in best_scores if b >= 0.9 and bn is not None]
    offset_hist: Dict[str, int] = {}
    for o in offsets:
        offset_hist[str(o)] = offset_hist.get(str(o), 0) + 1
    top_offsets = sorted(offset_hist.items(), key=lambda kv: -kv[1])[:6]

    examples = []
    for n, s in low[:5]:
        bn = next(bn for nn, b, bn in best_scores if nn == n)
        examples.append({
            "number": n,
            "sameNumberContainment": round(s, 3),
            "bestNumber": bn,
            "bestContainment": round(next(b for nn, b, _ in best_scores if nn == n), 3),
            "lk_matn": normalize_arabic(lk[n]["arabic_matn"])[:140],
            "referenceSameNumber": normalize_arabic(ref[n])[:140],
        })

    empty_matn = sum(1 for n in lk_numbers if not lk[n]["arabic_matn"].strip())
    empty_isnad = sum(1 for n in lk_numbers if not lk[n]["arabic_isnad"].strip())
    grades: Dict[str, int] = {}
    for n in lk_numbers:
        g = lk[n]["grade"] or "unstated"
        grades[g] = grades.get(g, 0) + 1

    body: Dict[str, Any] = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "source": {
            "lk": {"path": LK_DIR.relative_to(ROOT).as_posix(), "commit": LK_COMMIT,
                   "obtain": ("git clone --depth 1 --filter=blob:none --sparse "
                              "https://github.com/ShathaTm/LK-Hadith-Corpus && "
                              "cd LK-Hadith-Corpus && git sparse-checkout set Bukhari"),
                   "files": files, "rowsRead": total,
                   "rowsWithNumber": len(lk_numbers) + duplicates,
                   "rowsWithoutNumber": unnumbered,
                   "uniqueNumbers": len(lk_numbers), "duplicateRows": duplicates,
                   "segmentation": "manual for Bukhari; the other five books auto at 92%",
                   "license": "none declared in the repository; research use, do not redistribute"},
            "reference": {"path": REFERENCE.relative_to(ROOT).as_posix(),
                          "entries": len(ref), "lineage": "fawazahmed0 hadith-api",
                          "note": "both corpora derive from sunnah.com — shared lineage, "
                                  "not independent witnesses"},
        },
        "normalization": "harakat/tatweel/Quranic marks removed; alef, ya, ta-marbuta unified; "
                         "punctuation dropped; whitespace collapsed; no stemming",
        "overlap": {
            "intersection": len(common),
            "lkOnly": len(lk_only), "lkOnlyFirst": lk_only[:20],
            "referenceOnly": len(ref_only), "referenceOnlyFirst": ref_only[:20],
        },
        "matnAgreement": {
            "pairsCompared": len(common),
            "sameNumberExact": exact, "sameNumberAtLeast90": ge90,
            "sameNumberBetween70and90": mid, "sameNumberBelow70": len(low),
            "sameNumberMedianContainment": round(statistics.median(values), 4) if values else None,
            "sameNumberLowest": low[:10],
            "bestMatchAtLeast90": best90,
            "bestMatchMedianContainment": round(statistics.median(bvalues), 4) if bvalues else None,
            "numberingOffsetTop": dict(top_offsets),
            "offsetInterpretation": ("matched reference number minus LK number, for best matches "
                                     "at containment ≥ 0.9; a non-zero mode means the two "
                                     "editions number differently"),
        },
        "quality": {
            "rowsWithoutMatn": empty_matn, "rowsWithoutIsnad": empty_isnad,
            "grades": grades,
        },
        "examples": examples,
        "establishes": ("whether the matn LK isolates is found in the reference text — both at "
                        "the same number and anywhere in the collection — the numbering offset "
                        "between the two editions, and exactly which numbers each side lacks"),
        "doesNotEstablish": ("that either text matches the printed edition, or that a matn is "
                             "authentic: both corpora descend from sunnah.com, so agreement is "
                             "shared lineage. Independence would require a scanned print edition."),
    }
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def check() -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build()
    keys = (("overlap", "intersection"), ("overlap", "lkOnly"), ("overlap", "referenceOnly"),
            ("matnAgreement", "sameNumberExact"), ("matnAgreement", "sameNumberAtLeast90"),
            ("matnAgreement", "sameNumberBelow70"), ("matnAgreement", "bestMatchAtLeast90"))
    drift = [f"{a}.{b}" for a, b in keys if stored.get(a, {}).get(b) != live.get(a, {}).get(b)]
    return {"ok": not drift, "drift": drift, "digest": live["digest"]}


def main(argv=None) -> int:
    args = list(argv or [])
    if "--check" in args:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = build()
    if "--write" in args:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps({
        "lk": doc["source"]["lk"]["uniqueNumbers"],
        "reference": doc["source"]["reference"]["entries"],
        "intersection": doc["overlap"]["intersection"],
        "lkOnly": doc["overlap"]["lkOnly"],
        "referenceOnly": doc["overlap"]["referenceOnly"],
        "agreement": {k: doc["matnAgreement"][k] for k in
                      ("pairsCompared", "sameNumberExact", "sameNumberAtLeast90",
                       "sameNumberBetween70and90", "sameNumberBelow70",
                       "sameNumberMedianContainment", "bestMatchAtLeast90",
                       "bestMatchMedianContainment", "numberingOffsetTop")},
        "digest": doc["digest"][:16],
    }, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
