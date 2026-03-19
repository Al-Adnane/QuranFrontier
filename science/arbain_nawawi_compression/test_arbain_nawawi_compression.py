#!/usr/bin/env python3
"""Tests for ArbainNawawiCompression (QSM-450)."""
import pytest
from science.arbain_nawawi_compression.arbain_nawawi_compression import ArbainNawawiCompression


class TestArbainNawawiCompression:

    @pytest.fixture
    def model(self):
        return ArbainNawawiCompression()

    def test_initialization(self, model):
        assert model.model_id == "QSM-450"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("MDL" in s or "coverage" in s.lower() or "redundancy" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_hadiths": 40, "topics": ["intentions", "prayer"] * 20})
        for key in ("topic_coverage", "redundancy", "mdl_score", "compression_ratio", "arbain_score"):
            assert key in result

    def test_full_coverage(self, model):
        canonical = model.CANONICAL_TOPICS + model.CANONICAL_TOPICS[:20]
        result = model.compute({"n_hadiths": 40, "topics": canonical})
        assert result["topic_coverage"] == 1.0

    def test_high_redundancy_same_topic(self, model):
        result = model.compute({"n_hadiths": 10, "topics": ["intentions"] * 10})
        assert result["redundancy"] > 0.5

    def test_arbain_score_range(self, model):
        result = model.compute({"n_hadiths": 20})
        assert 0.0 <= result["arbain_score"] <= 1.0

    def test_topic_coverage_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["topic_coverage"] <= 1.0

    def test_redundancy_range(self, model):
        result = model.compute({"n_hadiths": 15, "topics": model.CANONICAL_TOPICS[:15]})
        assert 0.0 <= result["redundancy"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-450"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Nawawi" in model.islamic_source or "Hadith" in model.islamic_source

    def test_nawawi_count_is_40(self, model):
        assert model.NAWAWI_COUNT == 40
