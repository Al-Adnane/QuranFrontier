"""
Botany Module: Al-Dinawari + Ibn al-Baytar Framework (TIER_2_MODERATE)

Source: Al-Dinawari Kitab al-Nabat (Book of Plants, 9th century)
        + Ibn al-Baytar Al-Jami li-Mufradat al-Adwiya (Comprehensive Materia Medica)

This module extracts Quranic plant references using ONLY classical Islamic
botanical and medicinal knowledge. No modern taxonomy (Linnaean system).

Quranic Plants Covered:
- Zaytoona (Olive) - 23:20, 24:35, 32:27, 80:29, 95:1
- Nakhla (Date Palm) - 13:4, 16:11, 18:32, 19:10, etc.
- Tina (Fig) - 95:1
- A'nab (Grapes) - 2:266, 6:99, 16:11, etc.
- Rumman (Pomegranate) - 6:99, 6:141
- Various garden plants mentioned in Quranic contexts

Islamic framework preserves medieval understanding of plant medicine,
cultivation, and religious significance as understood by Al-Dinawari
and Ibn al-Baytar.
"""

from typing import Dict, List, Any
import re


class BotanyModule:
    """Extract Quranic plant references using Al-Dinawari Islamic framework."""

    SCHOLARLY_TIER = 'TIER_2_MODERATE'

    ISLAMIC_SOURCES = {
        'primary': 'Al-Dinawari Kitab al-Nabat (Book of Plants, 9th century)',
        'secondary': 'Ibn al-Baytar Al-Jami li-Mufradat al-Adwiya; Classical Tafsir for plant references',
    }

    MANDATORY_DISCLAIMER = (
        "ISLAMIC SOURCES ONLY: This module uses Al-Dinawari's 9th-century Islamic botanical knowledge "
        "and Ibn al-Baytar's medicinal plant framework. It presents classical Islamic understanding of plants "
        "as documented by medieval Islamic scholars. This is NOT a claim that the Quran describes modern botany. "
        "NO modern Linnaean taxonomy (genus/species/family) is used. The Quran is not a science textbook. "
        "Use Al-Dinawari and Ibn al-Baytar's frameworks only for understanding medieval Islamic plant knowledge."
    )

    # Quranic plants with Al-Dinawari/Ibn al-Baytar references
    PLANTS = {
        'زيتون': {
            'plant_name_english': 'Olive',
            'plant_name_arabic': 'Zaytoon',
            'al_dinawari_reference': 'Kitab al-Nabat: Olive tree of Levant, blessed tree, produces oil',
            'ibn_al_baytar_reference': 'Medicinal oil from olives, beneficial for skin and digestion',
            'quranic_verses': ['23:20', '24:35', '32:27', '80:29', '95:1'],
            'islamic_properties': 'Blessed tree (Quran 24:35), medicinal properties, oil for lamps and food',
            'cultivation_notes': 'Grows in Mediterranean climates, requires care and patience',
        },
        'نخل': {
            'plant_name_english': 'Date Palm',
            'plant_name_arabic': 'Nakhl',
            'al_dinawari_reference': 'Kitab al-Nabat: Date palm, provides dates and other benefits',
            'ibn_al_baytar_reference': 'Dates (tamr) sustain body, provide energy, medicinal benefits',
            'quranic_verses': ['13:4', '16:11', '18:32', '19:10', '23:19', '50:10'],
            'islamic_properties': 'Provides food (dates), sustenance, mentioned for benefits throughout Quran',
            'cultivation_notes': 'Requires warm climate, produces abundantly, every part has use',
        },
        'تين': {
            'plant_name_english': 'Fig',
            'plant_name_arabic': 'Tin',
            'al_dinawari_reference': 'Kitab al-Nabat: Fig tree, sweet fruit with health benefits',
            'ibn_al_baytar_reference': 'Figs are nutritious, mentioned with olive and date as blessed fruits',
            'quranic_verses': ['95:1'],
            'islamic_properties': 'Fig tree invoked as sacred witness in Quran 95:1',
            'cultivation_notes': 'Grows in Mediterranean regions, seasonal fruit, multiple uses',
        },
        'عنب': {
            'plant_name_english': 'Grapes',
            'plant_name_arabic': 'A\'nab',
            'al_dinawari_reference': 'Kitab al-Nabat: Grapes, produced from gardens and vineyards',
            'ibn_al_baytar_reference': 'Grapes as food and source of wine (khamr), nutritious fruit',
            'quranic_verses': ['2:266', '6:99', '13:4', '16:11', '18:32', '23:19'],
            'islamic_properties': 'Fruit of gardens (jannaat), sustenance, source of raisins',
            'cultivation_notes': 'Grows on vines, requires support, seasonal harvest',
        },
        'رمان': {
            'plant_name_english': 'Pomegranate',
            'plant_name_arabic': 'Rumman',
            'al_dinawari_reference': 'Kitab al-Nabat: Pomegranate with many seeds and chambers',
            'ibn_al_baytar_reference': 'Pomegranate juice beneficial for health, seeds edible',
            'quranic_verses': ['6:99', '6:141'],
            'islamic_properties': 'Fruit of Jannah (Paradise), multiple seeds and chambers, wholesome',
            'cultivation_notes': 'Tree produces pomegranate fruit, grows in warm climates',
        },
        'حبة': {
            'plant_name_english': 'Seed/Grain',
            'plant_name_arabic': 'Habba',
            'al_dinawari_reference': 'Kitab al-Nabat: Seeds and grains, foundation of agriculture',
            'ibn_al_baytar_reference': 'Various seeds used for food and medicine',
            'quranic_verses': ['2:261', '12:47', '80:31'],
            'islamic_properties': 'Seeds/grains as sustenance, agricultural foundation',
            'cultivation_notes': 'Planted in earth, grows with water and care',
        },
        'أعشاب': {
            'plant_name_english': 'Pasture/Herbage',
            'plant_name_arabic': 'A\'shab',
            'al_dinawari_reference': 'Kitab al-Nabat: Various herbs and pasture plants for sustenance',
            'ibn_al_baytar_reference': 'Medicinal herbs used in classical Islamic medicine',
            'quranic_verses': ['80:31', '16:8'],
            'islamic_properties': 'Natural pasture for animals, medicinal properties',
            'cultivation_notes': 'Grows naturally, provides grazing for livestock',
        },
    }

    def extract(self, verse: str) -> Dict[str, Any]:
        """
        Extract plant references from a verse using Al-Dinawari framework.

        Parameters
        ----------
        verse : str
            Quranic verse text (Arabic)

        Returns
        -------
        Dict[str, Any]
            Extraction result with plants, Islamic source attribution, disclaimers.
        """
        # Remove diacritical marks for matching
        stripped_verse = self._remove_diacritics(verse)

        # Find all plants in the verse
        found_plants = []
        for arabic_plant, plant_info in self.PLANTS.items():
            if arabic_plant in verse or arabic_plant in stripped_verse:
                found_plants.append({
                    'plant_name_english': plant_info['plant_name_english'],
                    'plant_name_arabic': plant_info['plant_name_arabic'],
                    'al_dinawari_reference': plant_info['al_dinawari_reference'],
                    'ibn_al_baytar_reference': plant_info['ibn_al_baytar_reference'],
                    'quranic_verses': plant_info['quranic_verses'],
                    'islamic_properties': plant_info['islamic_properties'],
                    'cultivation_notes': plant_info['cultivation_notes'],
                })

        return {
            'verse': verse,
            'plants': found_plants,
            'plant_count': len(found_plants),
            'islamic_source_reference': self.ISLAMIC_SOURCES['primary'],
            'secondary_sources': self.ISLAMIC_SOURCES['secondary'],
            'modern_science_note': (
                'This extraction uses Al-Dinawari\'s 9th-century Islamic botanical framework. '
                'It does NOT use modern Linnaean taxonomy (genus/species). '
                'The classical Islamic understanding of plants is preserved as documented by medieval scholars. '
                'No modern botanical claims are made.'
            ),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
        }

    @staticmethod
    def _remove_diacritics(text: str) -> str:
        """Remove Arabic diacritical marks from text."""
        return re.sub(r'[\u064b-\u065f]', '', text)
