# -*- coding: utf-8 -*-
"""
Quranic Word Modules - Individual modeling of all 77,430 Quran words.

This package provides:
- Word extraction from Quran corpus
- Morphological analysis
- Individual word modules (~15,000 unique)
- Relationship graphs
- Multi-agent processing
- REST API

Usage:
    from data.quran.word_modules import get_word, search_words
    
    # Get word module
    word = get_word("الله")
    print(word.WORD_DATA["occurrence_count"])  # 2698
    
    # Search by root
    words = search_words(root="رحم")
"""

from .core.extractor import WordExtractor, WordEntry, WordOccurrence
from .core.morphological import MorphologicalAnalyzer, MorphologicalAnalysis
from .core.module_generator import ModuleGenerator, WordModuleData

__version__ = "1.0.0"
__author__ = "QuranFrontier"

__all__ = [
    "WordExtractor",
    "WordEntry",
    "WordOccurrence",
    "MorphologicalAnalyzer",
    "MorphologicalAnalysis",
    "ModuleGenerator",
    "WordModuleData",
]

# Try to import from generated modules
try:
    from .modules import get_word, search_words, get_all_words, get_word_count
    __all__.extend(["get_word", "search_words", "get_all_words", "get_word_count"])
except ImportError:
    # Modules not yet generated
    pass
