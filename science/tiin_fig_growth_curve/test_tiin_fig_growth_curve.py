#!/usr/bin/env python3
"""Tests for TiinFigGrowthCurve (QSM-624)."""
import pytest
from science.tiin_fig_growth_curve.tiin_fig_growth_curve import TiinFigGrowthCurve


class TestTiinFigGrowthCurve:

    @pytest.fixture
    def model(self):
        return TiinFigGrowthCurve()

    def test_initialization(self, model):
        assert model.model_id == "QSM-624"
        assert model.name is not None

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
        result = model.compute({})
        for key in ("weights", "inflection_weight", "max_growth_rate", "W_max"):
            assert key in result

    def test_inflection_at_half_max(self, model):
        result = model.compute({"W_max": 40.0, "k": 0.15, "t0": 30.0,
                                  "t_values": [30.0]})
        assert abs(result["weights"][0] - 20.0) < 1e-9

    def test_monotone_growth(self, model):
        result = model.compute({})
        w = result["weights"]
        assert all(w[i] <= w[i+1] for i in range(len(w)-1))

    def test_weights_bounded(self, model):
        result = model.compute({"W_max": 40.0})
        assert all(0.0 <= wi <= 40.0 for wi in result["weights"])

    def test_inflection_weight_half_wmax(self, model):
        result = model.compute({"W_max": 60.0})
        assert result["inflection_weight"] == 30.0

    def test_max_growth_rate_positive(self, model):
        result = model.compute({})
        assert result["max_growth_rate"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
