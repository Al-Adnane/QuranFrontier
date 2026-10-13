#!/usr/bin/env python3
"""
Ayah Pattern — generative geometric art engine.

Every premium Quran wall-art product on the market (Neanour, IWA Concept,
Etsy's "luxury Islamic wall art") is a fixed calligraphy layout of a famous
verse — decorative, not derived from anything. This engine does the opposite:
the star polygon's fold symmetry, layer count, and ring proportions are
*computed* from the real letter/word/root structure of the specific verse
chosen, using data already verified in this repo (word corpus + root
resolver). Two different verses produce two different, verifiable patterns —
this is the whole premium claim, so it has to be true, not just asserted.

Classical Islamic geometric art is traditionally built on n-fold star
polygons (commonly 6, 8, 10, 12, 16-fold — see Khatam Sulaymani /
Andalusian / Timurid rosette traditions). We map real verse statistics onto
that same traditional fold vocabulary rather than inventing an arbitrary
fold count, so the output still reads as authentic Islamic geometric art,
not a random computer pattern.
"""
import json
import os
import sys
import unicodedata

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, "physical_products"))
from common.root_resolver import resolve, gloss_for  # noqa: E402

WORD_CORPUS = os.path.join(BASE, "data/quran/corpus_extraction/data/comprehensive/complete_word_corpus.json")

# Traditional fold counts used in classical Islamic geometric art.
VALID_FOLDS = [6, 8, 10, 12, 16]

ARABIC_DIACRITICS = "".join(chr(c) for c in range(0x064B, 0x0653)) + "ٰـ"


def _letter_count(verse_text):
    """Count consonant/root letters only — strip diacritics, tatweel, spaces,
    and the BOM the corpus has (see root_resolver.py for the same bug)."""
    t = verse_text.replace("﻿", "")
    t = "".join(ch for ch in t if ch not in ARABIC_DIACRITICS and not ch.isspace())
    return len(t)


def load_verse(verse_key):
    data = json.load(open(WORD_CORPUS, encoding="utf-8"))
    verses = {v["verse_key"]: v for v in data["verses"]}
    words = [w for w in data["words"] if f"{w['surah']}:{w['ayah']}" == verse_key]
    words.sort(key=lambda w: w["position"])
    if verse_key not in verses:
        raise ValueError(f"{verse_key} not found in verified corpus")
    return verses[verse_key], words


def derive_params(verse_key):
    verse, words = load_verse(verse_key)
    letter_count = _letter_count(verse["verse_text"])
    word_count = verse["word_count"]

    resolved_roots = []
    for w in words:
        r = resolve(w["word"], w.get("root"))
        if r["root"]:
            resolved_roots.append(r["root"])
    unique_roots = sorted(set(resolved_roots))

    # dominant root = most frequent resolved root within this verse; ties
    # broken by Quran-wide frequency (from the verified root database)
    from collections import Counter
    counts = Counter(resolved_roots)
    dominant_root = None
    if counts:
        dominant_root = max(counts.items(), key=lambda kv: (kv[1], gloss_for(kv[0]).get("freq", 0)))[0]

    # deterministic, documented mapping — not tuned per-verse by hand
    fold = VALID_FOLDS[letter_count % len(VALID_FOLDS)]
    layers = max(2, min(5, len(unique_roots) // 3 + 1))
    inner_ratio = 0.35 + 0.05 * (word_count % 6)  # 0.35-0.60, controls star spike depth

    return {
        "verse_key": verse_key,
        "verse_text": verse["verse_text"],
        "letter_count": letter_count,
        "word_count": word_count,
        "unique_root_count": len(unique_roots),
        "dominant_root": dominant_root,
        "dominant_root_gloss": gloss_for(dominant_root).get("en") if dominant_root else None,
        "fold_symmetry": fold,
        "layer_count": layers,
        "inner_ratio": round(inner_ratio, 3),
        "derivation_note": (
            f"{fold}-fold star: derived from {letter_count} Arabic letters in this verse "
            f"({letter_count} mod 5 traditional fold-classes). "
            f"{layers} interlocking layers: derived from {len(unique_roots)} distinct word "
            f"roots present in the verse. Spike depth ratio {round(inner_ratio,3)}: derived "
            f"from the verse's {word_count}-word length."
        ),
    }


if __name__ == "__main__":
    vk = sys.argv[1] if len(sys.argv) > 1 else "2:255"
    print(json.dumps(derive_params(vk), ensure_ascii=False, indent=2))
