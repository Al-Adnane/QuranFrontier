"""
Qiraat Sciences - Canonical Recitations

Computational models for the canonical Qiraat (recitations) of the Quran.

Only the modules that exist are exported here. Two names the class docstring
previously promised -- ``SevenQiraatModels`` and ``RecitationAnalyzer`` -- were
never implemented (no such files in the repo or its git history), so importing
the package raised ModuleNotFoundError. The public surface below matches the
three modules that do exist.
"""

from .qiraat_detector import QiraatDetector
from .qiraat_detector_ar import كاشف_القراءات as QiraatDetectorAr
from .tajweed_engine import TajweedEngine

__all__ = [
    'QiraatDetector',
    'QiraatDetectorAr',
    'TajweedEngine',
]

__version__ = '1.0.0'
__author__ = 'QuranFrontier Team'
