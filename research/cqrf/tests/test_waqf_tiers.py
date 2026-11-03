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


# ---- collect_full tests (require the turath book store) --------------------

pytestmark_store = pytest.mark.skipif(
    not WT.STORE.is_file(), reason="turath/30187.json not present"
)


@pytest.fixture(scope="module")
def book():
    if not WT.STORE.is_file():
        pytest.skip("turath/30187.json not present")
    return WT._book()


def test_surah_spans_first_entry(book):
    """al-Fātiḥah starts at printed page 90 in this edition; the heading page-ID offset
    is about 4 — using IDs directly shifted every boundary by that amount."""
    spans = WT.surah_spans(book)
    assert spans[0] == (90, 1), f"expected (90, 1), got {spans[0]}"
    assert len(spans) == 108


def test_kafyan_normalises_to_kaf(book):
    """كافيان and كافي are grammatical forms of كاف (dual/construct); they must resolve
    to the same canonical tier, otherwise ~99 pauses are silently discarded."""
    spans = WT.surah_spans(book)
    verses = WT._verse_index()
    # page 105 holds ayah 13 of al-Baqara (2:13) — first كافيان in the book
    from research.cqrf.core.waqf_tiers import _candidates, _canonical_tier
    assert _canonical_tier("كافيان") == "كاف"
    assert _canonical_tier("كافي") == "كاف"


@pytest.fixture(scope="module")
def full():
    if not WT.STORE.is_file():
        pytest.skip("turath/30187.json not present")
    return WT.collect_full()


def test_full_snapshot_figures(full):
    """Pin the headline numbers so a parser regression is caught immediately."""
    assert full["entriesRead"] == 6614
    assert full["resolved"] == 6315
    assert full["versesWithTier"] == 3739
    assert full["surahsWithTier"] == 109
    assert full["pagesRead"] == 978
    assert full["byReference"] == 332
    assert full["attributedToNamedAuthorities"] == 838


def test_mithluhuu_inherits_previous_tier(full):
    """مثله ('same as the previous pause') must carry the preceding row's tier, not None.
    Early versions kept مثله as tier=None and dropped the row entirely."""
    mithlahu_rows = [r for r in full["rows"] if r["byReference"]]
    assert len(mithlahu_rows) >= 330
    # every مثله row must have a non-None tier
    no_tier = [r for r in mithlahu_rows if r["tier"] is None]
    assert no_tier == [], f"مثله rows with no tier: {no_tier[:3]}"


def test_footnotes_excluded_from_body(full):
    """The editor's footnotes give other scholars' tiers. They must be counted but
    not parsed into the main rows — otherwise the footnote concordance contaminates
    al-Sarrāj's own text."""
    # footnote_refs should have entries for the major authorities cited below
    fn = full["footnoteAuthorityMentions"]
    assert fn.get("الداني", 0) >= 700, "al-Dānī footnote mentions should be ~760"
    assert fn.get("النحاس", 0) >= 900, "al-Naḥḥās footnote mentions should be ~988"
    # None of the footnote authorities should appear at that frequency in the body rows
    # — if they did, we'd have far more attributed rows than the 838 we measured
    assert full["attributedToNamedAuthorities"] < 900


def test_surahs_without_tier_are_genuine(full):
    """Sūrahs 100, 103, 110, 113, 114 have no tier in the book. The test is that
    they are absent from the resolved set, not that the parser failed to reach them."""
    resolved_surahs = {int(r["verseKey"].split(":")[0])
                       for r in full["rows"] if r["resolution"] == "resolved"}
    for absent in (100, 103, 110, 113, 114):
        assert absent not in resolved_surahs, f"sūrah {absent} should have no resolved tier"
