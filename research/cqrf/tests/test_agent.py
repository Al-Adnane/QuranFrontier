"""The agentic layer: rules that refuse, and a pipeline that cannot skip a stage.

The tests below are about refusals, because a refutation that is not executed is a comment.
If the agentic layer ever starts answering where it should refuse, these fail.
"""
from __future__ import annotations

import pytest

from research.cqrf.agent import (Dalalah, Evidence, Position, Purpose, Synthesis,
                                 Thubut, Violation, weigh)
from research.cqrf.agent import pipeline as P
from research.cqrf.agent.council import (HadithEvaluatorAgent, RhetoricAgent,
                                        SynthesisAgent, UsuliAgent, council)
from research.cqrf.tests._gates import requires_corpus


# ---- R2: a weak narration is not proof ------------------------------------
def test_daif_cannot_be_hujjah():
    e = Evidence(text="x", source="Tirmidhi 3007", kind="hadith",
                 grade="daif", purpose=Purpose.HUJJAH)
    with pytest.raises(Violation) as exc:
        e.check_use()
    assert "cannot be ḥujjah" in str(exc.value)


def test_daif_may_be_fadail():
    e = Evidence(text="x", source="Tirmidhi 3007", kind="hadith",
                 grade="daif", purpose=Purpose.FADAIL)
    e.check_use()                      # must not raise
    assert e.weakened()


def test_mawdu_is_also_weak():
    e = Evidence(text="x", source="fabricated", grade="mawdu", purpose=Purpose.HUJJAH)
    with pytest.raises(Violation):
        e.check_use()


# ---- R4: dalalah is per claim, with a school ------------------------------
def test_dalalah_without_a_claim_is_refused():
    e = Evidence(text="x", source="al-Razi", dalalah=Dalalah.QATI, school="Ash'ari")
    with pytest.raises(Violation) as exc:
        e.check_dalalah()
    assert "without a claim" in str(exc.value)


def test_dalalah_without_a_school_is_refused():
    e = Evidence(text="x", source="al-Razi", dalalah=Dalalah.QATI, claim="the obligation of fasting")
    with pytest.raises(Violation) as exc:
        e.check_dalalah()
    assert "without naming the school" in str(exc.value)


def test_dalalah_with_claim_and_school_passes():
    e = Evidence(text="x", source="al-Razi", dalalah=Dalalah.QATI,
                 claim="fasting is obligatory", school="Hanafi")
    e.check_dalalah()


# ---- R1: dhanni does not override qati -----------------------------------
def test_dhanni_against_qati_is_reported_not_permitted():
    q = Evidence(text="الزكاة واجبة", source="Qur'an 2:43", thubut=Thubut.QATI,
                 claim="zakat is obligatory")
    d = Evidence(text="لا زكاة", source="a weak report", thubut=Thubut.DHANNI,
                 claim="zakat is obligatory")
    w = weigh([q, d])
    assert w["qatiCount"] == 1 and w["dhanniCount"] == 1
    assert w["refusedOverrides"], "the attempt must be surfaced"
    assert "does not override" in w["refusedOverrides"][0]


# ---- R3: no invented positions -------------------------------------------
def test_synthesis_without_holder_is_refused():
    s = Synthesis(question="q", positions=[Position(holder="", statement="x", source="")])
    with pytest.raises(Violation):
        s.check()


def test_consensus_needs_positions():
    s = Synthesis(question="q", consensus="the scholars agree")
    with pytest.raises(Violation):
        s.check()


def test_documented_positions_pass():
    s = Synthesis(question="is the rock specific or generic?",
                  positions=[Position(holder="al-Nasafi", statement="genus, not a known rock",
                                      source="Madarik 1/92")])
    s.check()
    assert s.as_dict()["positions"][0]["holder"] == "al-Nasafi"


# ---- the agents refuse where they must -----------------------------------
def test_agent_never_marks_itself_generated():
    for name, a in council().items():
        assert a._result({})["generated"] is False, name


@requires_corpus
def test_usuli_withholds_the_interpretive_labels():
    r = UsuliAgent().run(2, 60)
    withheld = r["findings"]["notDerivedByTool"]
    for label in ("ʿāmm", "khāṣṣ", "muṭlaq", "muqayyad", "mansūkh"):
        assert label in withheld, label
    # but the agent DOES report what works say — Ansari's correction
    assert "scopePassages" in r["findings"]
    assert "ijtihād" in (r["refusal"] or "")


def test_synthesis_agent_refuses_a_ruling():
    r = SynthesisAgent().run("q")
    assert "not issue a ruling" in (r["refusal"] or "")


# ---- the pipeline cannot be reordered -----------------------------------
def test_stage_order_is_fixed():
    assert P.STAGES == ("1_linguistic", "2_balagha", "3_quran_by_quran", "4_mathur",
                        "5_asbab", "6_juridical", "7_tarjih")


def test_balagha_precedes_the_transmitted_tradition():
    """Ansari, 2026-10-22: al-Zamakhshari, al-Razi and Abu Hayyan integrate rhetoric into
    the analysis of meaning; al-Sakkaki and al-Qazwini treat it as inseparable from dalalat
    al-alfaz. Placing it last let the transmitted tafsir be read through an assumed meaning.
    """
    order = list(P.STAGES)
    assert order.index("2_balagha") < order.index("4_mathur")


def test_pipeline_reports_every_stage_as_not_generated():
    try:
        r = P.reason(2, 60)
    except Exception as exc:                        # network-dependent
        pytest.skip(f"pipeline needs live sources: {exc}")
    for stage in r["order"]:
        assert r["stages"][stage].get("generated") is False, stage
    assert r["generated"] is False


def test_pipeline_registers_the_verse_as_qati():
    """A weighing that omitted the verse would report 'no definitive evidence' about a
    verse, which is a category error."""
    try:
        r = P.reason(2, 60)
    except Exception as exc:
        pytest.skip(f"pipeline needs live sources: {exc}")
    assert r["weighing"]["qatiCount"] >= 1


def test_pipeline_refusals_are_part_of_the_answer():
    try:
        r = P.reason(2, 60)
    except Exception as exc:
        pytest.skip(f"pipeline needs live sources: {exc}")
    assert r["refusals"], "the pipeline must state what it would not conclude"
    assert "refusals are part of" in r["note"]


def test_the_council_module_does_not_shadow_its_factory():
    """`from .council import council` inside pipeline.py resolved to the module, not the
    factory, and only the CLI surfaced it. Pinned here."""
    from research.cqrf.agent.council import council as factory
    agents = factory()
    assert set(agents) == {"linguist", "hadith", "usuli", "rhetoric", "synthesis"}


def test_kalimat_reads_the_key_from_dotenv():
    """The key sat in a gitignored .env while available() reported False, because only
    os.environ was read. A false negative that reads as 'no access' when access exists."""
    from research.cqrf.core import kalimat as K
    import os
    if not (K.ROOT_ENV.exists() or (K.ROOT_ENV.parent / ".env").exists()):
        pytest.skip("no .env in this checkout")
    K.available()                       # triggers the loader; must not raise
    assert os.environ.get(K.ENV_KEY), "the key on disk must reach os.environ"


# ---- the ordering settlement (Ansari, 2026-10-24) -------------------------
def test_authority_order_puts_language_fifth():
    """Ibn Taymiyya's Muqaddimah: Qur'an, Sunnah, Sahaba, Tabi'un, then language.
    Language RANKS fifth even though the reader parses words first."""
    keys = [k for k, _ in P.AUTHORITY_ORDER]
    assert keys == ["quran_by_quran", "sunnah", "sahaba", "tabiun", "lugha",
                    "ray_mahmud"]


def test_analysis_order_is_not_the_authority_order():
    """The two must be distinguishable, or a reader takes one for the other."""
    assert P.STAGES[0] == "1_linguistic"
    assert [k for k, _ in P.AUTHORITY_ORDER].index("lugha") == 4
    assert P.STAGES[0] != P.AUTHORITY_ORDER[0][0]


def test_policy_names_both_roles():
    pol = P.POLICY
    assert "prerequisite" in pol["languageRole"]
    assert "descriptive" in pol["balaghaRole"], "balagha is descriptive, not constitutive"
    assert "2026-10-24" in pol["ruling"]
    assert "superseding" in pol["ruling"]


def test_policy_is_emitted_with_every_run():
    try:
        r = P.reason(2, 60)
    except Exception as exc:
        pytest.skip(f"pipeline needs live sources: {exc}")
    assert r["policy"]["balaghaRole"].startswith("descriptive")
    assert r["orderKind"] == "analysis"


def test_the_2026_10_22_claim_is_marked_superseded_in_the_source():
    """The earlier note said a rhetorical feature 'IS how the meaning is carried'.
    Ansari's later ruling corrects that, and the file must say so."""
    import inspect
    src = inspect.getsource(P)
    assert "IS how the meaning is carried" in src      # quoted as superseded
    assert "that over-stated it" in src
