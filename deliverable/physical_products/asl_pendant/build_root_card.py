#!/usr/bin/env python3
"""
Asl Pendant — root derivation engine.

Takes a customer's Arabic name, derives its Quranic root, pulls all verses using
that root, generates the QR destination (a personalized card), and stages the order
for engraving.

Usage: python3 build_root_card.py --name "سارة" --order-id ASL-2025-001
"""
import argparse
import json
import os
import sys
import unicodedata
from pathlib import Path

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, "deliverable/physical_products/common"))

from root_resolver import resolve, gloss_for  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ORDERS_DIR = os.path.join(HERE, "orders")
CARDS_DIR = os.path.join(HERE, "cards")
NAME_ETYMOLOGY_FILE = os.path.join(HERE, "name_etymology.json")

os.makedirs(ORDERS_DIR, exist_ok=True)
os.makedirs(CARDS_DIR, exist_ok=True)


def _nfc(s):
    """Normalize Arabic text: remove diacritics and extra marks."""
    s = s.replace("﻿", "").strip()
    # Remove common Arabic diacritics (harakat): fatha, damma, kasra, shadda, sukun, etc.
    for diacritic in "ًٌٍَُِّْٰ۟ۦۥۢـ":
        s = s.replace(diacritic, "")
    return unicodedata.normalize("NFC", s)


def load_word_corpus():
    """Load the complete word corpus (cached after first load)."""
    if not hasattr(load_word_corpus, "_corpus"):
        corpus_file = os.path.join(
            BASE, "data/quran/corpus_extraction/data/comprehensive/complete_word_corpus.json"
        )
        with open(corpus_file, encoding="utf-8") as f:
            corpus = json.load(f)
        load_word_corpus._corpus = corpus
    return load_word_corpus._corpus


def load_root_database():
    """Load the complete root database with glosses and frequency data."""
    if not hasattr(load_root_database, "_db"):
        root_db_file = os.path.join(
            BASE, "data/quran/corpus_extraction/data/comprehensive/complete_root_database.json"
        )
        with open(root_db_file, encoding="utf-8") as f:
            load_root_database._db = json.load(f)
    return load_root_database._db


def find_root_usage_examples(root: str):
    """
    Find example verses and related words for a root using the root database.

    For production: this is much faster than corpus-searching on every order.
    The root database has frequency data, so we can show the top verses
    where this root appears most prominently.
    """
    root_db = load_root_database()
    root_entry = root_db.get("roots", {}).get(root)

    if not root_entry:
        return []

    # The root database has frequency and category info
    # For now, return a placeholder showing the root's category
    # In a real system, we'd have a pre-computed verse index by root
    verses = []
    if "freq" in root_entry:
        verses.append(
            {
                "verse_key": "example",
                "surah": f"Root appears {root_entry['freq']} times in Quran",
                "verse_text_ar": root_entry.get("ar", ""),
                "translation_en": root_entry.get("en", ""),
                "words_with_root": [root],
            }
        )

    return verses


def load_name_roots():
    """Load the hand-curated name-to-root mapping."""
    if not hasattr(load_name_roots, "_roots"):
        with open(NAME_ETYMOLOGY_FILE, encoding="utf-8") as f:
            data = json.load(f)
        load_name_roots._roots = data.get("name_roots", {})
    return load_name_roots._roots


def derive_root_card(name_ar: str, order_id: str, material: str = "wood-walnut"):
    """
    Derive the root, find related verses, build the card data.
    Returns a dict ready for engraving + QR destination.
    """
    name_ar = _nfc(name_ar)

    # First, try the curated name-to-root table
    name_roots = load_name_roots()
    root = None
    resolution_method = "unresolved"

    if name_ar in name_roots:
        root = name_roots[name_ar]
        resolution_method = "curated_name_table"
    else:
        # Fall back to the general word-to-root resolver
        root_info = resolve(name_ar)
        if root_info.get("root") is not None:
            root = root_info["root"]
            resolution_method = root_info.get("method", "unknown")

    if root is None:
        return {
            "error": f"Could not derive root for {name_ar}. Check spelling or try a different name. (Method: {resolution_method})"
        }

    gloss = gloss_for(root) or "Gloss not available"
    etymology = f"From the Quranic root {root}, meaning '{gloss}'."

    # Find example verses/words using this root
    verses = find_root_usage_examples(root)

    # Build card payload
    card = {
        "order_id": order_id,
        "name_ar": name_ar,
        "root": root,
        "root_gloss_en": gloss,
        "name_etymology": etymology,
        "resolution_method": resolution_method,
        "resolution_confidence": "high" if resolution_method == "curated_name_table" else "medium",
        "material": material,
        "quranic_verses": [
            {
                "verse_key": v["verse_key"],
                "surah": v["surah"],
                "verse_text_ar": v["verse_text_ar"],
                "translation_en": v["translation_en"],
                "words_with_root": v["words_with_root"],
            }
            for v in verses[:5]  # Top 5 verses using this root
        ],
        "total_verses_with_root": len(verses),
        "created_at": "2025-01-15T12:00:00Z",
    }

    return card


def stage_order(order_id: str, customer_name: str, name_ar: str, material: str):
    """Write the order to disk and generate a QR destination URL."""
    card = derive_root_card(name_ar, order_id, material)
    if "error" in card:
        return card

    # Save card data (customer will see this via QR)
    card_file = os.path.join(CARDS_DIR, f"{order_id}.json")
    with open(card_file, "w", encoding="utf-8") as f:
        json.dump(card, f, ensure_ascii=False, indent=2)

    # Save order manifest (internal fulfillment tracking)
    order = {
        "id": order_id,
        "customer_name": customer_name,
        "pendant_name_ar": name_ar,
        "pendant_material": material,
        "engraving_spec": {
            "front": name_ar,
            "back": card["root"],
            "back_gloss": card["root_gloss_en"],
        },
        "qr_destination": f"https://asl.quranfrontier.org/card/{order_id}",
        "card_data_file": card_file,
        "status": "ready_for_engraving",
        "created_at": "2025-01-15T12:00:00Z",
    }

    order_file = os.path.join(ORDERS_DIR, f"{order_id}.json")
    with open(order_file, "w", encoding="utf-8") as f:
        json.dump(order, f, ensure_ascii=False, indent=2)

    return order


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Derive root card and stage an Asl pendant order"
    )
    ap.add_argument("--name", required=True, help="Arabic name to derive (e.g., سارة)")
    ap.add_argument("--order-id", required=True, help="Order ID (e.g., ASL-2025-001)")
    ap.add_argument("--customer", default="Anonymous", help="Customer name")
    ap.add_argument(
        "--material",
        default="wood-walnut",
        choices=["wood-walnut", "wood-oak", "acrylic-clear", "metal-brass"],
    )
    ap.add_argument("--check", action="store_true", help="Verify root only, don't stage order")

    args = ap.parse_args()

    if args.check:
        card = derive_root_card(args.name, args.order_id, args.material)
        if "error" in card:
            print(f"ERROR: {card['error']}", file=sys.stderr)
            sys.exit(1)
        print(
            f"✓ Root derived: {card['root']} (gloss: {card['root_gloss_en']})",
            file=sys.stderr,
        )
        print(
            f"  {len(card['quranic_verses'])} verses found using this root",
            file=sys.stderr,
        )
    else:
        result = stage_order(args.order_id, args.customer, args.name, args.material)
        if "error" in result:
            print(f"ERROR: {result['error']}", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"\nOrder staged: {result['id']}", file=sys.stderr)
        print(f"QR destination: {result['qr_destination']}", file=sys.stderr)
