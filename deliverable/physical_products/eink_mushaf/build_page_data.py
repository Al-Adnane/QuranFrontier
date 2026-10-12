#!/usr/bin/env python3
"""
E-Ink Study Mushaf — content pipeline.
Reads the verified word/root corpus and emits one JSON record per verse:
word list, per-word root + gloss, occurrence count of that root in the Quran.
This is the payload the e-ink firmware renders and taps into (word -> popup).

Root resolution goes through common/root_resolver.py, which fixes the source
corpus's broken "first 3 letters" root field (see that module's docstring).
Every token carries a `confidence` field — the firmware should render
low/no-confidence words as plain text with no tappable popup rather than
show a wrong gloss.

Usage: python3 build_page_data.py 2 255   (surah 2, ayah 255 = Ayat al-Kursi)
       python3 build_page_data.py --surah 1   (whole surah)
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, "physical_products"))

from common.root_resolver import resolve, gloss_for, load_words  # noqa: E402


def _token_payload(w):
    r = resolve(w["word"], w.get("root"))
    if r["method"] == "particle":
        return {
            "word": w["word"],
            "root": None,
            "gloss_en": None,
            "root_frequency_in_quran": None,
            "confidence": "n/a",
            "note": "grammatical particle — no derivational root",
            "tappable": False,
        }
    if r["root"] is None:
        return {
            "word": w["word"],
            "root": None,
            "gloss_en": None,
            "root_frequency_in_quran": None,
            "confidence": "none",
            "note": "unresolved — do not render as tappable",
            "tappable": False,
        }
    g = gloss_for(r["root"])
    return {
        "word": w["word"],
        "root": r["root"],
        "gloss_en": g.get("en") or None,
        "root_frequency_in_quran": g.get("freq"),
        "occurrence_of_this_word_root": w.get("root_occurrence_number"),
        "confidence": r["confidence"],
        "resolution_method": r["method"],
        "tappable": bool(g.get("en")),
    }


def build_verse_page(words, surah, ayah):
    verse_words = [w for w in words if w["surah"] == surah and w["ayah"] == ayah]
    verse_words.sort(key=lambda w: w["position"])
    tokens = [_token_payload(w) for w in verse_words]
    return {"surah": surah, "ayah": ayah, "tokens": tokens}


def build_surah_page(words, surah):
    ayahs = sorted({w["ayah"] for w in words if w["surah"] == surah})
    return [build_verse_page(words, surah, a) for a in ayahs]


if __name__ == "__main__":
    words = load_words()
    if "--surah" in sys.argv:
        surah = int(sys.argv[sys.argv.index("--surah") + 1])
        out = build_surah_page(words, surah)
    else:
        surah, ayah = int(sys.argv[1]), int(sys.argv[2])
        out = build_verse_page(words, surah, ayah)
    print(json.dumps(out, ensure_ascii=False, indent=2))
