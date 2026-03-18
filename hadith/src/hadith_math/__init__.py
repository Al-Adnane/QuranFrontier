"""
Hadith Mathematics Package

Mathematical formalization and computational analysis of Hadith collections.

This package provides:
- Hadith data transformation to mathematical structures
- Isnad (chain of narration) graph analysis
- Authentication scoring using Bayesian models
- Thematic classification and clustering
- Quran-Hadith cross-referencing
- RESTful API for querying and analysis

Author: QuranFrontier Team
Date: March 16, 2026
"""

__version__ = "1.0.0"
__author__ = "QuranFrontier Team"
__email__ = "contact@quranfrontier.org"

from .transformer import (
    HadithMathematicalTransformer,
    Hadith,
    IsnadChain,
    Matn,
    Narrator,
    Grade
)

from .authentication import (
    HadithGrader,
    BayesianAuthenticator,
    NarratorScorer,
    CorroborationAnalyzer,
    TextualConsistencyChecker,
    AuthenticationGrade,
    ScholarEvaluation
)

from .isnad_analysis import (
    IsnadGraphAnalyzer,
    TemporalAnalyzer,
    NarratorMetrics,
    ChainAnalysis
)

__all__ = [
    # Version
    "__version__",
    "__author__",
    "__email__",
    
    # Transformer
    "HadithMathematicalTransformer",
    "Hadith",
    "IsnadChain",
    "Matn",
    "Narrator",
    "Grade",
    
    # Authentication
    "HadithGrader",
    "BayesianAuthenticator",
    "NarratorScorer",
    "CorroborationAnalyzer",
    "TextualConsistencyChecker",
    "AuthenticationGrade",
    "ScholarEvaluation",
    
    # Graph Analysis
    "IsnadGraphAnalyzer",
    "TemporalAnalyzer",
    "NarratorMetrics",
    "ChainAnalysis"
]
