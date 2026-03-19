#!/usr/bin/env python3
"""Tests for PolysemyNurPrimaryMetaphor (QSM-735)."""
import pytest
from science.polysemy_nur_primary_metaphor.polysemy_nur_primary_metaphor import (
    PolysemyNurPrimaryMetaphor,
)


class TestPolysemyNurPrimaryMetaphor:

    @pytest.fixture
    def model(self):
        return PolysemyNurPrimaryMetaphor()

    def test_initialization(self, model):
        assert model.model_id == "QSM-735"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "النور" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("metaphor" in s.lower() or "light" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"domain": "revelation"})
        for key in ("nur_type", "brightness_metaphor", "illumination_score", "darkness_contrast"):
            assert key in result

    def test_revelation_max_illumination(self, model):
        result = model.compute({"domain": "revelation"})
        assert result["illumination_score"] == 1.0

    def test_prophetic_illumination(self, model):
        result = model.compute({"domain": "prophetic"})
        assert result["illumination_score"] == 0.95

    def test_illumination_ordering(self, model):
        r_rev = model.compute({"domain": "revelation"})
        r_pro = model.compute({"domain": "prophetic"})
        r_gui = model.compute({"domain": "guidance"})
        assert r_rev["illumination_score"] > r_pro["illumination_score"] > r_gui["illumination_score"]

    def test_physical_lowest(self, model):
        r_phys = model.compute({"domain": "physical"})
        r_gui = model.compute({"domain": "guidance"})
        assert r_phys["illumination_score"] < r_gui["illumination_score"]

    def test_illumination_range(self, model):
        for domain in ["physical", "guidance", "revelation", "prophetic", "knowledge"]:
            result = model.compute({"domain": domain})
            assert 0.0 <= result["illumination_score"] <= 1.0

    def test_darkness_contrast_non_empty(self, model):
        for domain in ["physical", "guidance", "revelation", "prophetic", "knowledge"]:
            result = model.compute({"domain": domain})
            assert isinstance(result["darkness_contrast"], str)
            assert len(result["darkness_contrast"]) > 0

    def test_nur_type_is_string(self, model):
        result = model.compute({"domain": "knowledge"})
        assert isinstance(result["nur_type"], str)

    def test_brightness_metaphor_is_string(self, model):
        result = model.compute({"domain": "guidance"})
        assert isinstance(result["brightness_metaphor"], str)
        assert len(result["brightness_metaphor"]) > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
