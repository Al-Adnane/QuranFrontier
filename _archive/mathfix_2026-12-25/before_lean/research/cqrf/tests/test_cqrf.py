"""CQRF test suite — invariants, the pinned convention, and the guardrails."""
import pytest

from research.cqrf import (
    ARABIC_ALPHABET_28, ABJAD_MASHRIQI, CQRFCorpus, CQRFVerseIndexer, ConcordanceEngine,
    ClassicalTafsirReference, ClassicalRetrievalAgent, EpistemologicalViolationError,
    QiraatVariant, assert_epistemologically_safe, calculate_abjad, count_chars_uthmani,
    count_letters_sigma28, normalize_sigma28, scan_for_violations, validate_record,
)

V25 = "أُو۟لَٰٓئِكَ عَلَىٰ هُدًى مِّن رَّبِّهِمْ ۖ وَأُو۟لَٰٓئِكَ هُمُ ٱلْمُفْلِحُونَ"      # 2:5
V22 = "ذَٰلِكَ ٱلْكِتَـٰبُ لَا رَيْبَ ۛ فِيهِ ۛ هُدًى لِّلْمُتَّقِينَ"                 # 2:2
V29 = "يُخَٰدِعُونَ ٱللَّهَ وَٱلَّذِينَ ءَامَنُوا۟ وَمَا يَخْدَعُونَ إِلَّآ أَنفُسَهُمْ وَمَا يَشْعُرُونَ"  # 2:9


def _refs():
    return [ClassicalTafsirReference("Ibn Kathir", "Tafsir", "bi-l-Ma'thur", "summary")]


def test_alphabet_and_abjad_table_invariants():
    assert len(ARABIC_ALPHABET_28) == 28
    assert set(ABJAD_MASHRIQI) == set(ARABIC_ALPHABET_28)


def test_sigma28_normalization_folds_variants():
    # alef-wasla, hamza forms, ta-marbuta, alif-maqsura all fold; spaces are dropped
    assert normalize_sigma28("ٱللَّه أإآء ة ى") == "اللهااااهي"
    assert count_letters_sigma28("الٓمٓ") == 3


def test_pinned_dagger_alif_convention():
    """CORRECTED (v1.2): the dagger alif is a REAL LETTER and is counted.

    v1.1 pinned 26 letters / Abjad 2220 by stripping U+0670 as a "combining mark". That
    was wrong (Ansari, 2026-10-12; rasm al-muṣḥaf): the dagger is how the Uthmani rasm
    writes a genuine alif. The old rule deleted a real letter from 4,367 of 6,236 verses.
    """
    assert count_letters_sigma28(V22) == 28
    assert calculate_abjad(V22)[0] == 2222
    # the superseded v1.1 figures remain reproducible, explicitly, for comparison only
    assert count_letters_sigma28(V22, strip_dagger_alif=True) == 26
    assert calculate_abjad(V22.replace("\u0670", ""))[0] == 2220
    # and the two orthographies of the same word now agree
    from research.cqrf.core.normalizer import normalize_sigma28 as _nu
    assert _nu("ٱلْكِتَـٰبُ") == _nu("الكتاب")


def test_char_count_is_not_letter_count():
    # letters and all-non-whitespace chars are different metrics, reported separately
    assert count_chars_uthmani(V22) == 54
    assert count_letters_sigma28(V22) == 28


def test_abjad_known_values():
    assert calculate_abjad("الم")[0] == 71          # 2:1
    assert calculate_abjad(V25)[0] == 899           # 2:5 (v1.2: dagger alifs counted)


def test_guardrail_blocks_forbidden_keys():
    assert assert_epistemologically_safe({"ok": 1}) is True
    with pytest.raises(EpistemologicalViolationError):
        assert_epistemologically_safe({"nested": {"barakah_score": 0.9}})
    with pytest.raises(EpistemologicalViolationError):
        assert_epistemologically_safe({"x": [{"numerical_miracle_score": 1}]})
    assert scan_for_violations({"a": {"taqwa_measurement": 1}}) == ["root.a.taqwa_measurement"]


def test_indexer_builds_and_runs_guardrails():
    idx = CQRFVerseIndexer("2:5", V25, "Medinan", _refs())
    rec = idx.build()
    d = rec.to_dict()
    assert d["level1_textualFoundation"]["textUthmani"] == V25
    assert d["level4_auxiliaryMetrics"]["letterCount_sigma28"] == count_letters_sigma28(V25)
    assert "disclaimer" in d["level4_auxiliaryMetrics"]
    validate_record(d)                                   # must not raise


def test_record_rejects_numeric_omega():
    # Ω catalogues classical positions as names; a number is never a position.
    idx = CQRFVerseIndexer("2:5", V25, "Medinan", _refs(),
                           residual_omega={"positions": [0.9]})
    with pytest.raises(EpistemologicalViolationError):
        idx.build().to_dict()


def test_twenty_riwayat_with_differs_flags():
    # ten READERS x two TRANSMISSIONS = twenty riwayat; a reader is not a transmission
    from research.cqrf.core.classical_sources import QIRAAT_READERS, all_riwayat
    assert len(QIRAAT_READERS) == 10
    assert len(all_riwayat()) == 20
    assert QIRAAT_READERS["ʿĀṣim"] == ["Ḥafṣ", "Shuʿbah"]
    assert QIRAAT_READERS["Nāfiʿ"] == ["Warsh", "Qālūn"]

    differing = [QiraatVariant(reader="Nāfiʿ", transmission="Warsh", differs=True,
                               type="vowel_length", note="yukhadhi'na"),
                 QiraatVariant(reader="ʿĀṣim", transmission="Shuʿbah", differs=True,
                               type="vowel_length", note="yukhaadi'na")]
    reads = CQRFVerseIndexer.full_canonical_readings(differing)
    assert len(reads) == 20
    assert sum(1 for r in reads if r.status == "differs") == 2
    # a verse with NO source consulted -> all twenty are UNVERIFIED, never "agrees":
    # the qira'at differ widely, so silence must not be read as agreement.
    default = CQRFVerseIndexer.full_canonical_readings()
    assert all(r.status == "unverified" and r.differs is None for r in default)
    assert CQRFVerseIndexer.qiraat_summary(default)["unverified"] == 20
    # and an 'agrees' claim cannot be made without a source
    with pytest.raises(ValueError):
        QiraatVariant(reader="Nāfiʿ", transmission="Warsh", status="agrees")


def test_missing_level_raises():
    with pytest.raises(EpistemologicalViolationError):
        validate_record({"level4_auxiliaryMetrics": {"disclaimer": "x"}})


def test_verse_key_and_revelation_validation():
    with pytest.raises(ValueError):
        CQRFVerseIndexer("25", V25, "Medinan", _refs()).build()      # bad key
    with pytest.raises(ValueError):
        CQRFVerseIndexer("2:5", V25, "Meccan", _refs()).build()      # bad revelation
    with pytest.raises(ValueError):
        CQRFVerseIndexer("2:5", V25, "Medinan", []).build()          # no tafsir ref


def test_corpus_and_concordance():
    c = CQRFCorpus()
    c.add(CQRFVerseIndexer("2:5", V25, "Medinan", _refs(),
                           morphological_roots=["هدي", "فلح"]).build())
    c.add(CQRFVerseIndexer("2:9", V29, "Medinan", _refs(),
                           morphological_roots=["خدع"]).build())
    assert len(c) == 2 and c.keys() == ["2:5", "2:9"]
    eng = ConcordanceEngine(c)
    assert eng.by_root("هدي") == ["2:5"]
    assert eng.by_token("هدى") == ["2:5"]
    with pytest.raises(ValueError):
        c.add(c.get("2:5"))          # duplicate rejected


def test_qurashi_lexicon_is_real_radicals():
    from research.cqrf.core import lexicon
    if not lexicon.available():
        pytest.skip("quran_frontier.db not present")
    lex = lexicon.load()
    assert len(lex) >= 50                                  # 86 curated roots
    from research.cqrf.core.normalizer import normalize_sigma28 as n28
    rahm = lex.get(n28("ر ح م"))
    assert rahm is not None
    assert "mercy" in str(rahm["primary_meaning_classical"]).lower()
    assert str(rahm["scholarly_tier"]).startswith("TIER_1")


def test_lexicon_citations_in_retrieval_bundle():
    from research.cqrf.core import lexicon
    if not lexicon.available():
        pytest.skip("quran_frontier.db not present")
    c = CQRFCorpus()
    c.add(CQRFVerseIndexer("2:2", V22, "Medinan", _refs(),
                           morphological_roots=["ر ح م", "ك ت ب", "ه د ي"]).build())
    b = ClassicalRetrievalAgent(c).retrieve_dict("2:2")
    assert b["epistemologicalCompliance"] == "VERIFIED_DYNAMIC"
    assert len(b["level2_lexiconCitations"]) >= 1


def test_ansari_review_prohibited_categories():
    """Boundaries Ansari's review added: no rulings, no personal faith judgement,
    no devotional/legal generation, no divination."""
    for key in ("fatwa_ruling", "takfir", "faith_status", "halal_verdict",
                "dua_formula", "dream_interpretation", "contract_document"):
        with pytest.raises(EpistemologicalViolationError):
            assert_epistemologically_safe({"x": {key: 1}})


def test_dalalah_is_per_claim_not_per_verse():
    """Ansari (2026-10-08): dalālah is a property of a specific dalīl for a specific
    ḥukm, never of the verse; a blanket per-verse label is overreach. Claims are
    recorded one at a time and must carry a school and a source."""
    d = CQRFVerseIndexer("2:2", V22, "Medinan", _refs()).build().to_dict()
    l3 = d["level3_methodology"]
    assert l3["dalalahClaims"] == []                       # nothing asserted by default
    assert "not of a verse as a whole" in l3["dalalahNote"]
    # a claim without a school or source is refused
    bad = CQRFVerseIndexer("2:2", V22, "Medinan", _refs()).build().to_dict()
    bad["level3_methodology"]["dalalahClaims"] = [
        {"claim": "the verse obliges prayer", "dalalah": "qat'i_al_dalalah"}]
    with pytest.raises(EpistemologicalViolationError):
        validate_record(bad)
    # a properly sourced claim passes
    ok = CQRFVerseIndexer("2:2", V22, "Medinan", _refs()).build().to_dict()
    ok["level3_methodology"]["dalalahClaims"] = [
        {"claim": "kitāb denotes the revealed Book", "dalalah": "dhanni_al_dalalah",
         "school": "Hanafi", "source": "al-Mustasfā (al-Ghazālī), dalālāt al-alfāẓ"}]
    assert validate_record(ok) is True


def test_omega_catalogues_positions_without_taking_a_side():
    """Ansari (2026-10-08): tafwīḍ as a default is an Ashʿarī lean. Ω must record the
    classical positions and mark no position normative."""
    d = CQRFVerseIndexer("2:1", "الٓمٓ", "Medinan", _refs(),
                         residual_omega={"positions": ["tafwid", "tawil",
                                                       "attention_marker"]}).build().to_dict()
    om = d["level3_methodology"]["residualOmega"]
    assert om["normativeStance"] == "none"
    assert set(om["positionsRecorded"]) == {"tafwid", "tawil", "attention_marker"}
    assert om["scholarsDiffer"] is True
    # the retired level shape must be rejected
    bad = CQRFVerseIndexer("2:1", "الٓمٓ", "Medinan", _refs()).build().to_dict()
    bad["level3_methodology"]["residualOmega"] = {"vector": {"tafwid": "maximal"}}
    with pytest.raises(EpistemologicalViolationError):
        validate_record(bad)
    # ranking the positions is refused
    bad2 = CQRFVerseIndexer("2:1", "الٓمٓ", "Medinan", _refs(),
                            residual_omega={"positions": ["tafwid"]}).build().to_dict()
    bad2["level3_methodology"]["residualOmega"]["normativeStance"] = "tafwid"
    with pytest.raises(EpistemologicalViolationError):
        validate_record(bad2)
