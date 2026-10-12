"""Guardrail tests: isnād provenance and the Muḥākam arbiter."""

from __future__ import annotations

import pytest

from research.math_framework.quran.isnad import (
    GRADES,
    Claim,
    Link,
    Tier,
    computed_claim,
    normalize_grade,
    transmitted_claim,
)
from research.math_framework.quran.muhakam import RULES, Muhakam


def _strong():
    return transmitted_claim(
        "2:189", "tafsir", "x",
        [Link("Tafsīr al-Ṭabarī", "al-Ṭabarī", 310, book="Jāmiʿ al-Bayān", volume=2, page=104)],
        "sahih",
    )


def _weak():
    return transmitted_claim("2:189", "tafsir", "y", [Link("Misc", "Nobody")], "daif")


def _aux(**over):
    kw = dict(computed_by="zipf_ols", code_hash="sha256:c", corpus_hash="sha256:d")
    kw.update(over)
    return computed_claim(Tier.AUXILIARY, "surah:2", "zipf", 0.73, **kw)


def test_tier_ordering_encodes_guardrail():
    assert Tier.SOURCE < Tier.TRANSMITTED < Tier.DERIVED < Tier.AUXILIARY
    assert Tier.SOURCE.arabic == "naṣẓ"
    assert Tier.AUXILIARY.arabic == "aʿrāḍ"


def test_grade_normalisation():
    assert normalize_grade("sahih") == "ṣaḥīḥ"
    assert normalize_grade("daif") == "ḍaʿīf"
    assert normalize_grade("ṢAḤĪḤ") == "ṣaḥīḥ"
    assert normalize_grade(None) is None
    for g in ("sahih", "hasan", "daif", "mutawatir", "mashhur"):
        assert normalize_grade(g) in GRADES


def test_isnad_pedigree_order_isoldest_first():
    c = transmitted_claim(
        "1:1", "tafsir", "v",
        [Link("Work A", "Later Author"), Link("Work B", "Earlier Author")],
        "hasan",
    )
    # chain lists newest-first; pedigree reports oldest-first
    assert c.pedigree() == ("Earlier Author", "Later Author")


def test_content_hash_is_deterministic_and_sensitive():
    a, b = _strong(), _strong()
    assert a.content_hash() == b.content_hash()
    b.value = "changed"
    assert a.content_hash() != b.content_hash()
    assert a.content_hash().startswith("sha256:")


def test_rule_r1_lower_tier_cannot_write_source():
    m = Muhakam()
    for actor in (Tier.TRANSMITTED, Tier.DERIVED, Tier.AUXILIARY):
        v = m.check_write(actor, Tier.SOURCE)
        assert not v.admitted and v.rule_id == "R1"


def test_rule_r2_isolation():
    m = Muhakam()
    v = m.check_write(Tier.AUXILIARY, Tier.TRANSMITTED)
    assert not v.admitted and v.rule_id == "R2"
    # writing sideways/downward at own tier is allowed
    assert m.check_write(Tier.AUXILIARY, Tier.AUXILIARY).admitted
    assert m.check_write(Tier.DERIVED, Tier.AUXILIARY).admitted


def test_rule_r3_transmitted_needs_isnad():
    m = Muhakam()
    c = transmitted_claim("2:189", "tafsir", "z", [], "sahih")
    v = m.admit(c)
    assert not v.admitted and v.rule_id == "R3"


def test_rule_r4_grade_required_and_recognised():
    m = Muhakam()
    missing = transmitted_claim("2:189", "tafsir", "w", [Link("W", "A")], "")
    assert m.admit(missing).rule_id == "R4"
    unknown = transmitted_claim("2:189", "tafsir", "v", [Link("W", "A")], "best")
    assert m.admit(unknown).rule_id == "R4"
    ok = transmitted_claim("2:189", "tafsir", "u", [Link("W", "A")], "sahih")
    assert m.admit(ok).admitted


def test_rule_r5_computed_needs_full_provenance():
    m = Muhakam()
    v = m.admit(_aux(computed_by="", code_hash="", corpus_hash=""))
    assert not v.admitted and v.rule_id == "R5"
    assert m.admit(_aux()).admitted


def test_rule_r6_provenance_modes_never_mix():
    m = Muhakam()
    t = transmitted_claim("2:189", "tafsir", "t", [Link("W", "A")], "sahih")
    t.computed_by = "agent"
    assert m.admit(t).rule_id == "R6"
    c = _aux()
    c.isnad = [Link("W", "A")]
    assert m.admit(c).rule_id == "R6"


def test_rule_r7_weak_cannot_override_strong():
    m = Muhakam()
    m.seal([_strong()])
    v = m.admit(_weak())
    assert not v.admitted and v.rule_id == "R7"


def test_rule_r8_supersession_cannot_climb_tiers():
    m = Muhakam()
    base = transmitted_claim("2:189", "abrogate", "old", [Link("W", "A")], "sahih")
    m.seal([base])
    higher = transmitted_claim("2:189", "abrogate", "new", [Link("W", "A")], "sahih")
    higher.supersedes = base.claim_id
    # same tier supersession is fine
    assert m.admit(higher).admitted
    # AUXILIARY cannot supersede TRANSMITTED
    low = _aux()
    low.supersedes = base.claim_id
    v = m.admit(low)
    assert not v.admitted and v.rule_id == "R8"
    # unknown target
    low2 = _aux()
    low2.supersedes = "nope"
    assert m.admit(low2).rule_id == "R8"


def test_all_rules_registered_and_documented():
    assert set(RULES) == {f"R{i}" for i in range(1, 9)}
    for r in RULES.values():
        assert r.name and r.arabic and r.principle


def test_seal_separates_accepted_from_rejected():
    m = Muhakam().seal([_strong(), _aux()])
    assert len(m.accepted) == 2
    bad = transmitted_claim("3:1", "tafsir", "x", [], "sahih")
    assert not m.admit(bad).admitted
    assert m.rejected and m.rejected[-1]["rule_id"] == "R3"
    rep = m.report()
    assert rep["admitted"] == 2 and rep["rejected"] == 1
    assert "R1" in rep["rules"]


def test_guardrail_is_documented_in_framework():
    """The isolation rule must remain part of the shipped framework contract."""
    from research.math_framework.quran.framework import build_all_frameworks
    fw = build_all_frameworks()[2]
    # every framework exposes the tiering map used by the arbiter
    assert "L1_measure" in fw.tiering
    assert fw.auxiliary_levels  # L9-L20 registered
