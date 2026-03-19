#!/usr/bin/env python3
"""Tests for RafathIntimacyEntropyReduction (QSM-537)."""
import math
import pytest
from science.rafath_intimacy_entropy_reduction.rafath_intimacy_entropy_reduction import (
    RafathIntimacyEntropyReduction,
)


class TestRafathIntimacyEntropyReduction:

    @pytest.fixture
    def model(self):
        return RafathIntimacyEntropyReduction()

    def test_initialization(self, model):
        assert model.model_id == "QSM-537"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("entropy_change", "entropy_reduced", "order_parameter", "bonding_energy"):
            assert key in result

    def test_entropy_reduced_when_fewer_microstates(self, model):
        result = model.compute({"W_isolation": 100.0, "W_intimacy": 5.0})
        assert result["entropy_reduced"] is True

    def test_entropy_change_formula(self, model):
        result = model.compute({"W_isolation": 100.0, "W_intimacy": 10.0, "k_B": 1.0})
        expected = math.log(10.0 / 100.0)
        assert abs(result["entropy_change"] - expected) < 1e-9

    def test_equal_microstates_zero_change(self, model):
        result = model.compute({"W_isolation": 50.0, "W_intimacy": 50.0})
        assert abs(result["entropy_change"]) < 1e-9

    def test_order_parameter_range(self, model):
        result = model.compute({"W_isolation": 100.0, "W_intimacy": 30.0})
        assert 0.0 <= result["order_parameter"] <= 1.0

    def test_bonding_energy_positive(self, model):
        result = model.compute({"W_isolation": 100.0, "W_intimacy": 10.0, "temperature": 1.0})
        assert result["bonding_energy"] > 0

    def test_microstate_ratio(self, model):
        result = model.compute({"W_isolation": 80.0, "W_intimacy": 20.0})
        assert abs(result["microstate_ratio"] - 0.25) < 1e-9

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["entropy_reduced"] is True

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-537"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
