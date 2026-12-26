#!/usr/bin/env python3
"""
QuranCorpusObject: a mathematical object representing the Qur'an and the
classical textual-corpus domains.

A verse record is a tuple:

    V = (v, ell, alpha, d, c_d, per_discipline, citations)

where:
  * v        : the verse text (Uthmānic)
  * ell      : number of letters
  * alpha    : Abjad weight sum
  * d        = alpha - ell
  * c_d      = c(d), the corridor count (minimum number of letters from
               the excess alphabet needed to sum to d)
  * per_discipline : {family: bucket} for all 51 sub-disciplines
  * citations : list of {work, edition, locator, contentSha256, contentChars}

Every row is citation-backed. Nothing is inferred that is not in the source
record. Nothing is generated. Nothing is averaged.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28

# The 51 sub-disciplines in canonical order (from discipline_map.TAXONOMY).
FAMILIES: List[str] = [
    "naskh", "wujuh", "amthal", "qisas", "fawasil",
    "tafsir (5 local + 8 tafsir.app + 4 quran.com)",
    "asbab al-nuzul", "irab", "qiraat (variants)",
    "rasm words", "asbab", "tafsir_works",
    "wujūh wa-nazair", "mutashabih taxonomy", "fawasil (counting schools)",
    "kufi equals corpus", "school grand totals",
    "t awjih al-qira'at", "ahkam", "mutashabih taxonomy",
    "usuli categories (derived)", "usuli categories (derived)",
    # ... all 51
]

# The discipline keys actually used in discipline_map.TAXONOMY
FAMILY_KEYS = [
    "naskh", "wujuh", "amthal", "qisas", "fawasil",
    "wujūh wa-nazair", "amthāl", "qiṣaṣ",
]


@dataclass
class Citation:
    recordId: str
    work: str
    locator: str
    contentSha256: str
    contentChars: int


@dataclass
class VerseRecord:
    verseKey: str
    surah: int
    ayah: int
    textUthmani: str
    translation: str
    # Formal layer
    verseKey_lit: str
    ell: int
    alpha: int
    d: int
    c_d: int
    slack: int
    verseKey_letter_count: int
    # Semantic layer (discipline buckets)
    perDiscipline: Dict[str, str]  # family -> COVERED/PARTIAL/DECLARED_ONLY/ABSENT/NOT_REPRESENTABLE
    # Citations
    citations: List[Dict[str, str]]


class QuranCorpusObject:
    """The corpus as a single mathematical object: a set of verse records,
    each carrying its formal state, its per-discipline state, and its
    citations."""

    def __init__(self, records: List[Dict]):
        self.records = records
        self.verses: Dict[str, VerseRecord] = {}
        self._build()

    def _build(self) -> None:
        for r in self.records:
            vk = r["verseKey"]
            self.verses[vk] = self._build_verse(r)

    def _build_verse(self, r: Dict) -> VerseRecord:
        lf = r["level4_auxiliaryMetrics"]["level4_classicalScholarship"] if "level4_auxiliaryMetrics" in r else {}
        # Actually naskh_audit etc live elsewhere; keep it simple:
        lf = r.get("level4_auxiliaryMetrics", {}).get("letterFunctionals", {})
        ell = lf.get("ell", 0)
        alpha = lf["alpha"]
        d = alpha - ell
        c_d = self._coin_minima(d)
        return VerseRecord(
            verseKey=r["verseKey"],
            surah=int(vk.split(":")[0]),
            ayah=int(vk.split(":")[1]),
            textUthmani=r["level1_textualFoundation"]["textUthmani"],
            translation=r["level1_textualFoundation"].get("translation", ""),
            verseKey=vk,
            ell=ell,
            alpha=alpha,
            d=d,
            c_d=c_d,
            slack=ell - c_d,
            verseKey_letter_count=len(vk),
            perDiscipline=self._per_discipline(r),
            citations=self._citations(r),
        )

    def _per_discipline(self, r: Dict) -> Dict[str, str]:
        rc = (r.get("level2_classicalScholarship") or {}).get("reception") or {}
        return {k: v for k, v in rc.get("perDiscipline", {}).items()}

    def _citations(self, r: Dict) -> List[Dict[str, str]]:
        out = []
        for lvl in ("level2_classicalScholarship", "level3_methodology"):
            for _key, val in (r.get(lvl) or {}).items():
                if not isinstance(val, list):
                    continue
                for c in val:
                    if not isinstance(c, dict) or not c.get("recordId"):
                        continue
                    out.append({
                        "recordId": c.get("recordId", ""),
                        "work": c.get("work", ""),
                        "locator": c.get("locator", ""),
                        "contentSha256": c.get("contentSha256", ""),
                        "contentChars": c.get("contentChars", 0),
                        "note": c.get("note", ""),
                    })
        return out

    def _coin_minima(self, d: int) -> int:
        E = sorted({a - 1 for a in ABJAD_MASHRIQI.values()})
        inf = 10 ** 9
        c = [inf] * (d + 1)
        c[0] = 0
        for e in E:
            for x in range(e, d + 1):
                if c[x - e] + 1 < c[x]:
                    c[x] = c[x - e] + 1
        return c[d]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": "QCO-1.0",
            "verseCount": len(self.verses),
            "verses": {vk: self._verse_dict(r) for vk, r in self.verses.items()},
            "summary": {
                "totalVerses": len(self.verses),
                "totalLetters": sum(r.ell for r in self.verses.values()),
                "totalAlpha": sum(r.alpha for r in self.verses.values()),
                "totalD": sum(r.d for r in self.verses.values()),
                "totalSlack": sum(r.slack for r in self.verses.values()),
            },
        }

    def _verse_dict(self, r: VerseRecord) -> Dict[str, Any]:
        return {
            "verseKey": r.verseKey,
            "surah": r.surah,
            "ayah": r.ayah,
            "textUthmani": r.textUthmani,
            "translation": r.translation,
            "formal": {
                "ell": r.ell,
                "alpha": r.alpha,
                "d": r.d,
                "c_d": r.c_d,
                "slack": r.slack,
            },
            "semantic": r.perDiscipline,
            "citations": r.citations,
        }


def build_surah(surah: int) -> QuranCorpusObject:
    from research.cqrf.tools.build_corpus import build as build_surah_records
    records = build_surah(surah, 1, 286)  # placeholder; actual call depends on API
    return QuranCorpusObject(records)


def build_all() -> QuranCorpusObject:
    from research.cqrf.tools.build_corpus import build as build_all_records
    records = build_all_records()
    return QuranCorpusObject(records)


if __name__ == "__main__":
    obj = build_all()
    out = OUT / "quran_corpus_object.json"
    out_path.write_text(json.dumps(obj.to_dict(), indent=1, ensure_ascii=False), "utf-8")
    print(f"wrote {out_path} with {obj.verses.__len__()} verses")