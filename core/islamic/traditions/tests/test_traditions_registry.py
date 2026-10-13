"""Tests for TraditionsRegistry and individual tradition modules.

Run with:
    cd /Users/mac/Desktop/QuranFrontier
    python3 -m pytest traditions/tests/test_traditions_registry.py -v
"""

import sys
import os

# Ensure project root is on the path
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest
from core.islamic.traditions.traditions_registry import TraditionsRegistry


class TestTraditionsRegistry:

    def test_registry_initializes(self):
        """TraditionsRegistry() should create without error."""
        registry = TraditionsRegistry()
        assert registry is not None

    def test_list_traditions_non_empty(self):
        """At least 4 traditions must be available after initialization."""
        registry = TraditionsRegistry()
        traditions = registry.list_traditions()
        assert isinstance(traditions, list), "list_traditions() must return a list"
        assert len(traditions) >= 4, (
            f"Expected at least 4 traditions, got {len(traditions)}: {traditions}. "
            f"Load errors: {registry.list_failed()}"
        )

    def test_get_principles_for_domain(self):
        """get_principles_for_domain('ethics') should return a non-empty dict."""
        registry = TraditionsRegistry()
        result = registry.get_principles_for_domain("ethics")
        assert isinstance(result, dict), "Should return a dict"
        assert len(result) > 0, "Should have at least one tradition's ethics principles"
        # Each value should be a list
        for tradition_name, principles in result.items():
            assert isinstance(principles, list), (
                f"Principles for {tradition_name} should be a list, got {type(principles)}"
            )

    def test_compare_all_returns_dict_with_tradition_keys(self):
        """compare_all('usury_prohibition') should return a dict with tradition name keys."""
        registry = TraditionsRegistry()
        result = registry.compare_all("usury_prohibition")
        assert isinstance(result, dict), "compare_all() must return a dict"
        assert len(result) > 0, "Result should have at least one tradition"
        loaded = set(registry.list_traditions())
        # Every loaded tradition should appear in the result
        for trad in loaded:
            assert trad in result, f"Tradition '{trad}' should appear in compare_all result"
        # Each comparison should have the required keys
        for trad, comparison in result.items():
            assert isinstance(comparison, dict), f"Comparison for {trad} should be a dict"
            # At minimum, the comparison should have 'parallel' or 'convergence' or 'error'
            assert any(k in comparison for k in ("parallel", "convergence", "error")), (
                f"Comparison for {trad} missing expected keys: {list(comparison.keys())}"
            )

    def test_individual_tradition_get_principles(self):
        """At least one individual tradition should have get_principles() returning a list."""
        registry = TraditionsRegistry()
        traditions = registry.list_traditions()
        assert len(traditions) >= 1, "Need at least one loaded tradition"

        found_valid = False
        for trad_name in traditions:
            tradition = registry.get(trad_name)
            if tradition is not None:
                result = tradition.get_principles("ethics")
                if isinstance(result, list) and len(result) > 0:
                    found_valid = True
                    # Check principle structure
                    first = result[0]
                    assert isinstance(first, dict), "Principle should be a dict"
                    assert "name" in first, f"Principle from {trad_name} should have 'name' key"
                    assert "description" in first, f"Principle from {trad_name} should have 'description' key"
                    break

        assert found_valid, (
            "No tradition returned a non-empty list of principles with name/description keys"
        )

    def test_get_tradition_by_name(self):
        """registry.get('jewish') should return a non-None object with get_principles."""
        registry = TraditionsRegistry()
        traditions = registry.list_traditions()
        if "jewish" in traditions:
            jewish = registry.get("jewish")
            assert jewish is not None
            principles = jewish.get_principles("ethics")
            assert isinstance(principles, list)
            assert len(principles) > 0
        else:
            # At minimum some tradition should be gettable
            for trad_name in traditions:
                obj = registry.get(trad_name)
                assert obj is not None, f"get('{trad_name}') returned None"
                break

    def test_compare_with_islamic_structure(self):
        """compare_with_islamic should return dict with required keys for known principles."""
        registry = TraditionsRegistry()
        if "jewish" in registry.list_traditions():
            jewish = registry.get("jewish")
            result = jewish.compare_with_islamic("usury_prohibition")
            assert isinstance(result, dict)
            expected_keys = {"parallel", "divergent", "unique_islamic", "unique_tradition", "convergence"}
            assert expected_keys.issubset(set(result.keys())), (
                f"Missing keys: {expected_keys - set(result.keys())}"
            )

    def test_all_traditions_have_required_methods(self):
        """Every loaded tradition must have get_principles and compare_with_islamic methods."""
        registry = TraditionsRegistry()
        for trad_name in registry.list_traditions():
            tradition = registry.get(trad_name)
            assert hasattr(tradition, "get_principles"), (
                f"Tradition '{trad_name}' missing get_principles method"
            )
            assert callable(tradition.get_principles), (
                f"Tradition '{trad_name}' get_principles is not callable"
            )
            assert hasattr(tradition, "compare_with_islamic"), (
                f"Tradition '{trad_name}' missing compare_with_islamic method"
            )
            assert callable(tradition.compare_with_islamic), (
                f"Tradition '{trad_name}' compare_with_islamic is not callable"
            )
