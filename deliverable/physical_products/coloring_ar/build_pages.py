#!/usr/bin/env python3
"""
AR Coloring Book — content pipeline.

Cross-checks every hand-curated parable entry's verse_text_ar against the
verified corpus (complete_word_corpus.json) — if a citation drifts or was
mistyped, the build fails loudly instead of printing a wrong verse on a
child's page. Then emits one page record per parable: illustrator brief,
printed caption, AR animation brief, and narration/quiz content for the
companion app.

Usage: python3 build_pages.py            # build + verify all pages
       python3 build_pages.py --check    # verification only, no output
"""
import argparse
import json
import os
import sys
import unicodedata

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORD_CORPUS = os.path.join(BASE, "data/quran/corpus_extraction/data/comprehensive/complete_word_corpus.json")
HERE = os.path.dirname(os.path.abspath(__file__))
CATALOGUE = os.path.join(HERE, "parables_catalogue.json")


def load_verified_verses():
    verses = json.load(open(WORD_CORPUS, encoding="utf-8"))["verses"]
    return {v["verse_key"]: v["verse_text"] for v in verses}


def _norm(s):
    """Comparison-only normalization: strips BOM and applies Unicode NFC.
    Arabic combining diacritics can be encoded in different orders (NFC vs
    NFD) depending on the input method — visually identical text can compare
    unequal without this. This does NOT alter which letters/diacritics are
    present, only their encoding, so it can't hide a real mismatch."""
    s = s.replace("﻿", "").strip()
    return unicodedata.normalize("NFC", s)


def verify_catalogue(catalogue, verified_verses):
    errors = []
    for p in catalogue["parables"]:
        vk = p["verse_key"]
        if vk not in verified_verses:
            errors.append(f"{p['id']}: verse_key {vk} does not exist in the verified corpus")
            continue
        corpus_text = _norm(verified_verses[vk])
        entry_text = _norm(p["verse_text_ar"])
        # entry_text may be a leading excerpt of a longer verse — check prefix match
        if not corpus_text.startswith(entry_text) and entry_text not in corpus_text:
            errors.append(
                f"{p['id']} ({vk}): verse_text_ar does not match corpus.\n"
                f"    catalogue: {entry_text}\n"
                f"    corpus:    {corpus_text}"
            )
    return errors


def build_page(p):
    return {
        "id": p["id"],
        "surah_verse": f"{p['surah']} {p['verse_key']}",
        "print_page": {
            "title": p["title"],
            "illustrator_brief": p["scene_description"],
            "printed_caption": p["coloring_caption"],
            "no_human_figures": True,
        },
        "ar_trigger": {
            "marker_id": p["id"],
            "animation_brief": p["ar_animation_brief"],
        },
        "app_content": {
            "narration_script": p["narration_script"],
            "quiz_question": p["quiz_question"],
            "quiz_answer": p["quiz_answer"],
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify only, don't print output")
    args = ap.parse_args()

    catalogue = json.load(open(CATALOGUE, encoding="utf-8"))
    verified_verses = load_verified_verses()
    errors = verify_catalogue(catalogue, verified_verses)

    if errors:
        print(f"BUILD FAILED — {len(errors)} verse citation error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Verified {len(catalogue['parables'])} verse citations against the corpus — all match.",
          file=sys.stderr)

    if not args.check:
        pages = [build_page(p) for p in catalogue["parables"]]
        print(json.dumps({"total_pages": len(pages), "pages": pages}, ensure_ascii=False, indent=2))
