"""Tests for TraditionComparator.

Run with:
    cd /Users/mac/Desktop/QuranFrontier
    python3 -m pytest science/tests/test_tradition_comparator.py -v
"""

import sys
import os

# Ensure project root is on the path
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest
from science.tradition_comparator import TraditionComparator


class TestTraditionComparator:

    def test_compare_embryology_has_islamic_key(self):
        """compare('embryological_development') must have an 'islamic' key."""
        tc = TraditionComparator()
        result = tc.compare("embryological_development")
        assert isinstance(result, dict), "compare() should return a dict"
        assert "error" not in result, f"Unexpected error: {result.get('error')}"
        assert "islamic" in result, (
            f"'islamic' key missing from embryological_development comparison. "
            f"Keys present: {list(result.keys())}"
        )
        assert len(result["islamic"]) > 10, "Islamic embryology description should be substantial"

    def test_compare_embryology_has_convergence(self):
        """compare('embryological_development') must include 'convergence' and 'islamic_unique' keys."""
        tc = TraditionComparator()
        result = tc.compare("embryological_development")
        assert "convergence" in result, "'convergence' key missing"
        assert "islamic_unique" in result, "'islamic_unique' key missing"
        assert len(result["convergence"]) > 5, "Convergence should have content"

    def test_list_comparisons_returns_five_or_more(self):
        """list_comparisons() should return at least 5 items."""
        tc = TraditionComparator()
        comparisons = tc.list_comparisons()
        assert isinstance(comparisons, list), "list_comparisons() should return a list"
        assert len(comparisons) >= 5, (
            f"Expected at least 5 comparison topics, got {len(comparisons)}: {comparisons}"
        )

    def test_get_convergences_non_empty(self):
        """get_convergences() should return a non-empty dict."""
        tc = TraditionComparator()
        convergences = tc.get_convergences()
        assert isinstance(convergences, dict), "get_convergences() should return a dict"
        assert len(convergences) > 0, "Convergences dict should not be empty"
        # All values should be non-empty strings
        for key, value in convergences.items():
            assert isinstance(value, str), f"Convergence for '{key}' should be a string"
            assert len(value) > 5, f"Convergence for '{key}' should have content"

    def test_get_islamic_unique_non_empty(self):
        """get_islamic_unique() should return a non-empty dict with substantive content."""
        tc = TraditionComparator()
        unique = tc.get_islamic_unique()
        assert isinstance(unique, dict), "get_islamic_unique() should return a dict"
        assert len(unique) > 0, "Islamic unique dict should not be empty"
        for key, value in unique.items():
            assert isinstance(value, str), f"Islamic unique for '{key}' should be a string"

    def test_compare_returns_error_for_unknown(self):
        """compare() with unknown key should return error dict with 'available' key."""
        tc = TraditionComparator()
        result = tc.compare("nonexistent_principle_xyz")
        assert "error" in result, "Unknown principle should return error"
        assert "available" in result, "Error response should include 'available' list"
        assert isinstance(result["available"], list)

    def test_all_comparisons_have_required_keys(self):
        """Every comparison in COMPARISONS should have at least 'islamic', 'convergence', 'islamic_unique'."""
        tc = TraditionComparator()
        required = {"islamic", "convergence", "islamic_unique"}
        for topic in tc.list_comparisons():
            data = tc.compare(topic)
            assert "error" not in data, f"Topic '{topic}' returned error"
            missing = required - set(data.keys())
            assert not missing, f"Topic '{topic}' missing keys: {missing}"

    def test_compare_tradition_method(self):
        """compare_tradition() should return a string for a valid principle and tradition."""
        tc = TraditionComparator()
        result = tc.compare_tradition("social_justice", "jewish")
        assert isinstance(result, str), "compare_tradition() should return a string"
        assert len(result) > 5, "Result should have content"
