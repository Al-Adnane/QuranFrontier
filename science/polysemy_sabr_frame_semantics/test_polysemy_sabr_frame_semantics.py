#!/usr/bin/env python3
"""Tests for PolysemySabrFrameSemantics (QSM-729)."""
import pytest
from science.polysemy_sabr_frame_semantics.polysemy_sabr_frame_semantics import (
    PolysemySabrFrameSemantics,
)


class TestPolysemySabrFrameSemantics:

    @pytest.fixture
    def model(self):
        return PolysemySabrFrameSemantics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-729"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "النحل" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("frame" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"frame_element_focus": "agent,hardship"})
        for key in ("profiled_meaning", "background_frame", "scalar_value", "bitter_index"):
            assert key in result

    def test_agent_hardship_yields_endurance(self, model):
        result = model.compute({"frame_element_focus": "agent,hardship", "context_domain": "spiritual"})
        assert result["profiled_meaning"] == "endurance"

    def test_botanical_yields_bitter_plant(self, model):
        result = model.compute({"frame_element_focus": "physical", "context_domain": "botanical"})
        assert result["profiled_meaning"] == "bitter_plant"

    def test_botanical_bitter_index_one(self, model):
        result = model.compute({"frame_element_focus": "physical", "context_domain": "botanical"})
        assert result["bitter_index"] == 1.0

    def test_agent_result_patience_reward(self, model):
        result = model.compute({"frame_element_focus": "agent,result", "context_domain": "spiritual"})
        assert result["profiled_meaning"] == "patience_reward"

    def test_scalar_range(self, model):
        result = model.compute({"frame_element_focus": "agent,hardship"})
        assert 0.0 <= result["scalar_value"] <= 1.0

    def test_bitter_index_range(self, model):
        result = model.compute({"frame_element_focus": "agent,hardship"})
        assert 0.0 <= result["bitter_index"] <= 1.0

    def test_background_frame_is_string(self, model):
        result = model.compute({})
        assert isinstance(result["background_frame"], str)
        assert len(result["background_frame"]) > 0

    def test_spiritual_scalar_high(self, model):
        result = model.compute({"frame_element_focus": "agent,result", "context_domain": "spiritual"})
        assert result["scalar_value"] >= 0.9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
