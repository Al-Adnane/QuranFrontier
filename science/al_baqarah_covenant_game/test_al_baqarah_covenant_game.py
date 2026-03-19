#!/usr/bin/env python3
"""Tests for AlBaqarahCovenantGame (QSM-302)."""
import pytest
from science.al_baqarah_covenant_game.al_baqarah_covenant_game import AlBaqarahCovenantGame


class TestAlBaqarahCovenantGame:

    @pytest.fixture
    def model(self):
        return AlBaqarahCovenantGame()

    def test_initialization(self, model):
        assert model.model_id == "QSM-302"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("coop" in s.lower() or "defect" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_rounds": 10, "cooperation_rate": 0.7, "discount_factor": 0.9})
        for key in ("cooperation_payoff", "defection_payoff", "equilibrium", "covenant_score"):
            assert key in result

    def test_high_discount_cooperative(self, model):
        result = model.compute({"discount_factor": 0.95, "cooperation_rate": 0.9})
        assert result["cooperation_payoff"] > result["defection_payoff"]
        assert result["equilibrium"] == "cooperative"

    def test_low_discount_defection(self, model):
        result = model.compute({"discount_factor": 0.1, "cooperation_rate": 0.5})
        assert result["defection_payoff"] > result["cooperation_payoff"]
        assert result["equilibrium"] == "defection"

    def test_covenant_score_range(self, model):
        result = model.compute({"cooperation_rate": 0.8, "discount_factor": 0.9})
        assert 0.0 <= result["covenant_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-302"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_cooperation_payoff_positive(self, model):
        result = model.compute({"discount_factor": 0.9})
        assert result["cooperation_payoff"] > 0

    def test_defection_payoff_positive(self, model):
        result = model.compute({"discount_factor": 0.9})
        assert result["defection_payoff"] > 0

    def test_equilibrium_valid_string(self, model):
        result = model.compute({})
        assert result["equilibrium"] in ("cooperative", "defection")
