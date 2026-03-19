#!/usr/bin/env python3
"""Tests for SunnahContinuityCondensed (QSM-075)."""
import pytest
from science.sunnah_continuity_condensed.sunnah_continuity_condensed import SunnahContinuityCondensed


class TestSunnahContinuityCondensed:

    @pytest.fixture
    def model(self):
        return SunnahContinuityCondensed()

    def test_initialization(self, model):
        assert model.model_id == "QSM-075"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("order" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"adherence_levels": [0.8, 0.9], "social_temperature": 0.3})
        for key in ("order_parameter", "phase", "correlation_length"):
            assert key in result

    def test_order_parameter_range(self, model):
        result = model.compute({"adherence_levels": [0.5, 0.7, 0.6]})
        assert 0.0 <= result["order_parameter"] <= 1.0

    def test_perfect_adherence(self, model):
        result = model.compute({"adherence_levels": [1.0, 1.0], "social_temperature": 0.1})
        assert abs(result["order_parameter"] - 1.0) < 1e-9

    def test_low_temp_ordered(self, model):
        result = model.compute({"adherence_levels": [0.8], "social_temperature": 0.1})
        assert result["phase"] == "ordered"

    def test_high_temp_disordered(self, model):
        result = model.compute({"adherence_levels": [0.5], "social_temperature": 0.9})
        assert result["phase"] == "disordered"

    def test_correlation_length_positive(self, model):
        result = model.compute({"adherence_levels": [0.8, 0.7], "social_temperature": 0.2})
        assert result["correlation_length"] > 0

    def test_empty_adherence_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "sunnah" in model.islamic_source.lower() or "Sunnah" in model.islamic_source

    def test_canonical_keys_accepted(self, model):
        # Spec requires 'practice_observations' and 'temperature' keys
        result = model.compute({"practice_observations": [0.8, 0.9, 0.7], "temperature": 0.3})
        assert "order_parameter" in result
        assert "phase" in result
        assert "crystallinity" in result

    def test_crystallinity_range(self, model):
        result = model.compute({"adherence_levels": [0.8, 0.9, 0.4, 0.6]})
        assert 0.0 <= result["crystallinity"] <= 1.0
