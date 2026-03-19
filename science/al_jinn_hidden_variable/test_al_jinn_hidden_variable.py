#!/usr/bin/env python3
"""Tests for AlJinnHiddenVariable (QSM-372)."""
import pytest
from science.al_jinn_hidden_variable.al_jinn_hidden_variable import AlJinnHiddenVariable


class TestAlJinnHiddenVariable:

    @pytest.fixture
    def model(self):
        return AlJinnHiddenVariable()

    def test_initialization(self, model):
        assert model.model_id == "QSM-372"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert any("EM" in s or "Gaussian" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("p(x)" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("hidden_means", "hidden_weights", "log_likelihood", "jinn_score"):
            assert key in result

    def test_weights_sum_to_one(self, model):
        result = model.compute({"observations": [1.0, 2.0, 5.0, 6.0], "n_hidden": 2})
        assert abs(sum(result["hidden_weights"]) - 1.0) < 1e-6

    def test_correct_number_of_components(self, model):
        result = model.compute({"observations": [1.0, 2.0, 5.0, 6.0, 10.0], "n_hidden": 3})
        assert len(result["hidden_means"]) == 3

    def test_log_likelihood_negative(self, model):
        result = model.compute({"observations": [0.0, 1.0, 2.0, 3.0], "n_hidden": 2})
        assert result["log_likelihood"] < 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-372"
