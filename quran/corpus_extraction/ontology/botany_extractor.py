import re
from typing import Dict, List


class BotanyExtractor:
    """Extract botanical references from Quranic text with taxonomy IDs.

    Scholarly tier: TIER_2_MODERATE
    Sources: Classical tafsir for plant identification; modern Linnaean taxonomy
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Classical tafsir for plant identification; modern Linnaean taxonomy (NCBI/ITIS)"

    PLANTS = {
        'الزيتون': {'name_english': 'Olive', 'taxonomy': 'Olea europaea',
                    'taxonomy_id': 'NCBI:4146', 'quran_refs': ['6:99', '16:11', '80:29']},
        'الرمان':  {'name_english': 'Pomegranate', 'taxonomy': 'Punica granatum',
                    'taxonomy_id': 'NCBI:22663', 'quran_refs': ['6:99', '6:141', '55:68']},
        'النخل':   {'name_english': 'Date Palm', 'taxonomy': 'Phoenix dactylifera',
                    'taxonomy_id': 'NCBI:42345', 'quran_refs': ['6:99', '16:67', '50:10']},
        'العنب':   {'name_english': 'Grape', 'taxonomy': 'Vitis vinifera',
                    'taxonomy_id': 'NCBI:29760', 'quran_refs': ['6:99', '16:67', '36:34']},
        'التين':   {'name_english': 'Fig', 'taxonomy': 'Ficus carica',
                    'taxonomy_id': 'NCBI:3494', 'quran_refs': ['95:1']},
        'السدر':   {'name_english': 'Lote Tree (Sidr)', 'taxonomy': 'Ziziphus spina-christi',
                    'taxonomy_id': 'NCBI:152528', 'quran_refs': ['34:16', '53:14', '56:28']},
        'الزنجبيل': {'name_english': 'Ginger', 'taxonomy': 'Zingiber officinale',
                     'taxonomy_id': 'NCBI:94328', 'quran_refs': ['76:17']},
        'الكافور': {'name_english': 'Camphor', 'taxonomy': 'Cinnamomum camphora',
                    'taxonomy_id': 'NCBI:3834', 'quran_refs': ['76:5']},
        'الثوم':   {'name_english': 'Garlic', 'taxonomy': 'Allium sativum',
                    'taxonomy_id': 'NCBI:4682', 'quran_refs': ['2:61']},
        'البصل':   {'name_english': 'Onion', 'taxonomy': 'Allium cepa',
                    'taxonomy_id': 'NCBI:35883', 'quran_refs': ['2:61']},
        'العدس':   {'name_english': 'Lentil', 'taxonomy': 'Lens culinaris',
                    'taxonomy_id': 'NCBI:3864', 'quran_refs': ['2:61']},
        'الخردل':  {'name_english': 'Mustard Seed', 'taxonomy': 'Sinapis alba',
                    'taxonomy_id': 'NCBI:3708', 'quran_refs': ['21:47', '31:16']},
    }

    @staticmethod
    def _strip(text: str) -> str:
        return re.sub(r'[\u064b-\u065f]', '', text)

    def extract(self, verse: str) -> Dict:
        stripped = self._strip(verse)
        found = []
        for arabic_name, meta in self.PLANTS.items():
            if arabic_name in verse or arabic_name in stripped:
                found.append({
                    'arabic_name': arabic_name,
                    'english_name': meta['name_english'],
                    'taxonomy': meta['taxonomy'],
                    'taxonomy_id': meta['taxonomy_id'],
                    'known_quran_refs': meta['quran_refs'],
                })
        return {
            'verse': verse,
            'plants': found,
            'plant_count': len(found),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
