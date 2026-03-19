#!/usr/bin/env python3
"""Tests for PolysemyYadForceDynamics (QSM-733)."""
import math
import pytest
from science.polysemy_yad_force_dynamics.polysemy_yad_force_dynamics import (
    PolysemyYadForceDynamics,
)


class TestPolysemyYadForceDynamics:

    @pytest.fixture
    def model(self):
        return PolysemyYadForceDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-733"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "الفتح" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("force" in s.lower() or "agonist" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"referent": "divine", "domain": "power"})
        for key in ("yad_meaning", "force_role", "power_differential", "metaphor_schema"):
            assert key in result

    def test_divine_power_infinite(self, model):
        result = model.compute({"referent": "divine", "domain": "power"})
        assert result["power_differential"] == float("inf")

    def test_divine_gift_favor(self, model):
        result = model.compute({"referent": "divine", "domain": "gift"})
        assert result["yad_meaning"] == "divine_favor"

    def test_divine_ownership_dominion(self, model):
        result = model.compute({"referent": "divine", "domain": "ownership"})
        assert result["yad_meaning"] == "divine_dominion"

    def test_human_gift_finite(self, model):
        result = model.compute({"referent": "human", "domain": "gift"})
        assert result["power_differential"] != float("inf")

    def test_human_physical_hand_organ(self, model):
        result = model.compute({"referent": "human", "domain": "physical"})
        assert result["yad_meaning"] == "hand_organ"

    def test_metaphor_schema_is_string(self, model):
        result = model.compute({"referent": "divine", "domain": "power"})
        assert isinstance(result["metaphor_schema"], str)
        assert len(result["metaphor_schema"]) > 0

    def test_force_role_is_string(self, model):
        result = model.compute({"referent": "human", "domain": "work"})
        assert isinstance(result["force_role"], str)

    def test_divine_power_schema(self, model):
        result = model.compute({"referent": "divine", "domain": "power"})
        assert "POWER" in result["metaphor_schema"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
