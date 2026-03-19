#!/usr/bin/env python3
"""Tests for AlAdlBalanceFunctional (QSM-595)."""
import math
import pytest
from science.al_adl_balance_functional.al_adl_balance_functional import AlAdlBalanceFunctional


class TestAlAdlBalanceFunctional:

    @pytest.fixture
    def model(self):
        return AlAdlBalanceFunctional()

    def test_initialization(self, model):
        assert model.model_id == "QSM-595"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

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
        result = model.compute({"forces": [1.0, -1.0], "distances": [1.0, 1.0]})
        for key in ("net_torque", "adl_score", "is_balanced", "torques"):
            assert key in result

    def test_perfect_balance(self, model):
        result = model.compute({"forces": [3.0, -3.0], "distances": [2.0, 2.0]})
        assert result["is_balanced"] is True
        assert abs(result["net_torque"]) < 1e-9

    def test_adl_score_unity_at_balance(self, model):
        result = model.compute({"forces": [1.0, -1.0], "distances": [1.0, 1.0]})
        assert abs(result["adl_score"] - 1.0) < 1e-9

    def test_imbalance_reduces_adl(self, model):
        result = model.compute({"forces": [4.0, -1.0], "distances": [1.0, 1.0]})
        assert result["adl_score"] < 1.0
        assert result["is_balanced"] is False

    def test_lever_principle(self, model):
        # F1*d1 = F2*d2 => 2*3 = 6*1 = 6
        result = model.compute({"forces": [2.0, -6.0], "distances": [3.0, 1.0]})
        assert result["is_balanced"] is True

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
