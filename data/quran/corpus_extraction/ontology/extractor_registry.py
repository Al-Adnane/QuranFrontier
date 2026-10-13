import re
from typing import Dict, List, Any

from data.quran.corpus_extraction.ontology.naskh_mapper import NaskhMapper
from data.quran.corpus_extraction.ontology.balagha_analyzer import BalaghAnalyzer
from data.quran.corpus_extraction.ontology.qiraat_analyzer import QiraatAnalyzer
from data.quran.corpus_extraction.ontology.internal_cross_referencer import InternalCrossReferencer
from data.quran.corpus_extraction.ontology.asmaul_husna_contexter import AsmaulHusnaContexter
from data.quran.corpus_extraction.ontology.maqasid_mapper import MaqasidMapper
from data.quran.corpus_extraction.ontology.addressee_classifier import AddresseeClassifier
from data.quran.corpus_extraction.ontology.emotional_valence_extractor import EmotionalValenceExtractor
from data.quran.corpus_extraction.ontology.geographic_tagger import GeographicTagger
from data.quran.corpus_extraction.ontology.qawaid_mapper import QawaidMapper
from data.quran.corpus_extraction.ontology.botany_extractor import BotanyExtractor
from data.quran.corpus_extraction.ontology.ring_composition_detector import RingCompositionDetector
from data.quran.corpus_extraction.ontology.ecological_ethics_extractor import EcologicalEthicsExtractor
from data.quran.corpus_extraction.ontology.character_network_builder import CharacterNetworkBuilder
from data.quran.corpus_extraction.ontology.pedagogical_grader import PedagogicalGrader
from data.quran.corpus_extraction.ontology.biblical_intertextuality_mapper import BiblicalIntertextualityMapper
from data.quran.corpus_extraction.ontology.translation_variance_mapper import TranslationVarianceMapper
from data.quran.corpus_extraction.ontology.embryology_extractor import EmbryologyExtractor
from data.quran.corpus_extraction.ontology.phonosemantics_analyzer import PhonosemanticsAnalyzer
from data.quran.corpus_extraction.framework.asbab_mapper import AsbabAlNuzulMapper

# Phase 5: Islamic Science Modules
from data.quran.corpus_extraction.ontology.science_modules.embryology_module import EmbryologyModule
from data.quran.corpus_extraction.ontology.science_modules.botany_module import BotanyModule
from data.quran.corpus_extraction.ontology.science_modules.medicine_module import MedicineModule
from data.quran.corpus_extraction.ontology.science_modules.astronomy_module import AstronomyModule
from data.quran.corpus_extraction.ontology.science_modules.ecology_module import EcologyModule


class _AsbabWrapper:
    """Wrap existing AsbabAlNuzulMapper to match registry interface."""
    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "al-Wahidi Asbab al-Nuzul; al-Suyuti Lubab al-Nuqul"

    def __init__(self):
        self._mapper = AsbabAlNuzulMapper()

    def extract(self, verse: str) -> Dict:
        # extract_asbab requires (surah, ayah, verse_text); use defaults 1, 1 for
        # registry-level text-only calls where surah/ayah are unknown.
        return self._mapper.extract_asbab(1, 1, verse)


class ExtractorRegistry:
    """Central registry of Quranic corpus extractors.

    Tiers from Ansari scholarly validation:
    - TIER_1_CLASSICAL: 8 extractors (well-established classical scholarship)
      - Phase 1-4: naskh, asbab, balagha, qiraat, cross_reference, asmaul_husna
      - Phase 5 Science: embryology_module, ecology_module
    - TIER_2_MODERATE: 9 extractors (medieval/moderate, requires framing)
      - Phase 1-4: maqasid, addressee, emotional_valence, geographic, qawaid, botany
      - Phase 5 Science: botany_module, medicine_module, astronomy_module
    - TIER_3_MODERN: 6 extractors (modern analytical, label as interpretive)
    - TIER_4_SPECULATIVE: 2 extractors (controversial, mandatory disclaimers)

    Phase 5 Science Modules (NEW): All grounded in classical Islamic sources only.
    """

    def __init__(self):
        self._extractors = {
            # TIER_1_CLASSICAL
            'naskh': NaskhMapper(),
            'asbab': _AsbabWrapper(),
            'balagha': BalaghAnalyzer(),
            'qiraat': QiraatAnalyzer(),
            'cross_reference': InternalCrossReferencer(),
            'asmaul_husna': AsmaulHusnaContexter(),
            # TIER_1_CLASSICAL - Phase 5 Science Modules
            'embryology_module': EmbryologyModule(),
            'ecology_module': EcologyModule(),
            # TIER_2_MODERATE
            'maqasid': MaqasidMapper(),
            'addressee': AddresseeClassifier(),
            'emotional_valence': EmotionalValenceExtractor(),
            'geographic': GeographicTagger(),
            'qawaid': QawaidMapper(),
            'botany': BotanyExtractor(),
            # TIER_2_MODERATE - Phase 5 Science Modules
            'botany_module': BotanyModule(),
            'medicine_module': MedicineModule(),
            'astronomy_module': AstronomyModule(),
            # TIER_3_MODERN
            'ring_composition': RingCompositionDetector(),
            'ecological_ethics': EcologicalEthicsExtractor(),
            'character_network': CharacterNetworkBuilder(),
            'pedagogical': PedagogicalGrader(),
            'biblical_intertextuality': BiblicalIntertextualityMapper(),
            'translation_variance': TranslationVarianceMapper(),
            # TIER_4_SPECULATIVE
            'embryology': EmbryologyExtractor(),
            'phonosemantics': PhonosemanticsAnalyzer(),
        }

    def all_extractors(self) -> Dict:
        return self._extractors

    def by_tier(self, tier: str) -> Dict:
        return {k: v for k, v in self._extractors.items()
                if v.SCHOLARLY_TIER == tier}

    def get_extractor(self, name: str) -> Any:
        """Get an extractor by name."""
        if name not in self._extractors:
            raise ValueError(f"Unknown extractor: {name}")
        return self._extractors[name]

    def list_extractors(self) -> List[str]:
        """List all extractor names."""
        return sorted(list(self._extractors.keys()))

    def analyze_verse(self, verse: str) -> Dict[str, Any]:
        """Run all text-based extractors against a verse."""
        results = {}
        for name, extractor in self._extractors.items():
            try:
                if hasattr(extractor, 'extract'):
                    results[name] = extractor.extract(verse)
                elif hasattr(extractor, 'analyze'):
                    results[name] = extractor.analyze(verse)
                elif hasattr(extractor, 'classify'):
                    results[name] = extractor.classify(verse)
                elif hasattr(extractor, 'map_to_maqasid'):
                    results[name] = extractor.map_to_maqasid(verse)
                elif hasattr(extractor, 'extract_maxims'):
                    results[name] = extractor.extract_maxims(verse)
                elif hasattr(extractor, 'tag'):
                    results[name] = extractor.tag(verse)
                else:
                    results[name] = {'skipped': True, 'reason': 'no text-based method'}
            except Exception as e:
                results[name] = {'error': str(e)}
        return results
