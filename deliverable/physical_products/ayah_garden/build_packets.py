#!/usr/bin/env python3
"""
Ayah Garden — content pipeline.

Cross-checks every hand-curated seed packet's verse_text_ar against the
verified corpus, same discipline as coloring_ar and ayah_pattern. Uses NFC
Unicode normalization from the start this time — that bug has now shown up
in two prior products (coloring_ar, ayah_pattern), so it's handled here
before a first failing run, not after one.

Usage: python3 build_packets.py --check   # verify citations only
       python3 build_packets.py           # full packet data
"""
import argparse
import json
import os
import sys
import unicodedata

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORD_CORPUS = os.path.join(BASE, "data/quran/corpus_extraction/data/comprehensive/complete_word_corpus.json")
HERE = os.path.dirname(os.path.abspath(__file__))
PACKETS = os.path.join(HERE, "seed_packets.json")


def _nfc(s):
    return unicodedata.normalize("NFC", s.replace("﻿", "").strip())


def load_verified_verses():
    verses = json.load(open(WORD_CORPUS, encoding="utf-8"))["verses"]
    return {v["verse_key"]: v["verse_text"] for v in verses}


def verify_packets(data, verified_verses):
    errors = []
    for p in data["packets"]:
        vk = p["verse_key"]
        if vk not in verified_verses:
            errors.append(f"{p['id']}: verse_key {vk} does not exist in the verified corpus")
            continue
        corpus_text = _nfc(verified_verses[vk])
        entry_text = _nfc(p["verse_text_ar"])
        if entry_text not in corpus_text and not corpus_text.startswith(entry_text):
            errors.append(
                f"{p['id']} ({vk}): verse_text_ar does not match corpus.\n"
                f"    packet: {entry_text}\n"
                f"    corpus: {corpus_text}"
            )
    return errors


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    data = json.load(open(PACKETS, encoding="utf-8"))
    verified_verses = load_verified_verses()
    errors = verify_packets(data, verified_verses)

    if errors:
        print(f"BUILD FAILED — {len(errors)} verse citation error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Verified {len(data['packets'])} verse citations against the corpus — all match.", file=sys.stderr)

    if not args.check:
        print(json.dumps(data, ensure_ascii=False, indent=2))
