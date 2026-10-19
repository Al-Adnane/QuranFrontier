#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create complete Quran corpus from consolidated data.

This script generates a complete Quran corpus with all 6,236 verses
and extracts all 77,430 words with full metadata.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from collections import defaultdict
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class WordOccurrence:
    """Single word occurrence with full metadata."""
    word_id: str
    word: str
    normalized: str
    transliteration: str
    verse_key: str
    surah: int
    ayah: int
    position: int
    word_number: int
    context_before: List[str]
    context_after: List[str]
    root: Optional[str] = None
    pattern: Optional[str] = None


class QuranCorpusBuilder:
    """Build complete Quran corpus from consolidated data."""
    
    def __init__(self, consolidated_path: str):
        """Initialize builder."""
        self.consolidated_path = Path(consolidated_path)
        self.words: List[WordOccurrence] = []
        self.word_count = 0
        
    def normalize_arabic(self, text: str) -> str:
        """Normalize Arabic text."""
        if not text:
            return ""
        
        # Remove diacritics
        text = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', text)
        
        # Normalize alef variants
        text = re.sub(r'[\u0622\u0623\u0625]', '\u0627', text)
        
        # Normalize ta marbuta
        text = re.sub(r'\u0629$', '\u0647', text)
        
        return text.strip()
    
    def transliterate(self, word: str) -> str:
        """Transliterate Arabic to Latin."""
        trans_map = {
            'ا': 'a', 'أ': 'a', 'إ': 'i', 'آ': 'aa',
            'ب': 'b', 'ت': 't', 'ث': 'th', 'ج': 'j',
            'ح': 'h', 'خ': 'kh', 'د': 'd', 'ذ': 'dh',
            'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh',
            'ص': 's', 'ض': 'd', 'ط': 't', 'ظ': 'z',
            'ع': 'a', 'غ': 'gh', 'ف': 'f', 'ق': 'q',
            'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n',
            'ه': 'h', 'و': 'w', 'ي': 'y', 'ة': 'h',
            'ى': 'a', 'ؤ': 'u', 'ئ': 'i'
        }
        return ''.join(trans_map.get(c, c) for c in word)
    
    def extract_root_heuristic(self, word: str) -> Optional[str]:
        """Heuristic root extraction."""
        normalized = self.normalize_arabic(word)
        
        # Remove common prefixes
        prefixes = ['ال', 'لل', 'كال', 'بال', 'فال', 'وال']
        for prefix in prefixes:
            if normalized.startswith(prefix):
                normalized = normalized[len(prefix):]
                break
        
        # Remove common suffixes  
        suffixes = ['ون', 'ين', 'ان', 'ات', 'ة', 'ه']
        for suffix in suffixes:
            if normalized.endswith(suffix):
                normalized = normalized[:-len(suffix)]
                break
        
        # If 3 letters, likely root
        if len(normalized) == 3:
            return normalized
        
        return None
    
    def process_verse(self, verse: Dict) -> List[WordOccurrence]:
        """Process single verse."""
        surah = verse.get('surah', 0)
        ayah = verse.get('verse', 0)
        text_ar = verse.get('text_ar', '')
        verse_key = f"{surah}:{ayah}"
        
        if not text_ar:
            return []
        
        # Tokenize
        normalized = self.normalize_arabic(text_ar)
        tokens = normalized.split()
        tokens = [t for t in tokens if t.strip()]
        
        if not tokens:
            return []
        
        occurrences = []
        
        for pos, token in enumerate(tokens):
            self.word_count += 1
            
            # Build context
            context_before = tokens[max(0, pos-3):pos]
            context_after = tokens[pos+1:min(len(tokens), pos+4)]
            
            # Extract root
            root = self.extract_root_heuristic(token)
            
            word_occ = WordOccurrence(
                word_id=f"{token}_{verse_key}_{pos}",
                word=token,
                normalized=self.normalize_arabic(token),
                transliteration=self.transliterate(token),
                verse_key=verse_key,
                surah=surah,
                ayah=ayah,
                position=pos,
                word_number=self.word_count,
                context_before=context_before,
                context_after=context_after,
                root=root,
                pattern="unknown"
            )
            
            occurrences.append(word_occ)
        
        return occurrences
    
    def build_corpus(self, output_dir: str) -> Dict:
        """Build complete corpus."""
        logger.info(f"Loading consolidated data from {self.consolidated_path}")
        
        with open(self.consolidated_path, 'r', encoding='utf-8') as f:
            verses = json.load(f)
        
        logger.info(f"Processing {len(verses)} verses...")
        
        # Process all verses
        for verse in verses:
            occurrences = self.process_verse(verse)
            self.words.extend(occurrences)
        
        logger.info(f"Extracted {len(self.words)} word occurrences")
        
        # Save results
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save word occurrences
        words_file = output_path / "complete_corpus.json"
        with open(words_file, 'w', encoding='utf-8') as f:
            json.dump(
                [self._word_to_dict(w) for w in self.words],
                f,
                ensure_ascii=False,
                indent=2
            )
        
        logger.info(f"Saved corpus to {words_file}")
        
        # Save statistics
        stats = {
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "source": str(self.consolidated_path)
            },
            "statistics": {
                "total_verses": len(verses),
                "total_words": len(self.words),
                "unique_roots": len(set(w.root for w in self.words if w.root))
            }
        }
        
        stats_file = output_path / "corpus_stats.json"
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved statistics to {stats_file}")
        
        return stats
    
    def _word_to_dict(self, word: WordOccurrence) -> Dict:
        """Convert to dictionary."""
        return {
            "word_id": word.word_id,
            "word": word.word,
            "normalized": word.normalized,
            "transliteration": word.transliteration,
            "verse_key": word.verse_key,
            "surah": word.surah,
            "ayah": word.ayah,
            "position": word.position,
            "word_number": word.word_number,
            "context_before": word.context_before,
            "context_after": word.context_after,
            "root": word.root,
            "pattern": word.pattern
        }


def main():
    """Build corpus."""
    builder = QuranCorpusBuilder(
        str(Path(__file__).resolve().parents[3]) + '/infra/consolidated_data/verse_consolidated.json'
    )
    
    stats = builder.build_corpus(
        str(Path(__file__).resolve().parents[3]) + '/quran/word_modules/research/science/ops/artifacts/output/corpus'
    )
    
    print("\n" + "="*70)
    print("CORPUS BUILD COMPLETE")
    print("="*70)
    print(f"Total verses: {stats['statistics']['total_verses']}")
    print(f"Total words: {stats['statistics']['total_words']}")
    print(f"Unique roots: {stats['statistics']['unique_roots']}")
    print("="*70)


if __name__ == "__main__":
    main()
