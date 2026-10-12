"""
Quran.com API v4 Integration — Tajweed + Audio Layer
=====================================================
Fetches per-word tajweed codes and chapter-level audio URLs for all 114 surahs.

API base: https://api.quran.com/api/v4/
- Verses with words:   GET /verses/by_chapter/{chapter_number}?words=true&word_fields=code_v1,char_type_name,page_number
- Chapter audio:       GET /chapter_recitations/{recitation_id}/{chapter_number}

Primary reciter: id=7 — Mishari Rashid al-Afasy (Hafs)

Output: corpus/integrations/tajweed_layer.json
"""

import json
import time
import sys
import urllib.request
import urllib.error
from pathlib import Path

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BASE_URL = "https://api.quran.com/api/v4"
RECITATION_ID = 7          # Mishari Rashid al-Afasy, Hafs
SLEEP_BETWEEN = 0.1        # seconds between surah requests

# Surah verse counts (standard Hafs/Uthmani mushaf)
SURAH_VERSE_COUNTS = [
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109,
    123, 111, 43,  52,  99,  128, 111, 110, 98,  135,
    112, 78,  118, 64,  77,  227, 93,  88,  69,  60,
    34,  30,  73,  54,  45,  83,  182, 88,  75,  85,
    54,  53,  89,  59,  37,  35,  38,  29,  18,  45,
    60,  49,  62,  55,  78,  96,  29,  22,  24,  13,
    14,  11,  11,  18,  12,  12,  30,  52,  52,  44,
    28,  28,  20,  56,  40,  31,  50,  40,  46,  42,
    29,  19,  36,  25,  22,  17,  19,  26,  30,  20,
    15,  21,  11,  8,   8,   19,  5,   8,   8,   11,
    11,  8,   3,   9,   5,   4,   7,   3,   6,   3,
    5,   4,   5,   6,
]

OUTPUT_DIR = Path(__file__).parent
OUTPUT_FILE = OUTPUT_DIR / "tajweed_layer.json"


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------
def fetch_json(url: str, timeout: int = 30) -> dict:
    """Fetch a URL and return parsed JSON, or raise on error."""
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "QuranFrontier/1.0 (corpus research)",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return json.loads(raw)


# ---------------------------------------------------------------------------
# Tajweed code → rule mapping
# The Quran.com v4 code_v1 field encodes the QPC v1 font codepoints.
# We store the raw codepoint and derive a human-readable rule label from
# known tajweed font mappings where possible.
# ---------------------------------------------------------------------------
# A sample of known QPC v1 tajweed codepoints → rule names (incomplete but useful).
# The full table has 1,000+ entries; we map the high-frequency ones here.
TAJWEED_RULES: dict[str, str] = {
    # Ikhfa
    "\ufc5e": "ikhfa",
    "\ufc5f": "ikhfa",
    "\ufc60": "ikhfa",
    "\ufc61": "ikhfa",
    "\ufc62": "ikhfa",
    # Idgham
    "\ufc63": "idgham",
    "\ufc64": "idgham_ghunnah",
    "\ufc65": "idgham_bila_ghunnah",
    # Qalqalah  (letters ق ط ب ج د with sukun)
    "\u0642": "qalqalah_candidate",  # qaf
    "\u0637": "qalqalah_candidate",  # taa
    "\u0628": "qalqalah_candidate",  # ba
    "\u062c": "qalqalah_candidate",  # jeem
    "\u062f": "qalqalah_candidate",  # dal
    # Madd
    "\u0627": "madd_candidate",      # alif
    "\u0648": "madd_candidate",      # waw
    "\u064a": "madd_candidate",      # ya
    # Ghunna
    "\u0646": "ghunna_candidate",    # nun (with tashdeed = ghunna)
    "\u0645": "ghunna_candidate",    # meem (with tashdeed = ghunna)
}


def infer_tajweed_code(code_v1: str | None, char_type: str) -> str:
    """
    Return a best-effort tajweed rule label from the QPC v1 font code.
    Falls back to char_type when no specific rule is recognised.
    """
    if not code_v1:
        return char_type or "unknown"
    # code_v1 can be multi-character; check each codepoint
    for ch in code_v1:
        rule = TAJWEED_RULES.get(ch)
        if rule:
            return rule
    return char_type or "word"


# ---------------------------------------------------------------------------
# Fetchers
# ---------------------------------------------------------------------------
def fetch_chapter_verses(chapter_num: int) -> list[dict]:
    """Return all verse objects (with words) for a chapter, handling pagination."""
    verses: list[dict] = []
    page = 1
    per_page = 50  # API default max

    while True:
        url = (
            f"{BASE_URL}/verses/by_chapter/{chapter_num}"
            f"?words=true"
            f"&word_fields=code_v1,char_type_name,page_number"
            f"&per_page={per_page}"
            f"&page={page}"
        )
        data = fetch_json(url)
        batch = data.get("verses", [])
        verses.extend(batch)

        pagination = data.get("pagination", {})
        total_pages = pagination.get("total_pages", 1)
        if page >= total_pages:
            break
        page += 1

    return verses


def fetch_chapter_audio(chapter_num: int, recitation_id: int) -> str | None:
    """Return the MP3 audio URL for a full chapter recitation, or None."""
    url = f"{BASE_URL}/chapter_recitations/{recitation_id}/{chapter_num}"
    try:
        data = fetch_json(url)
        audio_file = data.get("audio_file", {})
        return audio_file.get("audio_url")
    except Exception as exc:
        print(f"    [warn] audio fetch failed for surah {chapter_num}: {exc}")
        return None


# ---------------------------------------------------------------------------
# Core build logic
# ---------------------------------------------------------------------------
def build_tajweed_layer(surah_range: range) -> dict:
    """
    Build the full tajweed layer dict for the given range of surah numbers.
    Returns a dict keyed by verse_key (e.g. "1:1").
    """
    layer: dict = {}
    total_surahs = len(surah_range)

    for idx, surah_num in enumerate(surah_range, start=1):
        print(f"  [{idx:3d}/{total_surahs}] Surah {surah_num:3d} ...", end=" ", flush=True)

        # --- Fetch verse words ---
        try:
            verses = fetch_chapter_verses(surah_num)
        except Exception as exc:
            print(f"ERROR fetching verses: {exc}")
            time.sleep(1.0)
            continue

        # --- Fetch chapter audio ---
        audio_url = fetch_chapter_audio(surah_num, RECITATION_ID)

        verse_count = 0
        word_count = 0

        for verse in verses:
            verse_key: str = verse["verse_key"]
            words_raw: list[dict] = verse.get("words", [])

            words_out = []
            for w in words_raw:
                char_type = w.get("char_type_name", "word")
                code_v1 = w.get("code_v1")
                tajweed_code = infer_tajweed_code(code_v1, char_type)

                words_out.append(
                    {
                        "position": w.get("position"),
                        "text": w.get("text", ""),
                        "code_v1": code_v1,
                        "char_type": char_type,
                        "tajweed_code": tajweed_code,
                        "page_number": w.get("page_number"),
                        "audio_url": w.get("audio_url"),  # word-by-word audio (relative)
                    }
                )
                word_count += 1

            layer[verse_key] = {
                "words": words_out,
                "audio_url": audio_url,  # full chapter audio
            }
            verse_count += 1

        print(f"{verse_count} verses, {word_count} words  audio={'yes' if audio_url else 'no'}")
        time.sleep(SLEEP_BETWEEN)

    return layer


# ---------------------------------------------------------------------------
# Merge / extend helpers
# ---------------------------------------------------------------------------
def load_existing(path: Path) -> dict:
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_layer(layer: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(layer, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    args = sys.argv[1:]

    # Determine which surahs to fetch
    if "--all" in args:
        surah_range = range(1, 115)
        print("Mode: ALL 114 surahs")
    else:
        surah_range = range(1, 11)
        print("Mode: surahs 1–10 (test run; pass --all for full corpus)")

    print(f"Output: {OUTPUT_FILE}\n")

    # Load any previously saved data so we can extend incrementally
    existing = load_existing(OUTPUT_FILE)
    print(f"Existing entries in tajweed_layer.json: {len(existing)}\n")

    new_layer = build_tajweed_layer(surah_range)

    # Merge (new data overwrites old for same keys)
    merged = {**existing, **new_layer}

    save_layer(merged, OUTPUT_FILE)

    # Summary
    total_verses = len(merged)
    total_words = sum(len(v["words"]) for v in merged.values())
    surahs_with_audio = sum(1 for v in merged.values() if v.get("audio_url"))

    print(f"\n{'='*60}")
    print("TAJWEED LAYER SUMMARY")
    print(f"{'='*60}")
    print(f"  Total verses indexed   : {total_verses:,}")
    print(f"  Total word tokens      : {total_words:,}")
    print(f"  Verses with audio URL  : {surahs_with_audio:,}")
    print(f"  Saved to               : {OUTPUT_FILE}")
    print(f"{'='*60}")

    # Show sample
    sample_key = "1:1"
    if sample_key in merged:
        sample = merged[sample_key]
        print(f"\nSample entry [{sample_key}]:")
        print(f"  audio_url : {sample['audio_url']}")
        for w in sample["words"][:3]:
            print(f"  word[{w['position']}]  text={w['text']}  tajweed={w['tajweed_code']}  code_v1={repr(w['code_v1'])}")


if __name__ == "__main__":
    main()
