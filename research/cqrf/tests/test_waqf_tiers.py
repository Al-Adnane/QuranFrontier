"""Waqf tiers from Manāzil al-Qurʾān fī al-Wuqūf (Turath 30187).

On 2026-10-23 this layer was reported as unfixable — "no stop-and-start monograph on
tafsir.app or on disk". That was wrong: the work is on Turath and it labels every pause
with a tier. These tests pin the parser and the refusal rules, offline.
"""
from __future__ import annotations

import pytest

from research.cqrf.core import waqf_tiers as WT


def test_parses_a_numbered_tier_entry():
    frag = "[١٥٠]- ﴿حَرَّمَ هَذَا﴾ كاف (^١)، ﴿يَعْدِلُونَ﴾ تمام."
    rows = WT.parse_fragment(frag)
    assert {"ayah": 150, "phrase": "حَرَّمَ هَذَا", "tier": "كاف"} in rows
    assert any(r["tier"] == "تمام" for r in rows)


def test_parses_an_unnumbered_entry():
    rows = WT.parse_fragment("﴿عَلَى الْمُتَّقِينَ﴾ سنة.")
    assert any(r["tier"] == "سنة" and r["ayah"] is None for r in rows)


def test_tier_not_parsed_without_a_quotation():
    """A bare word 'كاف' in the prose is not a labelled pause."""
    assert WT.parse_fragment("والكاف حرف تشبيه في كلام العرب") == []


@pytest.fixture(scope="module")
def idx():
    return WT._corpus()


def test_corpus_index_is_populated(idx):
    """A wrong glob made every entry notFound, which looks like a source problem."""
    assert len(idx) == 286
    assert sum(len(v) for v in idx.values()) == 6236


def test_resolves_ayah_plus_phrase(idx):
    r = WT.resolve(241, "بِالْمَعْرُوفِ", idx)
    assert r["status"] == "resolved" and r["verseKey"] == "2:241"
    r = WT.resolve(150, "حَرَّمَ هَذَا", idx)
    assert r["status"] == "resolved" and r["verseKey"] == "6:150"


def test_refuses_an_ambiguous_phrase(idx):
    """A phrase shared by several verses at the same ayah number cannot be attributed
    from fragments, so it is refused rather than guessed."""
    r = WT.resolve(10, "الَّذِينَ آمَنُوا", idx)
    assert r["status"] == "ambiguous"
    assert len(r["candidates"]) > 1


def test_reports_a_miss_as_not_found(idx):
    assert WT.resolve(241, "هذا ليس في الآية", idx)["status"] == "not_found"
