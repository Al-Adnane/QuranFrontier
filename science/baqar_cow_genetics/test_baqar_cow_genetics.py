#!/usr/bin/env python3
"""Tests for BaqarCowGenetics (QSM-637)."""
import pytest
from science.baqar_cow_genetics.baqar_cow_genetics import BaqarCowGenetics


class TestBaqarCowGenetics:

    @pytest.fixture
    def model(self):
        return BaqarCowGenetics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-637"
        assert model.name is not None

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
        result = model.compute({})
        for key in ("p_dominant", "q_recessive", "chi2_statistic"):
            assert key in result

    def test_hwe_sums_to_N(self, model):
        exp = model.hwe_expected(0.6, 100)
        total = exp["E_AA"] + exp["E_Aa"] + exp["E_aa"]
        assert abs(total - 100.0) < 1e-9

    def test_p_plus_q_one(self, model):
        result = model.compute({"N_AA": 36, "N_Aa": 48, "N_aa": 16})
        assert abs(result["p_dominant"] + result["q_recessive"] - 1.0) < 1e-9

    def test_hwe_chi2_non_negative(self, model):
        chi2 = model.hwe_chi2(30, 50, 20)
        assert chi2 >= 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
