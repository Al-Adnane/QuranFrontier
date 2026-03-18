import re
from typing import Dict, List


class AddresseeClassifier:
    """Classify who is being addressed in each Quranic verse.

    Scholarly tier: TIER_2_MODERATE
    Sources: Classical tafsir (al-Tabari, Ibn Kathir) — addressee identification
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Classical tafsir (al-Tabari, Ibn Kathir) — addressee identification; modern systematization"

    ADDRESSEE_MARKERS = {
        'Believers': [
            'يا أيها الذين آمنوا', 'يا أيها الذين آمنو',
        ],
        'Prophet': [
            'يا أيها النبي', 'يا أيها الرسول', 'قل يا محمد',
        ],
        'People of the Book': [
            'يا أهل الكتاب', 'يا بني إسرائيل',
        ],
        'Hypocrites': [
            'المنافقون', 'المنافقين',
        ],
        'Disbelievers': [
            'الكافرون', 'الكافرين', 'الذين كفروا',
        ],
        'Universal (All Humanity)': [
            'يا أيها الناس', 'يا بني آدم',
        ],
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def classify(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        matched = []
        for addressee, markers in self.ADDRESSEE_MARKERS.items():
            if any(m in verse or m in stripped for m in markers):
                matched.append(addressee)
        primary = matched[0] if matched else 'Unspecified/Contextual'
        return {
            'verse': verse,
            'primary_addressee': primary,
            'all_addressees': matched,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
