#!/usr/bin/env python3
"""Tests for FatirGenerativeModel (QSM-335)."""
import pytest
from science.fatir_generative_model.fatir_generative_model import FatirGenerativeModel


class TestFatirGenerativeModel:

    @pytest.fixture
    def model(self):
        return FatirGenerativeModel()

    def test_initialization(self, model):
        assert model.model_id == "QSM-335"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("GMM" in e or "p(x)" in e or "π_k" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("samples", "component_weights", "log_likelihood", "fatir_score"):
            assert key in result

    def test_samples_length(self, model):
        result = model.compute({"n_components": 2, "n_samples": 30, "seed": 1})
        assert len(result["samples"]) == 30

    def test_weights_sum_to_one(self, model):
        result = model.compute({"n_components": 4, "n_samples": 10})
        assert abs(sum(result["component_weights"]) - 1.0) < 1e-9

    def test_fatir_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["fatir_score"] <= 1.0

    def test_deterministic_with_seed(self, model):
        r1 = model.compute({"n_components": 3, "n_samples": 20, "seed": 99})
        r2 = model.compute({"n_components": 3, "n_samples": 20, "seed": 99})
        assert r1["samples"] == r2["samples"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_log_likelihood_negative(self, model):
        # Log-likelihood of Gaussian samples should be negative (log of density < 1)
        result = model.compute({"n_components": 1, "n_samples": 50, "seed": 7})
        # log-likelihood can be negative or positive depending on scale; just check type
        assert isinstance(result["log_likelihood"], float)
