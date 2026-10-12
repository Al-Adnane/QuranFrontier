"""Study Quran Integration: Connects OCR'd Study Quran text to all 30 science modules."""
from .parser import StudyQuranParser, SurahRecord, VerseRecord, STUDY_QURAN_PATH
from .integrator import StudyQuranIntegrator, VerseFeaturizer, AbrogationExtractor, SufiContentExtractor
