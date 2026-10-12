#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Morphological Analyzer - Arabic word morphology analysis.

This module provides:
- Root extraction (الجذر)
- Pattern identification (الوزن)
- Part-of-speech tagging
- Morphological features (gender, number, case)
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MorphologicalAnalysis:
    """Complete morphological analysis of an Arabic word."""
    word: str
    root: Optional[str] = None
    pattern: Optional[str] = None
    pos: Optional[str] = None  # Part of speech
    gender: Optional[str] = None  # masculine/feminine
    number: Optional[str] = None  # singular/dual/plural
    case: Optional[str] = None  # nominative/accusative/genitive
    definiteness: Optional[str] = None  # definite/indefinite
    derivation: Optional[str] = None  # derived form
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "word": self.word,
            "root": self.root,
            "pattern": self.pattern,
            "pos": self.pos,
            "gender": self.gender,
            "number": self.number,
            "case": self.case,
            "definiteness": self.definiteness,
            "derivation": self.derivation
        }


class MorphologicalAnalyzer:
    """
    Arabic morphological analyzer for Quranic words.
    
    Uses pattern matching and root dictionaries to analyze
    Arabic word structure.
    """
    
    # Common Arabic patterns (awzan)
    PATTERNS = {
        'فعل': ['فعل', 'فعل', 'فعل', 'فعل', 'فعل', 'فعل'],
        'فاعل': ['فاعل', 'فاعل', 'فاعل'],
        'مفعول': ['مفعول', 'مفعول', 'مفعول'],
        'مفاعل': ['مفاعل', 'مفاعل'],
        'فعيل': ['فعيل', 'فعيل'],
        'فعول': ['فعول', 'فعول'],
        'فعال': ['فعال', 'فعال'],
        'تفعيل': ['تفعيل', 'تفعيل'],
        'تفاعل': ['تفاعل', 'تفاعل'],
        'انفعال': ['انفعال', 'انفعال'],
        'استفعال': ['استفعال', 'استفعال'],
        'مفتعل': ['مفتعل', 'مفتعل'],
        'مفعل': ['مفعل', 'مفعل'],
        'فعلان': ['فعلان', 'فعلان'],
    }
    
    # Common Quranic roots with meanings
    COMMON_ROOTS = {
        'اله': ['الله', 'إله', 'آلهة', 'تأله'],
        'رحم': ['رحمن', 'رحيم', 'رحمة', 'رحم', 'يرحم', 'ت رحم'],
        'كتب': ['كتاب', 'يكتب', 'كاتب', 'مكتوب'],
        'علم': ['علم', 'يعلم', 'عالم', 'عليم', 'تعليم'],
        'عمل': ['عمل', 'يعمل', 'عامل', 'أعمال'],
        'قول': ['قال', 'يقول', 'قول', 'مقال'],
        'سمع': ['سمع', 'يسمع', 'سميع', 'مسمع'],
        'بصر': ['بصر', 'يبصر', 'بصير', 'بصيرة'],
        'علو': ['علا', 'يعلو', 'علو', 'أعلى'],
        'حكم': ['حكم', 'يحكم', 'حكيم', 'حكمة'],
        'هدي': ['هدى', 'يهدي', 'هدي', 'مهتد'],
        'نصر': ['نصر', 'ينصر', 'نصير', 'نصرة'],
        'كفر': ['كفر', 'يكفر', 'كافر', 'كفار'],
        'أمن': ['آمن', 'يؤمن', 'مؤمن', 'إيمان'],
        'سلم': ['سلم', 'يسلم', 'مسلم', 'إسلام'],
        'رسل': ['رسل', 'يرسل', 'رسول', 'مرسل'],
        'نبي': ['نبي', 'نبوة', 'أنبياء'],
        'قرء': ['قرأ', 'يقرأ', 'قرآن', 'مقروء'],
        'صلا': ['صلاة', 'يصلي', 'مصلي'],
        'زكو': ['زكاة', 'يزكي', 'تزكية'],
        'صوم': ['صوم', 'يصوم', 'صائم'],
        'حجج': ['حج', 'يحج', 'حاج'],
        'جهل': ['جهل', 'جاهل', 'جاهلية'],
        'عدل': ['عدل', 'عدالة', 'عادل'],
        'ظلم': ['ظلم', 'ظالم', 'مظلوم'],
        'خير': ['خير', 'أخيار'],
        'شرر': ['شر', 'أشرار'],
        'حيا': ['حياة', 'حي', 'أحياء'],
        'موت': ['موت', 'ميت', 'أموات'],
        'يوم': ['يوم', 'أيام', 'يومي'],
        'ليل': ['ليل', 'ليالي', 'ليلة'],
        'شمس': ['شمس', 'شموس'],
        'قمر': ['قمر', 'أقمار'],
        'نور': ['نور', 'أنوار', 'منور'],
        'ظلم': ['ظلام', 'ظلمة'],
        'ربب': ['رب', 'ربوبية', 'ربانيون'],
        'ملك': ['ملك', 'ملكوت', 'مالك'],
        'قدر': ['قدر', 'قدرة', 'مقدور'],
        'خلق': ['خلق', 'مخلوق', 'خلاق'],
        'وجد': ['وجد', 'موجود', 'وجود'],
    }
    
    # Prefixes and suffixes
    PREFIXES = ['ال', 'لل', 'كال', 'بال', 'فال', 'وال', 'بال', 'أ', 'ت', 'ي', 'ن', 'س', 'ل', 'ب', 'ف', 'و']
    SUFFIXES = ['ون', 'ين', 'ان', 'ات', 'ة', 'ه', 'ها', 'هم', 'هن', 'ك', 'كم', 'كن', 'ي', 'نا']
    
    def __init__(self):
        """Initialize the analyzer."""
        self.root_cache: Dict[str, Optional[str]] = {}
        self.pattern_cache: Dict[str, Optional[str]] = {}
        
    def normalize(self, word: str) -> str:
        """Normalize Arabic word."""
        # Remove diacritics
        word = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', word)
        # Normalize alef
        word = re.sub(r'[\u0622\u0623\u0625]', '\u0627', word)
        return word.strip()
    
    def extract_root(self, word: str) -> Optional[str]:
        """
        Extract triliteral root from Arabic word.
        
        Args:
            word: Arabic word
            
        Returns:
            Triliteral root or None
        """
        word = self.normalize(word)
        
        # Check cache
        if word in self.root_cache:
            return self.root_cache[word]
        
        # Check common roots
        for root, derivatives in self.COMMON_ROOTS.items():
            if word in derivatives:
                self.root_cache[word] = root
                return root
        
        # Try pattern matching
        root = self._extract_root_heuristic(word)
        self.root_cache[word] = root
        return root
    
    def _extract_root_heuristic(self, word: str) -> Optional[str]:
        """Heuristic root extraction."""
        # Remove prefixes
        for prefix in sorted(self.PREFIXES, key=len, reverse=True):
            if word.startswith(prefix):
                word = word[len(prefix):]
                break
        
        # Remove suffixes
        for suffix in sorted(self.SUFFIXES, key=len, reverse=True):
            if word.endswith(suffix):
                word = word[:-len(suffix)]
                break
        
        # If word is 3 letters, it's likely the root
        if len(word) == 3:
            return word
        
        # For longer words, try to identify root letters
        # Remove weak letters (ا, و, ي) that might be pattern letters
        weak_letters = 'اوي'
        potential_root = ''.join([c for c in word if c not in weak_letters])
        
        if len(potential_root) == 3:
            return potential_root
        
        # If still not 3 letters, return None
        return None
    
    def identify_pattern(self, word: str, root: Optional[str] = None) -> Optional[str]:
        """
        Identify morphological pattern (wazan).
        
        Args:
            word: Arabic word
            root: Optional known root
            
        Returns:
            Pattern name or None
        """
        word = self.normalize(word)
        
        # Check cache
        if word in self.pattern_cache:
            return self.pattern_cache[word]
        
        if not root:
            root = self.extract_root(word)
        
        if not root or len(root) != 3:
            self.pattern_cache[word] = None
            return None
        
        # Try to match patterns
        f, a, l = root[0], root[1], root[2]
        
        for pattern_name, pattern_forms in self.PATTERNS.items():
            for pattern in pattern_forms:
                # Replace فعل with actual root
                expected = pattern.replace('ف', f).replace('ع', a).replace('ل', l)
                if expected in word or word in expected:
                    self.pattern_cache[word] = pattern_name
                    return pattern_name
        
        self.pattern_cache[word] = None
        return None
    
    def identify_pos(self, word: str, pattern: Optional[str] = None) -> str:
        """
        Identify part of speech.
        
        Args:
            word: Arabic word
            pattern: Optional known pattern
            
        Returns:
            POS tag
        """
        word = self.normalize(word)
        
        # Check for definite article
        is_definite = word.startswith('ال')
        
        # Common noun patterns
        noun_patterns = ['مفعول', 'مفاعل', 'فعيل', 'فعول', 'فعال', 'فاعل']
        
        # Common verb patterns
        verb_patterns = ['يفعل', 'تفعل', 'نفعل', 'أفعل', 'افعل', 'فعل', 'فعل']
        
        if pattern:
            if pattern in noun_patterns:
                return 'noun'
            if pattern in ['فعل', 'تفعيل', 'تفاعل']:
                return 'verb'
        
        # Heuristic checks
        if word.startswith('م') and len(word) > 3:
            return 'noun'  # Likely participle
        
        if word.startswith(('ي', 'ت', 'ن', 'أ')) and len(word) > 3:
            return 'verb'  # Likely verb
        
        if is_definite:
            return 'noun'  # Definite words are usually nouns
        
        return 'unknown'
    
    def analyze(self, word: str) -> MorphologicalAnalysis:
        """
        Perform complete morphological analysis.
        
        Args:
            word: Arabic word
            
        Returns:
            MorphologicalAnalysis object
        """
        normalized = self.normalize(word)
        root = self.extract_root(normalized)
        pattern = self.identify_pattern(normalized, root)
        pos = self.identify_pos(normalized, pattern)
        
        # Determine definiteness
        definiteness = 'definite' if normalized.startswith('ال') else 'indefinite'
        
        # Determine gender (heuristic)
        gender = 'feminine' if normalized.endswith('ة') else 'masculine'
        
        # Determine number (heuristic)
        if normalized.endswith(('ون', 'ين')):
            number = 'plural'
        elif normalized.endswith(('ان', 'ين')):
            number = 'dual'
        else:
            number = 'singular'
        
        return MorphologicalAnalysis(
            word=word,
            root=root,
            pattern=pattern,
            pos=pos,
            gender=gender,
            number=number,
            definiteness=definiteness
        )
    
    def analyze_batch(self, words: List[str]) -> Dict[str, MorphologicalAnalysis]:
        """
        Analyze multiple words.
        
        Args:
            words: List of Arabic words
            
        Returns:
            Dictionary mapping words to analyses
        """
        results = {}
        for word in words:
            results[word] = self.analyze(word)
        return results
    
    def export_analysis(self, analyses: Dict[str, MorphologicalAnalysis], output_path: str):
        """Export analyses to JSON."""
        data = {word: analysis.to_dict() for word, analysis in analyses.items()}
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Exported {len(data)} analyses to {output_path}")


def main():
    """Test the analyzer."""
    analyzer = MorphologicalAnalyzer()
    
    test_words = [
        'الله', 'الرحمن', 'الرحيم', 'كتاب', 'مؤمنون',
        'يعلم', 'مخلوقات', 'استغفار', 'تعليم'
    ]
    
    print("="*70)
    print("MORPHOLOGICAL ANALYSIS TEST")
    print("="*70)
    
    for word in test_words:
        analysis = analyzer.analyze(word)
        print(f"\nWord: {analysis.word}")
        print(f"  Root: {analysis.root or 'Unknown'}")
        print(f"  Pattern: {analysis.pattern or 'Unknown'}")
        print(f"  POS: {analysis.pos}")
        print(f"  Gender: {analysis.gender}")
        print(f"  Number: {analysis.number}")
        print(f"  Definiteness: {analysis.definiteness}")
    
    print("="*70)


if __name__ == "__main__":
    main()
