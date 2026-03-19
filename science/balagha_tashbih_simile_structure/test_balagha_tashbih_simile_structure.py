#!/usr/bin/env python3
"""Tests for BalaghaTashbihSimileStructure (QSM-787)."""
import pytest
from science.balagha_tashbih_simile_structure.balagha_tashbih_simile_structure import (
    BalaghaTashbihSimileStructure,
)


class TestBalaghaTashbihSimileStructure:

    @pytest.fixture
    def model(self):
        return BalaghaTashbihSimileStructure()

    def test_initialization(self, model):
        assert model.model_id == "QSM-787"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "التشبيه" in model.islamic_source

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
        result = model.compute({"mushabbah": "hero", "mushabbah_bihi": "lion"})
        for key in ("similarity_score", "completeness", "aesthetic_value", "cognitive_load"):
            assert key in result

    def test_tamm_all_parts_present(self, model):
        result = model.compute({
            "mushabbah": "Zayd", "mushabbah_bihi": "lion",
            "adaa": "ka", "wajh_al_shabah": "bravery"
        })
        assert result["completeness"] == "tamm"

    def test_mursal_no_adaa(self, model):
        result = model.compute({
            "mushabbah": "Zayd", "mushabbah_bihi": "lion",
            "adaa": "", "wajh_al_shabah": "bravery"
        })
        assert result["completeness"] == "mursal"

    def test_mujmal_no_wajh(self, model):
        result = model.compute({
            "mushabbah": "Zayd", "mushabbah_bihi": "lion",
            "adaa": "ka", "wajh_al_shabah": ""
        })
        assert result["completeness"] == "mujmal"

    def test_baligh_no_adaa_no_wajh(self, model):
        result = model.compute({
            "mushabbah": "Zayd", "mushabbah_bihi": "lion",
            "adaa": "", "wajh_al_shabah": ""
        })
        assert result["completeness"] == "baligh"

    def test_baligh_highest_cognitive_load(self, model):
        r_tamm = model.compute({
            "mushabbah": "a", "mushabbah_bihi": "b",
            "adaa": "ka", "wajh_al_shabah": "c"
        })
        r_baligh = model.compute({
            "mushabbah": "a", "mushabbah_bihi": "b",
            "adaa": "", "wajh_al_shabah": ""
        })
        assert r_baligh["cognitive_load"] > r_tamm["cognitive_load"]

    def test_aesthetic_value_positive(self, model):
        result = model.compute({})
        assert result["aesthetic_value"] > 0

    def test_similarity_score_range(self, model):
        result = model.compute({"mushabbah": "hero", "mushabbah_bihi": "lion"})
        assert 0.0 <= result["similarity_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
