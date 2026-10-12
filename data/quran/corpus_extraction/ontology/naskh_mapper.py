from typing import Dict, Optional


class NaskhMapper:
    """Map Quranic abrogation (Naskh) relationships.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: Ibn Hazm al-Nasikh wal-Mansukh; al-Nahhas; Ibn al-Jawzi
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = 'Ibn Hazm al-Nasikh wal-Mansukh; al-Nahhas; Ibn al-Jawzi'

    # Known mansukh (abrogated) verses with their nasikh (abrogating) verse
    # Format: (surah, ayah) -> {'nasikh': (surah, ayah), 'type': str, 'consensus': bool}
    ABROGATION_MAP = {
        (2, 180): {'nasikh': (4, 11), 'type': 'ruling_only', 'consensus': True,
                   'note': 'Bequest to parents abrogated by inheritance verses'},
        (2, 240): {'nasikh': (2, 234), 'type': 'ruling_only', 'consensus': True,
                   'note': 'Widow maintenance year abrogated by 4-month waiting'},
        (8, 65): {'nasikh': (8, 66), 'type': 'ruling_only', 'consensus': True,
                  'note': 'One Muslim = ten enemies ratio changed to two'},
        (2, 109): {'nasikh': (9, 5), 'type': 'ruling_only', 'consensus': False,
                   'note': 'Disputed; some scholars reject this abrogation'},
        (73, 2): {'nasikh': (73, 20), 'type': 'ruling_only', 'consensus': True,
                  'note': 'Tahajjud obligation lightened'},
    }

    # Verses with scholarly disagreement on abrogation status
    DISPUTED_VERSES = {(2, 234), (9, 5), (2, 109), (33, 52)}

    def check_abrogation(self, surah: int, ayah: int) -> Dict:
        """Check if a verse is abrogated (mansukh) and return abrogation data."""
        key = (surah, ayah)
        is_disputed = key in self.DISPUTED_VERSES

        if key in self.ABROGATION_MAP:
            entry = self.ABROGATION_MAP[key]
            nasikh = entry['nasikh']
            return {
                'surah': surah,
                'ayah': ayah,
                'is_mansukh': True,
                'nasikh_ref': f"{nasikh[0]}:{nasikh[1]}",
                'abrogation_type': entry['type'],
                'consensus': entry['consensus'],
                'scholarly_disagreement': is_disputed or not entry['consensus'],
                'note': entry.get('note', ''),
                'scholarly_tier': self.SCHOLARLY_TIER,
                'source_attribution': self.SOURCE,
            }

        return {
            'surah': surah,
            'ayah': ayah,
            'is_mansukh': False,
            'nasikh_ref': None,
            'abrogation_type': None,
            'consensus': True,
            'scholarly_disagreement': is_disputed,
            'note': '',
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def get_all_mansukh(self):
        """Return all known abrogated verses."""
        return [
            self.check_abrogation(s, a)
            for s, a in self.ABROGATION_MAP
        ]
