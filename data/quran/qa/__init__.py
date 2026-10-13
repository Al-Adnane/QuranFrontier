"""
QA Validation Gate - Phase 5.5 Implementation

Complete 3% sampling and 4-point verification of all extractions before merge.

Modules:
- qa_sampler.py: 3% random sampling of all extractions
- qa_validator.py: 4-point validation (source, executable, tradition, no speculation)
- qa_report.py: Report generation with pass/fail statistics and gate determination
"""

from data.quran.qa.qa_sampler import QASampler
from data.quran.qa.qa_validator import QAValidator
from data.quran.qa.qa_report import QAReport

__all__ = ['QASampler', 'QAValidator', 'QAReport']
