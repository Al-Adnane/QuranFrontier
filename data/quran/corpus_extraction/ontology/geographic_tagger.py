import re
from typing import Dict, List


class GeographicTagger:
    """Geo-tag place names in Quranic verses with coordinates.

    Scholarly tier: TIER_2_MODERATE
    Sources: Classical tafsir for place identification; modern coordinates added
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Classical tafsir (al-Tabari, Ibn Kathir) for place identification; modern coordinates"

    PLACES = {
        'مكة':    {'name_english': 'Mecca', 'lat': 21.4225, 'lon': 39.8262, 'modern': 'Mecca, Saudi Arabia'},
        'البيت':  {'name_english': 'Mecca (Al-Bayt)', 'lat': 21.4225, 'lon': 39.8262, 'modern': 'Kaaba, Mecca'},
        'المسجد الحرام': {'name_english': 'Al-Masjid al-Haram', 'lat': 21.4225, 'lon': 39.8262, 'modern': 'Grand Mosque, Mecca'},
        'المدينة': {'name_english': 'Medina', 'lat': 24.5247, 'lon': 39.5692, 'modern': 'Medina, Saudi Arabia'},
        'يثرب':   {'name_english': 'Yathrib (Medina)', 'lat': 24.5247, 'lon': 39.5692, 'modern': 'Medina, Saudi Arabia'},
        'مصر':    {'name_english': 'Egypt', 'lat': 26.8206, 'lon': 30.8025, 'modern': 'Egypt'},
        'الطور':  {'name_english': 'Mount Sinai (Al-Tur)', 'lat': 28.5393, 'lon': 33.9757, 'modern': 'Sinai Peninsula, Egypt'},
        'سيناء':  {'name_english': 'Sinai', 'lat': 29.5, 'lon': 34.0, 'modern': 'Sinai Peninsula'},
        'فلسطين': {'name_english': 'Palestine', 'lat': 31.9522, 'lon': 35.2332, 'modern': 'Palestine'},
        'بابل':   {'name_english': 'Babylon', 'lat': 32.5355, 'lon': 44.4204, 'modern': 'Hillah, Iraq'},
        'اليمن':  {'name_english': 'Yemen', 'lat': 15.5527, 'lon': 48.5164, 'modern': 'Yemen'},
        'الروم':  {'name_english': 'Byzantine (Rome)', 'lat': 41.9028, 'lon': 12.4964, 'modern': 'Historical Byzantium'},
        'سبأ':    {'name_english': "Saba' (Sheba)", 'lat': 15.35, 'lon': 44.2, 'modern': 'Yemen (ancient Sheba)'},
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def tag(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        found = []
        for arabic_name, meta in self.PLACES.items():
            if arabic_name in verse or arabic_name in stripped:
                found.append({
                    'name_arabic': arabic_name,
                    'name_english': meta['name_english'],
                    'lat': meta['lat'],
                    'lon': meta['lon'],
                    'modern_location': meta['modern'],
                })
        return {
            'verse': verse,
            'places': found,
            'place_count': len(found),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
