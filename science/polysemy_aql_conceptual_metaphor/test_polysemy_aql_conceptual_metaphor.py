#!/usr/bin/env python3
"""Tests for PolysemyAqlConceptualMetaphor (QSM-723)."""
import pytest
from science.polysemy_aql_conceptual_metaphor.polysemy_aql_conceptual_metaphor import (
    PolysemyAqlConceptualMetaphor,
)


class TestPolysemyAqlConceptualMetaphor:

    @pytest.fixture
    def model(self):
        return PolysemyAqlConceptualMetaphor()

    def test_initialization(self, model):
        assert model.model_id == "QSM-723"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("schema" in s.lower() or "metaphor" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"usage_domain": "cognitive", "object": "verse"})
        for key in ("primary_meaning", "metaphor_source", "metaphor_target", "image_schema", "abstraction_level"):
            assert key in result

    def test_physical_yields_bind(self, model):
        result = model.compute({"usage_domain": "physical", "object": "camel"})
        assert result["primary_meaning"] == "bind"

    def test_cognitive_yields_understand(self, model):
        result = model.compute({"usage_domain": "cognitive"})
        assert result["primary_meaning"] == "understand"

    def test_legal_yields_blood_money(self, model):
        result = model.compute({"usage_domain": "legal"})
        assert result["primary_meaning"] == "blood_money"

    def test_moral_yields_self_restraint(self, model):
        result = model.compute({"usage_domain": "moral"})
        assert result["primary_meaning"] == "self_restraint"

    def test_abstraction_level_range(self, model):
        for domain in ["physical", "cognitive", "legal", "moral"]:
            result = model.compute({"usage_domain": domain})
            assert 0 <= result["abstraction_level"] <= 3

    def test_physical_abstraction_zero(self, model):
        result = model.compute({"usage_domain": "physical"})
        assert result["abstraction_level"] == 0

    def test_moral_abstraction_three(self, model):
        result = model.compute({"usage_domain": "moral"})
        assert result["abstraction_level"] == 3

    def test_container_schema_all_domains(self, model):
        for domain in ["physical", "cognitive", "legal", "moral"]:
            result = model.compute({"usage_domain": domain})
            assert result["image_schema"] == "CONTAINER"

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
