#!/usr/bin/env python3
"""Tests for GhaybShahadahDuality (QSM-523)."""
import math
import pytest
from science.ghayb_shahadah_duality.ghayb_shahadah_duality import GhaybShahadahDuality


class TestGhaybShahadahDuality:

    @pytest.fixture
    def model(self):
        return GhaybShahadahDuality()

    @pytest.fixture
    def default_inputs(self):
        return {
            "alpha": 0.6, "beta": 0.8,
            "n_observations": 10, "collapse_threshold": 0.5,
            "seed": 42,
        }

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-523"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("ghayb" in s.lower() or "shahadah" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("initial_alpha", "initial_beta", "p_ghayb", "p_shahadah",
                    "initial_entropy", "final_alpha", "final_beta", "final_entropy",
                    "collapsed", "shahadah_count", "ghayb_count",
                    "normalization_check", "entropy_trace"):
            assert key in result, f"Missing key: {key}"

    def test_normalization(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["normalization_check"] < 1e-9

    def test_probabilities_sum_to_one(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert abs(result["p_ghayb"] + result["p_shahadah"] - 1.0) < 1e-9

    def test_initial_entropy_non_negative(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["initial_entropy"] >= 0.0

    def test_entropy_trace_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        n_obs = default_inputs["n_observations"]
        assert len(result["entropy_trace"]) == n_obs + 1

    def test_observation_counts_sum(self, model, default_inputs):
        result = model.compute(default_inputs)
        total = result["shahadah_count"] + result["ghayb_count"]
        assert total == default_inputs["n_observations"]

    def test_observed_p_shahadah_range(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert 0.0 <= result["observed_p_shahadah"] <= 1.0

    def test_collapsed_is_bool(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result["collapsed"], bool)

    def test_final_amplitudes_non_negative(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["final_alpha"] >= 0.0
        assert result["final_beta"] >= 0.0

    def test_zero_observations(self, model):
        result = model.compute({
            "alpha": 0.6, "beta": 0.8, "n_observations": 0,
            "collapse_threshold": 0.5, "seed": 0,
        })
        assert result["shahadah_count"] == 0
        assert result["ghayb_count"] == 0

    def test_unnormalized_inputs_normalized(self, model):
        # Large alpha and beta should still be normalized
        result = model.compute({
            "alpha": 3.0, "beta": 4.0, "n_observations": 5,
            "collapse_threshold": 0.9, "seed": 7,
        })
        assert result["normalization_check"] < 1e-9

    def test_pure_shahadah_state(self, model):
        # alpha=0, beta=1 → pure shahadah
        result = model.compute({
            "alpha": 0.0, "beta": 1.0, "n_observations": 5,
            "collapse_threshold": 0.5, "seed": 5,
        })
        assert abs(result["p_shahadah"] - 1.0) < 1e-9
        assert result["initial_entropy"] < 1e-9  # zero entropy for pure state

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-523"
