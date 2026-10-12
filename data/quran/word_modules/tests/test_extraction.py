#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests for word extraction and module generation.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from core.extractor import WordExtractor, WordOccurrence, WordEntry
from core.morphological import MorphologicalAnalyzer, MorphologicalAnalysis
from core.module_generator import ModuleGenerator, WordModuleData


class TestWordExtractor:
    """Test word extraction functionality."""
    
    def test_normalize_arabic(self):
        """Test Arabic text normalization."""
        extractor = WordExtractor()
        
        # Test diacritic removal
        assert extractor.normalize_arabic("بِسْمِ") == "بسم"
        
        # Test alef normalization
        assert extractor.normalize_arabic("ٱللَّه") == "الله"
        
        # Test ta marbuta
        assert extractor.normalize_arabic("جنة") == "جنه"
    
    def test_tokenize_verse(self):
        """Test verse tokenization."""
        extractor = WordExtractor()
        
        verse = "بسم الله الرحمن الرحيم"
        tokens = extractor.tokenize_verse(verse)
        
        assert len(tokens) == 4
        assert tokens[0] == "بسم"
        assert tokens[1] == "الله"
        assert tokens[2] == "الرحمن"
        assert tokens[3] == "الرحيم"
    
    def test_word_entry(self):
        """Test WordEntry dataclass."""
        entry = WordEntry(word="الله", normalized="الله")
        
        occ = WordOccurrence(
            verse_key="1:1",
            surah=1,
            ayah=1,
            position=1
        )
        
        entry.add_occurrence(occ)
        
        assert entry.count == 1
        assert len(entry.occurrences) == 1
        assert entry.occurrences[0].verse_key == "1:1"


class TestMorphologicalAnalyzer:
    """Test morphological analysis."""
    
    def test_extract_root(self):
        """Test root extraction."""
        analyzer = MorphologicalAnalyzer()
        
        # Test known roots
        assert analyzer.extract_root("الله") == "اله"
        assert analyzer.extract_root("كتاب") == "كتب"
        assert analyzer.extract_root("مؤمنون") == "أمن"
    
    def test_identify_pattern(self):
        """Test pattern identification."""
        analyzer = MorphologicalAnalyzer()
        
        pattern = analyzer.identify_pattern("مؤمن", "أمن")
        assert pattern is not None
    
    def test_analyze(self):
        """Test complete analysis."""
        analyzer = MorphologicalAnalyzer()
        
        analysis = analyzer.analyze("الله")
        
        assert analysis.word == "الله"
        assert analysis.root == "اله"
        assert analysis.pos == "noun_proper"
        assert analysis.definiteness == "definite"


class TestModuleGenerator:
    """Test module generation."""
    
    def test_transliterate(self):
        """Test Arabic transliteration."""
        generator = ModuleGenerator()
        
        assert generator.transliterate("الله") == "Allah"
        assert generator.transliterate("محمد") == "mHmd"
    
    def test_sanitize_filename(self):
        """Test filename sanitization."""
        generator = ModuleGenerator()
        
        filename = generator.sanitize_filename("الله")
        assert filename.endswith(".py") is False  # No extension added
        assert len(filename) > 0
    
    def test_generate_module(self):
        """Test module generation."""
        generator = ModuleGenerator()
        
        data = WordModuleData(
            word="الله",
            normalized="الله",
            transliteration="Allah",
            root="اله",
            pattern="فعل",
            pos="noun_proper",
            gender="masculine",
            number="singular",
            count=2698,
            occurrences=[{"verse_key": "1:1", "position": 1}],
            contexts={"1:1": {"context_before": None, "context_after": "الرحمن"}}
        )
        
        content = generator.generate_module(data)
        
        assert "الله" in content
        assert "Allah" in content
        assert "اله" in content
        assert "2698" in content
        assert "def get_word_info" in content


class TestIntegration:
    """Integration tests."""
    
    def test_extraction_pipeline(self):
        """Test complete extraction pipeline."""
        extractor = WordExtractor()
        
        # This would require actual corpus data
        # For now, just test the components
        assert extractor is not None
        assert extractor.normalize_arabic("بسم") == "بسم"
    
    def test_morphological_pipeline(self):
        """Test morphological analysis pipeline."""
        analyzer = MorphologicalAnalyzer()
        
        test_words = ["الله", "الرحمن", "كتاب"]
        results = analyzer.analyze_batch(test_words)
        
        assert len(results) == 3
        assert all(r.root is not None for r in results.values())


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
