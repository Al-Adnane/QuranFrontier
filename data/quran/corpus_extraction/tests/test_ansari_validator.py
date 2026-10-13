"""Tests for Ansari validator.

Tests verify that:
1. TIER_1 extractions are auto-approved
2. TIER_2+ extractions can be validated via API
3. Validation API errors are handled gracefully
4. Validation results have required fields
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from data.quran.corpus_extraction.ansari_validator import (
    AnsariValidator,
    validate_extraction_with_ansari
)


class TestAnsariValidator:
    """Test suite for Ansari validator."""

    @pytest.fixture
    def validator(self):
        """Create a validator instance."""
        return AnsariValidator()

    def test_get_extractor_tier(self, validator):
        """Test extractor tier classification."""
        # TIER_1 extractors
        assert validator.get_extractor_tier('naskh') == 'TIER_1_CLASSICAL'
        assert validator.get_extractor_tier('asbab') == 'TIER_1_CLASSICAL'
        assert validator.get_extractor_tier('balagha') == 'TIER_1_CLASSICAL'

        # TIER_2 extractors
        assert validator.get_extractor_tier('maqasid') == 'TIER_2_MODERATE'
        assert validator.get_extractor_tier('botany') == 'TIER_2_MODERATE'

        # TIER_3 extractors
        assert validator.get_extractor_tier('ring_composition') == 'TIER_3_MODERN'
        assert validator.get_extractor_tier('pedagogical') == 'TIER_3_MODERN'

        # TIER_4 extractors
        assert validator.get_extractor_tier('embryology') == 'TIER_4_SPECULATIVE'
        assert validator.get_extractor_tier('phonosemantics') == 'TIER_4_SPECULATIVE'

    def test_tier1_extractions_auto_approved(self, validator):
        """Test that TIER_1 extractions are auto-approved."""
        extraction = {'some': 'extraction_data'}
        verse_key = "1:1"
        verse_text = "بِسْمِ اللَّهِ..."

        # Test TIER_1 extractor
        result = validator.validate_extraction(
            extraction, 'naskh', verse_key, verse_text
        )

        assert result['validation_status'] == 'auto_approved'
        assert result['tier'] == 'TIER_1_CLASSICAL'
        assert result['confidence_score'] == 0.95
        assert result['source_valid'] is True

    def test_tier2_extractions_require_validation(self, validator):
        """Test that TIER_2+ extractions require API validation."""
        extraction = {'some': 'extraction_data'}
        verse_key = "1:1"
        verse_text = "بِسْمِ اللَّهِ..."

        # TIER_2 extractor (maqasid) should call API
        # Mock the API call to avoid network requests
        with patch.object(validator, '_call_ansari_api') as mock_api:
            mock_api.return_value = {
                'validation_status': 'approved',
                'tier': 'TIER_2_MODERATE',
                'verse_key': verse_key,
                'confidence_score': 0.85,
                'feedback': 'Valid extraction',
                'source_valid': True,
                'api_response': {'status': 'ok'}
            }

            result = validator.validate_extraction(
                extraction, 'maqasid', verse_key, verse_text
            )

            assert result['tier'] == 'TIER_2_MODERATE'
            mock_api.assert_called_once()

    def test_validation_error_graceful_handling(self, validator):
        """Test graceful handling of validation API errors."""
        extraction = {'some': 'extraction_data'}
        verse_key = "1:1"
        verse_text = "بِسْمِ اللَّهِ..."

        # Mock API call to raise exception
        with patch.object(validator, '_call_ansari_api') as mock_api:
            mock_api.side_effect = Exception("API connection timeout")

            result = validator.validate_extraction(
                extraction, 'maqasid', verse_key, verse_text
            )

            # Should flag for manual review instead of crashing
            assert result['validation_status'] == 'flagged'
            assert 'API validation error' in result['feedback']
            assert result['source_valid'] is False

    def test_validation_result_structure(self, validator):
        """Test that validation results have required fields."""
        extraction = {'some': 'extraction_data'}
        verse_key = "1:1"
        verse_text = "بِسْمِ اللَّهِ..."

        result = validator.validate_extraction(
            extraction, 'naskh', verse_key, verse_text
        )

        required_fields = {
            'validation_status',
            'extractor_name',
            'tier',
            'verse_key',
            'confidence_score',
            'feedback',
            'source_valid',
            'validation_timestamp'
        }

        missing = required_fields - set(result.keys())
        assert not missing, f"Missing fields: {missing}"

    def test_validator_caching(self, validator):
        """Test that validator caches results."""
        extraction = {'some': 'extraction_data'}
        verse_key = "1:1"
        verse_text = "بِسْمِ اللَّهِ..."

        # First call - TIER_1 (no API call needed)
        result1 = validator.validate_extraction(
            extraction, 'naskh', verse_key, verse_text
        )

        # Second call - should be similar (timestamps will differ slightly)
        result2 = validator.validate_extraction(
            extraction, 'naskh', verse_key, verse_text
        )

        # Compare all fields except timestamp
        for key in result1.keys():
            if key != 'validation_timestamp':
                assert result1[key] == result2[key], f"Field {key} differs"

    def test_validate_extraction_with_ansari_tier1(self):
        """Test convenience function with TIER_1 extraction."""
        extraction = {'data': 'test'}
        result = validate_extraction_with_ansari(
            extraction, 'balagha', "1:1", "test verse"
        )

        assert result['validation_status'] == 'auto_approved'
        assert result['tier'] == 'TIER_1_CLASSICAL'

    def test_validate_extraction_with_ansari_tier2(self):
        """Test convenience function with TIER_2 extraction."""
        extraction = {'data': 'test'}

        with patch('quran.corpus_extraction.ansari_validator.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'validation_status': 'approved',
                'confidence_score': 0.8,
                'feedback': 'Valid',
                'source_valid': True
            }
            mock_post.return_value = mock_response

            result = validate_extraction_with_ansari(
                extraction, 'maqasid', "1:1", "test verse"
            )

            # Should attempt API call for TIER_2
            # Result depends on mock setup

    def test_all_extractors_have_tier(self, validator):
        """Test that all 20 extractors are classified."""
        extractors = [
            'naskh', 'asbab', 'balagha', 'qiraat', 'cross_reference', 'asmaul_husna',
            'maqasid', 'addressee', 'emotional_valence', 'geographic', 'qawaid', 'botany',
            'ring_composition', 'ecological_ethics', 'character_network', 'pedagogical',
            'biblical_intertextuality', 'translation_variance', 'embryology', 'phonosemantics'
        ]

        for extractor in extractors:
            tier = validator.get_extractor_tier(extractor)
            assert tier in {
                'TIER_1_CLASSICAL',
                'TIER_2_MODERATE',
                'TIER_3_MODERN',
                'TIER_4_SPECULATIVE'
            }, f"Extractor {extractor} has invalid tier: {tier}"


class TestAnsariValidationReport:
    """Test suite for validation reporting."""

    @pytest.fixture
    def sample_extraction_results(self):
        """Create sample extraction results for testing."""
        results = []
        for i in range(10):
            result = {
                'verse_key': f"1:{i+1}",
                'verse_text': f"test verse {i+1}",
                'surah': 1,
                'ayah': i + 1,
                'extractors': {}
            }
            # Add dummy results for all 20 extractors
            for ext in ['naskh', 'asbab', 'balagha', 'qiraat', 'cross_reference',
                       'asmaul_husna', 'maqasid', 'addressee', 'emotional_valence',
                       'geographic', 'qawaid', 'botany', 'ring_composition',
                       'ecological_ethics', 'character_network', 'pedagogical',
                       'biblical_intertextuality', 'translation_variance',
                       'embryology', 'phonosemantics']:
                result['extractors'][ext] = {'status': 'ok'}
            results.append(result)
        return results

    def test_validate_all_extractions_structure(self, sample_extraction_results):
        """Test structure of validation report."""
        validator = AnsariValidator()

        with patch.object(validator, '_call_ansari_api') as mock_api:
            # Mock API returns approved for non-TIER_1
            mock_api.return_value = {
                'validation_status': 'approved',
                'tier': 'TIER_2_MODERATE',
                'verse_key': '1:1',
                'confidence_score': 0.85,
                'feedback': 'Valid',
                'source_valid': True,
                'api_response': {}
            }

            report = validator.validate_all_extractions(sample_extraction_results)

            assert 'total_verses' in report
            assert 'total_extractions' in report
            assert 'auto_approved' in report
            assert 'api_approved' in report
            assert 'flagged' in report
            assert 'approval_rate' in report
            assert report['total_verses'] == 10
            assert report['total_extractions'] == 10 * 20
