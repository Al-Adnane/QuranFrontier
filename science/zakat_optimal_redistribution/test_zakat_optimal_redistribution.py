#!/usr/bin/env python3
"""Tests for ZakatOptimalRedistribution (QSM-528)."""
import pytest
from science.zakat_optimal_redistribution.zakat_optimal_redistribution import ZakatOptimalRedistribution


class TestZakatOptimalRedistribution:

    @pytest.fixture
    def model(self):
        return ZakatOptimalRedistribution()

    @pytest.fixture
    def default_result(self, model):
        return model.compute({
            "total_wealth": 1_000_000,
            "nisab": 5_000,
            "zakat_rate": 0.025,
            "recipient_weights": [0.2, 0.2, 0.15, 0.15, 0.1, 0.1, 0.05, 0.05],
            "n_payers": 100,
            "wealth_distribution": "pareto",
        })

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-528"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Zakat" in s or "Gini" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_recipient_categories(self, model):
        assert len(model.RECIPIENT_CATEGORIES) == 8

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_result):
        for key in ("total_zakat_collected", "gini_before", "gini_after",
                    "gini_reduction", "rawlsian_before", "rawlsian_after",
                    "allocation", "n_payers"):
            assert key in default_result

    def test_zakat_collected_positive(self, model, default_result):
        assert default_result["total_zakat_collected"] > 0

    def test_gini_in_range(self, model, default_result):
        assert 0.0 <= default_result["gini_before"] <= 1.0
        assert 0.0 <= default_result["gini_after"] <= 1.0

    def test_gini_reduces(self, model, default_result):
        assert default_result["gini_after"] <= default_result["gini_before"]

    def test_rawlsian_improves(self, model, default_result):
        assert default_result["rawlsian_after"] >= default_result["rawlsian_before"]

    def test_eight_allocation_categories(self, model, default_result):
        assert len(default_result["allocation"]) == 8

    def test_allocation_sums_to_zakat(self, model, default_result):
        alloc_sum = sum(default_result["allocation"].values())
        assert abs(alloc_sum - default_result["total_zakat_collected"]) < 1e-6

    def test_uniform_distribution(self, model):
        result = model.compute({
            "total_wealth": 500_000, "nisab": 1_000,
            "n_payers": 50, "wealth_distribution": "uniform",
        })
        assert result["total_zakat_collected"] > 0

    def test_no_zakat_below_nisab(self, model):
        # If all wealth below nisab, no zakat collected
        result = model.compute({
            "total_wealth": 4_000, "nisab": 5_000,
            "n_payers": 10, "wealth_distribution": "uniform",
        })
        assert result["total_zakat_collected"] == 0.0

    def test_gini_reduction_non_negative(self, model, default_result):
        assert default_result["gini_reduction"] >= 0.0

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-528"
