#!/usr/bin/env python3
"""
Fetch real Quran corpus from Quran.com API.
Produces all 6,236 verses with Uthmani Arabic text, English translations,
chapter metadata, and revelation context.
"""

import json
import time
import hashlib
import sys
from pathlib import Path
from typing import Dict, List
from datetime import datetime

import requests

BASE_URL = "https://api.quran.com/api/v4"
OUTPUT_DIR = Path(__file__).parent.parent.parent / "corpus"


def fetch_json(url: str, retries: int = 3) -> dict:
    """Fetch JSON with retry logic and rate limiting."""
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise RuntimeError(f"Failed to fetch {url}: {e}")


def fetch_chapters() -> List[Dict]:
    """Fetch all 114 chapter metadata."""
    print("[API] Fetching chapter metadata...")
    data = fetch_json(f"{BASE_URL}/chapters")
    chapters = data["chapters"]
    print(f"[API] Got {len(chapters)} chapters")
    return chapters


def fetch_verses_uthmani() -> List[Dict]:
    """Fetch all verses in Uthmani script."""
    print("[API] Fetching all verses (Uthmani script)...")
    data = fetch_json(f"{BASE_URL}/quran/verses/uthmani")
    verses = data["verses"]
    print(f"[API] Got {len(verses)} verses")
    return verses


def fetch_translation(translation_id: int = 20) -> List[Dict]:
    """Fetch English translations (20 = Sahih International)."""
    print(f"[API] Fetching English translation (ID={translation_id})...")
    data = fetch_json(f"{BASE_URL}/quran/translations/{translation_id}")
    translations = data.get("translations", [])
    print(f"[API] Got {len(translations)} translations")
    return translations


def fetch_word_by_word() -> List[Dict]:
    """Fetch word-by-word data for root extraction."""
    print("[API] Fetching word-by-word data (this may take a while)...")
    all_words = []
    # Fetch per chapter to avoid timeouts
    for ch in range(1, 115):
        try:
            data = fetch_json(
                f"{BASE_URL}/quran/verses/uthmani?chapter_number={ch}"
            )
            # We'll process words from the text directly
            if ch % 20 == 0:
                print(f"[API]  Chapter {ch}/114...")
            time.sleep(0.15)  # rate limit
        except Exception as e:
            print(f"[WARN] Chapter {ch} failed: {e}")
    return all_words


def build_chapter_map(chapters: List[Dict]) -> Dict[int, Dict]:
    """Build a lookup map from chapter number to metadata."""
    ch_map = {}
    for ch in chapters:
        ch_map[ch["id"]] = {
            "number": ch["id"],
            "name_ar": ch["name_arabic"],
            "name_en": ch["name_simple"],
            "name_complex": ch["name_complex"],
            "name_translated": ch["translated_name"]["name"],
            "revelation_place": ch["revelation_place"],
            "revelation_order": ch["revelation_order"],
            "bismillah_pre": ch["bismillah_pre"],
            "verses_count": ch["verses_count"],
            "pages": ch["pages"],
        }
    return ch_map


def build_verses(
    raw_verses: List[Dict],
    translations: List[Dict],
    chapter_map: Dict[int, Dict],
) -> List[Dict]:
    """Build enriched verse objects with Arabic text, translation, and metadata."""
    trans_map = {}
    for t in translations:
        # translations are indexed same as verses
        trans_map[t.get("verse_key", "")] = t.get("text", "")

    # Also build from position if verse_key not present
    if translations and "verse_key" not in translations[0]:
        for i, t in enumerate(translations):
            if i < len(raw_verses):
                key = raw_verses[i].get("verse_key", "")
                trans_map[key] = t.get("text", "")

    verses = []
    for rv in raw_verses:
        verse_key = rv["verse_key"]  # e.g. "1:1"
        surah_num, ayah_num = map(int, verse_key.split(":"))
        ch_meta = chapter_map.get(surah_num, {})

        text_ar = rv.get("text_uthmani", "")
        text_en = trans_map.get(verse_key, "")

        verse = {
            "verse_id": f"{surah_num}_{ayah_num}",
            "verse_key": verse_key,
            "surah_number": surah_num,
            "surah_name_ar": ch_meta.get("name_ar", ""),
            "surah_name_en": ch_meta.get("name_en", ""),
            "ayah_number": ayah_num,
            "text_ar": text_ar,
            "text_en": text_en,
            "text_hash": hashlib.sha256(text_ar.encode("utf-8")).hexdigest(),
            "juz_number": rv.get("juz_number"),
            "page_number": rv.get("page_number"),
            "hizb_number": rv.get("hizb_number"),
            "rub_el_hizb_number": rv.get("rub_el_hizb_number"),
            "ruku_number": rv.get("ruku_number"),
            "manzil_number": rv.get("manzil_number"),
            "sajdah_number": rv.get("sajdah_number"),
            "source": {
                "name": "King Fahd Complex Uthmani Script",
                "version": "1.0",
                "url": "https://quran.com",
                "api": "https://api.quran.com/api/v4",
            },
            "revelation_context": {
                "revelation_type": (
                    "Meccan" if ch_meta.get("revelation_place") == "makkah" else "Medinan"
                ),
                "revelation_order": ch_meta.get("revelation_order"),
                "revelation_place": ch_meta.get("revelation_place"),
                "asbab_al_nuzul": None,
                "related_verses": [],
            },
            "tafsir": [],
            "hadith_references": [],
        }
        verses.append(verse)

    return verses


def build_chapters_json(chapter_map: Dict[int, Dict]) -> List[Dict]:
    """Build chapters list sorted by number."""
    return [chapter_map[i] for i in sorted(chapter_map.keys())]


def save_json(data, filepath: Path):
    """Save data as formatted JSON."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {filepath} ({filepath.stat().st_size / 1024:.1f} KB)")


def main():
    print("=" * 70)
    print("QURAN CORPUS FETCHER - Real Text Extraction")
    print("=" * 70)

    # 1. Fetch chapter metadata
    chapters_raw = fetch_chapters()
    chapter_map = build_chapter_map(chapters_raw)
    chapters_json = build_chapters_json(chapter_map)

    # 2. Fetch all verses (Uthmani)
    raw_verses = fetch_verses_uthmani()

    # 3. Fetch English translations (Sahih International)
    translations = fetch_translation(translation_id=20)

    # 4. Build enriched verses
    verses = build_verses(raw_verses, translations, chapter_map)

    print(f"\n[RESULT] Total verses: {len(verses)}")
    print(f"[RESULT] Expected:     6236")
    print(f"[RESULT] Match:        {len(verses) == 6236}")

    # 5. Save outputs
    save_json(chapters_json, OUTPUT_DIR / "chapters.json")
    save_json(verses, OUTPUT_DIR / "verses_raw.json")

    # 6. Save a sample for verification
    sample = {
        "total_verses": len(verses),
        "first_5": verses[:5],
        "last_5": verses[-5:],
        "sample_middle": verses[2000:2005],
        "surah_counts": {},
    }
    for v in verses:
        sn = v["surah_number"]
        sample["surah_counts"][str(sn)] = sample["surah_counts"].get(str(sn), 0) + 1
    save_json(sample, OUTPUT_DIR / "fetch_verification.json")

    print("\n" + "=" * 70)
    print("FETCH COMPLETE")
    print("=" * 70)
    return verses


if __name__ == "__main__":
    verses = main()
    sys.exit(0 if len(verses) == 6236 else 1)
