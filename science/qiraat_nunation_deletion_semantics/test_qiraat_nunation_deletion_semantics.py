#!/usr/bin/env python3
"""Tests for QiraatNunationDeletionSemantics (QSM-717)."""
import pytest
from science.qiraat_nunation_deletion_semantics.qiraat_nunation_deletion_semantics import (
    QiraatNunationDeletionSemantics,
)


class TestQiraatNunationDeletionSemantics:

    @pytest.fixture
    def model(self):
        return QiraatNunationDeletionSemantics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-717"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "التنوين" in model.islamic_source or "الوقف" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("definiteness" in s.lower() or "DEF" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"nunation_present": True, "pause_position": False, "case": "nom"})
        for key in ("definiteness", "referent_type", "boundary_effect", "prosodic_weight"):
            assert key in result

    def test_nunation_present_indefinite(self, model):
        result = model.compute({"nunation_present": True, "pause_position": False, "case": "nom"})
        assert result["definiteness"] == 0.2
        assert result["referent_type"] == "indefinite"

    def test_no_nunation_definite(self, model):
        result = model.compute({"nunation_present": False, "pause_position": False, "case": "nom"})
        assert result["definiteness"] == 1.0
        assert result["referent_type"] == "definite"

    def test_pause_reduces_prosodic_weight(self, model):
        r_pause = model.compute({"nunation_present": True, "pause_position": True, "case": "nom"})
        r_no_pause = model.compute({"nunation_present": True, "pause_position": False, "case": "nom"})
        assert r_pause["prosodic_weight"] < r_no_pause["prosodic_weight"]

    def test_pause_pause_generic_referent(self, model):
        result = model.compute({"nunation_present": True, "pause_position": True, "case": "nom"})
        assert result["referent_type"] == "pause-generic"

    def test_definiteness_range(self, model):
        for nunation in (True, False):
            for pause in (True, False):
                result = model.compute({"nunation_present": nunation, "pause_position": pause, "case": "acc"})
                assert 0.0 <= result["definiteness"] <= 1.0

    def test_prosodic_weight_positive(self, model):
        result = model.compute({"nunation_present": True, "pause_position": False, "case": "gen"})
        assert result["prosodic_weight"] > 0.0

    def test_boundary_effect_string(self, model):
        result = model.compute({"nunation_present": True, "pause_position": True, "case": "nom"})
        assert isinstance(result["boundary_effect"], str)
        assert len(result["boundary_effect"]) > 0

    def test_referent_type_string(self, model):
        result = model.compute({"nunation_present": False, "pause_position": False, "case": "acc"})
        assert isinstance(result["referent_type"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
