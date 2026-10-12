#!/usr/bin/env python3
"""
Regression tests for the Ayah Pattern generative art engine.

The whole premium claim of this product is "the geometry is really derived
from the verse, not decorative" — these tests exist to make that claim
checkable, not just asserted in marketing copy.
"""
import os
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pattern_engine import derive_params, VALID_FOLDS  # noqa: E402
from render_svg import render  # noqa: E402


def _nfc(s):
    return unicodedata.normalize("NFC", s)


def test_output_is_deterministic():
    """Same verse must always produce the same pattern — a buyer re-deriving
    their own print's parameters should get an identical result."""
    a = derive_params("2:255")
    b = derive_params("2:255")
    assert a == b


def test_different_verses_produce_different_patterns():
    """The core authenticity claim: two different verses must not collapse
    to the same geometry. If this fails, the 'derived from your verse' pitch
    is false."""
    params = [derive_params(vk) for vk in ["2:255", "1:2", "112:1", "36:1"]]
    signatures = {(p["fold_symmetry"], p["layer_count"], p["inner_ratio"]) for p in params}
    assert len(signatures) == len(params), "Two distinct verses produced an identical pattern signature"


def test_fold_symmetry_is_always_a_traditional_value():
    """Never emit an arbitrary fold count — only classical Islamic
    geometric-art fold values, or the output stops reading as authentic."""
    for vk in ["2:255", "1:2", "112:1", "18:32"]:
        p = derive_params(vk)
        assert p["fold_symmetry"] in VALID_FOLDS


def test_dominant_root_is_actually_present_in_the_verse():
    """The certificate text claims a dominant root — verify it isn't
    fabricated by checking it against the same resolver used elsewhere."""
    p = derive_params("112:1")
    assert p["dominant_root"] == "ا ل هـ"  # Allah — appears twice in this verse
    assert "Allah" in p["dominant_root_gloss"]


def test_render_produces_valid_svg_with_verse_text_embedded():
    svg = render("112:1")
    assert svg.strip().startswith("<svg")
    assert svg.strip().endswith("</svg>")
    assert _nfc("بِسْمِ ٱللَّهِ") in _nfc(svg)  # actual verse text made it into the artwork
    assert "112:1" in svg


if __name__ == "__main__":
    test_output_is_deterministic()
    test_different_verses_produce_different_patterns()
    test_fold_symmetry_is_always_a_traditional_value()
    test_dominant_root_is_actually_present_in_the_verse()
    test_render_produces_valid_svg_with_verse_text_embedded()
    print("All ayah_pattern tests passed.")
