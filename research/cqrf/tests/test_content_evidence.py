"""A commentary covering a verse is not evidence for a subject it does not discuss."""
import pytest

from research.cqrf.core import content_evidence as C
from research.cqrf.core import record_layers as rl

pytestmark = pytest.mark.skipif(not (C.APP_STORE / "kashaf").is_dir(),
                                reason="commentary store absent")


@pytest.mark.parametrize("discipline,text", [
    ("badi", "سبع سماوات طباقا"),
    ("maani", "ونهيهم عن الالتفات"),
    ("mujmal_mubayyan", "قاله في المجمل"),
    ("tafsir_mathur", "يقول تعالى ذكره"),
])
def test_lookalikes_do_not_match(discipline, text):
    assert C.match(discipline, text) is None


@pytest.mark.parametrize("discipline,text", [
    ("badi", "وفيه لَفٌّ ونشر"),
    ("maani", "على طريقة الالتفات"),
    ("jadal", "فَإِنْ قِيلَ: كيف"),
])
def test_terms_match_with_diacritics(discipline, text):
    assert C.match(discipline, text)


def test_covered_verse_without_the_term_is_not_evidence():
    assert C.evidence("badi", 112, 1) is None


def test_evidence_names_term_and_reach():
    e = C.evidence("jadal", 2, 18)
    assert "term «" in e and ("verses" in e or "verse's passage" in e)


def test_presence_no_longer_grants_the_gated_disciplines():
    ev = rl.evidence(112, 1)
    assert "qisas" not in ev
    for d in ("balagha", "jadal", "aqadi", "amm_khass", "mantuk_mafhum", "mujmal_mubayyan"):
        assert d not in ev or "term «" in ev[d]
    assert "munasabat" in ev and "tafsir_ray" in ev
