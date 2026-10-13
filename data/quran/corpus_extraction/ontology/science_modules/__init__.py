"""Islamic Science Modules for Quranic corpus extraction.

Phase 5 Implementation: 5 core science modules grounded in classical Islamic sources.
All extractions are EXCLUSIVELY from Islamic scholarship with mandatory source attribution.
"""

from data.quran.corpus_extraction.ontology.science_modules.embryology_module import EmbryologyModule
from data.quran.corpus_extraction.ontology.science_modules.botany_module import BotanyModule
from data.quran.corpus_extraction.ontology.science_modules.medicine_module import MedicineModule
from data.quran.corpus_extraction.ontology.science_modules.astronomy_module import AstronomyModule
from data.quran.corpus_extraction.ontology.science_modules.ecology_module import EcologyModule

__all__ = [
    'EmbryologyModule',
    'BotanyModule',
    'MedicineModule',
    'AstronomyModule',
    'EcologyModule',
]
