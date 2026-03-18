from typing import Dict, List
from collections import defaultdict


class InternalCrossReferencer:
    """Map Tafsir al-Quran bil-Quran — verses that explain other verses.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: Ibn Kathir Tafsir al-Quran al-Azim; al-Tabari Jami al-Bayan
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "Ibn Kathir Tafsir al-Quran al-Azim; al-Tabari Jami al-Bayan"

    CROSS_REFS = [
        ((73, 2), (73, 20), 'specifies', 'Night prayer obligation lightened in later verse'),
        ((2, 3), (31, 4), 'parallels', 'Qualities of believers mirrored'),
        ((2, 3), (8, 2), 'parallels', 'Believers who establish prayer'),
        ((1, 6), (6, 153), 'explains', 'Straight path defined as following His way'),
        ((51, 56), (2, 43), 'specifies', 'Worship specified as prayer and zakat'),
        ((2, 275), (2, 278), 'specifies', 'Usury prohibition elaborated'),
        ((2, 275), (3, 130), 'complements', 'Usury prohibition extended'),
        ((2, 51), (7, 142), 'parallels', 'Forty nights of Musa on the mountain'),
        ((20, 9), (28, 29), 'parallels', 'Story of Musa and burning bush'),
    ]

    def __init__(self):
        self._index = defaultdict(list)
        inverse = {'explains': 'explains', 'specifies': 'complements',
                   'complements': 'complements', 'parallels': 'parallels'}
        for (s1, a1), (s2, a2), rel, note in self.CROSS_REFS:
            self._index[(s1, a1)].append(
                {'target_surah': s2, 'target_ayah': a2, 'relationship': rel, 'note': note})
            self._index[(s2, a2)].append(
                {'target_surah': s1, 'target_ayah': a1,
                 'relationship': inverse.get(rel, 'parallels'), 'note': note})

    def get_cross_references(self, surah: int, ayah: int) -> Dict:
        refs = self._index.get((surah, ayah), [])
        return {
            'surah': surah,
            'ayah': ayah,
            'references': refs,
            'reference_count': len(refs),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
