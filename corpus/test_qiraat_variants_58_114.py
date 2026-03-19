"""
Pytest test suite for qiraat_variants_58_114.json

Tests cover:
  - File integrity and structure
  - Metadata correctness
  - Variant entry format
  - Specific documented qiraat differences
  - Hafs baseline always present
  - No Hafs in variant traditions
  - Known variant types
  - Arabic text presence
  - Surah range coverage
  - Cross-checks on key scholarly variants
"""

import json
import os
import re
import pytest

CORPUS_PATH = os.path.join(os.path.dirname(__file__), "qiraat_variants_58_114.json")

VALID_TRADITIONS = {
    "warsh", "qalun", "al_duri_abu_amr", "al_susi",
    "ibn_kathir", "ibn_amir", "khalaf", "al_kisai", "abu_jafar"
}

VALID_VARIANT_TYPES = {
    "vowel_length", "hamza", "idgham", "mad", "imalah",
    "ishmam", "gender_agreement", "singular_plural", "word_variant",
    "spelling_variant"
}


@pytest.fixture(scope="module")
def corpus():
    with open(CORPUS_PATH, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def variants(corpus):
    return corpus["variants"]


# ── 1. File loads without error ─────────────────────────────────────────────
def test_file_loads(corpus):
    assert isinstance(corpus, dict), "Corpus must be a JSON object"


# ── 2. Top-level keys present ───────────────────────────────────────────────
def test_top_level_keys(corpus):
    assert "metadata" in corpus
    assert "variants" in corpus


# ── 3. Metadata fields present and correct ──────────────────────────────────
def test_metadata_fields(corpus):
    meta = corpus["metadata"]
    assert meta["surah_range"] == "58-114"
    assert meta["approach"] == "Hafs-baseline diff — only stores actual documented differences"
    assert isinstance(meta["total_variant_verses"], int)
    assert meta["total_variant_verses"] > 0


# ── 4. Minimum variant verse count ──────────────────────────────────────────
def test_minimum_variant_count(variants):
    assert len(variants) >= 55, (
        f"Expected at least 55 variant verses, got {len(variants)}"
    )


# ── 5. total_variant_verses matches actual count ────────────────────────────
def test_total_count_matches_actual(corpus, variants):
    declared = corpus["metadata"]["total_variant_verses"]
    actual = len(variants)
    assert declared == actual, (
        f"Metadata declares {declared} but {actual} entries found"
    )


# ── 6. All variant keys are in surah range 58–114 ───────────────────────────
def test_all_keys_in_surah_range(variants):
    for key in variants:
        surah = int(key.split(":")[0])
        assert 58 <= surah <= 114, f"Verse {key} is outside surah 58–114"


# ── 7. Verse key format is correct (surah:ayah) ─────────────────────────────
def test_verse_key_format(variants):
    pattern = re.compile(r"^\d+:\d+$")
    for key in variants:
        assert pattern.match(key), f"Malformed verse key: {key}"


# ── 8. Every entry has required fields ──────────────────────────────────────
def test_entry_required_fields(variants):
    for key, entry in variants.items():
        assert "verse_key" in entry, f"{key}: missing verse_key"
        assert "hafs_text" in entry, f"{key}: missing hafs_text"
        assert "variants" in entry, f"{key}: missing variants dict"


# ── 9. verse_key field matches the dict key ─────────────────────────────────
def test_verse_key_matches_dict_key(variants):
    for key, entry in variants.items():
        assert entry["verse_key"] == key, (
            f"verse_key {entry['verse_key']!r} does not match dict key {key!r}"
        )


# ── 10. hafs_text is non-empty Arabic string ────────────────────────────────
def test_hafs_text_is_arabic(variants):
    arabic_re = re.compile(r"[\u0600-\u06FF]")
    for key, entry in variants.items():
        text = entry["hafs_text"]
        assert isinstance(text, str) and len(text) > 0, f"{key}: hafs_text is empty"
        assert arabic_re.search(text), f"{key}: hafs_text has no Arabic characters"


# ── 11. Hafs itself is NOT in the variant traditions ────────────────────────
def test_hafs_not_in_variant_traditions(variants):
    for key, entry in variants.items():
        assert "hafs" not in entry["variants"], (
            f"{key}: 'hafs' should not appear as a variant tradition"
        )


# ── 12. Every variant tradition is from the 9 non-Hafs canonical traditions ─
def test_only_valid_traditions_in_variants(variants):
    for key, entry in variants.items():
        for trad in entry["variants"]:
            assert trad in VALID_TRADITIONS, (
                f"{key}: unknown tradition '{trad}'"
            )


# ── 13. Every variant has text, type, and note ──────────────────────────────
def test_variant_entry_fields(variants):
    for key, entry in variants.items():
        for trad, var in entry["variants"].items():
            assert "text" in var, f"{key}/{trad}: missing text"
            assert "type" in var, f"{key}/{trad}: missing type"
            assert "note" in var, f"{key}/{trad}: missing note"


# ── 14. variant type is a known value ───────────────────────────────────────
def test_variant_types_are_valid(variants):
    for key, entry in variants.items():
        for trad, var in entry["variants"].items():
            assert var["type"] in VALID_VARIANT_TYPES, (
                f"{key}/{trad}: unknown type '{var['type']}'"
            )


# ── 15. All variant text fields contain Arabic ──────────────────────────────
def test_variant_text_contains_arabic(variants):
    arabic_re = re.compile(r"[\u0600-\u06FF]")
    for key, entry in variants.items():
        for trad, var in entry["variants"].items():
            assert arabic_re.search(var["text"]), (
                f"{key}/{trad}: variant text has no Arabic characters"
            )


# ── 16. note fields are non-empty strings ───────────────────────────────────
def test_notes_non_empty(variants):
    for key, entry in variants.items():
        for trad, var in entry["variants"].items():
            assert isinstance(var["note"], str) and len(var["note"]) > 5, (
                f"{key}/{trad}: note is too short or not a string"
            )


# ── 17. Specific key variant: 81:24 biz-zhanniin vs biz-dhanniin ────────────
def test_81_24_zaniin_variant(variants):
    assert "81:24" in variants, "Missing well-known variant verse 81:24"
    entry = variants["81:24"]
    # At least one reading should differ — warsh or ibn_kathir
    trad_set = set(entry["variants"].keys())
    assert trad_set & {"warsh", "ibn_kathir"}, (
        "81:24 should have warsh or ibn_kathir variant for ظنين/ضنين"
    )


# ── 18. Specific key variant: 111:1 lahb vs lahab ───────────────────────────
def test_111_1_lahb_variant(variants):
    assert "111:1" in variants, "Missing famous variant 111:1 (Abu Lahab)"
    entry = variants["111:1"]
    assert "ibn_kathir" in entry["variants"], (
        "111:1 should document Ibn Kathir's lahb reading"
    )
    assert entry["variants"]["ibn_kathir"]["type"] == "vowel_length"


# ── 19. Specific key variant: 76:4 salasila tanwin ──────────────────────────
def test_76_4_salasil_variant(variants):
    assert "76:4" in variants, "Missing variant verse 76:4"
    entry = variants["76:4"]
    assert len(entry["variants"]) >= 1, "76:4 should have at least one variant"


# ── 20. Every surah 58–114 has at least one entry ───────────────────────────
def test_all_surahs_have_coverage(variants):
    surah_set = {int(k.split(":")[0]) for k in variants}
    for s in range(58, 115):
        assert s in surah_set, f"Surah {s} has no variant entry at all"
