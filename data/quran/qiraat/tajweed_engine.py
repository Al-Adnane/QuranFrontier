#!/usr/bin/env python3
"""
Tajweed Rule Engine

Implements computational rules for Tajweed (proper Quranic recitation).
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class TajweedRule(Enum):
    """Tajweed rules"""
    NUN_SAKINAH = "Nun Sakinah"
    MEEM_SAKINAH = "Meem Sakinah"
    QALQALAH = "Qalqalah"
    MAD = "Madd (Elongation)"
    IDGHAM = "Idgham (Merging)"
    IZHAR = "Izhhar (Clarity)"
    IQLAB = "Iqlab (Conversion)"
    IKHFA = "Ikhfa (Concealment)"
    GHUNNAH = "Ghunna (Nasal Sound)"
    MADD = "Madd (Elongation)"


@dataclass
class TajweedApplication:
    """Represents application of a Tajweed rule"""
    rule: TajweedRule
    position: int
    length: int
    description: str
    pronunciation_guide: str


class TajweedEngine:
    """
    Computational Tajweed rule engine
    
    Applies Tajweed rules to Quranic Arabic text
    for proper recitation guidance.
    """
    
    def __init__(self):
        # Arabic letters
        self.nun_sakinah = 'نْ'
        self.meem_sakinah = 'مْ'
        self.qalqalah_letters = ['ق', 'ط', 'ب', 'ج', 'د']
        
        # Idgham letters (letters that cause merging)
        self.idgham_letters = ['ي', 'ن', 'م', 'و']
        self.idgham_with_ghunna = ['ي', 'ن', 'م', 'و']
        self.idgham_without_ghunna = ['ل', 'ر']
        
        # Izhhar letters (letters that cause clarity)
        self.izhhar_letters = ['ء', 'ه', 'ع', 'ح', 'غ', 'خ']
        
        # Iqlab letter
        self.iqlab_letter = 'ب'
        
        # Ikhfa letters
        self.ikhfa_letters = [
            'ت', 'ث', 'ج', 'د', 'ذ', 'ز', 'س', 'ش', 
            'ص', 'ض', 'ظ', 'ظ', 'غ', 'ف', 'ق', 'ك'
        ]
    
    def analyze_text(self, text: str) -> List[TajweedApplication]:
        """
        Analyze text for Tajweed rules
        
        Args:
            text: Arabic text to analyze
        
        Returns:
            List of TajweedApplication objects
        """
        applications = []
        
        # Apply Nun Sakinah rules
        applications.extend(self._apply_nun_sakinah_rules(text))
        
        # Apply Meem Sakinah rules
        applications.extend(self._apply_meem_sakinah_rules(text))
        
        # Apply Qalqalah rules
        applications.extend(self._apply_qalqalah_rules(text))
        
        # Apply Madd rules
        applications.extend(self._apply_madd_rules(text))
        
        return applications
    
    def _apply_nun_sakinah_rules(self, text: str) -> List[TajweedApplication]:
        """Apply Nun Sakinah rules"""
        applications = []
        
        # Find all nun sakinah occurrences
        pattern = r'نْ'
        for match in re.finditer(pattern, text):
            pos = match.start()
            
            # Check next letter
            if pos + 1 < len(text):
                next_letter = text[pos + 1]
                
                # Idgham
                if next_letter in self.idgham_letters:
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IDGHAM,
                        position=pos,
                        length=2,
                        description=f"Idgham: Nun sakinah merges with {next_letter}",
                        pronunciation_guide="Merge with ghunna" if next_letter in self.idgham_with_ghunna else "Merge without ghunna"
                    ))
                
                # Izhhar
                elif next_letter in self.izhhar_letters:
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IZHAR,
                        position=pos,
                        length=2,
                        description=f"Izhhar: Clear pronunciation before {next_letter}",
                        pronunciation_guide="Pronounce clearly"
                    ))
                
                # Iqlab
                elif next_letter == self.iqlab_letter:
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IQLAB,
                        position=pos,
                        length=2,
                        description="Iqlab: Nun changes to meem sound",
                        pronunciation_guide="Change to meem with ghunna"
                    ))
                
                # Ikhfa
                elif next_letter in self.ikhfa_letters:
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IKHFA,
                        position=pos,
                        length=2,
                        description=f"Ikhfa: Conceal nun before {next_letter}",
                        pronunciation_guide="Conceal with ghunna"
                    ))
        
        return applications
    
    def _apply_meem_sakinah_rules(self, text: str) -> List[TajweedApplication]:
        """Apply Meem Sakinah rules"""
        applications = []
        
        # Find all meem sakinah occurrences
        pattern = r'مْ'
        for match in re.finditer(pattern, text):
            pos = match.start()
            
            # Check next letter
            if pos + 1 < len(text):
                next_letter = text[pos + 1]
                
                # Idgham (only with meem)
                if next_letter == 'م':
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IDGHAM,
                        position=pos,
                        length=2,
                        description="Idgham: Meem sakinah merges with meem",
                        pronunciation_guide="Merge with ghunna"
                    ))
                
                # Ikhfa (with meem)
                elif next_letter == 'ب':
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IKHFA,
                        position=pos,
                        length=2,
                        description="Ikhfa: Conceal meem before ba",
                        pronunciation_guide="Conceal with ghunna"
                    ))
                
                # Izhhar (with all other letters)
                else:
                    applications.append(TajweedApplication(
                        rule=TajweedRule.IZHAR,
                        position=pos,
                        length=2,
                        description=f"Izhhar: Clear pronunciation of meem",
                        pronunciation_guide="Pronounce clearly"
                    ))
        
        return applications
    
    def _apply_qalqalah_rules(self, text: str) -> List[TajweedApplication]:
        """Apply Qalqalah rules"""
        applications = []
        
        # Find qalqalah letters with sukun
        for letter in self.qalqalah_letters:
            pattern = f'{letter}ْ'
            for match in re.finditer(pattern, text):
                applications.append(TajweedApplication(
                    rule=TajweedRule.QALQALAH,
                    position=match.start(),
                    length=2,
                    description=f"Qalqalah: Echo sound on {letter}",
                    pronunciation_guide="Add echo/vibration sound"
                ))
        
        return applications
    
    def _apply_madd_rules(self, text: str) -> List[TajweedApplication]:
        """Apply Madd (elongation) rules"""
        applications = []
        
        # Madd patterns (simplified)
        madd_patterns = [
            (r'آ', 'Madd Badal', 2),
            (r'اء', 'Madd Badal', 2),
            (r'اْ', 'Madd Laazim', 6),
        ]
        
        for pattern, rule_name, count in madd_patterns:
            for match in re.finditer(pattern, text):
                applications.append(TajweedApplication(
                    rule=TajweedRule.MADD,
                    position=match.start(),
                    length=len(match.group()),
                    description=f"{rule_name}: Elongate for {count} counts",
                    pronunciation_guide=f"Elongate for {count} harakat"
                ))
        
        return applications
    
    def generate_recitation_guide(self, text: str) -> str:
        """
        Generate recitation guide with Tajweed markings
        
        Args:
            text: Arabic text
        
        Returns:
            Formatted recitation guide
        """
        applications = self.analyze_text(text)
        
        guide = "Tajweed Recitation Guide\n"
        guide += "=" * 50 + "\n\n"
        guide += f"Text: {text}\n\n"
        guide += "Rules Applied:\n"
        
        for app in applications:
            guide += f"- Position {app.position}: {app.rule.value}\n"
            guide += f"  {app.description}\n"
            guide += f"  Guide: {app.pronunciation_guide}\n\n"
        
        return guide


# Example usage
if __name__ == '__main__':
    engine = TajweedEngine()
    
    # Example text with Tajweed rules
    text = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
    
    # Generate recitation guide
    guide = engine.generate_recitation_guide(text)
    print(guide)
