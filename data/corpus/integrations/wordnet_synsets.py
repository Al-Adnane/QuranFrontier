"""
Integration 1: Arabic WordNet Synset Mapping
Maps Quranic roots to Arabic WordNet (AWN v2) synsets via the `wn` library,
and builds a manual semantic field mapping based on classical Islamic lexicography.

Outputs:
  corpus/integrations/semantic_fields.json
"""

import json
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(str(Path(__file__).resolve().parents[2]) + '/corpus')
WORD_CORPUS_PATH = BASE_DIR / "word_corpus.json"
OUTPUT_PATH = BASE_DIR / "integrations" / "semantic_fields.json"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Manual Semantic Field Mapping — top 100 Quranic roots
# Based on classical Islamic lexicography (Lane's Lexicon, Lisān al-ʿArab, etc.)
# ---------------------------------------------------------------------------
QURANIC_ROOT_SEMANTIC_FIELDS = {
    # Knowledge & Cognition
    "علم": {"field": "knowledge", "related": ["فهم", "عرف", "درس", "حكم"], "hypernym": "cognition"},
    "عقل": {"field": "reason/intellect", "related": ["فكر", "فهم", "ذكر"], "hypernym": "cognition"},
    "فكر": {"field": "thought/reflection", "related": ["عقل", "ذكر", "تدبر"], "hypernym": "cognition"},
    "فهم": {"field": "understanding", "related": ["علم", "عقل", "درك"], "hypernym": "cognition"},
    "عرف": {"field": "recognition/knowing", "related": ["علم", "درك", "شهد"], "hypernym": "cognition"},
    "درس": {"field": "study/learning", "related": ["علم", "قرأ", "كتب"], "hypernym": "education"},
    "ذكر": {"field": "remembrance/mention", "related": ["نسي", "علم", "قلب"], "hypernym": "cognition"},
    "نسي": {"field": "forgetting/heedlessness", "related": ["ذكر", "غفل"], "hypernym": "cognition"},
    "حكم": {"field": "wisdom/judgment", "related": ["علم", "عدل", "قضى"], "hypernym": "cognition"},

    # Communication & Scripture
    "كتب": {"field": "writing/scripture", "related": ["قرأ", "وحي", "رسل"], "hypernym": "communication"},
    "قرأ": {"field": "reading/recitation", "related": ["كتب", "تلو", "ذكر"], "hypernym": "communication"},
    "قول": {"field": "speech/saying", "related": ["كلم", "نطق", "أمر"], "hypernym": "communication"},
    "كلم": {"field": "speech/word", "related": ["قول", "نطق", "لسن"], "hypernym": "communication"},
    "نطق": {"field": "utterance/speaking", "related": ["قول", "كلم", "لسن"], "hypernym": "communication"},
    "بلغ": {"field": "conveying/reaching", "related": ["رسل", "وحي", "أتى"], "hypernym": "communication"},
    "بشر": {"field": "good tidings", "related": ["نذر", "رسل", "وحي"], "hypernym": "communication"},
    "نذر": {"field": "warning", "related": ["بشر", "حذر", "خوف"], "hypernym": "communication"},

    # Revelation & Prophethood
    "وحي": {"field": "revelation/inspiration", "related": ["نزل", "رسل", "كتب"], "hypernym": "divine_communication"},
    "نزل": {"field": "descending/revelation", "related": ["وحي", "أنزل", "بعث"], "hypernym": "divine_communication"},
    "رسل": {"field": "messenger/sending", "related": ["نبي", "وحي", "بعث"], "hypernym": "prophethood"},
    "نبأ": {"field": "news/prophecy", "related": ["رسل", "وحي", "خبر"], "hypernym": "prophethood"},
    "بعث": {"field": "sending/resurrection", "related": ["رسل", "قيم", "حيي"], "hypernym": "divine_act"},

    # Worship & Ritual
    "صلى": {"field": "prayer/worship", "related": ["سجد", "ركع", "دعو"], "hypernym": "worship"},
    "سجد": {"field": "prostration", "related": ["صلى", "ركع", "عبد"], "hypernym": "worship"},
    "ركع": {"field": "bowing/kneeling", "related": ["سجد", "صلى", "عبد"], "hypernym": "worship"},
    "عبد": {"field": "worship/servitude", "related": ["صلى", "طاع", "خشع"], "hypernym": "worship"},
    "دعو": {"field": "calling/supplication", "related": ["صلى", "رجو", "أمل"], "hypernym": "worship"},
    "زكو": {"field": "purification/almsgiving", "related": ["صدق", "نفق", "طهر"], "hypernym": "worship"},
    "صوم": {"field": "fasting/abstinence", "related": ["عبد", "تقو", "صبر"], "hypernym": "worship"},
    "حجج": {"field": "pilgrimage/argument", "related": ["عبد", "زيار", "قصد"], "hypernym": "worship"},
    "ذبح": {"field": "sacrifice/slaughter", "related": ["قرب", "عبد", "نسك"], "hypernym": "ritual"},
    "طهر": {"field": "purity/purification", "related": ["زكو", "نظف", "قدس"], "hypernym": "ritual"},

    # Divine Attributes
    "رحم": {"field": "mercy/compassion", "related": ["عفو", "غفر", "لطف"], "hypernym": "divine_attribute"},
    "غفر": {"field": "forgiveness/pardon", "related": ["عفو", "رحم", "تاب"], "hypernym": "divine_attribute"},
    "عفو": {"field": "pardon/excuse", "related": ["غفر", "رحم", "صفح"], "hypernym": "divine_attribute"},
    "قدر": {"field": "power/destiny", "related": ["ملك", "أمر", "حكم"], "hypernym": "divine_attribute"},
    "ملك": {"field": "sovereignty/ownership", "related": ["قدر", "حكم", "أمر"], "hypernym": "divine_attribute"},
    "حيي": {"field": "life/living", "related": ["موت", "قيم", "نفس"], "hypernym": "existence"},
    "موت": {"field": "death/dying", "related": ["حيي", "فني", "قبر"], "hypernym": "existence"},
    "خلق": {"field": "creation", "related": ["أمر", "فطر", "بدأ"], "hypernym": "divine_act"},
    "أمر": {"field": "command/matter", "related": ["نهي", "قول", "حكم"], "hypernym": "divine_act"},
    "نعم": {"field": "blessing/bounty", "related": ["فضل", "رزق", "كرم"], "hypernym": "divine_attribute"},

    # Faith & Belief
    "أمن": {"field": "faith/security", "related": ["صدق", "تقو", "يقن"], "hypernym": "belief"},
    "كفر": {"field": "disbelief/ingratitude", "related": ["شرك", "ضلل", "فسق"], "hypernym": "belief"},
    "شرك": {"field": "polytheism/association", "related": ["كفر", "نفق", "ضلل"], "hypernym": "belief"},
    "تقو": {"field": "piety/God-consciousness", "related": ["أمن", "خشي", "خوف"], "hypernym": "belief"},
    "يقن": {"field": "certainty/conviction", "related": ["أمن", "علم", "شهد"], "hypernym": "belief"},
    "صدق": {"field": "truth/sincerity", "related": ["أمن", "حق", "وفي"], "hypernym": "virtue"},
    "كذب": {"field": "falsehood/lying", "related": ["نفق", "ظلم", "فسق"], "hypernym": "vice"},
    "نفق": {"field": "hypocrisy/spending", "related": ["كذب", "شرك", "كفر"], "hypernym": "vice"},

    # Morality & Ethics
    "عدل": {"field": "justice/equity", "related": ["حق", "قسط", "حكم"], "hypernym": "virtue"},
    "ظلم": {"field": "injustice/wrongdoing", "related": ["فسد", "بغي", "طغي"], "hypernym": "vice"},
    "حسن": {"field": "goodness/beauty", "related": ["صلح", "بر", "خير"], "hypernym": "virtue"},
    "صلح": {"field": "righteousness/reform", "related": ["حسن", "بر", "تاب"], "hypernym": "virtue"},
    "فسد": {"field": "corruption/ruin", "related": ["ظلم", "بغي", "طغي"], "hypernym": "vice"},
    "بر": {"field": "righteousness/piety", "related": ["صلح", "حسن", "تقو"], "hypernym": "virtue"},
    "صبر": {"field": "patience/perseverance", "related": ["شكر", "رضي", "تقو"], "hypernym": "virtue"},
    "شكر": {"field": "gratitude/thankfulness", "related": ["حمد", "نعم", "صبر"], "hypernym": "virtue"},
    "حمد": {"field": "praise/laudation", "related": ["شكر", "مجد", "ذكر"], "hypernym": "worship"},
    "توب": {"field": "repentance/return", "related": ["غفر", "صلح", "أمن"], "hypernym": "spiritual_act"},
    "خشع": {"field": "humility/reverence", "related": ["تقو", "خوف", "عبد"], "hypernym": "virtue"},

    # Human Condition
    "نفس": {"field": "soul/self", "related": ["روح", "قلب", "عقل"], "hypernym": "human_nature"},
    "قلب": {"field": "heart/mind", "related": ["نفس", "عقل", "روح"], "hypernym": "human_nature"},
    "روح": {"field": "spirit/soul", "related": ["نفس", "قلب", "حيي"], "hypernym": "human_nature"},
    "جسم": {"field": "body/physical form", "related": ["نفس", "روح", "شخص"], "hypernym": "human_nature"},
    "إنس": {"field": "humanity/human beings", "related": ["بشر", "آدم", "ناس"], "hypernym": "humanity"},
    "آدم": {"field": "Adam/humankind", "related": ["إنس", "بشر", "ناس"], "hypernym": "humanity"},

    # Eschatology & Afterlife
    "يوم": {"field": "day/time/Judgment Day", "related": ["أخر", "قيم", "حسب"], "hypernym": "time"},
    "آخر": {"field": "hereafter/last things", "related": ["قيم", "حشر", "جنة"], "hypernym": "eschatology"},
    "جنة": {"field": "paradise/garden", "related": ["نعم", "فوز", "رحم"], "hypernym": "eschatology"},
    "نار": {"field": "fire/hell", "related": ["عذب", "جهنم", "خزي"], "hypernym": "eschatology"},
    "عذب": {"field": "punishment/torment", "related": ["نار", "خزي", "غضب"], "hypernym": "eschatology"},
    "قيم": {"field": "resurrection/rising", "related": ["بعث", "نشر", "حشر"], "hypernym": "eschatology"},
    "حشر": {"field": "gathering/assembly", "related": ["قيم", "بعث", "يوم"], "hypernym": "eschatology"},
    "حسب": {"field": "reckoning/account", "related": ["يوم", "عدل", "قيم"], "hypernym": "eschatology"},
    "فوز": {"field": "success/salvation", "related": ["نجح", "نجا", "ظفر"], "hypernym": "eschatology"},

    # Nature & Cosmos
    "سمو": {"field": "sky/heaven", "related": ["أرض", "نجم", "قمر"], "hypernym": "cosmos"},
    "أرض": {"field": "earth/land", "related": ["سمو", "جبل", "بحر"], "hypernym": "cosmos"},
    "ماء": {"field": "water", "related": ["نهر", "بحر", "مطر"], "hypernym": "nature"},
    "نور": {"field": "light/guidance", "related": ["هدي", "ظلم", "ضيا"], "hypernym": "cosmos"},
    "ظلم": {"field": "darkness/injustice", "related": ["نور", "ليل", "ضلل"], "hypernym": "cosmos"},
    "ليل": {"field": "night", "related": ["نهار", "ظلم", "وقت"], "hypernym": "time"},
    "نهار": {"field": "day/daytime", "related": ["ليل", "يوم", "وقت"], "hypernym": "time"},
    "شمس": {"field": "sun", "related": ["قمر", "نور", "نهار"], "hypernym": "cosmos"},
    "قمر": {"field": "moon", "related": ["شمس", "نجم", "ليل"], "hypernym": "cosmos"},

    # Social & Legal
    "زوج": {"field": "spouse/pair", "related": ["نكح", "أسر", "ولد"], "hypernym": "social_relation"},
    "ولد": {"field": "child/birth", "related": ["أم", "أب", "أسر"], "hypernym": "social_relation"},
    "أب": {"field": "father/ancestor", "related": ["أم", "ولد", "أسر"], "hypernym": "social_relation"},
    "أخو": {"field": "brother/kinship", "related": ["أخت", "أسر", "صديق"], "hypernym": "social_relation"},
    "حرب": {"field": "war/conflict", "related": ["قتل", "جهد", "سلم"], "hypernym": "conflict"},
    "سلم": {"field": "peace/submission", "related": ["حرب", "أمن", "إسلام"], "hypernym": "peace"},
    "قتل": {"field": "killing/death", "related": ["موت", "حرب", "ظلم"], "hypernym": "conflict"},
    "جهد": {"field": "striving/effort", "related": ["صبر", "عمل", "سعي"], "hypernym": "effort"},
    "حكم": {"field": "rule/law/judgment", "related": ["عدل", "قضى", "أمر"], "hypernym": "governance"},
    "رزق": {"field": "provision/sustenance", "related": ["نعم", "طعم", "حيي"], "hypernym": "sustenance"},

    # Guidance & Misguidance
    "هدي": {"field": "guidance/right path", "related": ["ضلل", "نور", "صراط"], "hypernym": "guidance"},
    "ضلل": {"field": "straying/misguidance", "related": ["هدي", "كفر", "غوي"], "hypernym": "guidance"},
    "سبيل": {"field": "path/way", "related": ["صراط", "هدي", "طريق"], "hypernym": "guidance"},
    "صراط": {"field": "straight path", "related": ["سبيل", "هدي", "طريق"], "hypernym": "guidance"},
}

# ---------------------------------------------------------------------------
# WordNet lookup helpers
# ---------------------------------------------------------------------------
def get_synsets_for_lemma(lemma: str) -> list[dict]:
    """Query Arabic WordNet for a lemma, return structured synset data."""
    try:
        import wn
        results = []
        synsets = wn.synsets(lemma, lang="arb")
        for s in synsets[:5]:  # cap at 5 per root
            ar_lemmas = s.lemmas()
            en_def = None
            en_lemmas = []
            hypernym_ids = []
            hyponym_ids = []
            try:
                en_translations = s.translate(lang="en")
                for et in en_translations[:1]:
                    en_def = et.definition()
                    en_lemmas = et.lemmas()[:5]
                    hypernym_ids = [h.id for h in et.hypernyms()][:3]
                    hyponym_ids = [h.id for h in et.hyponyms()][:3]
            except Exception:
                pass
            results.append({
                "synset_id": s.id,
                "pos": s.pos,
                "ar_lemmas": ar_lemmas[:10],
                "en_definition": en_def,
                "en_lemmas": en_lemmas,
                "hypernyms": hypernym_ids,
                "hyponyms": hyponym_ids,
                "ili": s.ili,
            })
        return results
    except Exception as e:
        return [{"error": str(e)}]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("Arabic WordNet Synset Mapping for Quranic Corpus")
    print("=" * 60)

    # 1. Load word corpus and compute top 200 roots by frequency
    print("\n[1] Loading word corpus...")
    with open(WORD_CORPUS_PATH) as f:
        words = json.load(f)
    print(f"    Total words: {len(words):,}")

    root_counter: Counter = Counter()
    for w in words:
        root = w.get("root", "")
        if root and len(root) >= 2:
            root_counter[root] += 1

    top_200 = [root for root, _ in root_counter.most_common(200)]
    print(f"    Unique roots: {len(root_counter):,}")
    print(f"    Top 200 selected (min freq: {root_counter[top_200[-1]]})")

    # 2. WordNet lookup for top 200 roots
    print("\n[2] Looking up Arabic WordNet synsets...")
    try:
        import wn
        wn_available = True
        total_words_in_awn = len(list(wn.words(lang="arb")))
        print(f"    Arabic WordNet loaded: {total_words_in_awn:,} words")
    except ImportError:
        wn_available = False
        print("    WARNING: wn library not available — skipping online lookup")

    wordnet_results: dict[str, list[dict]] = {}
    found_count = 0
    for i, root in enumerate(top_200):
        synsets = get_synsets_for_lemma(root) if wn_available else []
        wordnet_results[root] = synsets
        if synsets and "error" not in synsets[0]:
            found_count += 1
        if (i + 1) % 20 == 0:
            print(f"    Processed {i+1}/200 roots ({found_count} with AWN matches so far)...")

    print(f"    AWN coverage: {found_count}/200 top roots ({100*found_count/200:.1f}%)")

    # 3. Build the combined output
    print("\n[3] Building combined semantic field mapping...")

    # For each root in top_200, merge manual fields + WordNet data
    combined: dict[str, dict] = {}

    for root in top_200:
        freq = root_counter[root]
        manual = QURANIC_ROOT_SEMANTIC_FIELDS.get(root, {})
        wn_data = wordnet_results.get(root, [])

        # Filter out error entries
        valid_synsets = [s for s in wn_data if "error" not in s]

        entry: dict = {
            "root": root,
            "frequency": freq,
            "in_top_200": True,
            "wordnet_synsets": valid_synsets,
            "wordnet_found": len(valid_synsets) > 0,
        }
        if manual:
            entry["semantic_field"] = manual["field"]
            entry["related_roots"] = manual["related"]
            entry["hypernym"] = manual["hypernym"]
            entry["source"] = "manual_classical_lexicography"
        else:
            # Derive field from WordNet if available
            if valid_synsets and valid_synsets[0].get("en_lemmas"):
                entry["semantic_field"] = valid_synsets[0]["en_lemmas"][0]
                entry["source"] = "wordnet_derived"
            else:
                entry["semantic_field"] = "uncategorized"
                entry["source"] = "none"

        combined[root] = entry

    # Also include all manual entries for roots not in top_200
    for root, manual in QURANIC_ROOT_SEMANTIC_FIELDS.items():
        if root not in combined:
            wn_data = get_synsets_for_lemma(root) if wn_available else []
            valid_synsets = [s for s in wn_data if "error" not in s]
            combined[root] = {
                "root": root,
                "frequency": root_counter.get(root, 0),
                "in_top_200": False,
                "wordnet_synsets": valid_synsets,
                "wordnet_found": len(valid_synsets) > 0,
                "semantic_field": manual["field"],
                "related_roots": manual["related"],
                "hypernym": manual["hypernym"],
                "source": "manual_classical_lexicography",
            }

    # 4. Build semantic field index (group roots by field)
    field_index: dict[str, list[str]] = {}
    for root, entry in combined.items():
        field = entry.get("semantic_field", "uncategorized")
        field_index.setdefault(field, []).append(root)

    # 5. Stats
    manual_count = sum(1 for e in combined.values() if e["source"] == "manual_classical_lexicography")
    wn_found = sum(1 for e in combined.values() if e["wordnet_found"])
    total_synsets = sum(len(e["wordnet_synsets"]) for e in combined.values())

    print(f"    Total roots mapped: {len(combined)}")
    print(f"    Manual (classical lexicography): {manual_count}")
    print(f"    WordNet matches found: {wn_found}")
    print(f"    Total synsets collected: {total_synsets}")
    print(f"    Semantic fields: {len(field_index)}")

    # 6. Save output
    output = {
        "metadata": {
            "created_at": "2026-03-19",
            "total_roots_mapped": len(combined),
            "top_200_roots_analyzed": len(top_200),
            "manual_entries": manual_count,
            "wordnet_entries_found": wn_found,
            "total_synsets": total_synsets,
            "semantic_fields_count": len(field_index),
            "sources": {
                "wordnet": "Arabic WordNet (AWN v2) via wn library — omw-arb:2.0",
                "manual": "Classical Islamic lexicography (Lane's Lexicon, Lisān al-ʿArab)",
            },
        },
        "semantic_field_index": field_index,
        "roots": combined,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n[4] Saved to: {OUTPUT_PATH}")

    # 7. Print sample output
    print("\n--- Sample: top 10 roots by frequency ---")
    for root in top_200[:10]:
        e = combined[root]
        print(
            f"  {root:8s} freq={e['frequency']:5d}  "
            f"field={e.get('semantic_field','?'):30s}  "
            f"wn_synsets={len(e['wordnet_synsets'])}"
        )

    print("\n--- Semantic field summary ---")
    for field, roots in sorted(field_index.items(), key=lambda x: -len(x[1]))[:15]:
        print(f"  {field:35s}: {len(roots):3d} roots  ({', '.join(roots[:4])}...)")

    print(f"\nDone. Output: {OUTPUT_PATH}")
    return output


if __name__ == "__main__":
    main()
