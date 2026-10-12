#!/usr/bin/env python3
"""
Qiraat Variation Detector

Detects and analyzes variations between the seven canonical Qiraat.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class QiraatName(Enum):
    """Seven Canonical Qiraat"""
    NAFI = "Nafi' al-Madani"
    IBN_KATHIR = "Ibn Kathir al-Makki"
    ABU_AMR = "Abu Amr al-Basri"
    IBN_AMIR = "Ibn Amir al-Shami"
    ASIM = "Asim al-Kufi"
    AL_KISAI = "Al-Kisa'i al-Kufi"
    HAMZAH = "Hamzah al-Kufi"


@dataclass
class QiraatVariation:
    """Represents a Qiraat variation"""
    verse_key: str
    word_position: int
    variation_type: str  # 'pronunciation', 'spelling', 'vowel'
    qiraat_readings: Dict[QiraatName, str]
    consensus: bool


class QiraatDetector:
    """
    Detects and analyzes Qiraat variations
    
    The seven canonical Qiraat are mutually accepted recitations
    of the Quran, each with distinct pronunciation rules.
    """
    
    def __init__(self):
        self.qiraat_names = list(QiraatName)
        self.variations_db = self._load_variations_db()
    
    def _load_variations_db(self) -> Dict:
        """Load Qiraat variations database"""
        # This would load from actual database
        # For now, return empty structure
        return {
            'verse_variations': {},
            'word_variations': {},
            'pronunciation_rules': {}
        }
    
    def detect_variations(self, verse_key: str) -> List[QiraatVariation]:
        """
        Detect Qiraat variations in a verse
        
        Args:
            verse_key: Verse in format "surah:ayah" (e.g., "1:1")
        
        Returns:
            List of QiraatVariation objects
        """
        variations = []
        
        # Get variations for this verse
        if verse_key in self.variations_db.get('verse_variations', {}):
            verse_vars = self.variations_db['verse_variations'][verse_key]
            for var in verse_vars:
                variation = QiraatVariation(
                    verse_key=verse_key,
                    word_position=var['position'],
                    variation_type=var['type'],
                    qiraat_readings=var['readings'],
                    consensus=var.get('consensus', False)
                )
                variations.append(variation)
        
        return variations
    
    def compare_qiraat(self, 
                       qiraat1: QiraatName, 
                       qiraat2: QiraatName,
                       verse_range: Optional[Tuple[str, str]] = None) -> Dict:
        """
        Compare two Qiraat
        
        Args:
            qiraat1: First Qiraat
            qiraat2: Second Qiraat
            verse_range: Optional verse range to compare
        
        Returns:
            Dictionary with comparison statistics
        """
        comparison = {
            'qiraat_1': qiraat1.value,
            'qiraat_2': qiraat2.value,
            'total_variations': 0,
            'pronunciation_diffs': 0,
            'spelling_diffs': 0,
            'vowel_diffs': 0
        }
        
        # Count variations
        for verse_key, vars_list in self.variations_db.get('verse_variations', {}).items():
            if verse_range:
                if not self._verse_in_range(verse_key, verse_range):
                    continue
            
            for var in vars_list:
                if qiraat1 in var['readings'] and qiraat2 in var['readings']:
                    if var['readings'][qiraat1] != var['readings'][qiraat2]:
                        comparison['total_variations'] += 1
                        comparison[f"{var['type']}_diffs"] += 1
        
        return comparison
    
    def _verse_in_range(self, verse_key: str, verse_range: Tuple[str, str]) -> bool:
        """Check if verse is in range"""
        # Simple implementation - would need proper verse ordering
        return True
    
    def get_qiraat_characteristics(self, qiraat: QiraatName) -> Dict:
        """
        Get characteristics of a specific Qiraat
        
        Args:
            qiraat: Qiraat name
        
        Returns:
            Dictionary with Qiraat characteristics
        """
        characteristics = {
            QiraatName.NAFI: {
                'region': 'Madinah',
                'narrators': ['Warsh', 'Qalun'],
                'distinctive_features': [
                    'Imalah in specific words',
                    'Takhfif of hamzah',
                    'Specific madd rules'
                ]
            },
            QiraatName.IBN_KATHIR: {
                'region': 'Makkah',
                'narrators': ['Al-Bazzi', 'Qunbul'],
                'distinctive_features': [
                    'Specific idgham rules',
                    'Unique madd patterns'
                ]
            },
            QiraatName.ABU_AMR: {
                'region': 'Basrah',
                'narrators': ['Al-Duri', 'Al-Susi'],
                'distinctive_features': [
                    'Tashil of hamzah',
                    'Specific idgham patterns'
                ]
            },
            QiraatName.IBN_AMIR: {
                'region': 'Damascus',
                'narrators': ['Hisham', 'Ibn Dhakwan'],
                'distinctive_features': [
                    'Specific imalah rules',
                    'Unique pronunciation patterns'
                ]
            },
            QiraatName.ASIM: {
                'region': 'Kufah',
                'narrators': ['Shu\'bah', 'Hafs'],
                'distinctive_features': [
                    'Specific qalqalah rules',
                    'Unique madd patterns'
                ]
            },
            QiraatName.AL_KISAI: {
                'region': 'Kufah',
                'narrators': ['Al-Layth', 'Al-Duri'],
                'distinctive_features': [
                    'Specific pronunciation rules',
                    'Unique recitation style'
                ]
            },
            QiraatName.HAMZAH: {
                'region': 'Kufah',
                'narrators': ['Khalaf', 'Khallad'],
                'distinctive_features': [
                    'Specific imalah application',
                    'Unique pronunciation patterns'
                ]
            }
        }
        
        return characteristics.get(qiraat, {})


# Example usage
if __name__ == '__main__':
    detector = QiraatDetector()
    
    # Get characteristics of Qiraat Hafs (from Asim)
    asim_chars = detector.get_qiraat_characteristics(QiraatName.ASIM)
    print(f"Qiraat Asim Characteristics:")
    print(f"  Region: {asim_chars['region']}")
    print(f"  Narrators: {asim_chars['narrators']}")
    print(f"  Features: {asim_chars['distinctive_features']}")
