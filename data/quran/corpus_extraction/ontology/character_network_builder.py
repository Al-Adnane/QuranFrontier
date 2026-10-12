import re
from typing import Dict, List


class CharacterNetworkBuilder:
    """Build character interaction networks from Quranic narratives.

    Scholarly tier: TIER_3_MODERN
    Classical element: Qisas al-Anbiya literature. Modern element: network mapping.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Classical Qisas al-Anbiya literature; modern network analysis"

    CHARACTERS = {
        'موسى':    'Musa (Moses)',
        'فرعون':   'Pharaoh (Firaun)',
        'إبراهيم': 'Ibrahim (Abraham)',
        'عيسى':    'Isa (Jesus)',
        'مريم':    'Maryam (Mary)',
        'يوسف':    'Yusuf (Joseph)',
        'يعقوب':   "Ya'qub (Jacob)",
        'نوح':     'Nuh (Noah)',
        'سليمان':  'Sulayman (Solomon)',
        'داود':    'Dawud (David)',
        'هارون':   'Harun (Aaron)',
        'آدم':     'Adam',
        'إبليس':   'Iblis (Satan)',
        'هامان':   'Haman',
        'قارون':   'Qarun (Korah)',
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def get_character_interactions(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        found = []
        for arabic, english in self.CHARACTERS.items():
            if arabic in verse or arabic in stripped:
                found.append({'arabic': arabic, 'character': english})
        interactions = []
        if len(found) >= 2:
            for i in range(len(found)):
                for j in range(i + 1, len(found)):
                    interactions.append({
                        'character_a': found[i]['character'],
                        'character_b': found[j]['character'],
                        'type': 'co-occurrence',
                    })
        return {
            'verse': verse,
            'characters': found,
            'interactions': interactions,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
