#!/usr/bin/env python3
"""Regression tests for the story card pipeline."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_story_cards import load_entries, to_card_script, _has_tension  # noqa: E402


def test_gentle_tier_never_contains_tension_content():
    entries = [e for e in load_entries("hasan") if not _has_tension(e["sabab_summary"])]
    for e in entries:
        card = to_card_script(e, "x", "gentle")
        assert card["contains_tension_content"] is False


def test_every_card_has_a_source_citation():
    entries = load_entries("hasan")[:30]
    for i, e in enumerate(entries):
        card = to_card_script(e, f"c{i}", "standard")
        assert "Source:" in card["source_note"]
        assert card["source_note"] != "Source: classical tafsir (narrated by unknown, grade: unrated)"


def test_minimum_deck_size_for_launch():
    """A launch deck needs enough cards to be a real product, not a demo."""
    hasan_plus = load_entries("hasan")
    assert len(hasan_plus) >= 100, f"Only {len(hasan_plus)} eligible cards at hasan+ grade"


def test_gentle_tier_has_enough_cards_for_a_standalone_deck():
    gentle = [e for e in load_entries("hasan") if not _has_tension(e["sabab_summary"])]
    assert len(gentle) >= 50, f"Only {len(gentle)} gentle-tier cards — too few for a standalone young-kids deck"


if __name__ == "__main__":
    test_gentle_tier_never_contains_tension_content()
    test_every_card_has_a_source_citation()
    test_minimum_deck_size_for_launch()
    test_gentle_tier_has_enough_cards_for_a_standalone_deck()
    print("All story_cards tests passed.")
