#!/usr/bin/env python3
"""Tests for FitrahInnateLearningTopology (QSM-547)."""
import pytest
from science.fitrah_innate_learning_topology.fitrah_innate_learning_topology import (
    FitrahInnateLearningTopology,
)


class TestFitrahInnateLearningTopology:

    @pytest.fixture
    def model(self):
        return FitrahInnateLearningTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-547"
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
        for key in ("q_next", "mean_fitness", "mean_fitness_next", "fitrah_index", "converging"):
            assert key in result

    def test_frequencies_sum_to_one(self, model):
        result = model.compute({"frequencies": [0.3, 0.4, 0.3], "fitnesses": [0.5, 1.0, 0.7]})
        assert abs(sum(result["q_next"]) - 1.0) < 1e-9

    def test_mean_fitness_nondecreasing(self, model):
        result = model.compute({"frequencies": [0.5, 0.3, 0.2], "fitnesses": [0.3, 0.8, 0.5]})
        assert result["converging"] is True

    def test_fitrah_index_is_max_fitness(self, model):
        fitnesses = [0.5, 1.0, 0.7]
        result = model.compute({"frequencies": [0.3, 0.3, 0.4], "fitnesses": fitnesses})
        assert result["fitrah_index"] == 1  # index of max fitness 1.0

    def test_high_fitness_frequency_grows(self, model):
        result = model.compute({"frequencies": [0.5, 0.5], "fitnesses": [0.2, 0.8], "dt": 0.5})
        # Second trait (higher fitness) should gain frequency
        assert result["q_next"][1] >= result["q_next"][0]

    def test_equal_fitness_no_change(self, model):
        result = model.compute({"frequencies": [0.5, 0.5], "fitnesses": [1.0, 1.0]})
        assert abs(result["q_next"][0] - 0.5) < 1e-9

    def test_frequencies_nonneg(self, model):
        result = model.compute({"frequencies": [0.1, 0.8, 0.1], "fitnesses": [0.0, 1.0, 0.5]})
        assert all(q >= 0 for q in result["q_next"])

    def test_default_inputs(self, model):
        result = model.compute({})
        assert len(result["q_next"]) > 0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-547"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
