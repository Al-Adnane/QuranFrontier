"""
Quranic Word Modules - Core Processing Engine

This package provides the core functionality for extracting, analyzing,
and modeling individual words from the Quran.
"""

from .extractor import WordExtractor, WordEntry, WordOccurrence
from .morphological import MorphologicalAnalyzer, MorphologicalAnalysis
from .module_generator import ModuleGenerator, WordModuleData

__all__ = [
    "WordExtractor",
    "WordEntry",
    "WordOccurrence",
    "MorphologicalAnalyzer",
    "MorphologicalAnalysis",
    "ModuleGenerator",
    "WordModuleData",
]
