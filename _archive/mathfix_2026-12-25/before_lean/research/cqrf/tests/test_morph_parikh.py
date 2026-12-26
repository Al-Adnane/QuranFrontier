"""The root-level mathematical rendering — the same algebra one level up."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import morph_parikh as mp

DATA = Path(__file__).resolve().parents[1] / "data"
MORPH_002 = Path(__file__).resolve().parents[2] / "output" / "qurancom_morphology_002.json"


def _words(*pairs):
    return [{"position": i + 1, "root": r} for i, r in enumerate(pairs)]


def test_root_sequence_skips_words_without_a_root():
    """A word with no retrieved root contributes nothing — it is never assigned one."""
    ws = [{"root": "كتب"}, {"root": None}, {"root": "ريب"}, {"root": ""}]
    assert mp.root_sequence(ws) == ["كتب", "ريب"]


def test_root_parikh_keeps_repeats_unlike_the_distinct_roots_field():
    """The morphology store's `roots` field de-duplicates, so it cannot carry order or
    repeats; the ordered sequence is what makes the root Parikh meaningful."""
    seq = ["اله", "اله", "حيي"]
    assert mp.root_parikh(seq) == {"اله": 2, "حيي": 1}
    assert len(seq) == 3


def test_root_bigrams_are_order_sensitive():
    a = mp.root_bigrams(["ا", "ب", "ج"])
    b = mp.root_bigrams(["ج", "ب", "ا"])
    assert a != b
    assert a == {"ا|ب": 1, "ب|ج": 1}


def test_root_profile_is_undefined_without_roots():
    p = mp.root_profile([{"root": None}])
    assert p["defined"] is False and p["rootTokens"] == 0


def test_root_profile_matches_the_known_roots_of_2_2():
    if not MORPH_002.exists():
        pytest.skip("morphology store absent")
    d = json.loads(MORPH_002.read_text(encoding="utf-8"))["verses"]
    p = mp.root_profile(d["2:2"]["words"])
    assert p["defined"] and p["sequence"] == ["كتب", "ريب", "هدي", "وقي"]
    assert p["rootTokens"] == 4 and p["rootBigrams"] == 3


def test_root_multiset_conflates_reorderings_and_bigrams_separate_some():
    seqs = {"1:1": ["ا", "ب", "ج"], "1:2": ["ج", "ب", "ا"],     # a reordering
            "1:3": ["ا", "ب", "ج"],                              # a verbatim repeat
            "1:4": ["خ", "ي"]}
    a = mp.anagram_classes(seqs)
    assert a["rootMultisetCollisions"] == 1          # {1:1,1:2,1:3} share a multiset
    assert a["versesRendered"] == 4
    # the bigram separates the reordering from the repeats, so its class is smaller
    assert a["rootBigramVersesInvolved"] < a["rootMultisetVersesInvolved"]


def test_the_note_states_the_measured_split_not_an_overclaim():
    """The first version said the bigram 'separates them'; measured, it separates 6 of
    186 multiset classes — so the note must carry the numbers, not the bare claim."""
    seqs = {"1:1": ["ا", "ب"], "1:2": ["ب", "ا"]}
    note = mp.anagram_classes(seqs)["note"]
    low = note.lower()
    assert "reorderings" in low
    assert "overstated" in low or "6" in note          # the correction is recorded


def test_record_carries_the_root_profile():
    doc = json.loads((DATA / "surah_002_1_286_cqrf.json").read_text(encoding="utf-8"))
    rp = doc["records"][1]["level4_auxiliaryMetrics"]["rootProfile"]
    assert rp["defined"] and rp["rootTokens"] > 0
    rs = doc["manifest"]["rootLevelSummary"]
    # the letter-level collision was 2:47/2:122; the root level finds the same pair
    assert "2:47" in rs["largestClass"]
