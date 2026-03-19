#!/usr/bin/env python3
"""Tests for QiraatArjulakumArjulikumMaida (QSM-704)."""
import pytest
from science.qiraat_arjulakum_arjulikum_maida.qiraat_arjulakum_arjulikum_maida import (
    QiraatArjulakumArjulikumMaida,
)


class TestQiraatArjulakumArjulikumMaida:

    @pytest.fixture
    def model(self):
        return QiraatArjulakumArjulikumMaida()

    def test_initialization(self, model):
        assert model.model_id == "QSM-704"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "المائدة" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("case" in s.lower() or "Case" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"case": "nasb", "body_part": "feet"})
        for key in ("ritual_action", "water_used_liters", "governing_verb", "fiqh_ruling"):
            assert key in result

    def test_nasb_ghusl(self, model):
        result = model.compute({"case": "nasb"})
        assert result["fiqh_ruling"] == "ghusl"
        assert result["ritual_action"] == "wash"

    def test_jarr_mash(self, model):
        result = model.compute({"case": "jarr"})
        assert result["fiqh_ruling"] == "mash"
        assert result["ritual_action"] == "wipe"

    def test_ghusl_more_water(self, model):
        r_nasb = model.compute({"case": "nasb"})
        r_jarr = model.compute({"case": "jarr"})
        assert r_nasb["water_used_liters"] > r_jarr["water_used_liters"]

    def test_water_positive(self, model):
        for case in ("nasb", "jarr"):
            result = model.compute({"case": case})
            assert result["water_used_liters"] > 0.0

    def test_governing_verb_present(self, model):
        result = model.compute({"case": "nasb"})
        assert len(result["governing_verb"]) > 0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["fiqh_ruling"] in ("ghusl", "mash")

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
