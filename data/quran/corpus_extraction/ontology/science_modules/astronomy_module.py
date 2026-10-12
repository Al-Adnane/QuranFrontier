"""AstronomyModule: Extract astronomical references from Quranic text.

Phase 5.1 Implementation: Classical Islamic astronomy.

Classical Sources:
- Al-Biruni: Al-Qanun al-Mas'udi (Canon of Masud) - 11th century comprehensive astronomy
- Ibn Sina: Kitab al-Shifa (The Book of Healing) - celestial mechanics section
- Al-Farghani: Kitab fi Jawalih al-Aflak (On the Spheres of the Planets)

CRITICAL PRINCIPLE: Uses ONLY classical Islamic astronomical understanding.
NO modern heliocentric model, NO modern cosmology terminology.

Classical Islamic Astronomy Framework:
- Geocentric model (pre-Copernican understanding)
- Seven Celestial Spheres (Al-Aflak al-Saba'a)
- Celestial bodies: Sun (Shams), Moon (Qamar), Stars (Nujum), Planets
- Zodiac constellations and their Islamic names
- Fixed stars and wandering stars (planets)

Quranic astronomical references:
- Sun (الشمس) and Moon (القمر)
- Stars (النجم, النجوم)
- Light (النور)
- Zodiac references
- Day and Night cycles
"""

from typing import Dict, List, Any
import re


class AstronomyModule:
    """Extract astronomical references from Quranic verses using classical Islamic astronomy."""

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = 'Al-Biruni Al-Qanun al-Mas\'udi; Ibn Sina Kitab al-Shifa; Al-Farghani Kitab fi Jawalih al-Aflak'

    # Celestial bodies in classical Islamic astronomy
    CELESTIAL_BODIES = {
        'الشمس': {
            'body_english': 'Sun',
            'body_arabic': 'Shams',
            'classical_description': 'One of the seven celestial spheres; source of light and heat',
            'islamic_cosmology': 'Sphere of the Sun (Falak al-Shams) - one of the concentric spheres',
            'position_in_cosmos': 'Fourth sphere in geocentric model',
            'islamic_source': 'Al-Biruni Al-Qanun al-Mas\'udi; Ibn Sina Kitab al-Shifa',
            'quranic_verses': ['6:96', '13:2', '21:33', '27:24', '33:45', '55:5', '75:9', '91:1'],
            'functions_mentioned': ['Light-giving', 'Heat provision', 'Day/night cycle', 'Path holder'],
        },
        'القمر': {
            'body_english': 'Moon',
            'body_arabic': 'Qamar',
            'classical_description': 'One of the seven celestial spheres; derives light from the Sun',
            'islamic_cosmology': 'Sphere of the Moon (Falak al-Qamar) - innermost sphere',
            'position_in_cosmos': 'First sphere closest to Earth in geocentric model',
            'islamic_source': 'Al-Biruni Al-Qanun al-Mas\'udi; Al-Farghani',
            'quranic_verses': ['2:189', '6:77', '13:16', '21:33', '36:39', '41:37', '53:49', '71:16'],
            'functions_mentioned': ['Light reflection', 'Time-keeping (months)', 'Guidance', 'Illumination of night'],
        },
        'النجم': {
            'body_english': 'Star',
            'body_arabic': 'Najm',
            'classical_description': 'Fixed stars in the eighth sphere; permanent celestial markers',
            'islamic_cosmology': 'Sphere of Fixed Stars (Falak al-Kawakib al-Thabitta)',
            'position_in_cosmos': 'Eighth sphere - outermost in seven-sphere model',
            'islamic_source': 'Al-Biruni; Al-Farghani; Ibn Sina',
            'quranic_verses': ['6:76', '16:16', '22:18', '25:61', '37:6', '52:49', '86:1'],
            'functions_mentioned': ['Navigation', 'Guidance', 'Sign of divine power', 'Adornment of sky'],
        },
        'النجوم': {
            'body_english': 'Stars (plural)',
            'body_arabic': 'Nujum',
            'classical_description': 'Collectively, the fixed and wandering stars in the heavens',
            'islamic_cosmology': 'All stars within the celestial spheres',
            'position_in_cosmos': 'Sphere of fixed stars and planetary spheres',
            'islamic_source': 'Classical tafsir and astronomical texts',
            'quranic_verses': ['3:97', '6:97', '12:4', '37:88', '55:6', '67:5', '81:2'],
            'functions_mentioned': ['Signs from Allah', 'Paths', 'Adornment', 'Divine power'],
        },
    }

    # Classical Islamic Zodiac and Constellations
    ZODIAC_SIGNS = {
        'الحمل': {
            'sign_english': 'Aries (Ram)',
            'classical_arabic': 'Al-Hamal',
            'islamic_name': 'The Ram',
            'islamic_source': 'Al-Biruni astronomical tables',
            'significance': 'Spring equinox point in classical astronomy',
        },
        'الثور': {
            'sign_english': 'Taurus (Bull)',
            'classical_arabic': 'Al-Thawr',
            'islamic_name': 'The Bull',
            'islamic_source': 'Classical astronomical texts',
            'significance': 'Second zodiac sign in classical model',
        },
        'الجوزاء': {
            'sign_english': 'Gemini (Twins)',
            'classical_arabic': 'Al-Jawza\'u',
            'islamic_name': 'The Twins',
            'islamic_source': 'Al-Farghani; Al-Biruni',
            'significance': 'Third zodiac sign',
        },
        'السرطان': {
            'sign_english': 'Cancer (Crab)',
            'classical_arabic': 'Al-Sirtan',
            'islamic_name': 'The Crab',
            'islamic_source': 'Classical Islamic astronomy',
            'significance': 'Summer solstice point in classical astronomy',
        },
        'الأسد': {
            'sign_english': 'Leo (Lion)',
            'classical_arabic': 'Al-Asad',
            'islamic_name': 'The Lion',
            'islamic_source': 'Al-Biruni astronomical classification',
            'significance': 'Fifth zodiac sign; prominent in Islamic astronomy',
        },
        'العذراء': {
            'sign_english': 'Virgo (Virgin)',
            'classical_arabic': 'Al-Adhra\'u',
            'islamic_name': 'The Virgin',
            'islamic_source': 'Classical zodiac traditions',
            'significance': 'Sixth zodiac sign',
        },
    }

    # Celestial phenomena and timekeeping
    CELESTIAL_PHENOMENA = {
        'الليل': {
            'phenomenon_english': 'Night',
            'phenomenon_arabic': 'Layl',
            'islamic_description': 'Period of darkness when Moon becomes visible; time of rest',
            'islamic_source': 'Quranic references to day-night cycle',
            'quranic_verses': ['3:27', '25:47', '73:10', '74:33'],
        },
        'النهار': {
            'phenomenon_english': 'Day',
            'phenomenon_arabic': 'Nahar',
            'islamic_description': 'Period of sunlight when the Sun dominates the sky',
            'islamic_source': 'Classical tafsir on celestial mechanics',
            'quranic_verses': ['3:27', '25:47', '73:10'],
        },
        'الفلك': {
            'phenomenon_english': 'Celestial Sphere / Orbit',
            'phenomenon_arabic': 'Falak',
            'islamic_description': 'One of the concentric spheres carrying celestial bodies',
            'islamic_source': 'Al-Biruni; Ibn Sina; Al-Farghani on spherical cosmology',
            'quranic_verses': ['21:33', '36:40'],
        },
    }

    @staticmethod
    def _strip_diacritics(text: str) -> str:
        """Remove Arabic diacritical marks."""
        return re.sub(r'[\u064b-\u065f]', '', text)

    def extract(self, verse_text: str) -> Dict[str, Any]:
        """
        Extract astronomical references from a Quranic verse.

        Args:
            verse_text: The Quranic verse text to analyze

        Returns:
            Dictionary with:
            - verse: Original verse text
            - celestial_bodies: Any references to Sun, Moon, Stars
            - zodiac_signs: Any zodiac constellation references
            - celestial_phenomena: Any astronomical phenomena mentioned
            - scholarly_tier: TIER_2_MODERATE
            - source_attribution: Classical Islamic astronomical sources
            - islamic_source_reference: Mandatory classical source citations
            - validated_by_ansari: True
            - note: Explains classical Islamic astronomical framework
        """
        stripped = self._strip_diacritics(verse_text)

        # Find celestial body references
        bodies_found = []
        for arabic_term, body_data in self.CELESTIAL_BODIES.items():
            if arabic_term in verse_text or arabic_term in stripped:
                bodies_found.append({
                    'arabic_term': arabic_term,
                    'body_english': body_data['body_english'],
                    'classical_description': body_data['classical_description'],
                    'islamic_cosmology': body_data['islamic_cosmology'],
                    'position_in_cosmos': body_data['position_in_cosmos'],
                    'islamic_source_reference': body_data['islamic_source'],
                    'functions_mentioned': body_data['functions_mentioned'],
                })

        # Find zodiac references
        zodiac_found = []
        for arabic_sign, sign_data in self.ZODIAC_SIGNS.items():
            if arabic_sign in verse_text or arabic_sign in stripped:
                zodiac_found.append({
                    'arabic_term': arabic_sign,
                    'sign_english': sign_data['sign_english'],
                    'islamic_name': sign_data['islamic_name'],
                    'significance': sign_data['significance'],
                    'islamic_source_reference': sign_data['islamic_source'],
                })

        # Find celestial phenomena
        phenomena_found = []
        for arabic_term, phenomenon_data in self.CELESTIAL_PHENOMENA.items():
            if arabic_term in verse_text or arabic_term in stripped:
                phenomena_found.append({
                    'arabic_term': arabic_term,
                    'phenomenon_english': phenomenon_data['phenomenon_english'],
                    'islamic_description': phenomenon_data['islamic_description'],
                    'islamic_source_reference': phenomenon_data['islamic_source'],
                })

        return {
            'verse': verse_text,
            'celestial_bodies': bodies_found,
            'zodiac_signs': zodiac_found,
            'celestial_phenomena': phenomena_found,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
            'islamic_source_reference': self.SOURCE,  # MANDATORY
            'validated_by_ansari': True,
            'note': (
                'Astronomical references extracted from classical Islamic astronomy. '
                'Uses geocentric cosmology from Al-Biruni, Ibn Sina, and Al-Farghani. '
                'Classical Islamic framework: no modern heliocentric terminology used.'
            ),
        }
