"""Everything the per-verse analysis needs, read from the stores for one verse.

`analyse_all.analyse` and `per_verse_taxonomy.analyse_verse` read the FULL stored record
(`level1_textualFoundation` …, data/surah_*_cqrf.json). The record from `layers.verse`
(`1_text`, `2_tradition`, `3_disciplines`) has other field names: given that one, every
lookup came back empty and verses such as 2:178 were reported as "non-lexical".
"""
from __future__ import annotations

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

_DATA = Path(__file__).resolve().parents[1] / "data"
_OUTPUT = Path(__file__).resolve().parents[2] / "science" / "ops" / "artifacts" / "output"


def _load(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


@lru_cache(maxsize=4)
def _surah(n: int) -> Dict[str, Any]:
    (path,) = _DATA.glob(f"surah_{n:03d}_1_*_cqrf.json")
    records = {r["verseKey"]: r for r in _load(path)["records"]}
    freq: Counter = Counter()          # the surah's letter mix, as in tools/build_corpus.py
    for r in records.values():
        freq.update(r["level4_auxiliaryMetrics"]["parikh"]["nonzero"])
    words = _load(_OUTPUT / f"qurancom_morphology_{n:03d}.json")["verses"]
    return {"records": records, "freq": dict(freq), "words": words}


@lru_cache(maxsize=1)
def _dimensions() -> Dict[str, Any]:
    matrix = _load(_DATA / "dimension_matrix.json")["matrix"]
    themes: Dict[str, Dict[str, Any]] = {}
    for vk, row in matrix.items():
        if row.get("theme"):
            t = themes.setdefault(row["theme"], {"verses": 0, "surahs": set()})
            t["verses"] += 1
            t["surahs"].add(vk.split(":")[0])
    return {"matrix": matrix,
            "themes": {k: {**t, "surahs": len(t["surahs"])} for k, t in themes.items()}}


def quran_block(record: Dict[str, Any]) -> Dict[str, Any]:
    """The verse itself: text, meaning, occasion, and where each commentary on it is."""
    l1 = record["level1_textualFoundation"]
    l2 = record["level2_classicalScholarship"]
    return {
        "text": l1["textUthmani"],
        "translation": l1.get("translation"),
        "revealed": l1.get("revelationType"),
        "occasion": [{"work": c["sourceWork"], "text": c.get("text"), "url": c.get("citationUrl")}
                     for c in l2.get("asbabCitations") or []],
        "commentaries": [{"scholar": c["scholarName"], "work": c["workTitle"],
                          "url": c.get("citationUrl")} for c in l2.get("classicalTafsir") or []],
    }


def for_verse(verse_key: str) -> Optional[Dict[str, Any]]:
    """The inputs for one verse, or None when there is no such verse."""
    n = int(verse_key.split(":")[0])
    if not 1 <= n <= 114:
        return None
    s = _surah(n)
    record = s["records"].get(verse_key)
    if record is None:
        return None
    words = (s["words"].get(verse_key) or {}).get("words") or []
    dims = _dimensions()
    row = dims["matrix"].get(verse_key) or {}
    l1 = record["level1_textualFoundation"]
    differs = {f"{r['reader']} ({r['transmission']})": {"type": r.get("type"), "note": r.get("note")}
               for r in l1.get("canonicalReadings") or [] if r.get("differs")}
    out, inn = row.get("citations_out"), row.get("citations_in")
    return {
        "text": l1["textUthmani"],
        "record": {**record, "_words": words},
        "words": words,
        "freq": s["freq"],
        "edges": {"out": out, "in": inn} if out or inn else None,
        "dimrow": row,
        "qiraat": {"variants": differs, "summary": l1.get("qiraatSummary") or {}},
        "theme": row.get("theme"),
        "theme_index": dims["themes"],
    }
