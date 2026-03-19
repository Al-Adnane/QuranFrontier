#!/usr/bin/env python3
"""Tests for BalaghaItnaabElaboration (QSM-796)."""
import pytest
from science.balagha_itnaab_elaboration.balagha_itnaab_elaboration import BalaghaItnaabElaboration


class TestBalaghaItnaabElaboration:

    @pytest.fixture
    def model(self):
        return BalaghaItnaabElaboration()

    def test_initialization(self, model):
        assert model.model_id == "QSM-796"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "الإطناب" in model.islamic_source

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
        result = model.compute({"elaboration_type": "repetition", "elaboration_count": 2})
        for key in ("justification", "emphasis_score", "redundancy_rate", "functional_necessity"):
            assert key in result

    def test_repetition_emphasis_increases_with_count(self, model):
        r1 = model.compute({"elaboration_type": "repetition", "elaboration_count": 1})
        r3 = model.compute({"elaboration_type": "repetition", "elaboration_count": 3})
        assert r3["emphasis_score"] >= r1["emphasis_score"]

    def test_repetition_emphasis_capped_at_one(self, model):
        result = model.compute({"elaboration_type": "repetition", "elaboration_count": 10})
        assert result["emphasis_score"] <= 1.0

    def test_clarification_functional_necessity_true(self, model):
        result = model.compute({"elaboration_type": "clarification"})
        assert result["functional_necessity"] is True

    def test_repetition_functional_necessity_false(self, model):
        result = model.compute({"elaboration_type": "repetition"})
        assert result["functional_necessity"] is False

    def test_tail_functional_necessity_true(self, model):
        result = model.compute({"elaboration_type": "tail"})
        assert result["functional_necessity"] is True

    def test_redundancy_rate_range(self, model):
        result = model.compute({"elaboration_count": 3})
        assert 0.0 <= result["redundancy_rate"] <= 1.0

    def test_justification_nonempty(self, model):
        for t in ("repetition", "clarification", "tail"):
            result = model.compute({"elaboration_type": t})
            assert bool(result["justification"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0
