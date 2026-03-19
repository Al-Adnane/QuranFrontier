#!/usr/bin/env python3
"""Tests for BalaghaKinayaIndirectAllusion (QSM-783)."""
import pytest
from science.balagha_kinaya_indirect_allusion.balagha_kinaya_indirect_allusion import (
    BalaghaKinayaIndirectAllusion,
)


class TestBalaghaKinayaIndirectAllusion:

    @pytest.fixture
    def model(self):
        return BalaghaKinayaIndirectAllusion()

    def test_initialization(self, model):
        assert model.model_id == "QSM-783"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الكناية" in model.islamic_source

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
        result = model.compute({"kinaya_type": "sifa"})
        for key in ("allusion_strength", "deniability", "aesthetic_value", "inferential_chain"):
            assert key in result

    def test_deniability_always_true(self, model):
        for t in ("sifa", "mawsuf", "nisba"):
            assert model.compute({"kinaya_type": t})["deniability"] is True

    def test_allusion_strength_range(self, model):
        for t in ("sifa", "mawsuf", "nisba"):
            r = model.compute({"kinaya_type": t})
            assert 0.0 <= r["allusion_strength"] <= 1.0

    def test_aesthetic_value_range(self, model):
        for t in ("sifa", "mawsuf", "nisba"):
            r = model.compute({"kinaya_type": t})
            assert 0.0 <= r["aesthetic_value"] <= 1.0

    def test_inferential_chain_is_list(self, model):
        result = model.compute({"kinaya_type": "sifa"})
        assert isinstance(result["inferential_chain"], list)

    def test_inferential_chain_has_steps(self, model):
        result = model.compute({"kinaya_type": "sifa", "literal_content": "X", "intended_meaning": "Y"})
        assert len(result["inferential_chain"]) >= 2

    def test_nisba_deepest_allusion(self, model):
        r_nisba = model.compute({"kinaya_type": "nisba"})
        r_mawsuf = model.compute({"kinaya_type": "mawsuf"})
        assert r_nisba["allusion_strength"] >= r_mawsuf["allusion_strength"]

    def test_invalid_type_defaults(self, model):
        result = model.compute({"kinaya_type": "unknown"})
        assert isinstance(result, dict)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
