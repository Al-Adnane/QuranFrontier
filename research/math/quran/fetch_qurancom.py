#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch real Quran.com data for one surah and cache it locally.

Sources (Quran.com API v4):
  * ``/quran/verses/uthmani?chapter_number=N``  -> the Uthmani text per verse
  * ``/tafsirs/169/by_chapter/N``               -> Ibn Kathir (Abridged) tafsir

Writes ``research/science/ops/artifacts/output/qurancom_surah_<n>.json``:

    {"verses": {"2:1": "<uthmani text>", ...},
     "tafsir": {"2:1": {"chars": <int>, "present": true}, ...},
     "source": {"verses": "...", "tafsir_id": 169, "tafsir_name": "..."}}
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

_OUT = Path(__file__).resolve().parents[3] / "output"
_BASE = "https://api.quran.com/api/v4"


def _get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "QuranFrontier/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch(surah: int, tafsir_id: int = 169) -> dict:
    verses = {}
    data = _get(f"{_BASE}/quran/verses/uthmani?chapter_number={surah}")
    for v in data["verses"]:
        verses[v["verse_key"]] = v.get("text_uthmani", "")

    # Per-verse tafsir: Ibn Kathir is grouped by passage in the chapter endpoint,
    # so we resolve each verse individually.
    tafsir = {}
    tafsir_name = ""
    for i, vk in enumerate(verses, 1):
        try:
            td = _get(f"{_BASE}/tafsirs/{tafsir_id}/by_ayah/{vk}")
            node = td.get("tafsir", {})
            tafsir_name = tafsir_name or node.get("resource_name", "")
            txt = node.get("text", "") or ""
            tafsir[vk] = {"chars": len(txt), "present": bool(txt.strip())}
        except Exception:
            tafsir[vk] = {"chars": 0, "present": False}
        if i % 25 == 0:
            print(f"  tafsir {i}/{len(verses)}")

    return {
        "verses": verses,
        "tafsir": tafsir,
        "source": {
            "verses": f"{_BASE}/quran/verses/uthmani?chapter_number={surah}",
            "tafsir_id": tafsir_id,
            "tafsir_name": tafsir_name,
            "tafsir_endpoint": f"{_BASE}/tafsirs/{tafsir_id}/by_ayah/{{verse_key}}",
        },
    }


def main(surah: int = 2) -> None:
    payload = fetch(surah)
    _OUT.mkdir(exist_ok=True)
    p = _OUT / f"qurancom_surah_{surah:03d}.json"
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {p}: {len(payload['verses'])} verses, "
          f"{len(payload['tafsir'])} tafsir entries ({payload['source']['tafsir_name']})")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
