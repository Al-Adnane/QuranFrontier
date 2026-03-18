"""
Ecology/Ethics Module: Ibn al-Qayyim Framework (TIER_2_MODERATE)

Source: Ibn al-Qayyim Al-Jawziyya Madarij al-Salikin (Ranks of the Divine Seekers, 14th century)
        Classical Islamic environmental ethics
        Quranic principles of stewardship and balance

This module extracts Quranic environmental and ethical principles using ONLY
classical Islamic ethics framework. No modern environmental science concepts.

Quranic Environmental Principles:
- Khalifah (خليفة) - Stewardship on Earth - 2:30
- Mizan (ميزان) - Balance/Justice - 55:7, 26:183
- Israf (إسراف) - Excess/Waste - 6:141, 7:31, 17:26
- Amanah (أمانة) - Trust/Responsibility - 2:285, 33:72
- Fasad (فساد) - Corruption/Spoilage - 2:11, 27:88

Ibn al-Qayyim's ethical framework preserves classical Islamic understanding
of humanity's role as stewards (khalifah) on Earth, with responsibility to
maintain balance (mizan) and avoid excess (israf).
"""

from typing import Dict, List, Any
import re


class EcologyModule:
    """Extract environmental ethics using Ibn al-Qayyim Islamic framework."""

    SCHOLARLY_TIER = 'TIER_2_MODERATE'

    ISLAMIC_SOURCES = {
        'primary': 'Ibn al-Qayyim Al-Jawziyya Madarij al-Salikin (Ranks of the Divine Seekers, 14th century)',
        'secondary': 'Classical Islamic jurisprudence (Fiqh); Tafsir references on environmental responsibility',
    }

    MANDATORY_DISCLAIMER = (
        "ISLAMIC SOURCES ONLY: This module uses Ibn al-Qayyim's 14th-century Islamic ethical framework. "
        "It presents classical Islamic understanding of environmental stewardship and responsibility as documented by medieval Islamic scholars. "
        "This is NOT a claim that the Quran describes modern environmental science or ecology. "
        "No modern concepts (ecosystem, biodiversity, carrying capacity, etc.) are used. "
        "The Islamic ethical framework of stewardship (khalifah), balance (mizan), and avoidance of excess (israf) is preserved. "
        "The Quran is not an environmental science textbook. Use Ibn al-Qayyim's framework for understanding Islamic ethics."
    )

    # Quranic environmental and ethical principles
    ETHICAL_PRINCIPLES = {
        'خليفة': {
            'principle_name_english': 'Stewardship',
            'principle_name_arabic': 'Khalifah',
            'ibn_al_qayyim_reference': 'Madarij: Khalifah (steward) entrusted with responsibility on Earth',
            'quranic_verses': ['2:30', '6:165', '10:14', '27:62', '35:39'],
            'islamic_meaning': 'Humanity as divine stewards (khalifah) on Earth with responsibility for creation',
            'ethical_framework': 'Stewardship implies care, protection, and wise management of entrusted resources',
        },
        'ميزان': {
            'principle_name_english': 'Balance/Justice',
            'principle_name_arabic': 'Mizan',
            'ibn_al_qayyim_reference': 'Madarij: Balance (mizan) in all matters, especially in use of resources',
            'quranic_verses': ['55:7', '26:183', '11:84', '7:85', '83:1-3'],
            'islamic_meaning': 'Divine justice and balance reflected in creation and in human conduct',
            'ethical_framework': 'Maintaining balance in consumption, production, and treatment of creation',
        },
        'إسراف': {
            'principle_name_english': 'Excess/Waste',
            'principle_name_arabic': 'Israf',
            'ibn_al_qayyim_reference': 'Madarij: Israf (excess) is forbidden; moderation is Islamic virtue',
            'quranic_verses': ['6:141', '7:31', '17:26', '25:67', '40:43'],
            'islamic_meaning': 'Prohibition of excess, waste, and extravagance; virtue of moderation',
            'ethical_framework': 'Avoiding waste in food, resources, and environmental use; responsible consumption',
        },
        'أمانة': {
            'principle_name_english': 'Trust/Responsibility',
            'principle_name_arabic': 'Amanah',
            'ibn_al_qayyim_reference': 'Madarij: Amanah (trust) is sacred responsibility toward creation',
            'quranic_verses': ['2:285', '33:72', '23:8'],
            'islamic_meaning': 'Divine trust placed in humanity; sacred responsibility for creation',
            'ethical_framework': 'Accountability to Allah for stewardship of Earth and its creatures',
        },
        'فساد': {
            'principle_name_english': 'Corruption/Spoilage',
            'principle_name_arabic': 'Fasad',
            'ibn_al_qayyim_reference': 'Madarij: Fasad (corruption) of Earth violates divine trust',
            'quranic_verses': ['2:11', '2:205', '27:88', '30:41', '40:41'],
            'islamic_meaning': 'Prohibition of corruption and spoilage of Earth; preservation of creation',
            'ethical_framework': 'Avoiding harm to environment, society, and natural systems',
        },
        'رزق': {
            'principle_name_english': 'Sustenance/Provision',
            'principle_name_arabic': 'Rizq',
            'ibn_al_qayyim_reference': 'Madarij: Rizq is divine provision; gratitude requires wise use',
            'quranic_verses': ['2:3', '7:10', '15:19-20', '16:71', '29:60'],
            'islamic_meaning': 'Earth\'s provision is divine gift requiring gratitude and responsibility',
            'ethical_framework': 'Using resources wisely with gratitude; not wasting divine provision',
        },
        'عهد': {
            'principle_name_english': 'Covenant/Promise',
            'principle_name_arabic': 'Ahd',
            'ibn_al_qayyim_reference': 'Madarij: Covenant with Allah regarding trust and stewardship',
            'quranic_verses': ['2:286', '3:81', '7:172', '36:60'],
            'islamic_meaning': 'Covenant to fulfill responsibility as stewards on Earth',
            'ethical_framework': 'Fulfilling obligation to Allah by protecting His creation',
        },
    }

    def extract(self, verse: str) -> Dict[str, Any]:
        """
        Extract environmental/ethical principles from a verse using Ibn al-Qayyim framework.

        Parameters
        ----------
        verse : str
            Quranic verse text (Arabic)

        Returns
        -------
        Dict[str, Any]
            Extraction result with principles, Islamic source attribution, disclaimers.
        """
        # Remove diacritical marks for matching
        stripped_verse = self._remove_diacritics(verse)

        # Find all ethical principles in the verse
        found_principles = []
        for arabic_principle, principle_info in self.ETHICAL_PRINCIPLES.items():
            if arabic_principle in verse or arabic_principle in stripped_verse:
                found_principles.append({
                    'principle_name_english': principle_info['principle_name_english'],
                    'principle_name_arabic': principle_info['principle_name_arabic'],
                    'ibn_al_qayyim_reference': principle_info['ibn_al_qayyim_reference'],
                    'quranic_verses': principle_info['quranic_verses'],
                    'islamic_meaning': principle_info['islamic_meaning'],
                    'ethical_framework': principle_info['ethical_framework'],
                })

        return {
            'verse': verse,
            'ethical_principles': found_principles,
            'principle_count': len(found_principles),
            'islamic_source_reference': self.ISLAMIC_SOURCES['primary'],
            'secondary_sources': self.ISLAMIC_SOURCES['secondary'],
            'modern_science_note': (
                'This extraction uses Ibn al-Qayyim\'s classical Islamic ethical framework. '
                'It presents medieval Islamic understanding of environmental responsibility and stewardship. '
                'The concepts of khalifah (stewardship), mizan (balance), and israf (excess) are preserved as documented. '
                'Modern environmental science concepts (ecosystem, biodiversity, carrying capacity) are NOT used. '
                'This is not an attempt to validate modern environmental science from Quranic text.'
            ),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
        }

    @staticmethod
    def _remove_diacritics(text: str) -> str:
        """Remove Arabic diacritical marks from text."""
        return re.sub(r'[\u064b-\u065f]', '', text)
