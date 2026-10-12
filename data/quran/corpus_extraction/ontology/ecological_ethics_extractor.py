import re
from typing import Dict, List


class EcologicalEthicsExtractor:
    """Extract ecological ethics principles from Quranic verses.

    Scholarly tier: TIER_3_MODERN
    Classical concepts (khalifah, mizan) exist but systematic 'ecological ethics'
    framework is a modern thematic extraction.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Classical concepts from tafsir; ecological framework is modern interpretation"
    MODERN_CAVEAT = (
        "Ecological ethics is a modern thematic framework. Classical Quranic terms "
        "(khalifah, mizan, israf) are well-established; their systematic application "
        "to environmentalism is a contemporary scholarly development."
    )

    ECOLOGICAL_PRINCIPLES = {
        'Khalifah (Stewardship)': {
            'keywords': ['خليفة', 'خلفاء'],
        },
        'Mizan (Balance/Equilibrium)': {
            'keywords': ['الميزان', 'ميزان'],
        },
        'Israf (Prohibition of Waste)': {
            'keywords': ['إسراف', 'مسرفين', 'لا تسرفوا'],
        },
        'Fasad (Prohibition of Corruption)': {
            'keywords': ['الفساد', 'تفسدوا', 'لا تفسدوا', 'مفسدين'],
        },
        'Ihsan (Excellence in Care)': {
            'keywords': ['إحسان', 'أحسن'],
        },
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def extract(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        found = []
        for principle, data in self.ECOLOGICAL_PRINCIPLES.items():
            hits = [kw for kw in data['keywords'] if kw in verse or kw in stripped]
            if hits:
                found.append({'principle': principle, 'trigger_words': hits})
        return {
            'verse': verse,
            'ecological_principles': found,
            'modern_caveat': self.MODERN_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
