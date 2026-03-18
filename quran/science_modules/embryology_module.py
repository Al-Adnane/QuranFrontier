"""
Embryology Module: Ibn Sina Framework (TIER_2_MODERATE)

Source: Ibn Sina Qanun fi al-Tibb (Canon of Medicine), Book 3
        + Classical Tafsir (Ibn Kathir on Surah 23:14)

This module extracts the five developmental stages mentioned in Surah 23:14
using ONLY Ibn Sina's medieval Islamic medical framework and classical tafsir.

ISLAMIC SOURCES ONLY: No modern embryology (zygote, blastocyst, gastrulation, etc).
Classical Islamic framework preserves medieval understanding of human development.

Stages (from 23:14):
1. Nutfah (نطفة) - Small drop; mingled fluid (Ibn Sina: mizaj al-mani)
2. Alaqa (علقة) - Something that clings; clot of blood (Ibn Sina: stage of adherence)
3. Mudgha (مضغة) - Chewed flesh; mouthful-sized (Ibn Sina: stage of formation)
4. Izam (عظام) - Bones; skeletal formation (Ibn Sina: hardening stage)
5. Lahm (لحم) - Flesh; clothing of bones (Ibn Sina: final development)
"""

from typing import Dict, List, Any
import re


class EmbryologyModule:
    """Extract embryological stages using Ibn Sina's medieval Islamic framework."""

    SCHOLARLY_TIER = 'TIER_2_MODERATE'

    ISLAMIC_SOURCES = {
        'primary': 'Ibn Sina Qanun fi al-Tibb (Canon of Medicine), Book 3 - Human Generation',
        'secondary': 'Classical Tafsir: Ibn Kathir on Surah 23:14, al-Tabari, al-Zamakhshari',
    }

    MANDATORY_DISCLAIMER = (
        "ISLAMIC SOURCES ONLY: This module uses Ibn Sina's medieval Islamic medical framework. "
        "It presents classical Islamic understanding of human development as understood in the 10th-11th centuries. "
        "This is NOT a claim that the Quran describes modern embryology. "
        "The Quran is not a science textbook. Mapping these classical stages to modern embryological stages "
        "is a speculative modern exercise explicitly rejected by many classical scholars. "
        "Use Ibn Sina's framework only for understanding medieval Islamic medicine."
    )

    # Five stages from Surah 23:14, explained using Ibn Sina
    STAGES = {
        'نطفة': {
            'stage_number': 1,
            'stage_english': 'Nutfah',
            'classical_meaning': 'Small drop of mingled fluid (Ibn Sina: mizaj al-mani - mixture of male and female seeds)',
            'ibn_sina_reference': 'Qanun, Book 3: The generation begins with mingling of seeds',
            'quranic_verses': ['22:5', '23:13', '35:11', '36:77', '75:37', '76:2', '80:19'],
            'duration_ibn_sina': 'First 40 days (according to Islamic tradition)',
        },
        'علقة': {
            'stage_number': 2,
            'stage_english': 'Alaqa',
            'classical_meaning': 'Something that clings; leech-like; clot of blood (Ibn Sina: stage of adhesion and darkening)',
            'ibn_sina_reference': 'Qanun, Book 3: The seeds adhere and darken into blood-like mass',
            'quranic_verses': ['22:5', '23:14', '40:67', '75:38', '96:2'],
            'duration_ibn_sina': 'Second 40 days (days 41-80)',
        },
        'مضغة': {
            'stage_number': 3,
            'stage_english': 'Mudgha',
            'classical_meaning': 'Chewed piece of flesh; size of a mouthful (Ibn Sina: stage of differentiation)',
            'ibn_sina_reference': 'Qanun, Book 3: The mass becomes differentiated and flesh-like, size of mouthful',
            'quranic_verses': ['22:5', '23:14'],
            'duration_ibn_sina': 'Third 40 days (days 81-120)',
        },
        'عظام': {
            'stage_number': 4,
            'stage_english': 'Izam',
            'classical_meaning': 'Bones; skeletal frame; hardening (Ibn Sina: stage of bone formation and hardening)',
            'ibn_sina_reference': 'Qanun, Book 3: The form becomes hardened; bones form from the essence',
            'quranic_verses': ['23:14'],
            'duration_ibn_sina': 'Beginning of second trimester (days 121+)',
        },
        'لحم': {
            'stage_number': 5,
            'stage_english': 'Lahm',
            'classical_meaning': 'Flesh; meat; clothing of bones (Ibn Sina: final completion with muscle and soft tissue)',
            'ibn_sina_reference': 'Qanun, Book 3: The bones are clothed with flesh, completing the form',
            'quranic_verses': ['23:14'],
            'duration_ibn_sina': 'Second and third trimesters',
        },
    }

    def extract(self, verse: str) -> Dict[str, Any]:
        """
        Extract embryological stages from a verse using Ibn Sina framework.

        Parameters
        ----------
        verse : str
            Quranic verse text (Arabic)

        Returns
        -------
        Dict[str, Any]
            Extraction result with stages, Islamic source attribution, and disclaimers.
        """
        # Remove diacritical marks for matching
        stripped_verse = self._remove_diacritics(verse)

        # Find all stages in the verse
        found_stages = []
        for arabic_term, stage_info in self.STAGES.items():
            if arabic_term in verse or arabic_term in stripped_verse:
                found_stages.append({
                    'stage_number': stage_info['stage_number'],
                    'stage_arabic': arabic_term,
                    'stage_english': stage_info['stage_english'],
                    'classical_meaning': stage_info['classical_meaning'],
                    'ibn_sina_reference': stage_info['ibn_sina_reference'],
                    'quranic_verses': stage_info['quranic_verses'],
                    'duration_ibn_sina': stage_info['duration_ibn_sina'],
                })

        # Sort by stage number
        found_stages.sort(key=lambda x: x['stage_number'])

        return {
            'verse': verse,
            'stages': found_stages,
            'stage_count': len(found_stages),
            'islamic_source_reference': self.ISLAMIC_SOURCES['primary'],
            'secondary_sources': self.ISLAMIC_SOURCES['secondary'],
            'modern_science_note': (
                'This extraction uses Ibn Sina\'s medieval Islamic medical framework from the Qanun. '
                'It does NOT claim the Quran describes modern embryology. The classical Islamic framework '
                'is preserved as understood by Ibn Sina (10th-11th century). '
                'Modern embryology (zygote, blastocyst, gastrulation) is NOT mentioned here.'
            ),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
        }

    @staticmethod
    def _remove_diacritics(text: str) -> str:
        """Remove Arabic diacritical marks (tashkeel) from text."""
        # Arabic diacritical mark range: U+064B to U+065F
        return re.sub(r'[\u064b-\u065f]', '', text)
