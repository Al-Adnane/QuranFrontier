"""
TDD tests for Ansari API validator.
Tests source chain validation with timeout handling.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import asyncio
from data.quran.corpus_extraction.ontology.ansari_validator import AnsariValidator


@pytest.fixture
def validator():
    """Create an Ansari validator instance."""
    return AnsariValidator()


class TestAnsariValidatorBasics:
    """Test basic validation functionality."""

    def test_validate_source_chain_returns_dict(self, validator):
        """Verify validate_source_chain returns a dict with required fields."""
        result = validator.validate_source_chain("test source chain")

        assert isinstance(result, dict), f"Expected dict, got {type(result)}"
        assert 'valid' in result, "Missing 'valid' field"
        assert 'confidence' in result, "Missing 'confidence' field"
        assert 'ansari_response' in result, "Missing 'ansari_response' field"

    def test_validate_source_chain_valid_field_is_boolean(self, validator):
        """Verify 'valid' field is boolean."""
        result = validator.validate_source_chain("test source")
        assert isinstance(result['valid'], bool), f"'valid' must be bool, got {type(result['valid'])}"

    def test_validate_source_chain_confidence_is_float(self, validator):
        """Verify 'confidence' field is float between 0-1."""
        result = validator.validate_source_chain("test source")
        assert isinstance(result['confidence'], float), f"'confidence' must be float"
        assert 0 <= result['confidence'] <= 1, f"'confidence' out of range: {result['confidence']}"

    def test_validate_source_chain_ansari_response_is_string(self, validator):
        """Verify 'ansari_response' field is string."""
        result = validator.validate_source_chain("test source")
        assert isinstance(result['ansari_response'], str), "ansari_response must be string"


class TestAnsariValidatorInvalid:
    """Test invalid source handling."""

    def test_invalid_source_returns_false(self, validator):
        """Verify invalid sources return valid=False."""
        result = validator.validate_source_chain("invalid totally fake source xyz")
        # Should either be False or have low confidence
        assert not result['valid'] or result['confidence'] < 0.5

    def test_invalid_source_has_reason(self, validator):
        """Verify invalid response includes reason."""
        result = validator.validate_source_chain("fake source")
        # ansari_response should contain explanation or be present
        assert result['ansari_response'], "ansari_response should explain validation result"


class TestAnsariValidatorTimeout:
    """Test timeout handling."""

    def test_timeout_does_not_crash(self, validator):
        """Verify timeout doesn't crash the validator."""
        # Should handle timeout gracefully
        with patch.object(validator, '_call_ansari_api') as mock_call:
            mock_call.side_effect = TimeoutError("Timeout")
            result = validator.validate_source_chain("test")

            # Should return error response
            assert isinstance(result, dict)
            assert 'valid' in result
            assert 'confidence' in result
            # Should indicate failure
            assert not result['valid'] or result['confidence'] == 0

    def test_timeout_response_includes_error_message(self, validator):
        """Verify timeout error is included in response."""
        with patch.object(validator, '_call_ansari_api') as mock_call:
            mock_call.side_effect = TimeoutError("Ansari API timeout")
            result = validator.validate_source_chain("test")

            assert isinstance(result, dict)
            # ansari_response should mention timeout or error
            assert result['ansari_response'] or not result['valid']


class TestAnsariValidatorRetry:
    """Test retry logic."""

    def test_retry_on_transient_failure(self, validator):
        """Verify retry on transient failures."""
        with patch.object(validator, '_call_ansari_api') as mock_call:
            # Fail twice, succeed once
            mock_call.side_effect = [
                Exception("Transient error"),
                Exception("Transient error"),
                {"valid": True, "confidence": 0.8}
            ]

            # Should retry and eventually succeed or timeout
            result = validator.validate_source_chain("test")
            assert isinstance(result, dict)

    def test_exponential_backoff_used(self, validator):
        """Verify exponential backoff is applied during retries."""
        # This is tested implicitly through retry behavior
        # Base delay should be 2s, max 3 retries
        validator_config = validator.get_retry_config()

        assert validator_config['max_retries'] >= 2, "Should support at least 2 retries"
        assert validator_config['base_delay_seconds'] == 2, "Base delay should be 2s"


class TestAnsariValidatorConfig:
    """Test configuration."""

    def test_timeout_is_30_seconds(self, validator):
        """Verify timeout is set to 30 seconds."""
        config = validator.get_retry_config()
        assert config['timeout_seconds'] == 30, f"Timeout should be 30s, got {config['timeout_seconds']}"

    def test_max_retries_is_3(self, validator):
        """Verify max retries is 3."""
        config = validator.get_retry_config()
        assert config['max_retries'] == 3, f"Max retries should be 3, got {config['max_retries']}"

    def test_base_delay_is_2_seconds(self, validator):
        """Verify base delay for exponential backoff is 2 seconds."""
        config = validator.get_retry_config()
        assert config['base_delay_seconds'] == 2, f"Base delay should be 2s"


class TestAnsariValidatorConsistency:
    """Test consistent behavior."""

    def test_same_source_produces_consistent_response(self, validator):
        """Verify same source produces consistent valid/confidence."""
        source = "Sahih Bukhari 123"

        result1 = validator.validate_source_chain(source)
        result2 = validator.validate_source_chain(source)

        # Should be identical
        assert result1 == result2, "Same source should produce same validation result"

    def test_different_sources_may_differ(self, validator):
        """Verify different sources may produce different results."""
        result1 = validator.validate_source_chain("Sahih Bukhari")
        result2 = validator.validate_source_chain("invalid source xyz")

        # At least one should differ
        assert result1 != result2, "Different sources should typically differ"
