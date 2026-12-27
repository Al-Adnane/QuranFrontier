"""A cell filled from data/layer_sources.json names a source that addresses the subject."""
import pytest

from research.cqrf.core import record_layers as R

FILLED = [
    ("Kayfiyyat al-Waḥy", 96, 1), ("Awāʾil wa Awākhir al-Nuzūl", 9, 128),
    ("Ḥaḍarī wa Safarī / Laylī wa Nahārī", 2, 144), ("Tārīkh al-Jamʿ wa al-Tadwīn", 2, 281),
    ("Shawādhdh al-Qirāʾāt", 9, 3), ("Muʿarrab / Dakhīl", 19, 24), ("Aqsām al-Qurʾān", 91, 4),
    ("Dafʿ Īhām al-Ikhtilāf", 89, 11), ("Isrāʾīliyyāt Analysis", 18, 84),
    ("Tafsīr Ishārī", 24, 35), ("Tafsīr Adabī Ijtimāʿī", 103, 2),
    ("Muḥkam / Mutashābih", 7, 54), ("Muṭlaq / Muqayyad", 4, 92),
    ("Shawādhdh al-Qirāʾāt", 2, 258),     # al-Muḥtasab: the reading of Ibn al-Sumayfaʿ
]
#: false hits an earlier, looser rule produced
EMPTY = [
    ("Aqsām al-Qurʾān", 14, 45),          # people swearing, not an oath of the verse
    ("Muʿarrab / Dakhīl", 26, 225),       # an editor's footnote on a word in a poem
    ("Dafʿ Īhām al-Ikhtilāf", 12, 27),    # reconciles two opinions, not two verses
    ("Muḥkam / Mutashābih", 20, 4),       # the remark is about 112:1
    ("Kayfiyyat al-Waḥy", 17, 23),        # quoted in the section on the seven aḥruf
]


@pytest.mark.parametrize("layer,s,a", FILLED)
def test_sourced_names_a_source(layer, s, a):
    assert R.sourced(s, a).get(layer)


@pytest.mark.parametrize("layer,s,a", EMPTY)
def test_loose_hits_stay_empty(layer, s, a):
    assert layer not in R.sourced(s, a)


@pytest.mark.parametrize("layer", ["Naẓm al-Durar / Ring Composition", "Tafsīr Mawḍūʿī", "ʿIlm al-Qiṣaṣ"])
def test_layers_with_no_source_are_not_filled_here(layer):
    assert layer not in R._layer_sources()


#: further works read with the same terms (record_layers._FURTHER), and al-Kirmānī
@pytest.mark.parametrize("discipline,s,a,work", [
    ("maani", 70, 17, "Ibn ʿĀshūr"), ("bayan", 55, 38, "Ibn ʿĀshūr"),
    ("amm_khass", 4, 92, "al-Jaṣṣāṣ"), ("mantuk_mafhum", 4, 25, "Ibn al-ʿArabī"),
    ("tafsir_mathur", 11, 47, "Ibn Kathīr"),
])
def test_further_works_name_the_term(discipline, s, a, work):
    e = R._term_evidence(discipline, s, a)
    assert e and "term «" in e and e.startswith(work)


@pytest.mark.parametrize("discipline,s,a", [
    ("amm_khass", 4, 58),       # al-Jaṣṣāṣ: the remark is about a ḥadīth
    ("amm_khass", 2, 204),      # about 49:6
    ("amm_khass", 2, 286),      # about 18:24 and 20:14
    ("badi", 21, 73),           # al-Ālūsī: grammatical «مشاكلة»
    ("badi", 2, 87),
])
def test_further_works_loose_hits_stay_empty(discipline, s, a):
    assert R._term_evidence(discipline, s, a) is None


@pytest.mark.parametrize("text", ["والتقوى لا للحصر", "أولى الهمزة لا للاختصاص"])
def test_a_denied_term_is_recognised(text):
    m = R.content_evidence.TERMS["maani"].search(text)
    assert m and R._DENIED.search(text[:m.start()])


def test_kirmani_needs_a_reading():
    assert "al-Kirmānī" in R.sourced(6, 154)["Tawjīh al-Qirāʾāt"]
    assert R._kirmani_tawjih("65:2") is None       # «قرأ رسول الله» is a recitation
    assert R._kirmani_tawjih("15:90") is None      # parsing only, no reading named


def test_a_missing_work_gives_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "JSON_STORE", tmp_path)
    R._further_texts.cache_clear()
    assert R._further_texts("aljasas") == ({}, {})
    monkeypatch.setattr(R.content_evidence, "APP_STORE", tmp_path)
    R.content_evidence._spans.cache_clear()
    assert R.content_evidence._spans("ibn-aashoor", 70) == ({}, {})
    R._further_texts.cache_clear()
    R.content_evidence._spans.cache_clear()
