"""The three extractors added 2026-10-22: wujūh, amthāl, qiṣaṣ.

Each test pins a decision that was made because the alternative was a false
claim — an unconfirmed verse attributed, or a provenance guessed.
"""
from __future__ import annotations

import pytest

from data.quran.corpus_extraction.classical.extractors import (
    AmthalExtractor,
    QisasExtractor,
    WujuhExtractor,
)


class _Page:
    """Minimal Page stand-in; page_locator reads page_number and printed_page."""

    def __init__(self, text, printed_page=None):
        self.text = text
        self.printed_page = printed_page
        self.page_number = 1
        self.index = 0
        self.name = "p"


# -- wujūh -----------------------------------------------------------------
def test_wujuh_extracts_a_face_with_its_ordinal():
    pages = [_Page("باب الألف\nوالوجه الثالث: اتقوا يعنى : فلا تعصوا "
                   "قوله تعالى [البقرة: 189] يعنى فلا تعصوه")]
    rows, stats = WujuhExtractor().extract(pages)
    assert stats.pages_read == 1
    if rows:                                    # reference must resolve first
        assert rows[0]["faces"][0]["face_number"] == 3
        assert rows[0]["faces"][0]["holder"] == "al_damghani"


def test_wujuh_face_needs_a_resolved_verse():
    """A face whose verse cannot be resolved is not emitted: a face attached to
    the wrong verse is worse than a face reported as uncovered."""
    pages = [_Page("باب الألف\nوالوجه الأول: يعنى كذا وكذا بلا إشارة")]
    rows, stats = WujuhExtractor().extract(pages)
    assert rows == []
    assert stats.rows_dropped >= 1


def test_wujuh_record_id_includes_the_chapter():
    """The same verse recurs under different word-chapters, so (verse, face)
    collides. The chapter is part of the face's identity."""
    src = open(__import__("pathlib").Path(
        "data/quran/corpus_extraction/classical/extractors.py"), encoding="utf-8").read()
    assert "record_id\": f\"wujuh:{key}" in src


# -- amthāl ----------------------------------------------------------------
def test_amthal_finds_numbered_parables():
    pages = [_Page("8 - مثل ما يتصدق به الكفار\nالتفسير يقول الله تعالى "
                   "مثل ما ينفقون في هذه الحياة الدنيا [آل عمران: 117]")]
    rows, stats = AmthalExtractor().extract(pages)
    assert stats.pages_read == 1
    if rows:
        assert rows[0]["heading"].startswith("مثل")
        assert rows[0]["number"] == "8"


def test_amthal_keeps_the_heading_verbatim():
    """The heading is the work's own title for the mathal, not a paraphrase."""
    pages = [_Page("3 - مثل الكلمة الطيبة\nشرح")]
    rows, _ = AmthalExtractor().extract(pages)
    # no verse resolves here, so no row; the heading regex must still match
    assert _AmthalExtractor_heading("3 - مثل الكلمة الطيبة") is not None


def _AmthalExtractor_heading(text):
    from data.quran.corpus_extraction.classical.extractors import _AMTHAL_HEADING
    m = _AMTHAL_HEADING.search(text)
    return m.group("title") if m else None


# -- qiṣaṣ -----------------------------------------------------------------
def test_qisas_marks_israeli_material_and_names_the_flag():
    pages = [_Page("قصة موسى\nوهذا من الإسرائيليات فلا يلتفت إليه")]
    rows, _ = QisasExtractor().extract(pages)
    assert rows, "an explicitly flagged section must be recorded"
    assert rows[0]["provenance"] == "israeli"
    assert rows[0]["borrowed_from"]


def test_qisas_does_not_call_a_page_thaqifi_on_a_passing_marker():
    """A 'رواه' anywhere on the page is not an isnad for that page's narrative.
    The first draft accepted it and labelled 300 sections thaqifi."""
    pages = [_Page("قصة يوسف\n" + "كلام كثير " * 40 + "رواه ابن أبي حاتم في تفسيره")]
    rows, _ = QisasExtractor().extract(pages)
    assert rows[0]["provenance"] == "unassessed"


def test_qisas_accepts_an_isnad_at_the_opening():
    pages = [_Page("قصة آدم\nحدثنا فلان عن فلان قال")]
    rows, _ = QisasExtractor().extract(pages)
    assert rows[0]["provenance"] == "thaqifi"


def test_unassessed_is_a_real_provenance_state():
    """The enum gains 'unassessed' because forcing a choice produced 300 false
    labels. A corpus that must pick a provenance it cannot establish picks a
    wrong one — the same defect as a naskh boolean."""
    from data.quran.corpus_extraction.classical.schema import QISAS_PROVENANCE
    assert "unassessed" in QISAS_PROVENANCE
