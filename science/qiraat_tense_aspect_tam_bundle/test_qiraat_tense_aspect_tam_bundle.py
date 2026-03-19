#!/usr/bin/env python3
"""Tests for QiraatTenseAspectTamBundle (QSM-710)."""
import pytest
from science.qiraat_tense_aspect_tam_bundle.qiraat_tense_aspect_tam_bundle import (
    QiraatTenseAspectTamBundle,
)


class TestQiraatTenseAspectTamBundle:

    @pytest.fixture
    def model(self):
        return QiraatTenseAspectTamBundle()

    def test_initialization(self, model):
        assert model.model_id == "QSM-710"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "القراءات" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("fiber" in s.lower() or "TAM" in s or "bundle" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"tense": "past", "aspect": "perfective", "mood": "indicative"})
        for key in ("semantic_content", "temporal_location", "boundedness", "tam_vector"):
            assert key in result

    def test_perfective_bounded(self, model):
        result = model.compute({"aspect": "perfective"})
        assert result["boundedness"] is True

    def test_imperfective_unbounded(self, model):
        result = model.compute({"aspect": "imperfective"})
        assert result["boundedness"] is False

    def test_tam_vector_length(self, model):
        result = model.compute({"tense": "past", "aspect": "perfective", "mood": "indicative"})
        assert len(result["tam_vector"]) == 3

    def test_tam_vector_integers(self, model):
        result = model.compute({"tense": "present", "aspect": "imperfective", "mood": "subjunctive"})
        assert all(isinstance(x, int) for x in result["tam_vector"])

    def test_distinct_tam_specs(self, model):
        r1 = model.compute({"tense": "past", "aspect": "perfective", "mood": "indicative"})
        r2 = model.compute({"tense": "present", "aspect": "imperfective", "mood": "subjunctive"})
        assert r1["tam_vector"] != r2["tam_vector"]

    def test_temporal_location(self, model):
        result = model.compute({"tense": "future", "aspect": "imperfective", "mood": "jussive"})
        assert result["temporal_location"] == "future"

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["boundedness"] is True  # default: perfective

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
