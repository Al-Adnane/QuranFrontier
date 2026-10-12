import re
from typing import Dict, List


class MaqasidMapper:
    """Map Quranic verses to Maqasid al-Shariah (5 Higher Objectives).

    Scholarly tier: TIER_2_MODERATE
    Sources: al-Shatibi al-Muwafaqat; al-Ghazali al-Mustasfa
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "al-Shatibi al-Muwafaqat; al-Ghazali al-Mustasfa"
    INTERPRETIVE_CAVEAT = (
        "Maqasid mapping is an interpretive framework (al-Shatibi, 8th c. AH). "
        "Verse-to-objective mapping represents scholarly analysis, not definitive ruling."
    )

    FIVE_OBJECTIVES = [
        'Din (Religion/Faith)',
        'Nafs (Life/Self)',
        'Aql (Intellect)',
        'Nasl (Lineage/Progeny)',
        'Mal (Wealth/Property)',
    ]

    OBJECTIVE_KEYWORDS = {
        'Din (Religion/Faith)': [
            'الإيمان', 'الإسلام', 'التوحيد', 'الصلاة', 'الزكاة', 'الصوم',
            'الحج', 'الكفر', 'الشرك', 'الردة',
        ],
        'Nafs (Life/Self)': [
            'القتل', 'الحياة', 'النفس', 'الدم', 'القصاص', 'الجرح',
            'الحرب', 'يقتل', 'قتل',
        ],
        'Aql (Intellect)': [
            'الخمر', 'المسكر', 'العقل', 'الميسر', 'السكر', 'اللهو',
        ],
        'Nasl (Lineage/Progeny)': [
            'النكاح', 'الزواج', 'الطلاق', 'الأولاد', 'أولاد', 'الأسرة', 'الزنا',
            'النسب', 'الرضاع',
        ],
        'Mal (Wealth/Property)': [
            'الميراث', 'الزكاة', 'الربا', 'التجارة', 'المال', 'السرقة',
            'الغنيمة', 'الصدقة',
        ],
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def map_to_maqasid(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        matched = []
        for objective, keywords in self.OBJECTIVE_KEYWORDS.items():
            hits = [kw for kw in keywords if kw in verse or kw in stripped]
            if hits:
                matched.append({
                    'objective': objective,
                    'confidence': min(len(hits) * 0.3, 1.0),
                    'trigger_words': hits,
                })
        return {
            'verse': verse,
            'maqasid': matched,
            'primary_objective': matched[0]['objective'] if matched else None,
            'interpretive_caveat': self.INTERPRETIVE_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
