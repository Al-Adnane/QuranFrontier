#!/usr/bin/env python3
"""Tests for ZakatPurificationEconomicFlow (QSM-077)."""
import sys
import os
import pytest
sys.path.insert(0, os.path.dirname(__file__))
from research.science.unclassified.zakat_purification_economic_flow.zakat_purification_economic_flow import ZakatPurificationEconomicFlow


class TestZakatPurificationEconomicFlow:

    @pytest.fixture
    def model(self):
        return ZakatPurificationEconomicFlow()

    def test_initialization(self, model):
        assert model.model_id == "QSM-077"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) >= 3

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"wealth_distribution": [100.0, 1000.0, 50.0, 5000.0],
                                "nisab_threshold": 85.0, "zakat_rate": 0.025})
        assert "total_zakat" in result
        assert "redistribution_map" in result
        assert "purification_index" in result
        assert "gini_before" in result
        assert "gini_after" in result

    def test_total_zakat_positive(self, model):
        result = model.compute({"wealth": [100.0, 1000.0, 50.0, 5000.0], "nisab": 85.0})
        assert result["total_zakat"] > 0

    def test_gini_decreases(self, model):
        result = model.compute({"wealth": [100.0, 10000.0], "nisab": 50.0})
        assert result["gini_after"] <= result["gini_before"] + 1e-6

    def test_purification_index_range(self, model):
        result = model.compute({"wealth": [100.0, 1000.0, 50.0, 5000.0], "nisab": 85.0})
        assert 0.0 <= result["purification_index"] <= 1.0

    def test_below_nisab_no_zakat(self, model):
        result = model.compute({"wealth": [100.0, 1000.0, 50.0, 5000.0], "nisab": 85.0})
        assert result["zakat_payments"][2] == 0.0

    def test_above_nisab_pays_zakat(self, model):
        result = model.compute({"wealth": [1000.0], "nisab": 85.0})
        assert result["zakat_payments"][0] == round(1000.0 * 0.025, 4)

    def test_canonical_keys_accepted(self, model):
        result = model.compute({"wealth_distribution": [200.0, 2000.0, 40.0],
                                "nisab_threshold": 100.0, "zakat_rate": 0.025})
        assert "total_zakat" in result
        assert result["zakat_payments"][2] == 0.0  # 40 < 100

    def test_redistribution_map_present(self, model):
        result = model.compute({"wealth_distribution": [100.0, 5000.0, 50.0],
                                "nisab_threshold": 85.0})
        assert isinstance(result["redistribution_map"], dict)
        assert len(result["redistribution_map"]) > 0

    def test_verify(self, model):
        v = model.verify()
        assert v["valid"] is True
        assert len(v["checks"]) > 0

    def test_verse_reference(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "9:103" in result["verse_reference"]

    def test_islamic_source(self, model):
        result = model.compute({})
        assert "islamic_source" in result
        assert "9:103" in result["islamic_source"]

    def test_custom_zakat_rate(self, model):
        r1 = model.compute({"wealth": [1000.0], "nisab": 85.0, "zakat_rate": 0.025})
        r2 = model.compute({"wealth": [1000.0], "nisab": 85.0, "zakat_rate": 0.05})
        assert r2["total_zakat"] > r1["total_zakat"]


# Legacy standalone functions (preserved for backward compatibility)
def test_default_compute():
    model = ZakatPurificationEconomicFlow()
    result = model.compute({"wealth": [100.0, 1000.0, 50.0, 5000.0], "nisab": 85.0})
    assert result["total_zakat"] > 0
    assert result["gini_after"] <= result["gini_before"] + 1e-6
    assert 0.0 <= result["purification_index"] <= 1.0


def test_below_nisab_no_zakat():
    model = ZakatPurificationEconomicFlow()
    result = model.compute({"wealth": [100.0, 1000.0, 50.0, 5000.0], "nisab": 85.0})
    assert result["zakat_payments"][2] == 0.0


def test_above_nisab_pays_zakat():
    model = ZakatPurificationEconomicFlow()
    result = model.compute({"wealth": [1000.0], "nisab": 85.0})
    assert result["zakat_payments"][0] == round(1000.0 * 0.025, 4)


def test_gini_decreases():
    model = ZakatPurificationEconomicFlow()
    result = model.compute({"wealth": [100.0, 10000.0], "nisab": 50.0})
    assert result["gini_after"] < result["gini_before"]


def test_verify():
    model = ZakatPurificationEconomicFlow()
    v = model.verify()
    assert v["valid"] is True


def test_mathematical_structures():
    model = ZakatPurificationEconomicFlow()
    assert len(model.get_mathematical_structures()) >= 3


if __name__ == "__main__":
    test_default_compute()
    test_below_nisab_no_zakat()
    test_above_nisab_pays_zakat()
    test_gini_decreases()
    test_verify()
    test_mathematical_structures()
    print("All tests passed for ZakatPurificationEconomicFlow")
