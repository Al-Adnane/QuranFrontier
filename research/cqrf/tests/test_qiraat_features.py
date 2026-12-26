import pytest

from research.cqrf.core import record_layers as rl
from research.cqrf.core.store_paths import TAFSIR_DB

pytestmark = pytest.mark.skipif(not TAFSIR_DB.is_file(), reason="Tafsir Center store absent")


def test_negated_mention_is_not_a_feature():
    assert rl._features_in("قرأ بترك الإمالة.") == []
    assert rl._features_in("قرأ بالإمالة بلا خلاف عنه وقفا.") == ["imala"]


def test_naql_ignores_lookalike_words():
    assert rl._features_in("الألف المنقلبة") == []
    assert rl._features_in("قرأ بالنقل، وبالسكت.") == ["naql"]


def test_imala_at_2_2_names_word_and_readers():
    hits = rl.qiraat_features(2, 2)["imala"]
    assert {h["word"] for h in hits} == {6}
    assert any("حمزة" in h["readers"] for h in hits)
    assert not any("باقي" in h["readers"] for h in hits)
