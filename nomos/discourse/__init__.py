"""
nomos.discourse - Discourse Layer (Tasks 19-23)

Provides claim extraction, multi-tafsir integration, discourse analysis,
argument mapping, and export utilities for the QuranFrontier nomos project.
"""

from .claim_extractor import ClaimExtractor
from .tafsir_integration import TafsirIntegrator
from .discourse_analyzer import DiscourseAnalyzer
from .argument_mapper import ArgumentMapper
from .discourse_exporter import DiscourseExporter

__all__ = [
    "ClaimExtractor",
    "TafsirIntegrator",
    "DiscourseAnalyzer",
    "ArgumentMapper",
    "DiscourseExporter",
]
