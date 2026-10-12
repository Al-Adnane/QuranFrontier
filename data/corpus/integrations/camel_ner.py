"""
CAMeL Tools NER Integration for Quran Corpus
=============================================
Runs Named Entity Recognition on the Quran word corpus (77,647 tokens).
Attempts CAMeL Tools NER first; falls back to a comprehensive rule-based
approach using Quranic proper noun dictionaries.

Output: corpus/integrations/ner_entities.json
"""

import json
import os
import sys
import re
import unicodedata
from collections import defaultdict, Counter
from pathlib import Path
from datetime import datetime

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(str(Path(__file__).resolve().parents[2]))
CORPUS_PATH = BASE_DIR / "corpus" / "word_corpus.json"
OUTPUT_PATH = BASE_DIR / "corpus" / "integrations" / "ner_entities.json"

# ---------------------------------------------------------------------------
# Quranic Proper Noun Dictionaries
# ---------------------------------------------------------------------------

PROPHETS = {
    # Arabic name (with common diacritical variants as keys) -> normalised label
    "موسى": "موسى",
    "عيسى": "عيسى",
    "إبراهيم": "إبراهيم",
    "ابراهيم": "إبراهيم",
    "محمد": "محمد",
    "أحمد": "أحمد",
    "آدم": "آدم",
    "ادم": "آدم",
    "نوح": "نوح",
    "يوسف": "يوسف",
    "داود": "داود",
    "سليمان": "سليمان",
    "يحيى": "يحيى",
    "زكريا": "زكريا",
    "زكريّا": "زكريا",
    "إدريس": "إدريس",
    "ادريس": "إدريس",
    "هود": "هود",
    "صالح": "صالح",
    "شعيب": "شعيب",
    "لوط": "لوط",
    "إسماعيل": "إسماعيل",
    "اسماعيل": "إسماعيل",
    "إسحاق": "إسحاق",
    "اسحاق": "إسحاق",
    "يعقوب": "يعقوب",
    "أيوب": "أيوب",
    "ايوب": "أيوب",
    "ذو الكفل": "ذو الكفل",
    "ذا الكفل": "ذو الكفل",
    "الياس": "إلياس",
    "إلياس": "إلياس",
    "اليسع": "اليسع",
    "يونس": "يونس",
    "ذو القرنين": "ذو القرنين",
    "ذا القرنين": "ذو القرنين",
    "لقمان": "لقمان",
    "عزير": "عزير",
}

COMPANIONS_AND_FIGURES = {
    "مريم": "مريم",
    "فرعون": "فرعون",
    "هامان": "هامان",
    "قارون": "قارون",
    "آسية": "آسية",
    "بلقيس": "بلقيس",
    "جبريل": "جبريل",
    "جبرئيل": "جبريل",
    "ميكائيل": "ميكائيل",
    "ميكال": "ميكائيل",
    "إبليس": "إبليس",
    "ابليس": "إبليس",
    "طالوت": "طالوت",
    "جالوت": "جالوت",
    "أبو لهب": "أبو لهب",
    "ابو لهب": "أبو لهب",
    "العزى": "العزى",
    "اللات": "اللات",
    "مناة": "مناة",
    "إسرائيل": "إسرائيل",
    "اسرائيل": "إسرائيل",
    "الخضر": "الخضر",
    "ذو النون": "يونس",
}

PLACES = {
    "مكة": "مكة",
    "مكّة": "مكة",
    "بكة": "مكة",
    "المدينة": "المدينة",
    "بدر": "بدر",
    "أحد": "أحد",
    "احد": "أحد",
    "سيناء": "سيناء",
    "الطور": "الطور",
    "طور": "الطور",
    "سينين": "سيناء",
    "مصر": "مصر",
    "الشام": "الشام",
    "فلسطين": "فلسطين",
    "اليمن": "اليمن",
    "الحجاز": "الحجاز",
    "بابل": "بابل",
    "نينوى": "نينوى",
    "مدين": "مدين",
    "الأحقاف": "الأحقاف",
    "الرس": "الرس",
    "الحجر": "الحجر",
    "يثرب": "المدينة",
    "القرية": "القرية",
    "الجنة": "الجنة",
    "النار": "النار",
    "جهنم": "جهنم",
    "الفردوس": "الفردوس",
    "عدن": "عدن",
    "المسجد الحرام": "المسجد الحرام",
    "المسجد الأقصى": "المسجد الأقصى",
    "الكعبة": "الكعبة",
    "الصفا": "الصفا",
    "المروة": "المروة",
    "عرفات": "عرفات",
    "منى": "منى",
    "حنين": "حنين",
    "خيبر": "خيبر",
    "تبوك": "تبوك",
    "روم": "الروم",
    "فارس": "فارس",
    "الإسكندرية": "الإسكندرية",
    "اليمامة": "اليمامة",
    "وادي": "وادٍ",
    "الأرض": "الأرض",
}

TRIBES_AND_PEOPLES = {
    "قريش": "قريش",
    "بني إسرائيل": "بني إسرائيل",
    "بنو إسرائيل": "بني إسرائيل",
    "بني اسرائيل": "بني إسرائيل",
    "عاد": "عاد",
    "ثمود": "ثمود",
    "قوم نوح": "قوم نوح",
    "الروم": "الروم",
    "المنافقون": "المنافقون",
    "المشركون": "المشركون",
    "اليهود": "اليهود",
    "النصارى": "النصارى",
    "الأنصار": "الأنصار",
    "المهاجرون": "المهاجرون",
    "المؤمنون": "المؤمنون",
    "الكافرون": "الكافرون",
    "المسلمون": "المسلمون",
    "أهل الكتاب": "أهل الكتاب",
    "مدين": "مدين",
    "لقمان": "لقمان",
    "فرعون": "آل فرعون",
    "آل فرعون": "آل فرعون",
    "آل موسى": "آل موسى",
    "آل إبراهيم": "آل إبراهيم",
    "آل عمران": "آل عمران",
    "آل لوط": "آل لوط",
    "آل داود": "آل داود",
    "الأعراب": "الأعراب",
    "جن": "الجن",
    "الجن": "الجن",
    "إنس": "الإنس",
}

DIVINE_NAMES = {
    "الله": "الله",
    "الرحمن": "الرحمن",
    "ٱلرحمن": "الرحمن",
    "الرحيم": "الرحيم",
    "الملك": "الملك",
    "القدوس": "القدوس",
    "السلام": "السلام",
    "العزيز": "العزيز",
    "الغفور": "الغفور",
    "الرحيم": "الرحيم",
    "الحكيم": "الحكيم",
    "العليم": "العليم",
    "القدير": "القدير",
    "رب": "رب",
    "ربك": "رب",
    "ربنا": "رب",
    "ربهم": "رب",
}

SCRIPTURES_AND_CONCEPTS = {
    "القرآن": "القرآن",
    "الكتاب": "الكتاب",
    "التوراة": "التوراة",
    "الإنجيل": "الإنجيل",
    "الزبور": "الزبور",
    "الفرقان": "الفرقان",
    "الصحف": "الصحف",
    "اللوح المحفوظ": "اللوح المحفوظ",
}

# Category map: (dict_name) -> (entity_type, quranic_category)
CATEGORY_MAP = [
    (PROPHETS,                "PERSON",       "PROPHET"),
    (COMPANIONS_AND_FIGURES,  "PERSON",       "COMPANION"),
    (PLACES,                  "LOCATION",     "PLACE"),
    (TRIBES_AND_PEOPLES,      "ORGANIZATION", "TRIBE"),
    (DIVINE_NAMES,            "MISC",         "DIVINE_NAME"),
    (SCRIPTURES_AND_CONCEPTS, "MISC",         "SCRIPTURE"),
]

# ---------------------------------------------------------------------------
# Arabic normalisation helpers
# ---------------------------------------------------------------------------

def strip_diacritics(text: str) -> str:
    """Remove Arabic diacritical marks (harakat) for matching."""
    diacritic_range = "\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED"
    return re.sub(f"[{diacritic_range}]", "", text)


def normalise_alef(text: str) -> str:
    """Normalise various alef forms to plain alef."""
    text = re.sub(r"[أإآٱ]", "ا", text)
    return text


def normalise(text: str) -> str:
    """Full normalisation for matching: strip diacritics + normalise alef + strip tatweel."""
    text = strip_diacritics(text)
    text = normalise_alef(text)
    text = text.replace("\u0640", "")  # tatweel
    return text.strip()


def build_normalised_lookup() -> dict:
    """Build a lookup dict: normalised_form -> (canonical, entity_type, quranic_category)."""
    lookup = {}
    for (entity_dict, ent_type, qur_cat) in CATEGORY_MAP:
        for raw_key, canonical in entity_dict.items():
            norm = normalise(raw_key)
            if norm and norm not in lookup:
                lookup[norm] = (canonical, ent_type, qur_cat)
    return lookup


# ---------------------------------------------------------------------------
# CAMeL Tools NER (attempt)
# ---------------------------------------------------------------------------

def try_camel_ner(verses: dict) -> tuple[list, bool]:
    """
    Attempt to use CAMeL Tools NER.
    Returns (entities_list, success_flag).
    """
    try:
        from camel_tools.ner import NERecognizer
        from camel_tools.tokenizers.word import simple_word_tokenize

        print("  [INFO] CAMeL Tools NER found – loading model...")
        ner = NERecognizer.pretrained()

        entities = []
        verse_count = 0
        for verse_key, words in verses.items():
            arabic_text = " ".join(w["text_ar_stripped"] for w in words)
            tokens = simple_word_tokenize(arabic_text)
            labels = ner.predict_sentence(tokens)

            current_entity_tokens = []
            current_labels = []
            current_start = None

            for idx, (token, label) in enumerate(zip(tokens, labels)):
                if label.startswith("B-"):
                    if current_entity_tokens:
                        _flush_camel_entity(
                            entities, verse_key, words,
                            current_entity_tokens, current_labels, current_start
                        )
                    current_entity_tokens = [token]
                    current_labels = [label]
                    current_start = idx
                elif label.startswith("I-") and current_entity_tokens:
                    current_entity_tokens.append(token)
                    current_labels.append(label)
                else:
                    if current_entity_tokens:
                        _flush_camel_entity(
                            entities, verse_key, words,
                            current_entity_tokens, current_labels, current_start
                        )
                        current_entity_tokens = []
                        current_labels = []
                        current_start = None

            if current_entity_tokens:
                _flush_camel_entity(
                    entities, verse_key, words,
                    current_entity_tokens, current_labels, current_start
                )
            verse_count += 1

        print(f"  [INFO] CAMeL NER processed {verse_count} verses, found {len(entities)} entities.")
        return entities, True

    except ImportError:
        print("  [INFO] camel-tools not installed – using rule-based fallback.")
        return [], False
    except Exception as exc:
        print(f"  [WARN] CAMeL Tools NER failed ({exc}) – using rule-based fallback.")
        return [], False


def _map_camel_label(label_str: str, entity_text: str) -> tuple[str, str]:
    """Map CAMeL label to (entity_type, quranic_category)."""
    base = label_str.replace("B-", "").replace("I-", "").upper()
    norm_text = normalise(entity_text)

    if base == "PERS" or base == "PER" or base == "PERSON":
        if norm_text in {normalise(k) for k in PROPHETS}:
            return "PERSON", "PROPHET"
        return "PERSON", "COMPANION"
    if base in ("LOC", "LOCATION", "GPE"):
        return "LOCATION", "PLACE"
    if base in ("ORG", "ORGANIZATION"):
        return "ORGANIZATION", "TRIBE"
    return "MISC", "OTHER"


def _flush_camel_entity(entities, verse_key, words, tokens, labels, start_idx):
    entity_text = " ".join(tokens)
    base_label = labels[0] if labels else "O"
    ent_type, qur_cat = _map_camel_label(base_label, entity_text)

    # Try to refine category using our dictionaries
    norm = normalise(entity_text)
    lookup = build_normalised_lookup()
    if norm in lookup:
        canonical, ent_type, qur_cat = lookup[norm]
    else:
        canonical = entity_text

    entities.append({
        "verse_key": verse_key,
        "word_positions": list(range(start_idx, start_idx + len(tokens))),
        "entity_text": entity_text,
        "entity_canonical": canonical,
        "entity_type": ent_type,
        "quranic_category": qur_cat,
        "detection_method": "camel_ner",
    })


# ---------------------------------------------------------------------------
# Rule-based NER fallback
# ---------------------------------------------------------------------------

def rule_based_ner(verses: dict) -> list:
    """
    Scan every verse for known Quranic proper nouns.
    Uses both single-word and multi-word token matching.
    Returns list of entity dicts.
    """
    lookup = build_normalised_lookup()

    # Sort keys by length (longest first) to prefer multi-word matches
    sorted_keys = sorted(lookup.keys(), key=lambda k: len(k.split()), reverse=True)

    entities = []

    for verse_key, words in verses.items():
        # Build per-verse token list with normalised forms
        token_list = []
        for w in words:
            raw = w.get("text_ar_stripped") or w.get("text_ar_full", "")
            token_list.append({
                "raw": raw,
                "norm": normalise(raw),
                "pos": w["position_in_verse"],
            })

        matched_positions = set()
        n = len(token_list)

        for norm_key in sorted_keys:
            key_tokens = norm_key.split()
            key_len = len(key_tokens)
            canonical, ent_type, qur_cat = lookup[norm_key]

            for start in range(n - key_len + 1):
                # Skip if any position already matched
                positions = list(range(start, start + key_len))
                if any(p in matched_positions for p in positions):
                    continue

                window_norms = [token_list[i]["norm"] for i in positions]
                if window_norms == key_tokens:
                    matched_positions.update(positions)
                    entity_text = " ".join(token_list[i]["raw"] for i in positions)
                    word_positions = [token_list[i]["pos"] for i in positions]

                    entities.append({
                        "verse_key": verse_key,
                        "word_positions": word_positions,
                        "entity_text": entity_text,
                        "entity_canonical": canonical,
                        "entity_type": ent_type,
                        "quranic_category": qur_cat,
                        "detection_method": "rule_based",
                    })

    return entities


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def load_corpus(path: Path) -> list:
    print(f"Loading corpus from {path} …")
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    print(f"  Loaded {len(data):,} word tokens.")
    return data


def group_by_verse(tokens: list) -> dict:
    """Group token list into an ordered dict keyed by verse_key."""
    verses = defaultdict(list)
    for tok in tokens:
        verses[tok["verse_key"]].append(tok)
    # Sort each verse's tokens by position
    for vk in verses:
        verses[vk].sort(key=lambda t: t.get("position_in_verse", 0))
    print(f"  Grouped into {len(verses):,} verses.")
    return dict(verses)


def save_results(entities: list, method: str):
    output = {
        "metadata": {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "detection_method": method,
            "total_entities": len(entities),
            "corpus": "Quran – 77,647 word tokens",
        },
        "entities": entities,
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(output, fh, ensure_ascii=False, indent=2)
    print(f"\nSaved {len(entities):,} entities -> {OUTPUT_PATH}")


def print_summary(entities: list):
    print("\n" + "=" * 60)
    print("NER SUMMARY")
    print("=" * 60)

    print(f"\nTotal entities found: {len(entities):,}")

    # Category breakdown
    cat_counter = Counter(e["quranic_category"] for e in entities)
    print("\nBreakdown by Quranic category:")
    for cat, count in cat_counter.most_common():
        bar = "#" * min(40, count // max(1, max(cat_counter.values()) // 40))
        print(f"  {cat:<20} {count:>6,}  {bar}")

    # Entity type breakdown
    type_counter = Counter(e["entity_type"] for e in entities)
    print("\nBreakdown by entity type:")
    for etype, count in type_counter.most_common():
        print(f"  {etype:<20} {count:>6,}")

    # Top 10 most mentioned
    entity_verse_map = defaultdict(set)
    entity_total = Counter()
    for e in entities:
        key = e["entity_canonical"]
        entity_verse_map[key].add(e["verse_key"])
        entity_total[key] += 1

    print("\nTop 10 most mentioned entities (by occurrence count):")
    print(f"  {'Entity':<25} {'Occurrences':>12}  {'Unique Verses':>14}")
    print("  " + "-" * 55)
    for canonical, total in entity_total.most_common(10):
        unique_verses = len(entity_verse_map[canonical])
        print(f"  {canonical:<25} {total:>12,}  {unique_verses:>14,}")

    # Sample records
    print("\nSample entity records (5 examples):")
    samples = entities[:5] if len(entities) >= 5 else entities
    for i, rec in enumerate(samples, 1):
        print(f"\n  [{i}] verse_key      : {rec['verse_key']}")
        print(f"       entity_text   : {rec['entity_text']}")
        print(f"       entity_canonical: {rec['entity_canonical']}")
        print(f"       entity_type   : {rec['entity_type']}")
        print(f"       quranic_cat   : {rec['quranic_category']}")
        print(f"       word_positions: {rec['word_positions']}")
        print(f"       method        : {rec['detection_method']}")

    print("\n" + "=" * 60)


def main():
    print("=" * 60)
    print("Quran Corpus NER – CAMeL Tools + Rule-Based Fallback")
    print("=" * 60 + "\n")

    # 1. Load
    tokens = load_corpus(CORPUS_PATH)

    # 2. Group by verse
    verses = group_by_verse(tokens)

    # 3. Try CAMeL Tools NER
    print("\nAttempting CAMeL Tools NER …")
    entities, camel_success = try_camel_ner(verses)
    method = "camel_ner"

    # 4. Fallback to rule-based if needed
    if not camel_success or len(entities) == 0:
        if not camel_success:
            print("\nFalling back to rule-based NER …")
        else:
            print("\nCAMeL NER returned 0 entities; running rule-based as supplement …")
        rb_entities = rule_based_ner(verses)
        if camel_success and rb_entities:
            # Merge, dedup on (verse_key, entity_text, word_positions)
            existing = {
                (e["verse_key"], e["entity_text"], tuple(e["word_positions"]))
                for e in entities
            }
            for e in rb_entities:
                key = (e["verse_key"], e["entity_text"], tuple(e["word_positions"]))
                if key not in existing:
                    entities.append(e)
            method = "camel_ner+rule_based"
        else:
            entities = rb_entities
            method = "rule_based"
        print(f"  Rule-based NER found {len(entities):,} entities.")

    # 5. Sort by verse_key then word position
    def sort_key(e):
        vk = e["verse_key"]
        parts = vk.split(":")
        try:
            return (int(parts[0]), int(parts[1]), e["word_positions"][0] if e["word_positions"] else 0)
        except (IndexError, ValueError):
            return (0, 0, 0)

    entities.sort(key=sort_key)

    # 6. Save
    save_results(entities, method)

    # 7. Print summary
    print_summary(entities)


if __name__ == "__main__":
    main()
