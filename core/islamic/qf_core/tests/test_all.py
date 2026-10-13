"""Full verification suite for qf_core.

Each module ships its own verify() with domain assertions; these tests
run them plus a few cross-cutting invariants.
"""
import pytest

import core.islamic.qf_core
from core.islamic import qf_core
from core.islamic.qf_core.fiqh.faraid import Faraid, Estate
from core.islamic.qf_core.fiqh.zakat import Zakat
from core.islamic.qf_core.practice.qibla import Qibla
from core.islamic.qf_core.verify.qiraat_graph import QiraatGraph


@pytest.mark.parametrize("name,cls", list(qf_core.REGISTRY.items()))
def test_module_self_verify(name, cls):
    assert cls().verify() is True


def test_faraid_awl_sums_to_one():
    r = Faraid().compute(Estate(value=100, husband=True, full_sisters=2, mother=True))
    assert r["awl_applied"]
    assert r["total_fraction"] == 1


def test_faraid_conservation():
    # Distributed amount must never exceed the estate
    r = Faraid().compute(Estate(value=300_000, wives=1, sons=2, daughters=1))
    assert r["distributed"] <= 300_000 + 0.01


def test_zakat_below_nisab_is_zero():
    r = Zakat().compute(1_000, 100.0)
    assert r["zakat_due"] == 0.0


def test_zakat_never_increases_gini():
    r = Zakat().compute(50_000, 100.0, [1_000, 10_000, 100_000, 1_000_000])
    assert r["community"]["gini_after"] <= r["community"]["gini_before"]


def test_qibla_from_mecca_is_zero_distance():
    assert Qibla().compute(21.4225, 39.8262)["distance_km"] < 1


def test_qiraat_graph_juristic_split():
    g = QiraatGraph()
    wudu = g.by_verse(5, 6)[0]
    rulings = {rd["consequence"].split(" —")[0] for rd in wudu["readings"]}
    assert rulings == {"ghusl", "mash"}


def test_qiraat_graph_records_correction():
    assert QiraatGraph().corrections(), "malik/maalik reversal must be corrected"


def test_quran_hadith_linker():
    from core.islamic.qf_core.verify.quran_hadith_linker import QuranHadithLinker
    linker = QuranHadithLinker()
    assert linker.verify()

    # Corpus must be substantial
    assert linker.all_hadith, "no hadith loaded"
    assert len(linker.all_hadith) > 15000

    # Verse linking must work
    hadith_2_208 = linker.by_verse(2, 208)
    assert hadith_2_208, "Ayat al-Birr (2:208) should have hadith"
    assert len(hadith_2_208) > 100

    # All must be Sahih in this corpus
    assert all(h.get('grade') == 'Sahih' for h in hadith_2_208)

    # Chain strength must be computable
    strength = linker.chain_strength(hadith_2_208[0])
    assert strength['narrators'] > 0
    assert strength['certification'] in ('sahih', 'weak', 'no_chain')


def test_qiraat_complete():
    from core.islamic.qf_core.verify.qiraat_complete import QiraatComplete
    q = QiraatComplete()
    assert q.verify()

    # Must cover significant portion of Quran
    stats = q.stats()
    assert stats['total_variants'] >= 300, "need 300+ variants with verse_key"
    assert stats['verses'] >= 150, "need 150+ distinct verses"
    assert stats['surahs'] >= 80, "need 80+ surahs with variants"

    # Must have all three confidence levels
    assert stats['confidence_distribution'].get('HIGH', 0) > 0
    assert stats['confidence_distribution'].get('MEDIUM', 0) > 0
    assert stats['confidence_distribution'].get('PHONETIC_ONLY', 0) > 0

    # Sample queries must work
    high = q.by_consequence_confidence('HIGH')
    assert high, "no HIGH-confidence variants"
    by_surah = q.by_surah(1)  # Surah 1 has variants
    assert by_surah
