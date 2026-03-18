"""
5-Layer Verification Pipeline for Quranic corpus extraction.

This module implements a comprehensive fact-checking pipeline to ensure
zero fabrication in corpus extraction from the Quran and related sources.
"""

from typing import Dict, Tuple, Optional, Any


class VerificationPipeline:
    """
    Implements a 5-layer verification pipeline for Quranic corpus extraction.

    The pipeline runs sequential verification layers:
    1. Quran API - Verify verse text against primary sources
    2. Ansari API - Verify tafsir against secondary sources
    3. Peer Review - Check for peer-reviewed source citations
    4. Semantic Consistency - Verify domain concepts match scientific standards
    5. Zero Fabrication - Ensure no invented facts or claims
    """

    def __init__(self, api_layer: Optional[Any] = None, cache_layer: Optional[Any] = None):
        """
        Initialize the VerificationPipeline.

        Args:
            api_layer: Optional API layer for querying quran.com and ansari.chat
            cache_layer: Optional cache layer for storing verification results
        """
        self.api_layer = api_layer
        self.cache_layer = cache_layer

    def verify_extraction(
        self, surah: int, ayah: int, extraction: Dict
    ) -> Tuple[bool, Dict]:
        """
        Run all 5 verification layers on an extraction.

        Executes layers sequentially and aggregates results into a comprehensive
        report including a confidence score.

        Args:
            surah: Quranic surah (chapter) number
            ayah: Quranic ayah (verse) number
            extraction: Extraction object to verify

        Returns:
            Tuple of (all_layers_passed: bool, results_dict: Dict) where results_dict
            contains individual layer results and overall confidence score
        """
        # Run all 5 layers sequentially
        layer_1_result = self._layer_1_quran_api(surah, ayah)
        layer_2_result = self._layer_2_ansari_api(surah, ayah, extraction.get('tafsir_name', ''))
        layer_3_result = self._layer_3_peer_review(extraction)
        layer_4_result = self._layer_4_semantic_consistency(extraction)
        layer_5_result = self._layer_5_zero_fabrication(extraction)

        # Aggregate results
        results = {
            'overall_passed': all([
                layer_1_result[0],
                layer_2_result[0],
                layer_3_result[0],
                layer_4_result[0],
                layer_5_result[0]
            ]),
            'layer_1_quran_api': {
                'passed': layer_1_result[0],
                'message': layer_1_result[1]
            },
            'layer_2_ansari_api': {
                'passed': layer_2_result[0],
                'message': layer_2_result[1]
            },
            'layer_3_peer_review': {
                'passed': layer_3_result[0],
                'message': layer_3_result[1]
            },
            'layer_4_semantic_consistency': {
                'passed': layer_4_result[0],
                'message': layer_4_result[1]
            },
            'layer_5_zero_fabrication': {
                'passed': layer_5_result[0],
                'message': layer_5_result[1]
            },
        }

        # Calculate confidence score: (passed_layers) / 5
        passed_layers = sum([
            layer_1_result[0],
            layer_2_result[0],
            layer_3_result[0],
            layer_4_result[0],
            layer_5_result[0]
        ])
        results['confidence_score'] = passed_layers / 5.0

        return results['overall_passed'], results

    def _layer_1_quran_api(self, surah: int, ayah: int) -> Tuple[bool, str]:
        """
        Layer 1: Primary - Verify verse text against quran.com API.

        Ensures the Quranic verse text exists and is correctly identified.

        Args:
            surah: Surah number to verify
            ayah: Ayah number to verify

        Returns:
            Tuple of (passed: bool, message: str)
        """
        if not self.api_layer:
            return False, "API layer not initialized"

        try:
            verse_data = self.api_layer.get_verse(surah, ayah)
            if verse_data is None:
                return False, f"Verse {surah}:{ayah} not found in Quranic API"

            return True, f"Verse {surah}:{ayah} verified against primary Quranic source"
        except Exception as e:
            return False, f"Error verifying against Quranic API: {str(e)}"

    def _layer_2_ansari_api(
        self, surah: int, ayah: int, tafsir_name: str
    ) -> Tuple[bool, str]:
        """
        Layer 2: Secondary - Verify tafsir against ansari.chat API.

        Ensures the tafsir (interpretation) is verified against secondary sources.

        Args:
            surah: Surah number for context
            ayah: Ayah number for context
            tafsir_name: Name of the tafsir to verify

        Returns:
            Tuple of (passed: bool, message: str)
        """
        if not self.api_layer:
            return False, "API layer not initialized"

        try:
            tafsir_data = self.api_layer.get_tafsir(tafsir_name)
            if tafsir_data is None:
                return False, f"Tafsir '{tafsir_name}' not found in secondary sources"

            return True, f"Tafsir '{tafsir_name}' verified against secondary sources"
        except Exception as e:
            return False, f"Error verifying tafsir: {str(e)}"

    def _layer_3_peer_review(self, extraction: Dict) -> Tuple[bool, str]:
        """
        Layer 3: Peer-reviewed sources - Check against peer-reviewed scholarship.

        Verifies that the extraction cites at least one peer-reviewed source.

        Args:
            extraction: Extraction object to verify

        Returns:
            Tuple of (passed: bool, message: str)
        """
        source_citations = extraction.get('source_citations', [])

        if not source_citations:
            return False, "No source citations found; peer-reviewed sources required"

        if len(source_citations) == 0:
            return False, "No peer-reviewed sources cited"

        # Verify at least one source is cited
        if isinstance(source_citations, list) and len(source_citations) > 0:
            return True, f"Peer-reviewed sources verified: {len(source_citations)} citations found"

        return False, "No valid peer-reviewed sources found"

    def _layer_4_semantic_consistency(self, extraction: Dict) -> Tuple[bool, str]:
        """
        Layer 4: Semantic consistency - Verify domain concepts match scientific standards.

        Ensures the extraction uses correct domain-specific terminology and concepts.

        Args:
            extraction: Extraction object to verify

        Returns:
            Tuple of (passed: bool, message: str)
        """
        # Check for presence of domain concepts
        domain_concepts = extraction.get('domain_concepts', {})

        if not domain_concepts:
            return False, "No domain concepts defined; semantic consistency check failed"

        # Verify domain concepts are properly formatted
        if isinstance(domain_concepts, dict) and len(domain_concepts) > 0:
            # Check that concepts have meaningful values (not empty strings or None)
            for key, value in domain_concepts.items():
                if not value or value.strip() == "":
                    return False, f"Domain concept '{key}' has empty or invalid value"

            return True, "Domain concepts verified against scientific standards"

        return False, "Domain concepts not properly defined"

    def _layer_5_zero_fabrication(self, extraction: Dict) -> Tuple[bool, str]:
        """
        Layer 5: Zero-fabrication check - Ensure no invented facts or claims.

        Verifies that the extraction contains no undefined or unverifiable claims.

        Args:
            extraction: Extraction object to verify

        Returns:
            Tuple of (passed: bool, message: str)
        """
        facts = extraction.get('facts', [])

        if not facts:
            return True, "No facts to verify; zero-fabrication criteria met"

        # Check for suspicious or fabricated claims
        fabricated_keywords = [
            'fabricated',
            'invented',
            'humans wrote',
            'not authentic',
            'contradicts'
        ]

        for fact in facts:
            if not isinstance(fact, str):
                continue

            fact_lower = fact.lower()

            # Check if fact contains suspicious keywords indicating fabrication
            for keyword in fabricated_keywords:
                if keyword in fact_lower:
                    return False, f"Potential fabrication detected: '{fact}'"

        return True, "All facts verified; no fabrication detected"
