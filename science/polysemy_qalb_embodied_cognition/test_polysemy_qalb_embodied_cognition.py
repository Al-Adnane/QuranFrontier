#!/usr/bin/env python3
"""Tests for PolysemyQalbEmbodiedCognition (QSM-732)."""
import pytest
from science.polysemy_qalb_embodied_cognition.polysemy_qalb_embodied_cognition import (
    PolysemyQalbEmbodiedCognition,
)


class TestPolysemyQalbEmbodiedCognition:

    @pytest.fixture
    def model(self):
        return PolysemyQalbEmbodiedCognition()

    def test_initialization(self, model):
        assert model.model_id == "QSM-732"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "محمد" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("metonymy" in s.lower() or "container" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"usage_context": "cognitive", "locked": False})
        for key in ("qalb_sense", "metonymy_type", "cognitive_access", "sealing_index"):
            assert key in result

    def test_locked_sealing_one(self, model):
        result = model.compute({"usage_context": "cognitive", "locked": True})
        assert result["sealing_index"] == 1.0

    def test_locked_access_zero(self, model):
        result = model.compute({"usage_context": "cognitive", "locked": True})
        assert result["cognitive_access"] == 0.0

    def test_unlocked_access_one(self, model):
        result = model.compute({"usage_context": "cognitive", "locked": False})
        assert result["cognitive_access"] == 1.0

    def test_transformative_turning(self, model):
        result = model.compute({"usage_context": "transformative"})
        assert result["qalb_sense"] == "turning"

    def test_access_sealing_complement(self, model):
        result = model.compute({"usage_context": "spiritual", "locked": True})
        assert abs(result["cognitive_access"] + result["sealing_index"] - 1.0) < 1e-9

    def test_physical_yields_heart_organ(self, model):
        result = model.compute({"usage_context": "physical"})
        assert result["qalb_sense"] == "heart_organ"

    def test_cognitive_yields_intellect(self, model):
        result = model.compute({"usage_context": "cognitive"})
        assert result["qalb_sense"] == "intellect"

    def test_metonymy_type_is_string(self, model):
        result = model.compute({"usage_context": "spiritual"})
        assert isinstance(result["metonymy_type"], str)
        assert len(result["metonymy_type"]) > 0

    def test_sealing_index_range(self, model):
        for locked in [True, False]:
            result = model.compute({"locked": locked})
            assert 0.0 <= result["sealing_index"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
