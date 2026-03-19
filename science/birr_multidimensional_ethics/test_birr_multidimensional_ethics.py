#!/usr/bin/env python3
"""Tests for BirrMultidimensionalEthics (QSM-436)."""
import pytest
from science.birr_multidimensional_ethics.birr_multidimensional_ethics import BirrMultidimensionalEthics


class TestBirrMultidimensionalEthics:

    @pytest.fixture
    def model(self):
        return BirrMultidimensionalEthics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-436"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("birr" in s.lower() or "Pareto" in s or "weight" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({
            "ethics_dimensions": {"belief": 0.8, "worship": 0.7, "charity": 0.6,
                                   "patience": 0.9, "truthfulness": 0.75},
        })
        for key in ("dimension_scores", "weighted_sum", "pareto_optimal", "birr_score"):
            assert key in result

    def test_perfect_dimensions_high_score(self, model):
        result = model.compute({
            "ethics_dimensions": {"belief": 1.0, "worship": 1.0, "charity": 1.0,
                                   "patience": 1.0, "truthfulness": 1.0},
        })
        assert result["birr_score"] > 0.9
        assert result["pareto_optimal"] is True

    def test_low_dimension_pareto_false(self, model):
        result = model.compute({
            "ethics_dimensions": {"belief": 0.1, "worship": 0.9, "charity": 0.9,
                                   "patience": 0.9, "truthfulness": 0.9},
        })
        assert result["pareto_optimal"] is False

    def test_birr_score_range(self, model):
        result = model.compute({
            "ethics_dimensions": {"belief": 0.5, "worship": 0.6, "charity": 0.7,
                                   "patience": 0.4, "truthfulness": 0.8},
        })
        assert 0.0 <= result["birr_score"] <= 1.0

    def test_weighted_sum_computed(self, model):
        result = model.compute({
            "ethics_dimensions": {"belief": 1.0, "worship": 1.0},
            "weights": {"belief": 1.0, "worship": 1.0},
        })
        assert abs(result["weighted_sum"] - 1.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-436"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_default_compute(self, model):
        result = model.compute({})
        assert result["birr_score"] >= 0.0
