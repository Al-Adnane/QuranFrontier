"""Pin the 114 chapters' metadata (name, revelation place, verse count).

A record may not *assert* that a surah is Makkan or Medinan; it must read it from a
source. This writes ``cqrf/data/chapters.json``, which the offline build consumes —
one request, all 114 chapters.

    python3 -m cqrf.tools.fetch_chapters
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
from research.cqrf.core.qurancom import API, QuranComClient   # noqa: E402

_PLACE = {"makkah": "Makkan", "madinah": "Medinan"}


def main() -> None:
    raw = QuranComClient().chapters()
    out = {}
    for c in (raw.get("chapters") or []):
        place = _PLACE.get((c.get("revelation_place") or "").lower())
        if place is None:                       # never guess: an unknown place stays null
            place = None
        out[str(c["id"])] = {
            "nameSimple": c.get("name_simple"),
            "nameArabic": c.get("name_arabic"),
            "revelationPlace": place,
            "revelationOrder": c.get("revelation_order"),
            "versesCount": c.get("verses_count"),
            "bismillahPre": c.get("bismillah_pre"),
        }
    doc = {
        "source": f"{API}/chapters?language=en",
        "retrievedAt": datetime.now(timezone.utc).isoformat(),
        "note": ("Pinned chapter metadata. revelationPlace is read, never asserted; "
                 "null means the source did not state a place."),
        "chapters": out,
    }
    dest = _ROOT / "cqrf" / "data" / "chapters.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    got = sum(1 for v in out.values() if v["revelationPlace"])
    print(f"chapters={len(out)} with_place={got} -> {dest.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
