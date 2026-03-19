#!/usr/bin/env python3
"""Tests for TadbeerHierarchicalControl (QSM-574)."""
import math
import pytest
from science.tadbeer_hierarchical_control.tadbeer_hierarchical_control import TadbeerHierarchicalControl


class TestTadbeerHierarchicalControl:

    @pytest.fixture
    def model(self):
        return TadbeerHierarchicalControl()

    def test_initialization(self, model):
        assert model.model_id == "QSM-574"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("u_i" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("control_signals", "control_norm", "worst_case_error", "errors"):
            assert key in result

    def test_control_signal_formula(self, model):
        result = model.compute({"reference": 2.0, "outputs": [1.0], "gains": [3.0]})
        assert abs(result["control_signals"][0] - 3.0) < 1e-9

    def test_zero_error_zero_control(self, model):
        result = model.compute({"reference": 1.0, "outputs": [1.0, 1.0], "gains": [1.0, 1.0]})
        assert result["control_norm"] < 1e-12

    def test_norm_positive_with_error(self, model):
        result = model.compute({"reference": 1.0, "outputs": [0.0, 0.0], "gains": [1.0, 1.0]})
        assert result["control_norm"] > 0

    def test_worst_case_error(self, model):
        result = model.compute({"reference": 1.0, "outputs": [0.0, 0.5, 0.9]})
        assert abs(result["worst_case_error"] - 1.0) < 1e-9

    def test_hierarchical_gain(self, model):
        result = model.compute({"reference": 1.0, "outputs": [0.0, 0.0], "gains": [2.0, 3.0]})
        assert abs(result["hierarchical_gain"] - 6.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
