#!/usr/bin/env python3
"""Tests for GhuRfahParadiseDimensionalEmbedding (QSM-540)."""
import math
import pytest
from science.ghurfah_paradise_dimensional_embedding.ghurfah_paradise_dimensional_embedding import (
    GhuRfahParadiseDimensionalEmbedding,
)


class TestGhuRfahParadiseDimensionalEmbedding:

    @pytest.fixture
    def model(self):
        return GhuRfahParadiseDimensionalEmbedding()

    def test_initialization(self, model):
        assert model.model_id == "QSM-540"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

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
        for key in ("n_ball_volume", "ads_volume_factor", "chamber_ratio", "higher_dim"):
            assert key in result

    def test_higher_dim_flag_n6(self, model):
        result = model.compute({"dimensions": 6})
        assert result["higher_dim"] is True

    def test_higher_dim_flag_n4(self, model):
        result = model.compute({"dimensions": 4})
        assert result["higher_dim"] is False

    def test_volume_positive(self, model):
        result = model.compute({"dimensions": 5, "radius": 2.0})
        assert result["n_ball_volume"] > 0

    def test_3d_ball_volume(self, model):
        # 3-ball volume = (4/3)*pi*R^3
        result = model.compute({"dimensions": 3, "radius": 1.0})
        expected = 4.0 / 3.0 * math.pi
        assert abs(result["n_ball_volume"] - expected) < 1e-6

    def test_ads_volume_factor(self, model):
        result = model.compute({"dimensions": 4, "ads_length": 2.0})
        assert abs(result["ads_volume_factor"] - 16.0) < 1e-9

    def test_compactification_unity_at_n4(self, model):
        result = model.compute({"dimensions": 4, "radius": 1.0})
        assert result["compactification"] == 1.0

    def test_default_dimensions_is_higher(self, model):
        result = model.compute({})
        assert result["higher_dim"] is True

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-540"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0
