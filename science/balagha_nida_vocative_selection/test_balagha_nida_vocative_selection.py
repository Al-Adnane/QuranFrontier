#!/usr/bin/env python3
"""Tests for BalaghaNidaVocativeSelection (QSM-791)."""
import pytest
from science.balagha_nida_vocative_selection.balagha_nida_vocative_selection import (
    BalaghaNidaVocativeSelection,
)


class TestBalaghaNidaVocativeSelection:

    @pytest.fixture
    def model(self):
        return BalaghaNidaVocativeSelection()

    def test_initialization(self, model):
        assert model.model_id == "QSM-791"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "النداء" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"particle": "ya", "addressee_type": "near"})
        for key in ("rhetorical_function", "distance_implied", "respect_level", "urgency"):
            assert key in result

    def test_legislative_address_ayyuha_generic(self, model):
        result = model.compute({"particle": "ayyuha", "addressee_type": "generic"})
        assert result["rhetorical_function"] == "legislative_address"
        assert result["urgency"] == 1.0

    def test_near_small_distance(self, model):
        result = model.compute({"particle": "ya", "addressee_type": "near"})
        assert result["distance_implied"] < 0.5

    def test_far_large_distance(self, model):
        result = model.compute({"particle": "ya", "addressee_type": "far"})
        assert result["distance_implied"] > 0.5

    def test_urgency_range(self, model):
        for p in ("ya", "ayyuha", "ay"):
            for a in ("near", "far", "generic", "specific"):
                r = model.compute({"particle": p, "addressee_type": a})
                assert 0.0 <= r["urgency"] <= 1.0

    def test_respect_level_range(self, model):
        result = model.compute({"particle": "ayyuha", "addressee_type": "specific"})
        assert 0.0 <= result["respect_level"] <= 1.0

    def test_invalid_particle_defaults(self, model):
        result = model.compute({"particle": "aya", "addressee_type": "near"})
        assert isinstance(result, dict)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
