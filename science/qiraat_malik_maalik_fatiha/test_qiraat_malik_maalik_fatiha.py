#!/usr/bin/env python3
"""Tests for QiraatMalikMaalikFatiha (QSM-700)."""
import pytest
from science.qiraat_malik_maalik_fatiha.qiraat_malik_maalik_fatiha import QiraatMalikMaalikFatiha


class TestQiraatMalikMaalikFatiha:

    @pytest.fixture
    def model(self):
        return QiraatMalikMaalikFatiha()

    def test_initialization(self, model):
        assert model.model_id == "QSM-700"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الفاتحة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("DAG" in s or "Bayesian" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"qiraa": "hafs", "context_features": [0.5, 0.5, 0.5, 0.5, 0.5]})
        for key in ("dominant_meaning", "ownership_score", "sovereignty_score", "semantic_distance"):
            assert key in result

    def test_hafs_gives_king_meaning(self, model):
        result = model.compute({"qiraa": "hafs", "context_features": [0.5] * 5})
        assert "king" in result["dominant_meaning"] or "sovereignty" in result["dominant_meaning"]

    def test_warsh_gives_owner_meaning(self, model):
        result = model.compute({"qiraa": "warsh", "context_features": [0.5] * 5})
        assert "owner" in result["dominant_meaning"] or "possession" in result["dominant_meaning"]

    def test_scores_bounded(self, model):
        result = model.compute({"qiraa": "hafs", "context_features": [0.8, 0.3, 0.5, 0.7, 0.2]})
        assert 0.0 <= result["sovereignty_score"] <= 1.0
        assert 0.0 <= result["ownership_score"] <= 1.0

    def test_semantic_distance_nonneg(self, model):
        result = model.compute({"qiraa": "warsh", "context_features": [0.1, 0.9, 0.4, 0.6, 0.3]})
        assert result["semantic_distance"] >= 0.0

    def test_semantic_distance_equals_abs_diff(self, model):
        result = model.compute({"qiraa": "hafs", "context_features": [0.5] * 5})
        expected = abs(result["sovereignty_score"] - result["ownership_score"])
        assert abs(result["semantic_distance"] - expected) < 1e-5

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["dominant_meaning"] in ("malik_king_sovereignty", "maalik_owner_possession")

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
