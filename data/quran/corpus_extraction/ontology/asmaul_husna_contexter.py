import re
from typing import Dict, List


def _strip_diacritics(text: str) -> str:
    """Remove Arabic diacritics (harakat) from text for bare-consonant matching."""
    # Unicode range for Arabic diacritical marks (U+064B to U+065F) and tatweel (U+0640)
    return re.sub(r'[\u064B-\u065F\u0640]', '', text)


class AsmaulHusnaContexter:
    """Extract and contextualize Divine Names (Asma ul-Husna) per verse.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: al-Ghazali al-Maqsad al-Asna; Ibn al-Qayyim al-Asma wal-Sifat
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "al-Ghazali al-Maqsad al-Asna; Ibn al-Qayyim al-Asma wal-Sifat"

    DIVINE_NAMES = {
        'الله':    {'transliteration': 'Allah', 'meaning_english': 'The God (The Supreme Name)'},
        'الرحمن':  {'transliteration': 'Al-Rahman', 'meaning_english': 'The Most Gracious'},
        'الرحيم':  {'transliteration': 'Al-Rahim', 'meaning_english': 'The Most Merciful'},
        'الملك':   {'transliteration': 'Al-Malik', 'meaning_english': 'The King/Sovereign'},
        'القدوس':  {'transliteration': 'Al-Quddus', 'meaning_english': 'The Most Holy'},
        'السلام':  {'transliteration': 'Al-Salam', 'meaning_english': 'The Source of Peace'},
        'العزيز':  {'transliteration': 'Al-Aziz', 'meaning_english': 'The Almighty'},
        'الحكيم':  {'transliteration': 'Al-Hakim', 'meaning_english': 'The All-Wise'},
        'العليم':  {'transliteration': 'Al-Alim', 'meaning_english': 'The All-Knowing'},
        'الخبير':  {'transliteration': 'Al-Khabir', 'meaning_english': 'The All-Aware'},
        'القدير':  {'transliteration': 'Al-Qadir', 'meaning_english': 'The All-Powerful'},
        'الغفور':  {'transliteration': 'Al-Ghafur', 'meaning_english': 'The Oft-Forgiving'},
        'الرزاق':  {'transliteration': 'Al-Razzaq', 'meaning_english': 'The Provider'},
        'التواب':  {'transliteration': 'Al-Tawwab', 'meaning_english': 'The Accepter of Repentance'},
        'الحي':    {'transliteration': 'Al-Hayy', 'meaning_english': 'The Ever-Living'},
        'القيوم':  {'transliteration': 'Al-Qayyum', 'meaning_english': 'The Self-Subsisting'},
    }

    IMPLIED_NAMES = {
        'يرزق':  'الرزاق',
        'رزق':   'الرزاق',
        'غفر':   'الغفور',
        'يغفر':  'الغفور',
        'تاب':   'التواب',
        'يعلم':  'العليم',
        'علم':   'العليم',
        'حكم':   'الحكيم',
        'يحكم':  'الحكيم',
        'قدر':   'القدير',
    }

    def extract_names(self, verse: str) -> Dict:
        found = []
        verse_bare = _strip_diacritics(verse)
        for name, meta in self.DIVINE_NAMES.items():
            if name in verse_bare:
                found.append({
                    'name_arabic': name,
                    'transliteration': meta['transliteration'],
                    'meaning_english': meta['meaning_english'],
                    'occurrence': 'explicit',
                })
        for verb, implied_name in self.IMPLIED_NAMES.items():
            if verb in verse_bare and implied_name not in [f['name_arabic'] for f in found]:
                meta = self.DIVINE_NAMES[implied_name]
                found.append({
                    'name_arabic': implied_name,
                    'transliteration': meta['transliteration'],
                    'meaning_english': meta['meaning_english'],
                    'occurrence': 'implied',
                    'trigger_word': verb,
                })
        return {
            'verse': verse,
            'divine_names': found,
            'name_count': len(found),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
