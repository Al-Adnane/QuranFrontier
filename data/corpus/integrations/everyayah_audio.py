"""
EveryAyah Audio Map
===================
Generates a complete audio URL map for all 6,236 Quranic verses across
5 reciters hosted on everyayah.com.

URL pattern:
  https://www.everyayah.com/data/{reciter_folder}/{surah_padded}{ayah_padded}.mp3
  e.g.  https://www.everyayah.com/data/Alafasy_128kbps/001001.mp3  → 1:1

Note on Warsh:  EveryAyah does not host a Warsh-tradition reciter.
                Ghamadi_40kbps (Sa'd al-Ghamidi, Hafs) is used as the
                5th reciter instead.  To swap in a real Warsh source,
                update RECITERS below.

Output: corpus/integrations/audio_layer.json
"""

import json
import sys
import urllib.request
import urllib.error
from pathlib import Path

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BASE = "https://www.everyayah.com/data"

# (key_in_json, folder_on_server, description)
RECITERS: list[tuple[str, str, str]] = [
    ("alafasy",  "Alafasy_128kbps",               "Mishary Alafasy — Hafs 128 kbps"),
    ("husary",   "Husary_128kbps",                 "Mahmoud Khalil Al-Husary — Hafs 128 kbps"),
    ("abu_bakr", "Abu_Bakr_Ash-Shaatree_128kbps",  "Abu Bakr Ash-Shatri — Hafs 128 kbps"),
    ("ghamadi",  "Ghamadi_40kbps",                 "Sa'd al-Ghamidi — Hafs 40 kbps (Warsh unavailable on EveryAyah)"),
    ("abdulbasit","Abdul_Basit_Murattal_192kbps",  "Abdul Basit AbdulSamad — Murattal 192 kbps"),
]

# Standard Hafs/Uthmani verse counts per surah (114 entries)
SURAH_VERSE_COUNTS: list[int] = [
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
OUTPUT_FILE = OUTPUT_DIR / "audio_layer.json"

# Sample verses to spot-check (spread across the corpus)
SAMPLE_VERSE_KEYS = ["1:1", "2:255", "36:1", "67:1", "114:6"]


# ---------------------------------------------------------------------------
# URL builder
# ---------------------------------------------------------------------------
def verse_url(reciter_folder: str, surah: int, ayah: int) -> str:
    """Build the canonical EveryAyah MP3 URL for a single verse."""
    filename = f"{surah:03d}{ayah:03d}.mp3"
    return f"{BASE}/{reciter_folder}/{filename}"


def all_verse_keys() -> list[tuple[int, int]]:
    """Return (surah, ayah) tuples for all 6,236 verses."""
    keys: list[tuple[int, int]] = []
    for surah_idx, verse_count in enumerate(SURAH_VERSE_COUNTS, start=1):
        for ayah in range(1, verse_count + 1):
            keys.append((surah_idx, ayah))
    return keys


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------
def verify_url(url: str, timeout: int = 10) -> tuple[bool, int]:
    """
    Send an HTTP HEAD request (following redirects) and return (ok, status_code).
    Returns (False, 0) on network error.
    """
    try:
        req = urllib.request.Request(url, method="HEAD")
        req.add_header("User-Agent", "QuranFrontier/1.0 (corpus research)")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200, resp.status
    except urllib.error.HTTPError as exc:
        return False, exc.code
    except Exception:
        return False, 0


def verify_samples(layer: dict) -> None:
    """Check 5 sample verse URLs for the first reciter and print results."""
    primary_key, primary_folder, _ = RECITERS[0]
    print(f"\nVerifying sample URLs ({primary_key}):")
    all_ok = True
    for vk in SAMPLE_VERSE_KEYS:
        entry = layer.get(vk, {})
        url = entry.get(primary_key, "")
        ok, code = verify_url(url)
        mark = "OK" if ok else "FAIL"
        print(f"  [{mark:4s}] {code}  {vk:8s}  {url}")
        if not ok:
            all_ok = False
    print(f"  Result: {'all OK' if all_ok else 'some failures — check URLs above'}")


# ---------------------------------------------------------------------------
# Main build
# ---------------------------------------------------------------------------
def build_audio_layer() -> dict:
    """
    Build the complete audio layer dict keyed by verse_key ("surah:ayah").
    """
    keys = all_verse_keys()
    total = len(keys)
    print(f"Building audio map for {total:,} verses x {len(RECITERS)} reciters ...")

    layer: dict = {}
    for surah, ayah in keys:
        verse_key = f"{surah}:{ayah}"
        entry: dict = {}
        for rec_key, folder, _ in RECITERS:
            entry[rec_key] = verse_url(folder, surah, ayah)
        layer[verse_key] = entry

    print(f"Done. Total entries: {len(layer):,}")
    return layer


def save_layer(layer: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(layer, f, ensure_ascii=False, indent=2)
    size_mb = path.stat().st_size / 1_048_576
    print(f"Saved: {path}  ({size_mb:.1f} MB)")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    layer = build_audio_layer()

    # Spot-check 5 sample URLs before saving
    verify_samples(layer)

    save_layer(layer, OUTPUT_FILE)

    # Summary
    print(f"\n{'='*60}")
    print("AUDIO LAYER SUMMARY")
    print(f"{'='*60}")
    print(f"  Total verse entries    : {len(layer):,}")
    expected_total = sum(SURAH_VERSE_COUNTS)
    print(f"  Expected (Hafs canon)  : {expected_total:,}")
    print(f"  Match                  : {'YES' if len(layer) == expected_total else 'NO — check verse counts'}")
    print(f"\n  Reciters included:")
    for key, folder, desc in RECITERS:
        print(f"    {key:12s}  {folder}  —  {desc}")
    print(f"\n  Sample URL:")
    print(f"    {layer['1:1']['alafasy']}")
    print(f"    {layer['2:255']['husary']}")
    print(f"    {layer['114:6']['abdulbasit']}")
    print(f"\n  Output file: {OUTPUT_FILE}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
