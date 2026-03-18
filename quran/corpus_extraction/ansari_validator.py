"""Ansari API validation for Quranic corpus extractions.

This module validates extraction results using the Ansari API, focusing on
TIER_2+ extractions that require scholarly validation.

Validation strategy:
- TIER_1 (classical): Auto-approved (established classical scholarship)
- TIER_2+ (moderate, modern, speculative): Call Ansari API for validation
- Flagging: Mark failures and high-uncertainty results for manual review
"""

from typing import Dict, List, Any
import requests
from datetime import datetime


# Ansari API endpoint (can be overridden via environment variable)
ANSARI_API_ENDPOINT = "https://api.ansari.com/validate"


class AnsariValidator:
    """Validator for extraction results using Ansari API."""

    TIER_1_EXTRACTORS = {
        'naskh',
        'asbab',
        'balagha',
        'qiraat',
        'cross_reference',
        'asmaul_husna'
    }

    TIER_2_EXTRACTORS = {
        'maqasid',
        'addressee',
        'emotional_valence',
        'geographic',
        'qawaid',
        'botany'
    }

    TIER_3_EXTRACTORS = {
        'ring_composition',
        'ecological_ethics',
        'character_network',
        'pedagogical',
        'biblical_intertextuality',
        'translation_variance'
    }

    TIER_4_EXTRACTORS = {
        'embryology',
        'phonosemantics'
    }

    def __init__(self, api_endpoint: str = None, timeout: int = 30):
        """Initialize Ansari validator.

        Args:
            api_endpoint: URL of Ansari API endpoint (default: ANSARI_API_ENDPOINT)
            timeout: Request timeout in seconds (default: 30)
        """
        self.api_endpoint = api_endpoint or ANSARI_API_ENDPOINT
        self.timeout = timeout
        self.validation_cache = {}

    def get_extractor_tier(self, extractor_name: str) -> str:
        """Get scholarly tier for an extractor.

        Args:
            extractor_name: Name of the extractor

        Returns:
            One of: 'TIER_1_CLASSICAL', 'TIER_2_MODERATE', 'TIER_3_MODERN', 'TIER_4_SPECULATIVE'
        """
        if extractor_name in self.TIER_1_EXTRACTORS:
            return 'TIER_1_CLASSICAL'
        elif extractor_name in self.TIER_2_EXTRACTORS:
            return 'TIER_2_MODERATE'
        elif extractor_name in self.TIER_3_EXTRACTORS:
            return 'TIER_3_MODERN'
        elif extractor_name in self.TIER_4_EXTRACTORS:
            return 'TIER_4_SPECULATIVE'
        else:
            return 'UNKNOWN'

    def validate_extraction(self, extraction: Dict[str, Any],
                           extractor_name: str,
                           verse_key: str,
                           verse_text: str) -> Dict[str, Any]:
        """Validate a single extraction result.

        Args:
            extraction: The extraction result to validate
            extractor_name: Name of the extractor
            verse_key: Verse key (e.g., "1:1")
            verse_text: The verse text

        Returns:
            Validation result dict:
            {
                'validation_status': 'approved' | 'flagged' | 'auto_approved' | 'error',
                'extractor_name': str,
                'tier': str,
                'verse_key': str,
                'confidence_score': float,
                'feedback': str,
                'source_valid': bool,
                'api_response': dict (if applicable),
                'validation_timestamp': str
            }
        """
        tier = self.get_extractor_tier(extractor_name)

        # TIER_1: Auto-approve (classical scholarship)
        if tier == 'TIER_1_CLASSICAL':
            return {
                'validation_status': 'auto_approved',
                'extractor_name': extractor_name,
                'tier': tier,
                'verse_key': verse_key,
                'confidence_score': 0.95,
                'feedback': 'Auto-approved: TIER_1_CLASSICAL extractor (established classical scholarship)',
                'source_valid': True,
                'api_response': None,
                'validation_timestamp': datetime.utcnow().isoformat()
            }

        # TIER_2+: Validate via API
        try:
            validation = self._call_ansari_api(
                extraction, extractor_name, verse_key, verse_text, tier
            )
            return validation
        except Exception as e:
            # Fallback: flag for manual review on API error
            return {
                'validation_status': 'flagged',
                'extractor_name': extractor_name,
                'tier': tier,
                'verse_key': verse_key,
                'confidence_score': 0.0,
                'feedback': f'API validation error: {str(e)} - flagged for manual review',
                'source_valid': False,
                'api_response': None,
                'validation_timestamp': datetime.utcnow().isoformat()
            }

    def _call_ansari_api(self, extraction: Dict[str, Any],
                        extractor_name: str,
                        verse_key: str,
                        verse_text: str,
                        tier: str) -> Dict[str, Any]:
        """Call Ansari API to validate TIER_2+ extraction.

        Args:
            extraction: Extraction result
            extractor_name: Name of extractor
            verse_key: Verse key
            verse_text: Verse text
            tier: Scholarly tier

        Returns:
            Validation result from API
        """
        # Check cache first
        cache_key = f"{verse_key}:{extractor_name}"
        if cache_key in self.validation_cache:
            return self.validation_cache[cache_key]

        # Prepare request payload
        payload = {
            'extractor_name': extractor_name,
            'tier': tier,
            'verse_key': verse_key,
            'verse_text': verse_text,
            'extraction_result': extraction
        }

        try:
            # Make API call (with timeout)
            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()

            api_data = response.json()

            # Parse API response
            validation = {
                'validation_status': api_data.get('validation_status', 'approved'),
                'extractor_name': extractor_name,
                'tier': tier,
                'verse_key': verse_key,
                'confidence_score': api_data.get('confidence_score', 0.5),
                'feedback': api_data.get('feedback', ''),
                'source_valid': api_data.get('source_valid', True),
                'api_response': api_data,
                'validation_timestamp': datetime.utcnow().isoformat()
            }

            # Cache result
            self.validation_cache[cache_key] = validation
            return validation

        except requests.exceptions.RequestException as e:
            raise ValueError(f"Ansari API call failed: {str(e)}")

    def validate_all_extractions(self, extraction_results: List[Dict[str, Any]]
                                ) -> Dict[str, Any]:
        """Validate all extraction results.

        Args:
            extraction_results: List of extraction results from pipeline

        Returns:
            Validation report:
            {
                'total_verses': int,
                'total_extractions': int,
                'auto_approved': int,
                'api_approved': int,
                'flagged': int,
                'validation_errors': int,
                'approval_rate': float,
                'tier_stats': {...},
                'flagged_items': [...]
            }
        """
        print("Validating all extractions via Ansari API...")

        auto_approved = 0
        api_approved = 0
        flagged = 0
        errors = 0
        flagged_items = []

        for idx, result in enumerate(extraction_results):
            if (idx + 1) % 500 == 0:
                print(f"Validated {idx + 1}/{len(extraction_results)} verses...")

            verse_key = result['verse_key']
            verse_text = result['verse_text']

            for extractor_name, extraction in result['extractors'].items():
                validation = self.validate_extraction(
                    extraction, extractor_name, verse_key, verse_text
                )

                if validation['validation_status'] == 'auto_approved':
                    auto_approved += 1
                elif validation['validation_status'] == 'approved':
                    api_approved += 1
                elif validation['validation_status'] == 'flagged':
                    flagged += 1
                    flagged_items.append({
                        'verse_key': verse_key,
                        'extractor': extractor_name,
                        'reason': validation.get('feedback', '')
                    })
                elif validation['validation_status'] == 'error':
                    errors += 1

        total_extractions = len(extraction_results) * 20
        total_approved = auto_approved + api_approved

        return {
            'total_verses': len(extraction_results),
            'total_extractions': total_extractions,
            'auto_approved': auto_approved,
            'api_approved': api_approved,
            'flagged': flagged,
            'validation_errors': errors,
            'approval_rate': total_approved / total_extractions if total_extractions > 0 else 0,
            'flagged_items': flagged_items[:100]  # Return first 100 flagged
        }


def validate_extraction_with_ansari(extraction: Dict[str, Any],
                                   extractor_name: str,
                                   verse_key: str,
                                   verse_text: str) -> Dict[str, Any]:
    """Convenience function to validate a single extraction.

    Args:
        extraction: Extraction result
        extractor_name: Name of extractor
        verse_key: Verse key
        verse_text: Verse text

    Returns:
        Validation result
    """
    validator = AnsariValidator()
    return validator.validate_extraction(extraction, extractor_name, verse_key, verse_text)


def validate_all_extractions(extraction_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Convenience function to validate all extractions.

    Args:
        extraction_results: List of extraction results

    Returns:
        Validation report
    """
    validator = AnsariValidator()
    return validator.validate_all_extractions(extraction_results)
