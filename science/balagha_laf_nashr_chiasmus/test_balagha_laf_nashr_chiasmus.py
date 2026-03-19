#!/usr/bin/env python3
"""Tests for BalaghaLafNashrChiasmus (QSM-794)."""
import pytest
from science.balagha_laf_nashr_chiasmus.balagha_laf_nashr_chiasmus import BalaghaLafNashrChiasmus


class TestBalaghaLafNashrChiasmus:

    @pytest.fixture
    def model(self):
        return BalaghaLafNashrChiasmus()

    def test_initialization(self, model):
        assert model.model_id == "QSM-794"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "اللف" in model.islamic_source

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
        result = model.compute({"terms_laf": ["A"], "terms_nashr": ["X"]})
        for key in ("matching", "symmetry_score", "chiasm_depth", "rhetorical_effect"):
            assert key in result

    def test_murattab_symmetry_one(self, model):
        result = model.compute({
            "terms_laf": ["mercy", "punishment"],
            "terms_nashr": ["righteous", "wicked"],
            "order_type": "murattab"
        })
        assert result["symmetry_score"] == 1.0

    def test_ghair_murattab_symmetry_half(self, model):
        result = model.compute({
            "terms_laf": ["A", "B"],
            "terms_nashr": ["X", "Y"],
            "order_type": "ghair_murattab"
        })
        assert result["symmetry_score"] == 0.5

    def test_chiasm_depth_min_of_lengths(self, model):
        result = model.compute({
            "terms_laf": ["A", "B", "C"],
            "terms_nashr": ["X", "Y"]
        })
        assert result["chiasm_depth"] == 2

    def test_matching_is_list(self, model):
        result = model.compute({"terms_laf": ["A"], "terms_nashr": ["X"]})
        assert isinstance(result["matching"], list)

    def test_matching_length_equals_chiasm_depth(self, model):
        result = model.compute({
            "terms_laf": ["A", "B"],
            "terms_nashr": ["X", "Y"]
        })
        assert len(result["matching"]) == result["chiasm_depth"]

    def test_rhetorical_effect_nonempty(self, model):
        result = model.compute({})
        assert bool(result["rhetorical_effect"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
