#!/usr/bin/env python3
"""Tests for KhannasEvasionDynamics (QSM-618)."""
import pytest
from science.khannas_evasion_dynamics.khannas_evasion_dynamics import KhannasEvasionDynamics


class TestKhannasEvasionDynamics:

    @pytest.fixture
    def model(self):
        return KhannasEvasionDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-618"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("final_presence", "detection", "effective_growth", "retreated"):
            assert key in result

    def test_high_dhikr_causes_retreat(self, model):
        result = model.compute({"x0": 1.0, "alpha": 0.3, "beta": 0.5,
                                  "dhikr_level": 5.0, "steps": 200})
        assert result["retreated"] is True

    def test_detection_range(self, model):
        result = model.compute({"dhikr_level": 1.0})
        assert 0.0 <= result["detection"] <= 1.0

    def test_zero_dhikr_low_detection(self, model):
        result = model.compute({"dhikr_level": 0.0})
        assert result["detection"] == 0.0

    def test_final_presence_nonneg(self, model):
        result = model.compute({})
        assert result["final_presence"] >= 0.0

    def test_retreated_bool(self, model):
        result = model.compute({})
        assert isinstance(result["retreated"], bool)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
