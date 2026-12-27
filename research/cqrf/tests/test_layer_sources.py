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
