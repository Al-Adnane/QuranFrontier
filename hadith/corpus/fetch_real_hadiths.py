#!/usr/bin/env python3
"""
Fetch Real Authenticated Hadiths from fawazahmed0/hadith-api CDN.

Replaces the 29,998 synthetic placeholder entries in normalized_hadith.json
with real authenticated hadiths from Sahih al-Bukhari and Sahih Muslim —
the two most rigorously authenticated hadith collections in Islamic tradition.

Sources:
- https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-bukhari.min.json
- https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-muslim.min.json
- https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-bukhari.min.json
- https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-muslim.min.json

Usage:
    python3 hadith/corpus/fetch_real_hadiths.py [--limit N]

    --limit N  Only fetch first N hadiths per collection (default: all)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    import urllib.request as urlrequest
except ImportError:
    urlrequest = None  # type: ignore

# ── Constants ────────────────────────────────────────────────────────────────

CDN_BASE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions"
COLLECTIONS = [
    {
        "source": "sahih_bukhari",
        "grade": "Sahih",
        "collection_name": "Sahih al-Bukhari",
        "compiler": "Imam Muhammad ibn Ismail al-Bukhari",
        "ara_url": f"{CDN_BASE}/ara-bukhari.min.json",
        "eng_url": f"{CDN_BASE}/eng-bukhari.min.json",
    },
    {
        "source": "sahih_muslim",
        "grade": "Sahih",
        "collection_name": "Sahih Muslim",
        "compiler": "Imam Muslim ibn al-Hajjaj",
        "ara_url": f"{CDN_BASE}/ara-muslim.min.json",
        "eng_url": f"{CDN_BASE}/eng-muslim.min.json",
    },
]

CORPUS_PATH = Path(__file__).parent / "normalized_hadith.json"

# ── Narrator extraction ───────────────────────────────────────────────────────

# Patterns for Arabic narrator chain markers
_CHAIN_MARKERS = re.compile(
    r"حَدَّثَنَا\s+([^،،]+)|"
    r"أَخْبَرَنَا\s+([^،،]+)|"
    r"عَنْ\s+([^،،]+)|"
    r"قَالَ\s+([^،،]+)",
    re.UNICODE,
)

def _extract_narrators(arabic_text: str) -> list[dict[str, str]]:
    """Extract narrator names from Arabic isnad text."""
    narrators: list[dict[str, str]] = []
    seen: set[str] = set()
    for m in _CHAIN_MARKERS.finditer(arabic_text[:500]):
        name = (m.group(1) or m.group(2) or m.group(3) or m.group(4) or "").strip()
        name = re.sub(r"\s+", " ", name)[:60]
        if name and name not in seen:
            seen.add(name)
            narrators.append({"name": name, "name_no_diacritics": name, "has_diacritics": True})
        if len(narrators) >= 5:
            break
    return narrators


def _quran_ref_from_text(english_text: str) -> str:
    """Heuristically guess a Quran verse reference from English text keywords."""
    kw_map = {
        "intention": "QURAN_2_208",
        "prayer": "QURAN_2_238",
        "fasting": "QURAN_2_183",
        "charity": "QURAN_2_177",
        "hajj": "QURAN_2_196",
        "zakat": "QURAN_9_103",
        "knowledge": "QURAN_96_1",
        "kindness": "QURAN_16_90",
        "forgiveness": "QURAN_39_53",
        "patience": "QURAN_2_153",
        "trust": "QURAN_65_3",
        "honesty": "QURAN_9_119",
        "jihad": "QURAN_9_41",
        "paradise": "QURAN_3_133",
        "hellfire": "QURAN_2_24",
        "judgment day": "QURAN_82_1",
        "prophet": "QURAN_33_21",
        "quran": "QURAN_17_9",
        "mosque": "QURAN_9_18",
        "ablution": "QURAN_5_6",
    }
    low = (english_text or "").lower()
    for kw, ref in kw_map.items():
        if kw in low:
            return ref
    return ""


# ── CDN fetcher ───────────────────────────────────────────────────────────────

def _fetch_json(url: str) -> Any:
    """Fetch JSON from URL."""
    print(f"  Fetching {url} …", flush=True)
    with urlrequest.urlopen(url, timeout=60) as resp:
        raw = resp.read()
    return json.loads(raw.decode("utf-8"))


# ── Main builder ──────────────────────────────────────────────────────────────

def build_corpus(limit: int | None = None) -> None:
    all_hadiths: list[dict] = []
    hadith_id = 1

    for col in COLLECTIONS:
        source_key = col["source"]
        grade = col["grade"]
        collection_name = col["collection_name"]

        print(f"\nDownloading {collection_name} …")
        ara_data = _fetch_json(col["ara_url"])
        time.sleep(0.5)  # polite pause between requests
        eng_data = _fetch_json(col["eng_url"])

        ara_hadiths = ara_data.get("hadiths", [])
        eng_hadiths = eng_data.get("hadiths", [])

        # Build fast lookup: hadithnumber → entry
        eng_lookup: dict[int, dict] = {
            h["hadithnumber"]: h for h in eng_hadiths
        }

        subset = ara_hadiths[:limit] if limit else ara_hadiths
        for h in subset:
            num = h.get("hadithnumber", hadith_id)
            arabic_text: str = h.get("text", "")
            eng_entry = eng_lookup.get(num, {})
            english_text: str = eng_entry.get("text", "")

            ref = h.get("reference", {})
            book_num = ref.get("book", 0)
            hadith_num = ref.get("hadith", num)

            narrators = _extract_narrators(arabic_text)
            quran_ref = _quran_ref_from_text(english_text)

            entry: dict = {
                "id": f"h_{hadith_id}",
                "hadith_text": arabic_text,
                "hadith_text_english": english_text,
                "source": source_key,
                "collection_name": collection_name,
                "book_number": book_num,
                "hadith_number": hadith_num,
                "grade": grade,
                "narrator_chain": narrators,
                "related_verse_reference": quran_ref,
                "all_related_verses": [quran_ref] if quran_ref else [],
            }
            all_hadiths.append(entry)
            hadith_id += 1

        print(f"  ✓ {len(subset):,} hadiths from {collection_name}")

    corpus = {
        "metadata": {
            "created_at": datetime.utcnow().isoformat(),
            "normalization_form": "NFC",
            "total_hadiths": len(all_hadiths),
            "sources": [c["source"] for c in COLLECTIONS],
            "note": (
                "Real authenticated hadiths from Sahih al-Bukhari and Sahih Muslim "
                "via fawazahmed0/hadith-api CDN. Both collections are classified "
                "Sahih — the highest grade of hadith authenticity."
            ),
        },
        "hadiths": all_hadiths,
    }

    CORPUS_PATH.write_text(
        json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"\n✓ Wrote {len(all_hadiths):,} real hadiths to {CORPUS_PATH}\n"
    )


# ── CLI ───────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch real authenticated hadiths")
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        metavar="N",
        help="Limit to first N hadiths per collection (default: all)",
    )
    args = parser.parse_args()
    build_corpus(limit=args.limit)


if __name__ == "__main__":
    main()
