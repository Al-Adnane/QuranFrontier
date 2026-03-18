from typing import Dict, List


class QiraatAnalyzer:
    """Map canonical Qira'at (recitation variant) readings per verse.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: Ibn al-Jazari al-Nashr fi al-Qira'at al-Ashr; al-Dani al-Taysir
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "Ibn al-Jazari al-Nashr fi al-Qira'at al-Ashr; al-Dani al-Taysir"

    VARIANTS = {
        (1, 4): [
            {'reader': 'Asim (Hafs)', 'reading': 'مَالِكِ يَوْمِ الدِّينِ',
             'meaning': 'Owner of the Day of Judgment', 'semantic_diff': False, 'fiqh_impact': False},
            {'reader': 'Nafi, Ibn Kathir, others', 'reading': 'مَلِكِ يَوْمِ الدِّينِ',
             'meaning': 'King of the Day of Judgment', 'semantic_diff': True, 'fiqh_impact': False},
        ],
        (5, 6): [
            {'reader': 'Ibn Kathir, Abu Amr, Asim', 'reading': 'وَأَرْجُلَكُمْ (nasb)',
             'meaning': 'Wash your feet', 'semantic_diff': True, 'fiqh_impact': True},
            {'reader': 'Nafi, Ibn Amir, Hamza', 'reading': 'وَأَرْجُلِكُمْ (jarr)',
             'meaning': 'Wipe your feet', 'semantic_diff': True, 'fiqh_impact': True},
        ],
        (2, 222): [
            {'reader': 'Asim, Hamza', 'reading': 'حَتَّى يَطْهُرْنَ',
             'meaning': 'Until they are purified', 'semantic_diff': True, 'fiqh_impact': True},
            {'reader': 'Others', 'reading': 'حَتَّى يَطَّهَّرْنَ',
             'meaning': 'Until they purify themselves (ghusl)', 'semantic_diff': True, 'fiqh_impact': True},
        ],
        (3, 81): [
            {'reader': 'Asim', 'reading': 'آتَيْتُكُم (first person)',
             'meaning': 'I gave you', 'semantic_diff': True, 'fiqh_impact': False},
            {'reader': 'Others', 'reading': 'آتَيْنَاكُم (plural)',
             'meaning': 'We gave you', 'semantic_diff': True, 'fiqh_impact': False},
        ],
    }

    def get_variants(self, surah: int, ayah: int) -> Dict:
        key = (surah, ayah)
        variants = self.VARIANTS.get(key, [])
        has_semantic = any(v.get('semantic_diff') for v in variants)
        has_fiqh = any(v.get('fiqh_impact') for v in variants)
        return {
            'surah': surah,
            'ayah': ayah,
            'variants': variants,
            'variant_count': len(variants),
            'has_semantic_divergence': has_semantic,
            'has_fiqh_impact': has_fiqh,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def get_fiqh_impacting_verses(self) -> List[Dict]:
        return [
            self.get_variants(s, a)
            for (s, a), variants in self.VARIANTS.items()
            if any(v.get('fiqh_impact') for v in variants)
        ]
