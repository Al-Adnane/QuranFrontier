#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Word Extractor - Extract individual words from Quranic verses.

This module handles:
- Loading Quran corpus
- Arabic text tokenization
- Word normalization
- Deduplication
- Occurrence tracking
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict
from dataclasses import dataclass, field
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class WordOccurrence:
    """Single occurrence of a word in a verse."""
    verse_key: str  # Format: "surah:ayah"
    surah: int
    ayah: int
    position: int  # Word position in verse (0-indexed)
    context_before: Optional[str] = None
    context_after: Optional[str] = None
    full_verse: str = ""


@dataclass
class WordEntry:
    """Complete information about a unique word."""
    word: str
    normalized: str
    occurrences: List[WordOccurrence] = field(default_factory=list)
    count: int = 0
    
    def add_occurrence(self, occurrence: WordOccurrence):
        """Add an occurrence to this word."""
        self.occurrences.append(occurrence)
        self.count = len(self.occurrences)


class WordExtractor:
    """
    Extract and catalog all words from the Quran.
    
    Expected output:
    - ~77,430 total word occurrences
    - ~15,000 unique words
    - Full morphological and contextual data
    """
    
    # Arabic stop words (particles, pronouns, etc.)
    STOP_WORDS = {
        'في', 'من', 'إلى', 'على', 'عن', 'مع', 'هذا', 'هذه', 'ذلك',
        'التي', 'الذي', 'الذين', 'هم', 'هن', 'هو', 'هي', 'أنت', 'أنا',
        'نحن', 'ما', 'لا', 'لم', 'لن', 'قد', 'كان', 'يكون', 'أن',
        'إن', 'إذا', 'عند', 'بعد', 'قبل', 'كل', 'بعض', 'أي', 'أو',
        'ثم', 'و', 'ف', 'ل', 'ب', 'ك', 'ال', 'أ', 'س', 'ت', 'ي',
        'ن', 'هـ', 'وا', 'وا', 'ون', 'ين', 'ان', 'ات', 'ة'
    }
    
    def __init__(self, corpus_path: Optional[str] = None):
        """
        Initialize the word extractor.
        
        Args:
            corpus_path: Path to Quran corpus JSON file
        """
        self.corpus_path = corpus_path or self._find_corpus()
        self.words: Dict[str, WordEntry] = {}
        self.verse_count = 0
        self.total_word_count = 0
        self.unique_word_count = 0
        
    def _find_corpus(self) -> str:
        """Find the Quran corpus file."""
        possible_paths = [
            str(Path(__file__).resolve().parents[3]) + '/corpus/normalized_quran_searchable.json',
            str(Path(__file__).resolve().parents[3]) + '/quran/normalized_quran.json',
            "corpus/normalized_quran_searchable.json",
        ]
        for path in possible_paths:
            if Path(path).exists():
                return path
        raise FileNotFoundError("Quran corpus not found")
    
    def load_corpus(self) -> List[Dict]:
        """Load Quran corpus from JSON."""
        logger.info(f"Loading corpus from {self.corpus_path}")
        with open(self.corpus_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        verses = data.get('verses', [])
        self.verse_count = len(verses)
        logger.info(f"Loaded {self.verse_count} verses")
        return verses
    
    def normalize_arabic(self, text: str) -> str:
        """
        Normalize Arabic text for consistent processing.
        
        Removes:
        - Diacritics (tashkeel)
        - Special characters
        - Normalizes alef variants
        """
        if not text:
            return ""
        
        # Remove diacritics
        diacritics = re.compile(r'[\u064B-\u065F\u0670\u0640]')
        text = diacritics.sub('', text)
        
        # Normalize alef variants
        text = re.sub(r'[\u0622\u0623\u0625]', '\u0627', text)
        
        # Normalize ta marbuta
        text = re.sub(r'\u0629$', '\u0647', text)
        
        # Remove non-Arabic characters except spaces
        text = re.sub(r'[^\u0600-\u06FF\s]', '', text)
        
        return text.strip()
    
    def tokenize_verse(self, verse_text: str) -> List[str]:
        """
        Tokenize Arabic verse into individual words.
        
        Args:
            verse_text: Arabic verse text
            
        Returns:
            List of word tokens
        """
        if not verse_text:
            return []
        
        # Normalize
        normalized = self.normalize_arabic(verse_text)
        
        # Split on whitespace
        tokens = normalized.split()
        
        # Filter empty tokens
        tokens = [t for t in tokens if t.strip()]
        
        return tokens
    
    def extract_words(self, verses: List[Dict]) -> Dict[str, WordEntry]:
        """
        Extract all words from verses.
        
        Args:
            verses: List of verse dictionaries
            
        Returns:
            Dictionary mapping normalized words to WordEntry objects
        """
        logger.info("Extracting words from verses...")
        
        for verse in verses:
            verse_key = verse.get('verse_id', f"{verse.get('surah_number')}:{verse.get('ayah_number')}")
            surah = verse.get('surah_number', 0)
            ayah = verse.get('ayah_number', 0)
            
            # Get Arabic text - try different field names
            text_ar = verse.get('text_ar_searchable') or verse.get('text_ar') or verse.get('arabic_text', '')
            
            # Skip placeholder verses (like "1:1", "1:2" etc.)
            if re.match(r'^\d+:\d+$', text_ar.strip()):
                # Try to get actual text from other sources
                text_ar = verse.get('text_ar', '')
            
            if not text_ar or re.match(r'^\d+:\d+$', text_ar.strip()):
                continue
            
            # Tokenize
            tokens = self.tokenize_verse(text_ar)
            
            for pos, token in enumerate(tokens):
                normalized = self.normalize_arabic(token)
                
                if not normalized:
                    continue
                
                # Create context
                context_before = tokens[pos-1] if pos > 0 else None
                context_after = tokens[pos+1] if pos < len(tokens)-1 else None
                
                occurrence = WordOccurrence(
                    verse_key=verse_key,
                    surah=surah,
                    ayah=ayah,
                    position=pos,
                    context_before=context_before,
                    context_after=context_after,
                    full_verse=text_ar
                )
                
                # Add to word entry
                if normalized not in self.words:
                    self.words[normalized] = WordEntry(
                        word=token,
                        normalized=normalized
                    )
                
                self.words[normalized].add_occurrence(occurrence)
                self.total_word_count += 1
        
        self.unique_word_count = len(self.words)
        logger.info(f"Extracted {self.total_word_count} word occurrences")
        logger.info(f"Found {self.unique_word_count} unique words")
        
        return self.words
    
    def get_word_statistics(self) -> Dict:
        """Get statistics about extracted words."""
        if not self.words:
            return {}
        
        # Sort by frequency
        sorted_words = sorted(
            self.words.items(),
            key=lambda x: x[1].count,
            reverse=True
        )
        
        # Most frequent words
        top_words = [
            {"word": w, "count": entry.count}
            for w, entry in sorted_words[:20]
        ]
        
        # Words by frequency distribution
        freq_dist = defaultdict(int)
        for word, entry in self.words.items():
            freq_dist[entry.count] += 1
        
        return {
            "total_occurrences": self.total_word_count,
            "unique_words": self.unique_word_count,
            "verses_processed": self.verse_count,
            "avg_words_per_verse": round(self.total_word_count / max(self.verse_count, 1), 2),
            "top_20_words": top_words,
            "frequency_distribution": dict(freq_dist)
        }
    
    def export_to_json(self, output_path: str):
        """Export word data to JSON."""
        logger.info(f"Exporting to {output_path}")
        
        export_data = {}
        for word, entry in self.words.items():
            export_data[word] = {
                "word": entry.word,
                "normalized": entry.normalized,
                "count": entry.count,
                "occurrences": [
                    {
                        "verse_key": occ.verse_key,
                        "surah": occ.surah,
                        "ayah": occ.ayah,
                        "position": occ.position,
                        "context_before": occ.context_before,
                        "context_after": occ.context_after
                    }
                    for occ in entry.occurrences
                ]
            }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Exported {len(export_data)} words to {output_path}")
    
    def run_extraction(self, output_path: Optional[str] = None) -> Dict[str, WordEntry]:
        """
        Run complete word extraction pipeline.
        
        Args:
            output_path: Optional path to export JSON
            
        Returns:
            Dictionary of word entries
        """
        # Load corpus
        verses = self.load_corpus()
        
        # Extract words
        self.extract_words(verses)
        
        # Get statistics
        stats = self.get_word_statistics()
        logger.info(f"Statistics: {json.dumps(stats, indent=2, ensure_ascii=False)}")
        
        # Export if path provided
        if output_path:
            self.export_to_json(output_path)
        
        return self.words


def main():
    """CLI entry point."""
    extractor = WordExtractor()
    words = extractor.run_extraction(
        output_path=str(Path(__file__).resolve().parents[3]) + '/quran/word_modules/data/extracted_words.json'
    )
    
    # Print top 20 words
    print("\n" + "="*60)
    print("TOP 20 MOST FREQUENT WORDS")
    print("="*60)
    
    sorted_words = sorted(
        words.items(),
        key=lambda x: x[1].count,
        reverse=True
    )
    
    for i, (word, entry) in enumerate(sorted_words[:20], 1):
        print(f"{i:2d}. {word:15s} - {entry.count:4d} occurrences")
    
    print("="*60)
    print(f"Total: {len(words)} unique words from {extractor.total_word_count} occurrences")


if __name__ == "__main__":
    main()
