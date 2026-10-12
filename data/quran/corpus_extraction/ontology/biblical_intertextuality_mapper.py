from typing import Dict, List


class BiblicalIntertextualityMapper:
    """Map Quranic narratives to Biblical/apocryphal parallels.

    Scholarly tier: TIER_3_MODERN
    Academic comparative religion approach. Classical scholars noted similarities
    but not as systematic 'intertextuality'.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Academic comparative religion; classical scholars noted parallels in tafsir"
    MODERN_CAVEAT = (
        "Biblical intertextuality is an academic religious studies framework. "
        "The Quran presents itself as correcting/completing earlier scriptures, not as "
        "derived from them. Use this mapping for comparative study, not source criticism."
    )

    PARALLELS = {
        (12, 4):  [{'biblical_ref': 'Genesis 37:5-11', 'narrative': "Joseph's dream", 'relationship': 'parallel'}],
        (12, 19): [{'biblical_ref': 'Genesis 37:28', 'narrative': 'Joseph sold', 'relationship': 'parallel'}],
        (2, 51):  [{'biblical_ref': 'Exodus 24:18', 'narrative': 'Moses forty nights', 'relationship': 'parallel'}],
        (3, 45):  [{'biblical_ref': 'Luke 1:26-35', 'narrative': 'Annunciation to Mary', 'relationship': 'parallel'}],
        (5, 110): [{'biblical_ref': 'John 2:1-11', 'narrative': 'Jesus miracles', 'relationship': 'parallel'}],
        (21, 69): [{'biblical_ref': 'Genesis 15:7', 'narrative': 'Ibrahim and fire', 'relationship': 'divergent',
                    'note': 'Bible does not mention fire miracle'}],
        (4, 157): [{'biblical_ref': 'Mark 15:37', 'narrative': 'Death of Jesus', 'relationship': 'corrective',
                    'note': 'Quran corrects crucifixion narrative'}],
    }

    def map_parallels(self, surah: int, ayah: int) -> Dict:
        key = (surah, ayah)
        parallels = self.PARALLELS.get(key, [])
        return {
            'surah': surah,
            'ayah': ayah,
            'parallels': parallels,
            'parallel_count': len(parallels),
            'modern_caveat': self.MODERN_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
