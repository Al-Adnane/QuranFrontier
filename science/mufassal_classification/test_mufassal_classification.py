#!/usr/bin/env python3
"""Tests for MufassalClassification (QSM-612)."""
import pytest
from science.mufassal_classification.mufassal_classification import MufassalClassification


class TestMufassalClassification:

    @pytest.fixture
    def model(self):
        return MufassalClassification()

    def test_initialization(self, model):
        assert model.model_id == "QSM-612"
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
        for key in ("predictions", "margin", "w_norm", "accuracy", "n_classified"):
            assert key in result

    def test_correct_classification(self, model):
        result = model.compute({
            "w": [1.0, 0.0],
            "b": 0.0,
            "points": [[3.0, 0.0], [-3.0, 0.0]],
            "labels": [1, -1],
        })
        assert result["accuracy"] == 1.0

    def test_margin_positive(self, model):
        result = model.compute({"w": [1.0, 0.0]})
        assert result["margin"] > 0

    def test_accuracy_in_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["accuracy"] <= 1.0

    def test_predictions_are_pm1(self, model):
        result = model.compute({})
        for p in result["predictions"]:
            assert p in (1, -1)

    def test_n_classified_correct(self, model):
        result = model.compute({
            "w": [1.0, 0.0],
            "points": [[1.0, 0.0], [2.0, 0.0], [-1.0, 0.0]],
            "labels": [1, 1, -1],
        })
        assert result["n_classified"] == 3

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
