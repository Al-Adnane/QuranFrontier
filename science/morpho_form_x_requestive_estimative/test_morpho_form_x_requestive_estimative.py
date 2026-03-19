#!/usr/bin/env python3
"""Tests for MorphoFormXRequestiveEstimative (QSM-768)."""
import pytest
from science.morpho_form_x_requestive_estimative.morpho_form_x_requestive_estimative import (
    MorphoFormXRequestiveEstimative,
)


class TestMorphoFormXRequestiveEstimative:

    @pytest.fixture
    def model(self):
        return MorphoFormXRequestiveEstimative()

    def test_initialization(self, model):
        assert model.model_id == "QSM-768"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"semantic_subtype": "requestive", "subject": "a", "target": "b"})
        for key in ("form_x_meaning", "modal_operator", "deontic_force", "estimation_target"):
            assert key in result

    def test_requestive_operator(self, model):
        result = model.compute({"semantic_subtype": "requestive", "subject": "a", "target": "b"})
        assert result["modal_operator"] == "REQUEST"
        assert result["deontic_force"] == 0.8

    def test_estimative_operator(self, model):
        result = model.compute({"semantic_subtype": "estimative", "subject": "a", "target": "b"})
        assert result["modal_operator"] == "ESTIMATE"
        assert result["deontic_force"] == 0.5

    def test_inchoative_operator(self, model):
        result = model.compute({"semantic_subtype": "inchoative", "subject": "a", "target": "b"})
        assert result["modal_operator"] == "BECOME"
        assert result["deontic_force"] == 0.3

    def test_invalid_subtype_defaults_requestive(self, model):
        result = model.compute({"semantic_subtype": "unknown", "subject": "a", "target": "b"})
        assert result["modal_operator"] == "REQUEST"

    def test_estimation_target_matches(self, model):
        result = model.compute({"semantic_subtype": "estimative", "subject": "a", "target": "foo"})
        assert result["estimation_target"] == "foo"

    def test_deontic_force_decreasing(self, model):
        r1 = model.compute({"semantic_subtype": "requestive", "subject": "a", "target": "b"})
        r2 = model.compute({"semantic_subtype": "estimative", "subject": "a", "target": "b"})
        r3 = model.compute({"semantic_subtype": "inchoative", "subject": "a", "target": "b"})
        assert r1["deontic_force"] > r2["deontic_force"] > r3["deontic_force"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0
