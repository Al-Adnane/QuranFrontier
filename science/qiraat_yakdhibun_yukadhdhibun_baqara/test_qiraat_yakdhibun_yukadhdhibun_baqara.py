#!/usr/bin/env python3
"""Tests for QiraatYakdhibunYukadhdhibunBaqara (QSM-701)."""
import pytest
from science.qiraat_yakdhibun_yukadhdhibun_baqara.qiraat_yakdhibun_yukadhdhibun_baqara import (
    QiraatYakdhibunYukadhdhibunBaqara,
)


class TestQiraatYakdhibunYukadhdhibunBaqara:

    @pytest.fixture
    def model(self):
        return QiraatYakdhibunYukadhdhibunBaqara()

    def test_initialization(self, model):
        assert model.model_id == "QSM-701"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Form" in s or "causativ" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"form": "form_i", "subject": "hypocrites", "object": "prophet"})
        for key in ("agent", "patient", "semantic_type", "causativity_delta"):
            assert key in result

    def test_form_i_active_lying(self, model):
        result = model.compute({"form": "form_i", "subject": "hypocrites", "object": "prophet"})
        assert result["semantic_type"] == "active_lying"
        assert result["causativity_delta"] == 0.0

    def test_form_ii_causative_denial(self, model):
        result = model.compute({"form": "form_ii", "subject": "hypocrites", "object": "prophet"})
        assert result["semantic_type"] == "causative_denial"
        assert result["causativity_delta"] == 1.0

    def test_form_i_self_directed(self, model):
        result = model.compute({"form": "form_i", "subject": "X", "object": "Y"})
        assert result["patient"] == result["agent"]

    def test_form_ii_other_directed(self, model):
        result = model.compute({"form": "form_ii", "subject": "X", "object": "Y"})
        assert result["patient"] == "Y"
        assert result["agent"] == "X"
        assert result["agent"] != result["patient"]

    def test_causativity_delta_range(self, model):
        r1 = model.compute({"form": "form_i"})
        r2 = model.compute({"form": "form_ii"})
        assert r1["causativity_delta"] in (0.0, 1.0)
        assert r2["causativity_delta"] in (0.0, 1.0)

    def test_default_inputs(self, model):
        result = model.compute({})
        assert "semantic_type" in result

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
