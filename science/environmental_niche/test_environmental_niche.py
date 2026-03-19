#!/usr/bin/env python3
"""Tests for EnvironmentalNiche (QSM-661)."""
import pytest
from science.environmental_niche.environmental_niche import EnvironmentalNiche


class TestEnvironmentalNiche:

    @pytest.fixture
    def model(self):
        return EnvironmentalNiche()

    def test_initialization(self, model):
        assert model.model_id == "QSM-661"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("niche" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"fitnesses": [0.8, 0.9], "frequencies": [0.5, 0.5]})
        for key in ("mean_fitness", "niche_width", "niche_width_std"):
            assert key in result

    def test_uniform_niche_width(self, model):
        n = 4
        result = model.compute({"fitnesses": [1.0]*n, "frequencies": [0.25]*n})
        assert abs(result["niche_width"] - n) < 1e-9

    def test_specialist_niche_width(self, model):
        result = model.compute({"fitnesses": [1.0, 0.0], "frequencies": [1.0, 0.0]})
        assert abs(result["niche_width"] - 1.0) < 1e-9

    def test_niche_width_std_range(self, model):
        result = model.compute({})
        assert 0.0 < result["niche_width_std"] <= 1.0

    def test_mean_fitness_positive(self, model):
        result = model.compute({"fitnesses": [0.8, 0.9], "frequencies": [0.5, 0.5]})
        assert result["mean_fitness"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
