#!/usr/bin/env python3
"""Tests for AlWahhabGiftTransfer (QSM-586)."""
import math
import pytest
from science.al_wahhab_gift_transfer.al_wahhab_gift_transfer import AlWahhabGiftTransfer


class TestAlWahhabGiftTransfer:

    @pytest.fixture
    def model(self):
        return AlWahhabGiftTransfer()

    def test_initialization(self, model):
        assert model.model_id == "QSM-586"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("utility" in s.lower() or "Pareto" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("total_utility", "allocations", "is_pareto_optimal", "marginal_utilities"):
            assert key in result

    def test_total_utility_positive(self, model):
        result = model.compute({"n_receivers": 3, "budget": 30.0})
        assert result["total_utility"] > 0

    def test_equal_allocation_pareto(self, model):
        result = model.compute({"n_receivers": 4, "budget": 40.0})
        assert result["is_pareto_optimal"] is True

    def test_more_budget_more_utility(self, model):
        r1 = model.compute({"n_receivers": 3, "budget": 10.0})
        r2 = model.compute({"n_receivers": 3, "budget": 100.0})
        assert r2["total_utility"] > r1["total_utility"]

    def test_allocation_sum_equals_budget(self, model):
        result = model.compute({"n_receivers": 4, "budget": 100.0})
        assert abs(sum(result["allocations"]) - 100.0) < 1e-9

    def test_wahhab_ratio_positive(self, model):
        result = model.compute({"n_receivers": 3, "budget": 60.0})
        assert result["wahhab_ratio"] > 0

    def test_marginal_utilities_list(self, model):
        result = model.compute({"n_receivers": 3, "budget": 30.0})
        assert len(result["marginal_utilities"]) == 3

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
