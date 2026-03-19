#!/usr/bin/env python3
"""Tests for PolysemyFatrDerivationalGraph (QSM-726)."""
import pytest
from science.polysemy_fatr_derivational_graph.polysemy_fatr_derivational_graph import (
    PolysemyFatrDerivationalGraph,
)


class TestPolysemyFatrDerivationalGraph:

    @pytest.fixture
    def model(self):
        return PolysemyFatrDerivationalGraph()

    def test_initialization(self, model):
        assert model.model_id == "QSM-726"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "الروم" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("graph" in s.lower() or "path" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"derived_form": "fitra"})
        for key in ("root_meaning", "derived_meaning", "semantic_path", "distance"):
            assert key in result

    def test_fatr_distance_zero(self, model):
        result = model.compute({"derived_form": "fatr"})
        assert result["distance"] == 0.0

    def test_fitra_distance_one(self, model):
        result = model.compute({"derived_form": "fitra"})
        assert result["distance"] == 1.0

    def test_iftaar_distance_two(self, model):
        result = model.compute({"derived_form": "iftaar"})
        assert result["distance"] == 2.0

    def test_fitra_innate_nature(self, model):
        result = model.compute({"derived_form": "fitra"})
        assert "innate" in result["derived_meaning"]

    def test_iftaar_fast_breaking(self, model):
        result = model.compute({"derived_form": "iftaar"})
        assert "fast" in result["derived_meaning"]

    def test_semantic_path_is_list(self, model):
        result = model.compute({"derived_form": "fitra"})
        assert isinstance(result["semantic_path"], list)
        assert len(result["semantic_path"]) > 0

    def test_context_fast_detects_iftaar(self, model):
        result = model.compute({"derived_form": "unknown", "context": "fast breaking in Ramadan"})
        assert result["derived_meaning"] == "fast-breaking"

    def test_distance_monotone(self, model):
        r_fatr = model.compute({"derived_form": "fatr"})
        r_fitra = model.compute({"derived_form": "fitra"})
        r_iftaar = model.compute({"derived_form": "iftaar"})
        assert r_fatr["distance"] < r_fitra["distance"] < r_iftaar["distance"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
