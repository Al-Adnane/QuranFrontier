#!/usr/bin/env python3
"""Tests for AlKahfFourStories (QSM-318)."""
import pytest
from science.al_kahf_four_stories.al_kahf_four_stories import AlKahfFourStories


class TestAlKahfFourStories:

    @pytest.fixture
    def model(self):
        return AlKahfFourStories()

    def test_initialization(self, model):
        assert model.model_id == "QSM-318"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("K-means" in s or "Σ" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("cluster_labels", "centroids", "inertia", "kahf_score"):
            assert key in result

    def test_default_four_labels(self, model):
        result = model.compute({})
        assert len(result["cluster_labels"]) == 4

    def test_inertia_non_negative(self, model):
        result = model.compute({})
        assert result["inertia"] >= 0.0

    def test_kahf_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["kahf_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_custom_stories(self, model):
        stories = [
            {"type": "patience", "outcome": "salvation", "duration": 10},
            {"type": "power", "outcome": "containment", "duration": 5},
            {"type": "knowledge", "outcome": "wisdom", "duration": None},
            {"type": "gratitude", "outcome": "loss", "duration": 2},
        ]
        result = model.compute({"stories": stories})
        assert len(result["cluster_labels"]) == 4

    def test_centroids_length(self, model):
        result = model.compute({})
        assert len(result["centroids"]) <= 4
