"""
Astronomy Module: Al-Farghani + al-Biruni Framework (TIER_2_MODERATE)

Source: Al-Farghani Elements of Astronomy (Kitab al-Iqlidis, 9th century)
        + al-Biruni astronomical works
        + Classical Tafsir references

This module extracts Quranic celestial references using ONLY classical Islamic
astronomical framework. No modern astronomy (heliocentric model, light-years, etc).

Quranic Celestial References:
- Shams (Sun) - 91:1 and many other verses
- Qamar (Moon) - 91:2 and many other verses
- Nujum (Stars/Planets) - 53:1, 6:97, 22:18, etc.
- Aflak (Celestial Spheres) - 2:29, 65:12, 71:15
- Layalī (Nights) - celestial cycles
- Ayyam (Days) - celestial time measurement

Islamic framework preserves medieval understanding of celestial bodies,
spheres, and their motions as understood by Al-Farghani and al-Biruni,
who worked within Ptolemaic geocentric framework common to medieval science.
"""

from typing import Dict, List, Any
import re


class AstronomyModule:
    """Extract celestial references using Al-Farghani Islamic framework."""

    SCHOLARLY_TIER = 'TIER_2_MODERATE'

    ISLAMIC_SOURCES = {
        'primary': 'Al-Farghani Kitab al-Iqlidis (Elements of Astronomy, 9th century)',
        'secondary': 'al-Biruni astronomical works; Classical Tafsir (Ibn Kathir, al-Tabari) for celestial verses',
    }

    MANDATORY_DISCLAIMER = (
        "ISLAMIC SOURCES ONLY: This module uses Al-Farghani's and al-Biruni's medieval Islamic astronomical framework. "
        "It presents classical Islamic understanding of celestial bodies and the cosmos as understood in the 9th-10th centuries. "
        "This is NOT a claim that the Quran describes modern astronomy. "
        "The celestial spheres framework (aflak) and geocentric cosmology of medieval Islam is preserved as documented. "
        "Modern astronomy (heliocentrism, light-years, spectral classes) is NOT used. "
        "The Quran is not a science textbook. Use Al-Farghani's framework only for understanding medieval Islamic astronomy."
    )

    # Quranic celestial references with Al-Farghani/al-Biruni framework
    CELESTIAL_BODIES = {
        'شمس': {
            'body_name_english': 'Sun',
            'body_name_arabic': 'Shams',
            'al_farghani_reference': 'Elements of Astronomy: The sun is the largest celestial body, source of light',
            'quranic_verses': ['6:96', '13:2', '22:18', '29:61', '35:13', '37:5', '76:13', '91:1'],
            'islamic_property': 'Source of light and heat, regularity in motion reflects divine order',
            'medieval_properties': 'Largest of heavenly bodies, completes zodiac in one year',
        },
        'قمر': {
            'body_name_english': 'Moon',
            'body_name_arabic': 'Qamar',
            'al_farghani_reference': 'Elements of Astronomy: The moon reflects sunlight, marks time by phases',
            'quranic_verses': ['2:189', '6:77', '13:16', '37:5', '71:16', '91:2'],
            'islamic_property': 'Reflects sunlight, marks months and years, guides travelers',
            'medieval_properties': 'Closest celestial sphere to Earth, completes orbit in one month',
        },
        'نجم': {
            'body_name_english': 'Star',
            'body_name_arabic': 'Najm',
            'al_farghani_reference': 'Elements of Astronomy: Fixed stars in outer sphere, guide for navigation',
            'quranic_verses': ['6:97', '16:12', '22:18', '37:6', '41:12', '53:1', '85:1'],
            'islamic_property': 'Lights in the sky, guides for travelers, signs of divine creation',
            'medieval_properties': 'Fixed in outermost sphere, numerous and eternal',
        },
        'كوكب': {
            'body_name_english': 'Planet/Wandering Star',
            'body_name_arabic': 'Kawkab',
            'al_farghani_reference': 'Elements of Astronomy: Wandering stars (planets) move through zodiac spheres',
            'quranic_verses': ['3:97', '12:4', '37:88'],
            'islamic_property': 'Wandering stars visible to naked eye, move relative to fixed stars',
            'medieval_properties': 'Seven wandering stars known to classical astronomers',
        },
        'فلك': {
            'body_name_english': 'Celestial Sphere',
            'body_name_arabic': 'Falak',
            'al_farghani_reference': 'Elements of Astronomy: Concentric celestial spheres containing heavenly bodies',
            'quranic_verses': ['2:29', '21:33', '37:5', '65:12', '71:15'],
            'islamic_property': 'Divine order manifested through perfect spherical motion',
            'medieval_properties': 'Nested transparent spheres carrying sun, moon, stars, and planets',
        },
        'ليل': {
            'body_name_english': 'Night',
            'body_name_arabic': 'Layl',
            'al_farghani_reference': 'Elements of Astronomy: Night is absence of sunlight, caused by Earth\'s position',
            'quranic_verses': ['2:20', '22:61', '86:17', '91:4'],
            'islamic_property': 'Divine measure of time, rest for creation',
            'medieval_properties': 'Alternation with day due to celestial motions',
        },
        'نهار': {
            'body_name_english': 'Day',
            'body_name_arabic': 'Nahar',
            'al_farghani_reference': 'Elements of Astronomy: Day is sunlight, caused by Earth\'s position toward sun',
            'quranic_verses': ['2:20', '22:61', '86:16', '91:3'],
            'islamic_property': 'Divine measure of activity, divine regulation of time',
            'medieval_properties': 'Alternation with night due to celestial motions',
        },
    }

    def extract(self, verse: str) -> Dict[str, Any]:
        """
        Extract celestial references from a verse using Al-Farghani framework.

        Parameters
        ----------
        verse : str
            Quranic verse text (Arabic)

        Returns
        -------
        Dict[str, Any]
            Extraction result with celestial bodies, Islamic source attribution, disclaimers.
        """
        # Remove diacritical marks for matching
        stripped_verse = self._remove_diacritics(verse)

        # Find all celestial bodies in the verse
        found_bodies = []
        for arabic_body, body_info in self.CELESTIAL_BODIES.items():
            if arabic_body in verse or arabic_body in stripped_verse:
                found_bodies.append({
                    'body_name_english': body_info['body_name_english'],
                    'body_name_arabic': body_info['body_name_arabic'],
                    'al_farghani_reference': body_info['al_farghani_reference'],
                    'quranic_verses': body_info['quranic_verses'],
                    'islamic_property': body_info['islamic_property'],
                    'medieval_properties': body_info['medieval_properties'],
                })

        return {
            'verse': verse,
            'celestial_bodies': found_bodies,
            'body_count': len(found_bodies),
            'islamic_source_reference': self.ISLAMIC_SOURCES['primary'],
            'secondary_sources': self.ISLAMIC_SOURCES['secondary'],
            'modern_science_note': (
                'This extraction uses Al-Farghani\'s 9th-century Islamic astronomical framework. '
                'It presents classical Islamic understanding of celestial mechanics as understood by medieval scholars. '
                'The geocentric cosmology with celestial spheres (aflak) is preserved as documented. '
                'Modern astronomy (heliocentrism, light-years, spectral classes) is NOT used or claimed. '
                'This is not an attempt to validate modern astronomy from Quranic text.'
            ),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
        }

    @staticmethod
    def _remove_diacritics(text: str) -> str:
        """Remove Arabic diacritical marks from text."""
        return re.sub(r'[\u064b-\u065f]', '', text)
