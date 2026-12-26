"""Verse links to hadiths that quote it and to science models that declare it as their source.

Reads two tables built by `research.cqrf.tools.build_links`; needs none of the hadith or science code.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

_DATA = Path(__file__).resolve().parents[1] / "data"
HADITH_TABLE = _DATA / "hadith_quotations.json"
SCIENCE_TABLE = _DATA / "science_links.json"


@lru_cache(maxsize=None)
def _table(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _missing(framework: str) -> Dict[str, Any]:
    return {"status": "absent", "framework": framework,
            "reason": "table not built: run python3 -m research.cqrf.tools.build_links"}


def hadith_block(verse_key: str) -> Dict[str, Any]:
    name = "hadiths that quote this verse (al-Bukhari and Muslim)"
    if not HADITH_TABLE.is_file():
        return _missing(name)
    t = _table(HADITH_TABLE)
    found = t["quotations"].get(verse_key, [])
    shared = t["sharedPassages"].get(verse_key, [])
    out: Dict[str, Any] = {"status": "computed" if found else "absent", "framework": name}
    if found:
        out.update(count=len(found), hadiths=found, establishes=t["establishes"])
    else:
        out["reason"] = "no quotation of this verse alone was found; this does not mean no hadith exists"
    if shared:
        out["sharedPassages"] = shared
    out["doesNotEstablish"] = t["doesNotEstablish"]
    return out


def science_block(verse_key: str) -> Dict[str, Any]:
    name = "science models that declare this verse as their source"
    if not SCIENCE_TABLE.is_file():
        return _missing(name)
    t = _table(SCIENCE_TABLE)
    found = t["models"].get(verse_key, [])
    if not found:
        return {"status": "absent", "framework": name, "reason": "no science model declares this verse"}
    return {"status": "computed", "framework": name, "count": len(found), "models": found,
            "establishes": t["establishes"], "doesNotEstablish": t["doesNotEstablish"]}


def quotation_counts() -> Dict[str, int]:
    """Verse key -> number of al-Bukhari and Muslim hadiths quoting it. Unlisted verses have none."""
    return {k: len(v) for k, v in _table(HADITH_TABLE)["quotations"].items()}
