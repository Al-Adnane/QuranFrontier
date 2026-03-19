"""
Tests for the qiraat variant database covering Surahs 29-57.
Validates structure, content integrity, and scholarly accuracy of documented
differences from the Hafs baseline.

Run with:  pytest corpus/test_qiraat_variants_29_57.py -v
"""

import json
import os
import pytest

CORPUS_PATH = os.path.join(os.path.dirname(__file__), "qiraat_variants_29_57.json")

KNOWN_TRADITIONS = {
    "hafs", "warsh", "qalun", "al_duri_abu_amr", "al_susi",
    "ibn_kathir", "ibn_amir", "khalaf", "al_kisai", "abu_jafar",
    # ibn_masud_riwayah is a noted non-canonical scholarly reference
    "ibn_masud_riwayah",
}

VALID_VARIANT_TYPES = {
    "vowel_length", "hamza", "idgham", "mad", "imalah",
    "ishmam", "gender_agreement", "singular_plural", "word_variant",
}


@pytest.fixture(scope="module")
def corpus():
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def metadata(corpus):
    return corpus["metadata"]


@pytest.fixture(scope="module")
def variants(corpus):
    return corpus["variants"]


# ===========================================================================
# 1. Top-level structure
# ===========================================================================

class TestTopLevelStructure:

    def test_has_metadata_key(self, corpus):
        assert "metadata" in corpus

    def test_has_variants_key(self, corpus):
        assert "variants" in corpus

    def test_variants_is_dict(self, corpus):
        assert isinstance(corpus["variants"], dict)


# ===========================================================================
# 2. Metadata integrity
# ===========================================================================

class TestMetadata:

    def test_surah_range_field(self, metadata):
        assert metadata["surah_range"] == "29-57"

    def test_created_at_field(self, metadata):
        assert metadata["created_at"] == "2026-03-19"

    def test_approach_mentions_hafs(self, metadata):
        assert "Hafs" in metadata["approach"] or "hafs" in metadata["approach"].lower()

    def test_total_variant_verses_matches_actual(self, metadata, variants):
        assert metadata["total_variant_verses"] == len(variants)

    def test_minimum_50_variant_verses(self, variants):
        assert len(variants) >= 50, (
            f"Expected at least 50 variant verses, got {len(variants)}"
        )

    def test_has_primary_sources(self, metadata):
        assert "primary_sources" in metadata
        assert len(metadata["primary_sources"]) >= 3

    def test_ibn_al_jazari_is_cited(self, metadata):
        sources_combined = " ".join(metadata["primary_sources"])
        assert "Ibn al-Jazari" in sources_combined or "Jazari" in sources_combined


# ===========================================================================
# 3. Verse key format
# ===========================================================================

class TestVerseKeyFormat:

    def test_all_keys_have_colon(self, variants):
        for key in variants:
            assert ":" in key, f"Key '{key}' missing colon separator"

    def test_all_keys_are_valid_surah_ayah(self, variants):
        for key in variants:
            parts = key.split(":")
            assert len(parts) == 2, f"Key '{key}' has wrong number of parts"
            surah, ayah = parts
            assert surah.isdigit(), f"Surah part of '{key}' is not numeric"
            assert ayah.isdigit(), f"Ayah part of '{key}' is not numeric"

    def test_all_surahs_in_range_29_to_57(self, variants):
        for key in variants:
            surah = int(key.split(":")[0])
            assert 29 <= surah <= 57, (
                f"Surah {surah} in key '{key}' is outside the 29-57 range"
            )

    def test_all_29_surahs_represented(self, variants):
        surahs_present = {int(k.split(":")[0]) for k in variants}
        expected_surahs = set(range(29, 58))
        missing = expected_surahs - surahs_present
        assert not missing, f"Missing surahs: {sorted(missing)}"


# ===========================================================================
# 4. Per-entry structure
# ===========================================================================

class TestEntryStructure:

    def test_every_entry_has_hafs_text(self, variants):
        for key, entry in variants.items():
            assert "hafs_text" in entry, f"Entry {key} missing 'hafs_text'"

    def test_every_entry_has_variants_key(self, variants):
        for key, entry in variants.items():
            assert "variants" in entry, f"Entry {key} missing 'variants'"

    def test_variants_key_is_dict(self, variants):
        for key, entry in variants.items():
            assert isinstance(entry["variants"], dict), (
                f"Entry {key}: 'variants' is not a dict"
            )

    def test_every_entry_has_at_least_one_variant(self, variants):
        for key, entry in variants.items():
            assert len(entry["variants"]) >= 1, (
                f"Entry {key} has no variants listed"
            )

    def test_hafs_not_listed_as_variant(self, variants):
        """Hafs is the baseline — it should not appear as a variant of itself."""
        for key, entry in variants.items():
            assert "hafs" not in entry["variants"], (
                f"Entry {key} incorrectly lists 'hafs' as a variant"
            )


# ===========================================================================
# 5. Variant sub-entry fields
# ===========================================================================

class TestVariantSubEntries:

    def test_every_variant_has_text_field(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert "text" in var, (
                    f"{verse_key}/{tradition} missing 'text'"
                )

    def test_every_variant_has_type_field(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert "type" in var, (
                    f"{verse_key}/{tradition} missing 'type'"
                )

    def test_every_variant_has_note_field(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert "note" in var, (
                    f"{verse_key}/{tradition} missing 'note'"
                )

    def test_all_variant_types_are_valid(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert var["type"] in VALID_VARIANT_TYPES, (
                    f"{verse_key}/{tradition} has unknown type '{var['type']}'"
                )

    def test_all_tradition_names_are_known(self, variants):
        for verse_key, entry in variants.items():
            for tradition in entry["variants"]:
                assert tradition in KNOWN_TRADITIONS, (
                    f"{verse_key} lists unknown tradition '{tradition}'"
                )

    def test_no_empty_text_fields(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert var["text"].strip(), (
                    f"{verse_key}/{tradition} has empty 'text'"
                )

    def test_no_empty_note_fields(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert var["note"].strip(), (
                    f"{verse_key}/{tradition} has empty 'note'"
                )


# ===========================================================================
# 6. Arabic text presence
# ===========================================================================

class TestArabicText:

    def _contains_arabic(self, text: str) -> bool:
        return any("\u0600" <= ch <= "\u06ff" for ch in text)

    def test_hafs_texts_contain_arabic(self, variants):
        for key, entry in variants.items():
            assert self._contains_arabic(entry["hafs_text"]), (
                f"Entry {key}: hafs_text does not contain Arabic characters"
            )

    def test_variant_texts_contain_arabic(self, variants):
        for verse_key, entry in variants.items():
            for tradition, var in entry["variants"].items():
                assert self._contains_arabic(var["text"]), (
                    f"{verse_key}/{tradition}: variant text lacks Arabic characters"
                )


# ===========================================================================
# 7. Spot-checks for specific well-known variants
# ===========================================================================

class TestKnownVariants:

    def test_37_130_ilyas_variant_present(self, variants):
        """37:130 — 'Il-Yasin vs Ilyas is the most cited variant in this range."""
        assert "37:130" in variants
        v = variants["37:130"]
        traditions = v["variants"]
        # At least one tradition should read Ilyas differently
        assert len(traditions) >= 1

    def test_49_6_fatathabbatu_variant(self, variants):
        """49:6 — fatabayyanu/fatathabbatu is a famous documented difference."""
        assert "49:6" in variants
        v = variants["49:6"]
        # khalaf or warsh should be listed
        assert any(t in v["variants"] for t in ("khalaf", "warsh", "qalun", "ibn_amir"))

    def test_30_54_damma_variant(self, variants):
        """30:54 — da'f vs du'f (fatha vs damma on weakness) is classic."""
        assert "30:54" in variants
        v = variants["30:54"]
        assert len(v["variants"]) >= 1
        # At least one variant note should mention damma or du'f
        notes_combined = " ".join(var["note"] for var in v["variants"].values())
        assert "damma" in notes_combined or "du'f" in notes_combined.lower() or "dufin" in notes_combined.lower()

    def test_33_68_kathiran_vs_kabiran(self, variants):
        """33:68 — kathiran (many) vs kabiran (great) documented in Ibn Kathir."""
        assert "33:68" in variants
        v = variants["33:68"]
        assert "ibn_kathir" in v["variants"]

    def test_40_26_yughayira_variant(self, variants):
        """40:26 — yubaddila vs yughayira is a documented word variant."""
        assert "40:26" in variants
        v = variants["40:26"]
        notes_combined = " ".join(var["note"] for var in v["variants"].values())
        assert "yughay" in notes_combined or "change" in notes_combined.lower()

    def test_56_89_ruh_variant(self, variants):
        """56:89 — rawh (fatha) vs ruh (damma) meaning rest vs mercy."""
        assert "56:89" in variants
        v = variants["56:89"]
        assert "ibn_kathir" in v["variants"] or "warsh" in v["variants"]

    def test_35_28_imalah_on_ulama(self, variants):
        """35:28 — Warsh's imalah on al-'ulama' is a classic teaching example."""
        assert "35:28" in variants
        v = variants["35:28"]
        # Warsh or al-Duri should be listed
        assert any(t in v["variants"] for t in ("warsh", "al_duri_abu_amr"))
        # Type should be imalah
        for tradition, var in v["variants"].items():
            assert var["type"] == "imalah"


# ===========================================================================
# 8. File integrity
# ===========================================================================

class TestFileIntegrity:

    def test_file_is_valid_json(self):
        with open(CORPUS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data is not None

    def test_file_utf8_encoded(self):
        with open(CORPUS_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        # If it read without error, it is valid UTF-8
        assert len(content) > 0

    def test_no_duplicate_verse_keys(self, corpus):
        """JSON keys are deduplicated by Python's json.load; verify count matches."""
        with open(CORPUS_PATH, "r", encoding="utf-8") as f:
            raw = f.read()
        # Count occurrences of verse-key pattern in raw JSON
        import re
        keys_in_raw = re.findall(r'"(\d+:\d+)":', raw)
        unique_keys = set(keys_in_raw)
        assert len(keys_in_raw) == len(unique_keys), (
            f"Duplicate verse keys found: {len(keys_in_raw)} occurrences vs {len(unique_keys)} unique"
        )
