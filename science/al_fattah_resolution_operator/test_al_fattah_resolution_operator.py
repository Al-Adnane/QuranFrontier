#!/usr/bin/env python3
"""Tests for AlFattahResolutionOperator (QSM-587)."""
import pytest
from science.al_fattah_resolution_operator.al_fattah_resolution_operator import AlFattahResolutionOperator


class TestAlFattahResolutionOperator:

    @pytest.fixture
    def model(self):
        return AlFattahResolutionOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-587"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Nash" in s or "bargain" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("u1_star", "u2_star", "nash_product", "is_pareto", "equal_split"):
            assert key in result

    def test_equal_split_symmetric(self, model):
        result = model.compute({"surplus": 10.0, "d1": 1.0, "d2": 1.0})
        assert result["equal_split"] is True

    def test_pareto_efficient(self, model):
        result = model.compute({"surplus": 10.0, "d1": 1.0, "d2": 1.0})
        assert result["is_pareto"] is True

    def test_nash_product_positive(self, model):
        result = model.compute({"surplus": 10.0, "d1": 1.0, "d2": 1.0})
        assert result["nash_product"] > 0

    def test_u1_plus_u2_equals_surplus(self, model):
        result = model.compute({"surplus": 12.0, "d1": 2.0, "d2": 2.0})
        assert abs(result["u1_star"] + result["u2_star"] - 12.0) < 1e-9

    def test_asymmetric_more_to_less_disagreement(self, model):
        # d2 > d1: party 2 has higher disagreement → Nash gives party 2 more (equal surplus split over disagreement)
        # u1* = (S+d1-d2)/2 = (10+1-3)/2 = 4; u2* = (S+d2-d1)/2 = (10+3-1)/2 = 6
        result = model.compute({"surplus": 10.0, "d1": 1.0, "d2": 3.0})
        assert result["u2_star"] > result["u1_star"]

    def test_no_surplus_fallback(self, model):
        result = model.compute({"surplus": 2.0, "d1": 1.5, "d2": 1.5})
        assert result["nash_product"] == 0.0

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
