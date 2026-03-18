import re
from typing import Dict, List


class QawaidMapper:
    """Map Quranic verses to classical Islamic legal maxims (Qawaid Fiqhiyyah).

    Scholarly tier: TIER_2_MODERATE
    Sources: al-Suyuti al-Ashbah wal-Nazair; Ibn Nujaym al-Ashbah wal-Nazair
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "al-Suyuti al-Ashbah wal-Nazair; Ibn Nujaym al-Ashbah wal-Nazair"

    MAJOR_MAXIMS = [
        {
            'maxim_arabic': 'الأمور بمقاصدها',
            'transliteration': 'al-Umur bi-maqasidiha',
            'meaning': 'Matters are judged by their intentions',
            'trigger_words': ['نية', 'قصد'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (1st maxim)',
        },
        {
            'maxim_arabic': 'الضرر يزال',
            'transliteration': 'al-Darar yuzal',
            'meaning': 'Harm must be removed',
            'trigger_words': ['ضرر', 'ضرار'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair; Hadith la darar wa la dirar',
        },
        {
            'maxim_arabic': 'المشقة تجلب التيسير',
            'transliteration': 'al-Mashaqqa tajlib al-taysir',
            'meaning': 'Hardship brings ease',
            'trigger_words': ['مشقة', 'عسر', 'يسر'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (2nd maxim)',
        },
        {
            'maxim_arabic': 'العادة محكمة',
            'transliteration': "al-Ada muhakkama",
            'meaning': 'Custom is a legal arbiter',
            'trigger_words': ['عرف', 'عادة'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (5th maxim)',
        },
        {
            'maxim_arabic': 'اليقين لا يزول بالشك',
            'transliteration': "al-Yaqin la yazul bil-shakk",
            'meaning': 'Certainty is not overruled by doubt',
            'trigger_words': ['يقين', 'شك'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (3rd maxim)',
        },
    ]

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def extract_maxims(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        matched = []
        for maxim in self.MAJOR_MAXIMS:
            hits = [w for w in maxim['trigger_words'] if w in verse or w in stripped]
            if hits:
                matched.append({**maxim, 'trigger_hits': hits})
        return {
            'verse': verse,
            'maxims': matched,
            'maxim_count': len(matched),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
