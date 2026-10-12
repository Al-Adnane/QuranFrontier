#!/usr/bin/env python3
"""Tests for AdlJusticeEquilibrium."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from research.science.unclassified.adl_justice_equilibrium.adl_justice_equilibrium import AdlJusticeEquilibrium


def test_default_compute():
    model = AdlJusticeEquilibrium()
    result = model.compute({"players": [{"claim": 0.6, "weight": 1.0}, {"claim": 0.6, "weight": 1.0}]})
    assert "allocations" in result
    assert abs(sum(result["allocations"]) - 1.0) < 1e-4
    assert 0.0 <= result["adl_score"] <= 1.0


def test_equal_players():
    model = AdlJusticeEquilibrium()
    result = model.compute({"players": [{"claim": 0.5, "weight": 1.0}, {"claim": 0.5, "weight": 1.0}]})
    assert abs(result["allocations"][0] - 0.5) < 1e-6
    assert result["gini_coefficient"] < 1e-6


def test_weighted_allocation():
    model = AdlJusticeEquilibrium()
    result = model.compute({"players": [{"claim": 0.5, "weight": 2.0}, {"claim": 0.5, "weight": 1.0}]})
    assert result["allocations"][0] > result["allocations"][1]


def test_verify():
    model = AdlJusticeEquilibrium()
    v = model.verify()
    assert v["valid"] is True


def test_mathematical_structures():
    model = AdlJusticeEquilibrium()
    assert len(model.get_mathematical_structures()) >= 3

    def test_corpus_verse_count(self, model):
        """Test that compute() returns corpus_verse_count."""
        result = model.compute({})
        assert "corpus_verse_count" in result
        assert isinstance(result["corpus_verse_count"], int)


if __name__ == "__main__":
    test_default_compute()
    test_equal_players()
    test_weighted_allocation()
    test_verify()
    test_mathematical_structures()
    print("All tests passed for AdlJusticeEquilibrium")
