"""
pytest tests for corpus/qiraat_variants_1_28.json
Run: pytest corpus/test_qiraat_variants_1_28.py -v
"""
import json
import os
import pytest

CORPUS_PATH = os.path.join(os.path.dirname(__file__), "qiraat_variants_1_28.json")
VALID_TYPES = {
    "vowel_length", "hamza", "idgham", "mad", "imalah",
    "ishmam", "gender_agreement", "singular_plural", "word_variant", "word_variety",
}
VALID_TRADITIONS = {
    "warsh", "qalun", "al_duri_abu_amr", "al_susi",
    "ibn_kathir", "ibn_amir", "khalaf", "al_kisai", "abu_jafar",
}


@pytest.fixture(scope="module")
def corpus():
    with open(CORPUS_PATH, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def variants(corpus):
    return corpus["variants"]


# ── 1. File existence & top-level structure ────────────────────────────────
def test_file_exists():
    assert os.path.isfile(CORPUS_PATH), f"File not found: {CORPUS_PATH}"


def test_top_level_keys(corpus):
    assert "metadata" in corpus
    assert "variants" in corpus


def test_metadata_fields(corpus):
    meta = corpus["metadata"]
    assert meta["surah_range"] == "1-28"
    assert meta["created_at"] == "2026-03-19"
    assert "approach" in meta
    assert "total_variant_verses" in meta


# ── 2. Minimum coverage ────────────────────────────────────────────────────
def test_minimum_60_variant_verses(variants):
    assert len(variants) >= 60, f"Expected >= 60 variant verses, got {len(variants)}"


def test_metadata_count_matches_actual(corpus, variants):
    assert corpus["metadata"]["total_variant_verses"] == len(variants)


def test_all_surahs_in_range(variants):
    """Every verse_key surah number must be between 1 and 28."""
    for key in variants:
        surah = int(key.split(":")[0])
        assert 1 <= surah <= 28, f"Out-of-range surah in key {key}"


# ── 3. Per-entry structural integrity ─────────────────────────────────────
def test_every_entry_has_verse_key(variants):
    for key, entry in variants.items():
        assert "verse_key" in entry, f"Missing verse_key in {key}"
        assert entry["verse_key"] == key, f"verse_key mismatch in {key}"


def test_every_entry_has_hafs_text(variants):
    for key, entry in variants.items():
        assert "hafs_text" in entry, f"Missing hafs_text in {key}"
        assert isinstance(entry["hafs_text"], str) and entry["hafs_text"].strip(), \
            f"Empty hafs_text in {key}"


def test_every_entry_has_variants_dict(variants):
    for key, entry in variants.items():
        assert "variants" in entry, f"Missing variants in {key}"
        assert isinstance(entry["variants"], dict), f"variants not a dict in {key}"
        assert len(entry["variants"]) >= 1, f"No tradition variants in {key}"


# ── 4. Per-tradition entry fields ─────────────────────────────────────────
def test_tradition_keys_are_valid(variants):
    for key, entry in variants.items():
        for trad in entry["variants"]:
            assert trad in VALID_TRADITIONS, \
                f"Unknown tradition '{trad}' in verse {key}"


def test_tradition_entries_have_text(variants):
    for key, entry in variants.items():
        for trad, tdata in entry["variants"].items():
            assert "text" in tdata, f"Missing 'text' for {trad} in {key}"
            assert isinstance(tdata["text"], str) and tdata["text"].strip(), \
                f"Empty text for {trad} in {key}"


def test_tradition_entries_have_type(variants):
    for key, entry in variants.items():
        for trad, tdata in entry["variants"].items():
            assert "type" in tdata, f"Missing 'type' for {trad} in {key}"
            assert tdata["type"] in VALID_TYPES, \
                f"Unknown type '{tdata['type']}' for {trad} in {key}"


def test_tradition_entries_have_note(variants):
    for key, entry in variants.items():
        for trad, tdata in entry["variants"].items():
            assert "note" in tdata, f"Missing 'note' for {trad} in {key}"
            assert isinstance(tdata["note"], str) and tdata["note"].strip(), \
                f"Empty note for {trad} in {key}"


# ── 5. Known specific variants ─────────────────────────────────────────────
def test_1_4_malik_maalik_present(variants):
    """Surah 1 verse 4: malik/maalik is the most famous qiraat difference."""
    assert "1:4" in variants
    entry = variants["1:4"]
    assert "warsh" in entry["variants"]
    assert "مَلِكِ" in entry["variants"]["warsh"]["text"]


def test_1_4_at_least_seven_traditions_differ(variants):
    """Most traditions read malik (short a) instead of Hafs maalik."""
    assert len(variants["1:4"]["variants"]) >= 7


def test_2_259_nunshizuha_vs_nunshiruha(variants):
    """2:259: zay vs ra — nunshizuha (Hafs) vs nunshiruha (majority)."""
    assert "2:259" in variants
    entry = variants["2:259"]
    warsh_text = entry["variants"].get("warsh", {}).get("text", "")
    assert "نُنْشِرُهَا" in warsh_text or "نشر" in warsh_text


def test_3_146_qatala_vs_qutila(variants):
    """3:146: active qatala vs passive qutila."""
    assert "3:146" in variants
    entry = variants["3:146"]
    assert "ibn_kathir" in entry["variants"]
    assert entry["variants"]["ibn_kathir"]["type"] == "word_variant"


def test_5_54_yartadda_idgham(variants):
    """5:54: idgham variant yartadda vs yartadid."""
    assert "5:54" in variants
    entry = variants["5:54"]
    assert "warsh" in entry["variants"] or "ibn_kathir" in entry["variants"]
    types = {v["type"] for v in entry["variants"].values()}
    assert "idgham" in types


def test_7_57_three_way_bushran_nushran(variants):
    """7:57: three-way variant bushra/bushura/nushura."""
    assert "7:57" in variants
    entry = variants["7:57"]
    assert len(entry["variants"]) >= 2


def test_16_32_udkhulu_vs_adhkhilu(variants):
    """16:32: udkhulu (enter) vs adhkhilu (cause to enter)."""
    assert "16:32" in variants
    entry = variants["16:32"]
    assert "ibn_kathir" in entry["variants"]
    assert entry["variants"]["ibn_kathir"]["type"] == "word_variant"


def test_18_86_hamia_vs_hamiya(variants):
    """18:86: hami'ah (muddy) vs hamiyah (hot) — major meaning difference."""
    assert "18:86" in variants
    entry = variants["18:86"]
    assert "ibn_kathir" in entry["variants"]
    note = entry["variants"]["ibn_kathir"]["note"].lower()
    assert "hot" in note or "muddy" in note or "hami" in note


def test_20_63_hadhani_dual_case(variants):
    """20:63: hadhani (nominative) vs hadhayni (oblique) — famous grammatical variant."""
    assert "20:63" in variants
    entry = variants["20:63"]
    assert "warsh" in entry["variants"] or "qalun" in entry["variants"]


def test_21_4_qala_vs_qul(variants):
    """21:4: qala (he said) vs qul (say!) — changes the speaker dramatically."""
    assert "21:4" in variants
    entry = variants["21:4"]
    assert "ibn_kathir" in entry["variants"]
    assert entry["variants"]["ibn_kathir"]["type"] == "word_variant"
    assert "قُلْ" in entry["variants"]["ibn_kathir"]["text"]


def test_26_176_aykah_with_article(variants):
    """26:176: Aykah (proper noun, Hafs) vs al-Aykah (with article, others)."""
    assert "26:176" in variants
    entry = variants["26:176"]
    assert "warsh" in entry["variants"]
    assert "الْأَيْكَةِ" in entry["variants"]["warsh"]["text"]


def test_hafs_never_appears_as_variant_tradition(variants):
    """Hafs is the baseline — it must never appear in the variant dict."""
    for key, entry in variants.items():
        assert "hafs" not in entry["variants"], \
            f"hafs should not appear as a variant tradition in {key}"


def test_arabic_text_present_in_hafs(variants):
    """hafs_text must contain Arabic Unicode characters (U+0600–U+06FF)."""
    for key, entry in variants.items():
        has_arabic = any("\u0600" <= c <= "\u06ff" for c in entry["hafs_text"])
        assert has_arabic, f"No Arabic chars in hafs_text for {key}"
