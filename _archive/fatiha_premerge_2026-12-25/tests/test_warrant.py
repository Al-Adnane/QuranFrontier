"""Warrant receipts: a synthesis output that carries what it rests on.

The receipt is the epistemic analogue of the Lean axiom audit — the claim is emitted together
with its dependencies, each graded, and a digest over the whole so two outputs can be diffed.
A synthesis that fails R2 or R4 cannot emit a receipt at all: `receipt()` runs the same checks
and raises, so the refusal is the output.
"""
from __future__ import annotations

import pytest

from research.cqrf.agent.epistemic import (Dalalah, Evidence, Position, Purpose, Synthesis,
                                           Thubut, Violation)


def _position(evidence):
    return Position(holder="al-Ṭabarī", statement="the path is the straight one",
                    source="Jāmiʿ al-Bayān 1:7", evidence=evidence)


def _synthesis(evidence=()):
    return Synthesis(question="Who are those who incurred wrath (1:7)?",
                     positions=[_position(list(evidence))])


def test_receipt_carries_grade_and_digest():
    e = Evidence(text="المغضوب عليهم", source="al-Ṭabarī 1:7", kind="tafsir",
                 thubut=Thubut.DHANNI, grade="sahih", purpose=Purpose.CONTEXT)
    r = _synthesis([e]).receipt()
    assert len(r["digest"]) == 64
    item = r["positions"][0]["evidence"][0]
    assert item["grade"] == "sahih" and item["thubut"] == Thubut.DHANNI.value
    assert len(item["textSha256"]) == 64
    assert r["grades"]["dhanni"] == 1 and r["grades"]["weakened"] == 0


def test_receipt_is_deterministic():
    e = Evidence(text="نص", source="work 1:1", grade="sahih")
    assert _synthesis([e]).receipt()["digest"] == _synthesis([e]).receipt()["digest"]


def test_changing_the_text_changes_the_digest():
    a = Evidence(text="نص", source="work 1:1", grade="sahih")
    b = Evidence(text="نص آخر", source="work 1:1", grade="sahih")
    assert _synthesis([a]).receipt()["digest"] != _synthesis([b]).receipt()["digest"]


def test_a_weak_narration_as_hujjah_cannot_emit_a_receipt():
    """R2 applies at emission, not only in a separate check someone may forget to call."""
    e = Evidence(text="...", source="isnād", kind="hadith", grade="daif",
                 purpose=Purpose.HUJJAH)
    with pytest.raises(Violation, match="daif"):
        _synthesis([e]).receipt()


def test_dalalah_without_a_school_cannot_emit_a_receipt():
    e = Evidence(text="...", source="work 1:1", dalalah=Dalalah.QATI, claim="a ruling")
    with pytest.raises(Violation, match="school"):
        _synthesis([e]).receipt()


def test_receipt_reports_an_attempted_override():
    """A ẓannī text offered against a qatʿī one on the same claim is reported, not hidden."""
    q = Evidence(text="qat'i wording", source="Qur'an 1:7", kind="quran",
                 thubut=Thubut.QATI, claim="the group")
    d = Evidence(text="another wording", source="āḥād report", kind="hadith",
                 thubut=Thubut.DHANNI, grade="sahih", claim="the group")
    r = _synthesis([q, d]).receipt()
    assert r["admissibility"]["refusedOverrides"], r["admissibility"]
