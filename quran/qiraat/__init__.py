"""
Qiraat Sciences - Seven Canonical Recitations

This module implements computational models for the seven canonical Qiraat
(recitations) of the Quran.
"""

from .qiraat_detector import QiraatDetector
from .seven_qiraat_models import SevenQiraatModels
from .tajweed_engine import TajweedEngine
from .recitation_analyzer import RecitationAnalyzer

__all__ = [
    'QiraatDetector',
    'SevenQiraatModels',
    'TajweedEngine',
    'RecitationAnalyzer'
]

__version__ = '1.0.0'
__author__ = 'QuranFrontier Team'
