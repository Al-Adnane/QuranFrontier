#!/usr/bin/env python3
"""Tests for AlHujuratSocialDistance (QSM-349)."""
import pytest
from science.al_hujurat_social_distance.al_hujurat_social_distance import AlHujuratSocialDistance


class TestAlHujuratSocialDistance:

    @pytest.fixture
    def model(self):
        return AlHujuratSocialDistance()

    def test_initialization(self, model):
        assert model.model_id == "QSM-349"
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({"n_tribes": 3, "inter_connections": [0.1, 0.2, 0.15], "intra_density": 0.8})
        for key in ("modularity", "n_communities", "bridging_score", "hujurat_score"):
            assert key in result

    def test_n_communities_matches_n_tribes(self, model):
        result = model.compute({"n_tribes": 4, "inter_connections": [], "intra_density": 0.7})
        assert result["n_communities"] == 4

    def test_bridging_in_range(self, model):
        result = model.compute({"n_tribes": 3, "inter_connections": [0.3, 0.3, 0.3], "intra_density": 0.8})
        assert 0.0 <= result["bridging_score"] <= 1.0

    def test_hujurat_score_range(self, model):
        result = model.compute({"n_tribes": 2, "inter_connections": [0.5], "intra_density": 0.9})
        assert 0.0 <= result["hujurat_score"] <= 1.0

    def test_modularity_is_float(self, model):
        result = model.compute({"n_tribes": 3, "inter_connections": [0.1, 0.1, 0.1], "intra_density": 0.9})
        assert isinstance(result["modularity"], float)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-349"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_single_tribe_zero_bridging(self, model):
        result = model.compute({"n_tribes": 1, "inter_connections": [], "intra_density": 0.8})
        assert result["bridging_score"] == 0.0

    def test_high_inter_high_bridging(self, model):
        r_low = model.compute({"n_tribes": 2, "inter_connections": [0.01], "intra_density": 0.9})
        r_high = model.compute({"n_tribes": 2, "inter_connections": [0.9], "intra_density": 0.9})
        assert r_high["bridging_score"] > r_low["bridging_score"]
