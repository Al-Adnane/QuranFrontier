#!/usr/bin/env python3
"""Regression tests for the Asl Pendant root derivation pipeline."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_root_card import derive_root_card, stage_order  # noqa: E402


def test_root_derivation_for_common_names():
    """Test that common Arabic names resolve to the correct root."""
    test_cases = [
        ("محمد", "م ح د"),  # Muhammad → m-h-d root
        ("علي", "ع ل ي"),  # Ali → a-l-y root (meaning "on, upon")
        ("فاطمة", "ف ط م"),  # Fatima → f-t-m root
    ]

    for name, expected_root in test_cases:
        card = derive_root_card(name, f"TEST-{name}", material="wood-walnut")
        assert "error" not in card, f"Failed to derive root for {name}: {card.get('error')}"
        assert card["root"] == expected_root, f"Expected {expected_root}, got {card['root']}"
        print(f"✓ {name} → {card['root']} (gloss: {card['root_gloss_en']})")


def test_verses_found_for_root():
    """Test that verses are found for each derived root."""
    card = derive_root_card("نور", "TEST-nur", material="wood-walnut")
    assert "error" not in card
    assert len(card["quranic_verses"]) > 0, "No verses found for root نور"
    assert card["total_verses_with_root"] > 0
    print(f"✓ Found {card['total_verses_with_root']} verses with root نور")


def test_order_staging():
    """Test that an order is correctly staged for fulfillment."""
    order = stage_order("ASL-TEST-001", "Test Customer", "سارة", "wood-walnut")
    assert "error" not in order
    assert order["id"] == "ASL-TEST-001"
    assert order["status"] == "ready_for_engraving"
    assert os.path.exists(order["card_data_file"])

    # Verify card file is valid JSON
    with open(order["card_data_file"], encoding="utf-8") as f:
        card_data = json.load(f)
    assert card_data["order_id"] == "ASL-TEST-001"
    print(f"✓ Order ASL-TEST-001 staged successfully")


def test_nfc_normalization():
    """Test that Arabic diacritics don't break root derivation."""
    # Same name, different Unicode representations
    name1 = "محمد"  # Standard
    name2 = "مُحَمَّد"  # With diacritics (fatha, damma, shadda)

    card1 = derive_root_card(name1, "TEST-1", material="wood-walnut")
    card2 = derive_root_card(name2, "TEST-2", material="wood-walnut")

    assert "error" not in card1
    assert "error" not in card2
    assert card1["root"] == card2["root"], f"Diacritics broke root derivation: {card1['root']} != {card2['root']}"
    print(f"✓ Unicode normalization working: both representations → {card1['root']}")


if __name__ == "__main__":
    test_root_derivation_for_common_names()
    test_verses_found_for_root()
    test_order_staging()
    test_nfc_normalization()
    print("\nAll asl_pendant tests passed.")
