#!/usr/bin/env python3
"""Tests for QiraatPronominalBindingScope (QSM-709)."""
import pytest
from science.qiraat_pronominal_binding_scope.qiraat_pronominal_binding_scope import (
    QiraatPronominalBindingScope,
)


class TestQiraatPronominalBindingScope:

    @pytest.fixture
    def model(self):
        return QiraatPronominalBindingScope()

    def test_initialization(self, model):
        assert model.model_id == "QSM-709"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الضمائر" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("binding" in s.lower() or "Binding" in s or "c-command" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"pronoun": "3sg", "antecedent_candidates": ["Allah"]})
        for key in ("resolved_referent", "binding_distance", "c_command", "ambiguity_score"):
            assert key in result

    def test_single_candidate_no_ambiguity(self, model):
        result = model.compute({"pronoun": "3sg", "antecedent_candidates": ["Allah"]})
        assert result["ambiguity_score"] == 0.0
        assert result["c_command"] is True

    def test_multiple_candidates_ambiguous(self, model):
        result = model.compute({"pronoun": "3sg", "antecedent_candidates": ["A", "B", "C"]})
        assert result["ambiguity_score"] > 0.0
        assert result["c_command"] is False

    def test_ambiguity_monotone(self, model):
        r2 = model.compute({"antecedent_candidates": ["A", "B"]})
        r3 = model.compute({"antecedent_candidates": ["A", "B", "C"]})
        assert r3["ambiguity_score"] > r2["ambiguity_score"]

    def test_resolved_first_candidate(self, model):
        result = model.compute({"antecedent_candidates": ["Allah", "Jibreel"]})
        assert result["resolved_referent"] == "Allah"

    def test_binding_distance_nonneg(self, model):
        result = model.compute({"antecedent_candidates": ["Allah"]})
        assert result["binding_distance"] >= 0

    def test_ambiguity_nonneg(self, model):
        result = model.compute({"antecedent_candidates": ["A", "B"]})
        assert result["ambiguity_score"] >= 0.0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert "resolved_referent" in result

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
