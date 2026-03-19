#!/usr/bin/env python3
"""Tests for TawheedTerminalCategory (QSM-666)."""
import pytest
from science.tawheed_terminal_category.tawheed_terminal_category import TawheedTerminalCategory


class TestTawheedTerminalCategory:

    @pytest.fixture
    def model(self):
        return TawheedTerminalCategory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-666"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("is_terminal", "unity_score", "tawhid_index"):
            assert key in result

    def test_terminal_case(self, model):
        result = model.compute({"n_objects": 4, "candidate_homs": [1, 1, 1, 1]})
        assert result["is_terminal"] is True
        assert abs(result["tawhid_index"] - 1.0) < 1e-9

    def test_non_terminal_case(self, model):
        result = model.compute({"n_objects": 3, "candidate_homs": [1, 2, 1]})
        assert result["is_terminal"] is False

    def test_unity_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["unity_score"] <= 1.0

    def test_tawhid_index_range(self, model):
        result = model.compute({"candidate_homs": [1, 2, 3]})
        assert 0.0 <= result["tawhid_index"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0
