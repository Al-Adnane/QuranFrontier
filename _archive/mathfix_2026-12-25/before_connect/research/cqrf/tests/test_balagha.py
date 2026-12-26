"""Balāgha devices tagged only where a mufassir names them.

Method from Ansari (2026-10-24): al-Kashshāf primary, al-Bayḍāwī supplement; tag only what is
named, leave the rest unstated. The two guards below were both learned from a failed first
attempt — substring matching invented devices, and no proximity test attributed devices the
work had claimed for a different verse.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import balagha as B


def test_substring_is_not_a_device():
    """جِناس inside أجناس and طِباق inside إطباقهم must not match. The first version
    reported devices the work never claimed."""
    assert B._PAT["jinas"].search("من بين أجناس الأفعال") is None
    assert B._PAT["tibaq"].search("وإطباقهم عليه دليل") is None


def test_boundary_match_works():
    assert B._PAT["jinas"].search("وفيه جناس حسن") is not None
    assert B._PAT["kinaya"].search("كناية عن ذلك") is not None


def test_a_named_device_is_tagged_with_its_term_and_sentence():
    r = B.tag(2, 13)
    assert r["status"] == "named_in_source"
    tag = next(t for t in r["tags"] if t["device"] == "kinaya")
    assert tag["term"] == "كناية"
    assert "كناية" in tag["sentence"]
    assert tag["locator"]


def test_absence_is_stated_not_implied():
    r = B.tag(1, 1)
    assert r["status"] == "not_stated"
    assert r["count"] == 0
    assert "does NOT mean the verse has no rhetoric" in r["note"]


def test_proximity_rejects_a_device_about_other_material():
    """al-Fātiḥa's entry in al-Kashshāf discusses poetry shawāhid and other verses; devices
    named there are not tags for 1:1."""
    r = B.tag(1, 1)
    assert r["devices"] == []


def test_no_generated_device_ever_appears():
    """A tag must come from a work's sentence, never from the tool's own reading."""
    for verse in ((2, 17), (2, 13), (2, 2)):
        for t in B.tag(*verse)["tags"]:
            assert t["sentence"], t
            assert t["source"], t
