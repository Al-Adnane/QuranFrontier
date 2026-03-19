#!/usr/bin/env python3
"""
Comprehensive tests for أKhdh module (QSM-1045).
"""
import sys
import math
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from أkhdh import أKhdhModel


class TestأKhdhModel:
    """Test suite for أKhdhModel."""

    def setup_method(self):
        """Set up test fixtures."""
        self.model = أKhdhModel()

    def test_model_id(self):
        """Test that model_id is correctly set."""
        assert self.model.model_id == "QSM-1045", f"Expected QSM-1045, got {self.model.model_id}"

    def test_root_trilateral(self):
        """Test that root_trilateral is set."""
        assert self.model.root_trilateral == "أ-خ-ذ", f"Expected أ-خ-ذ, got {self.model.root_trilateral}"

    def test_occurrence_count(self):
        """Test that occurrence_count matches specification."""
        assert self.model.occurrence_count == 271, f"Expected 271, got {self.model.occurrence_count}"

    def test_scholarly_tier(self):
        """Test that SCHOLARLY_TIER is TIER_2_MATHEMATICAL."""
        assert self.model.SCHOLARLY_TIER == "TIER_2_MATHEMATICAL"

    def test_get_mathematical_structures(self):
        """Test mathematical structures method."""
        structures = self.model.get_mathematical_structures()
        assert isinstance(structures, dict), "get_mathematical_structures should return dict"
        assert "framework_name" in structures
        assert "model_id" in structures
        assert structures["model_id"] == "QSM-1045"

    def test_get_key_equations(self):
        """Test key equations method."""
        equations = self.model.get_key_equations()
        assert isinstance(equations, list), "get_key_equations should return list"
        assert len(equations) > 0, "Should have at least one equation"

    def test_compute_default_input(self):
        """Test compute with default/empty input."""
        result = self.model.compute({})
        assert isinstance(result, dict), "compute should return dict"
        assert "model_id" in result
        assert "framework" in result
        assert "occurrences" in result
        assert result["model_id"] == "QSM-1045"

    def test_compute_with_scale(self):
        """Test compute with custom scale parameter."""
        result1 = self.model.compute({"scale": 1.0})
        result2 = self.model.compute({"scale": 2.0})
        assert result1["model_id"] == result2["model_id"]
        assert "confidence" in result1

    def test_confidence_in_range(self):
        """Test that confidence value is in valid range [0, 1]."""
        result = self.model.compute({})
        assert 0.0 <= result["confidence"] <= 1.0, f"Confidence out of range: {result['confidence']}"

    def test_verify_all_checks_pass(self):
        """Test that verification passes all checks."""
        verification = self.model.verify()
        assert isinstance(verification, dict)
        assert "valid" in verification
        assert verification["valid"] is True, f"Verification failed: {verification['checks']}"
        assert all(check["passed"] for check in verification["checks"])

    def test_verify_model_id_in_result(self):
        """Test that verify result includes model_id."""
        verification = self.model.verify()
        assert "model_id" in verification
        assert verification["model_id"] == "QSM-1045"

    def test_consistency_across_calls(self):
        """Test that compute returns consistent results."""
        result1 = self.model.compute({})
        result2 = self.model.compute({})
        assert result1["occurrences"] == result2["occurrences"]
        assert result1["framework"] == result2["framework"]

    def test_invalid_scale_defaults(self):
        """Test that invalid scale values are handled gracefully."""
        result = self.model.compute({"scale": -1})
        assert "confidence" in result
        # Should use default scale of 1.0 instead of -1

    def test_framework_description_consistency(self):
        """Test that framework and description are consistent."""
        structures = self.model.get_mathematical_structures()
        assert structures["framework_name"] == self.model.framework


# Run tests if executed directly
if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
