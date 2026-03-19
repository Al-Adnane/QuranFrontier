#!/usr/bin/env python3
"""Tests for AlTinGrowthCurve (QSM-395)."""
import pytest
from science.al_tin_growth_curve.al_tin_growth_curve import AlTinGrowthCurve


class TestAlTinGrowthCurve:

    @pytest.fixture
    def model(self):
        return AlTinGrowthCurve()

    def test_initialization(self, model):
        assert model.model_id == "QSM-395"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Gompertz" in s or "gompertz" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"t_values": [0, 5, 10], "K": 1000.0, "b": 3.0, "c": 0.3})
        for key in ("populations", "inflection_time", "max_growth_rate", "tin_score"):
            assert key in result

    def test_populations_positive(self, model):
        result = model.compute({"t_values": [0, 5, 10, 20], "K": 500.0})
        assert all(p > 0 for p in result["populations"])

    def test_monotone_increasing(self, model):
        result = model.compute({"t_values": [0, 5, 10, 20], "K": 1000.0, "b": 3.0, "c": 0.3})
        pops = result["populations"]
        assert all(pops[i] < pops[i+1] for i in range(len(pops)-1))

    def test_approaches_carrying_capacity(self, model):
        result = model.compute({"t_values": [1000.0], "K": 1000.0, "b": 3.0, "c": 0.3})
        assert result["populations"][0] > 999.0

    def test_inflection_time_formula(self, model):
        import math
        result = model.compute({"K": 1000.0, "b": 3.0, "c": 0.3})
        expected = math.log(3.0) / 0.3
        assert abs(result["inflection_time"] - expected) < 0.001

    def test_tin_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["tin_score"] <= 1.0

    def test_higher_K_higher_max_rate(self, model):
        r_low = model.compute({"K": 500.0, "c": 0.3})
        r_high = model.compute({"K": 2000.0, "c": 0.3})
        assert r_high["max_growth_rate"] > r_low["max_growth_rate"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-395"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "95" in model.islamic_source
