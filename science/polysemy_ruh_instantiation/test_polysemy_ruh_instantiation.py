#!/usr/bin/env python3
"""Tests for PolysemyRuhInstantiation (QSM-722)."""
import pytest
from science.polysemy_ruh_instantiation.polysemy_ruh_instantiation import PolysemyRuhInstantiation


class TestPolysemyRuhInstantiation:

    @pytest.fixture
    def model(self):
        return PolysemyRuhInstantiation()

    def test_initialization(self, model):
        assert model.model_id == "QSM-722"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الشعراء" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("coerce" in s.lower() or "lambda" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"context_markers": ["amin"]})
        for key in ("instantiation", "type_signature", "coercion_path", "specificity_score"):
            assert key in result

    def test_amin_yields_jibreel(self, model):
        result = model.compute({"context_markers": ["amin"]})
        assert result["instantiation"] == "Jibreel"

    def test_revelation_yields_wahy(self, model):
        result = model.compute({"context_markers": ["revelation"]})
        assert result["instantiation"] == "Wahy"

    def test_mercy_yields_rahma(self, model):
        result = model.compute({"context_markers": ["mercy"]})
        assert result["instantiation"] == "Rahma"

    def test_life_yields_hayat(self, model):
        result = model.compute({"context_markers": ["life"]})
        assert result["instantiation"] == "Hayat"

    def test_specificity_range(self, model):
        result = model.compute({"context_markers": ["mercy"]})
        assert 0.0 <= result["specificity_score"] <= 1.0

    def test_amin_max_specificity(self, model):
        result = model.compute({"context_markers": ["amin"]})
        assert result["specificity_score"] == 1.0

    def test_coercion_path_is_list(self, model):
        result = model.compute({"context_markers": ["amin"]})
        assert isinstance(result["coercion_path"], list)
        assert len(result["coercion_path"]) > 0

    def test_no_markers_returns_default(self, model):
        result = model.compute({"context_markers": []})
        assert result["instantiation"] is not None
        assert result["specificity_score"] >= 0.0

    def test_type_signature_is_string(self, model):
        result = model.compute({"context_markers": ["amin"]})
        assert isinstance(result["type_signature"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
