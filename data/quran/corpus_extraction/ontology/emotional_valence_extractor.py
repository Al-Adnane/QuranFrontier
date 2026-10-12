import re
from typing import Dict, List


class EmotionalValenceExtractor:
    """Extract emotional/spiritual valence from Quranic verses.

    Scholarly tier: TIER_2_MODERATE
    Sources: Ibn al-Qayyim Madarij al-Salikin; al-Ghazali Ihya Ulum al-Din
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Ibn al-Qayyim Madarij al-Salikin; al-Ghazali Ihya Ulum al-Din"
    INTERPRETIVE_CAVEAT = (
        "Emotional valence extraction is interpretive (Ibn al-Qayyim's Raja/Khauf framework). "
        "Verse emotional tone reflects scholarly tradition, not algorithmic certainty."
    )

    VALENCE_KEYWORDS = {
        'Hope/Raja': [
            'غفور', 'رحيم', 'رحمن', 'توب', 'يغفر', 'عفو', 'رحمة', 'فضل',
            'بشرى', 'جنة', 'نعيم',
        ],
        'Fear/Khauf': [
            'عذاب', 'نار', 'جهنم', 'عقاب', 'غضب', 'خاف', 'اتقوا',
            'شديد', 'وعيد',
        ],
        'Gratitude/Shukr': [
            'شكر', 'نعمة', 'شكور', 'اشكروا', 'الحمد',
        ],
        'Grief/Huzn': [
            'حزن', 'بكى', 'اشتاق', 'فقد', 'مصيبة',
        ],
        'Awe/Khushu': [
            'سبحان', 'عظيم', 'جليل', 'كبير', 'تعالى',
        ],
        'Consolation/Sabr': [
            'صبر', 'اصبر', 'صابرين', 'لا تحزن',
        ],
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def extract(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        found_valences = []
        scores = {}
        for valence, keywords in self.VALENCE_KEYWORDS.items():
            hits = [kw for kw in keywords if kw in verse or kw in stripped]
            if hits:
                found_valences.append(valence)
                scores[valence] = min(len(hits) * 0.25, 1.0)
        dominant = max(scores, key=scores.get) if scores else None
        return {
            'verse': verse,
            'valences': found_valences,
            'valence_scores': scores,
            'dominant_valence': dominant,
            'interpretive_caveat': self.INTERPRETIVE_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
