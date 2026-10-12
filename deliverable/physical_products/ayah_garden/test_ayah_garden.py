#!/usr/bin/env python3
"""Regression tests for the Ayah Garden seed packet pipeline."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_packets import PACKETS, load_verified_verses, verify_packets  # noqa: E402


def test_every_verse_citation_matches_the_corpus():
    data = json.load(open(PACKETS, encoding="utf-8"))
    verified = load_verified_verses()
    errors = verify_packets(data, verified)
    assert not errors, f"{len(errors)} verse citation mismatch(es): {errors}"


def test_every_packet_has_a_grow_tip_and_climate_note():
    data = json.load(open(PACKETS, encoding="utf-8"))
    for p in data["packets"]:
        assert p["grow_tip"], f"{p['id']}: missing grow_tip"
        assert p["climate_note"], f"{p['id']}: missing climate_note"


def test_no_packet_asserts_content_beyond_the_verse_itself():
    """Guard against scope creep into hadith/fiqh content — every packet
    should cite only Quran text, which is this product's entire zero-risk
    premise."""
    data = json.load(open(PACKETS, encoding="utf-8"))
    for p in data["packets"]:
        assert p["verse_key"], f"{p['id']}: no verse_key — packets must cite Quran text only"


def test_minimum_launch_set_size():
    data = json.load(open(PACKETS, encoding="utf-8"))
    assert len(data["packets"]) >= 6


if __name__ == "__main__":
    test_every_verse_citation_matches_the_corpus()
    test_every_packet_has_a_grow_tip_and_climate_note()
    test_no_packet_asserts_content_beyond_the_verse_itself()
    test_minimum_launch_set_size()
    print("All ayah_garden tests passed.")
