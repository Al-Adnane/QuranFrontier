"""
Medicine Module: Al-Razi + Ibn Sina + al-Zahrawi Framework (TIER_2_MODERATE)

Source: Al-Razi Kitab al-Hawi fi al-Tibb (Comprehensive Medicine, 9th century)
        Ibn Sina Qanun fi al-Tibb (Canon of Medicine, 11th century)
        al-Zahrawi Al-Tasrif (Comprehensive Medical Handbook, 10th century)
        Classical Tafsir for medical references

This module extracts Quranic medical concepts using ONLY classical Islamic
medical framework. No modern pathophysiology, germ theory, or pharmacology.

Quranic Medical Concepts:
- Shifa (Healing/Cure) - 17:82, 26:80, etc.
- Asal (Honey) as medicine - 16:69
- Dawa (Medicine/Remedy) - classical Islamic pharmacology
- Mard (Disease/Illness) - classical classification
- Shifaa (Recovery) - healing process

Islamic framework preserves medieval Islamic medicine based on:
- Galenic theory of humors (al-akhlat)
- Herbal medicine (adwiya) from Ibn al-Baytar
- Surgical techniques from al-Zahrawi
- Preventive medicine (tibb al-wiqayah)
"""

from typing import Dict, List, Any
import re


class MedicineModule:
    """Extract Quranic medical concepts using Islamic medical framework."""

    SCHOLARLY_TIER = 'TIER_2_MODERATE'

    ISLAMIC_SOURCES = {
        'primary': 'Al-Razi Kitab al-Hawi + Ibn Sina Qanun fi al-Tibb + al-Zahrawi Al-Tasrif',
        'secondary': 'Classical Tafsir (Ibn Kathir, al-Tabari); Ibn al-Baytar Materia Medica',
    }

    MANDATORY_DISCLAIMER = (
        "ISLAMIC SOURCES ONLY: This module uses Al-Razi, Ibn Sina, and al-Zahrawi's medieval Islamic medical framework. "
        "It presents classical Islamic understanding of medicine and healing as documented by 9th-11th century physicians. "
        "This is NOT a claim that the Quran describes modern medicine or pathophysiology. "
        "The Galenic theory of humors and herbal medicine of medieval Islam are preserved as documented. "
        "Modern medicine (germ theory, antibiotics, immunology) is NOT used. "
        "The Quran is not a medical textbook. Use classical Islamic medical sources for understanding medieval medicine."
    )

    # Quranic medical concepts with Al-Razi/Ibn Sina framework
    MEDICAL_CONCEPTS = {
        'شفاء': {
            'concept_name_english': 'Healing/Cure',
            'concept_name_arabic': 'Shifa',
            'al_razi_reference': 'Kitab al-Hawi: Healing is restoration of balance (mizaj) of humors',
            'ibn_sina_reference': 'Qanun: Healing requires understanding the disease and its opposite cure',
            'quranic_verses': ['17:82', '26:80'],
            'islamic_property': 'Divine gift; mentioned with Quran as shifa (healing) and rahma (mercy)',
            'classical_framework': 'Restoration of humor balance (temperament) through diet, medicine, or bloodletting',
        },
        'مرض': {
            'concept_name_english': 'Disease/Illness',
            'concept_name_arabic': 'Mard',
            'al_razi_reference': 'Kitab al-Hawi: Disease is imbalance (ikhtilal) of temperament',
            'ibn_sina_reference': 'Qanun: Disease defined as deviation from natural health state',
            'quranic_verses': ['2:10', '5:52', '9:125', '22:53', '33:60', '47:29', '74:31'],
            'islamic_property': 'Spiritual diseases of the heart (qalb) mentioned alongside physical illness',
            'classical_framework': 'Four humors imbalance: blood, phlegm, yellow bile, black bile',
        },
        'دواء': {
            'concept_name_english': 'Medicine/Remedy',
            'concept_name_arabic': 'Dawa',
            'al_razi_reference': 'Kitab al-Hawi: Medicine works through opposite qualities (contraria contrariis)',
            'ibn_sina_reference': 'Qanun: Medicines have specific powers (quwa) suited to diseases',
            'quranic_verses': ['16:69', '26:80'],
            'islamic_property': 'Remedies from natural substances, especially plants and herbs',
            'classical_framework': 'Simple and compound medicines; plant-based pharmacology from Ibn al-Baytar',
        },
        'عسل': {
            'concept_name_english': 'Honey',
            'concept_name_arabic': 'Asal',
            'al_razi_reference': 'Kitab al-Hawi: Honey as universal medicine, beneficial for most conditions',
            'ibn_sina_reference': 'Qanun: Honey with shifa (healing) power, especially for cough and weakness',
            'quranic_verses': ['16:69'],
            'islamic_property': 'Honey from bees as medicine for mankind - explicitly mentioned in 16:69',
            'classical_framework': 'Honey combined with other substances for medical remedies',
        },
        'صحة': {
            'concept_name_english': 'Health',
            'concept_name_arabic': 'Sihha',
            'al_razi_reference': 'Kitab al-Hawi: Health is perfect balance of temperaments',
            'ibn_sina_reference': 'Qanun: Health as optimal function of body parts',
            'quranic_verses': ['80:3', '92:4'],
            'islamic_property': 'State of wellness and wholeness, gift from Allah',
            'classical_framework': 'Preventive medicine (tibb al-wiqayah) to maintain health',
        },
        'نبض': {
            'concept_name_english': 'Pulse',
            'concept_name_arabic': 'Nabz',
            'al_razi_reference': 'Kitab al-Hawi: Pulse diagnosis reveals humor imbalance and disease stage',
            'ibn_sina_reference': 'Qanun: Pulse examination essential diagnostic tool in medicine',
            'quranic_verses': [],
            'islamic_property': 'Key diagnostic method in classical Islamic medicine',
            'classical_framework': 'Pulse characteristics indicate disease type and treatment needed',
        },
        'دم': {
            'concept_name_english': 'Blood',
            'concept_name_arabic': 'Dam',
            'al_razi_reference': 'Kitab al-Hawi: Blood as primary humor, its quality affects health',
            'ibn_sina_reference': 'Qanun: Blood circulation and its role in nutrition and heat',
            'quranic_verses': ['2:49', '7:133', '16:4'],
            'islamic_property': 'Life essence in Islamic medical tradition',
            'classical_framework': 'Bloodletting (hijama) as treatment for humor imbalance',
        },
    }

    def extract(self, verse: str) -> Dict[str, Any]:
        """
        Extract medical concepts from a verse using Al-Razi/Ibn Sina framework.

        Parameters
        ----------
        verse : str
            Quranic verse text (Arabic)

        Returns
        -------
        Dict[str, Any]
            Extraction result with medical concepts, Islamic source attribution, disclaimers.
        """
        # Remove diacritical marks for matching
        stripped_verse = self._remove_diacritics(verse)

        # Find all medical concepts in the verse
        found_concepts = []
        for arabic_concept, concept_info in self.MEDICAL_CONCEPTS.items():
            if arabic_concept in verse or arabic_concept in stripped_verse:
                found_concepts.append({
                    'concept_name_english': concept_info['concept_name_english'],
                    'concept_name_arabic': concept_info['concept_name_arabic'],
                    'al_razi_reference': concept_info['al_razi_reference'],
                    'ibn_sina_reference': concept_info['ibn_sina_reference'],
                    'quranic_verses': concept_info['quranic_verses'],
                    'islamic_property': concept_info['islamic_property'],
                    'classical_framework': concept_info['classical_framework'],
                })

        return {
            'verse': verse,
            'medical_concepts': found_concepts,
            'concept_count': len(found_concepts),
            'islamic_source_reference': self.ISLAMIC_SOURCES['primary'],
            'secondary_sources': self.ISLAMIC_SOURCES['secondary'],
            'modern_science_note': (
                'This extraction uses Al-Razi, Ibn Sina, and al-Zahrawi\'s medieval Islamic medical framework. '
                'It presents classical Islamic medicine as understood by medieval physicians (9th-11th centuries). '
                'The Galenic theory of humors and herbal medicine framework are preserved as documented. '
                'Modern medicine (germ theory, antibiotics, immunology, molecular pathophysiology) is NOT used or claimed. '
                'This is not an attempt to validate modern medicine from Quranic text.'
            ),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
        }

    @staticmethod
    def _remove_diacritics(text: str) -> str:
        """Remove Arabic diacritical marks from text."""
        return re.sub(r'[\u064b-\u065f]', '', text)
