#!/usr/bin/env python3
"""Tests for the QasasNarrativeComplexity module (QSM-085)."""
import pytest
import math
from research.science.quran.qasas_narrative_complexity.qasas_narrative_complexity import QasasNarrativeComplexity


class TestQasasNarrativeComplexity:

    @pytest.fixture
    def model(self):
        return QasasNarrativeComplexity()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-085"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({
            "narrative_events": ["exile", "trial", "triumph"],
            "character_count": 3,
            "themes": ["justice", "mercy"],
        })
        assert "narrative_complexity" in result
        assert "information_density" in result
        assert "moral_coherence_score" in result
        assert "kolmogorov_bound" in result

    def test_narrative_complexity_nonnegative(self, model):
        result = model.compute({"narrative_events": ["a", "b", "c"], "character_count": 2})
        assert result["narrative_complexity"] >= 0

    def test_information_density_nonnegative(self, model):
        result = model.compute({"narrative_events": ["a", "b", "c"]})
        assert result["information_density"] >= 0

    def test_information_density_uniform(self, model):
        """Uniform event distribution has maximum entropy = log2(N)."""
        result = model.compute({"narrative_events": ["a", "b", "c", "d"]})
        assert abs(result["information_density"] - 2.0) < 1e-9

    def test_information_density_constant(self, model):
        """Constant event sequence has zero entropy."""
        result = model.compute({"narrative_events": ["a", "a", "a", "a"]})
        assert abs(result["information_density"]) < 1e-9

    def test_moral_coherence_range(self, model):
        result = model.compute({"themes": ["mercy", "justice", "mercy"]})
        assert 0.0 <= result["moral_coherence_score"] <= 1.0

    def test_moral_coherence_unique_themes(self, model):
        """All unique themes => higher coherence than all repeated."""
        unique = model.compute({"narrative_events": ["a"], "themes": ["mercy", "justice", "tawbah"]})
        repeated = model.compute({"narrative_events": ["a"], "themes": ["mercy", "mercy", "mercy"]})
        assert unique["moral_coherence_score"] >= repeated["moral_coherence_score"]

    def test_kolmogorov_bound_range(self, model):
        result = model.compute({"narrative_events": ["a", "b", "c", "d"]})
        assert 0.0 <= result["kolmogorov_bound"] <= 1.0

    def test_kolmogorov_constant_low(self, model):
        """Constant sequence is highly compressible => low Kolmogorov bound."""
        result = model.compute({"narrative_events": ["a"] * 20})
        assert result["kolmogorov_bound"] <= 0.2  # highly compressible

    def test_more_characters_more_complexity(self, model):
        events = ["a", "b", "c", "d"]
        r_few = model.compute({"narrative_events": events, "character_count": 1})
        r_many = model.compute({"narrative_events": events, "character_count": 10})
        assert r_many["narrative_complexity"] > r_few["narrative_complexity"]

    def test_empty_narrative_events(self, model):
        result = model.compute({"narrative_events": []})
        assert isinstance(result, dict)
        assert result["narrative_complexity"] >= 0

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0
