"""Tests for nomos.applications.finance — FinanceScreener."""

import os
import sys

# Wire project root so imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest
from core.nomos.applications.finance import FinanceScreener, FinanceReport


class TestFinanceScreener:

    def test_finance_screener_initializes(self):
        """FinanceScreener instantiates without error."""
        fs = FinanceScreener()
        assert fs is not None
        assert repr(fs).startswith("FinanceScreener")

    def test_conventional_bond_not_halal(self):
        """Conventional interest-bearing bond → is_halal=False."""
        fs = FinanceScreener()
        report = fs.screen(
            instrument="conventional_bond",
            context={"interest_rate": 0.05, "purpose": "investment"},
        )
        assert isinstance(report, FinanceReport)
        assert report.instrument == "conventional_bond"
        assert report.is_halal is False, (
            f"Expected conventional_bond to be not halal, got is_halal={report.is_halal}"
        )
        assert isinstance(report.explanation, str)
        assert len(report.explanation) > 0

    def test_sukuk_is_halal(self):
        """Sukuk (Islamic bond) → is_halal=True."""
        fs = FinanceScreener()
        report = fs.screen(
            instrument="sukuk",
            context={"purpose": "investment", "underlying_asset": "real_estate"},
        )
        assert isinstance(report, FinanceReport)
        assert report.instrument == "sukuk"
        assert report.is_halal is True, (
            f"Expected sukuk to be halal, got is_halal={report.is_halal}"
        )
        # Sukuk should have no violations
        assert len(report.violations) == 0, (
            f"Expected no violations for sukuk, got: {report.violations}"
        )

    def test_violations_listed(self):
        """Violations list includes riba reason for interest-bearing instrument."""
        fs = FinanceScreener()
        report = fs.screen(
            instrument="interest_bearing_bond",
            context={"interest_rate": 0.07},
        )
        assert isinstance(report, FinanceReport)
        assert report.is_halal is False
        assert len(report.violations) > 0, "Expected at least one violation"
        # At least one violation should mention riba
        violations_text = " ".join(report.violations).lower()
        assert "riba" in violations_text or "interest" in violations_text, (
            f"Expected riba/interest in violations, got: {report.violations}"
        )

    def test_alternatives_provided(self):
        """Alternatives list is non-empty for a prohibited instrument."""
        fs = FinanceScreener()
        report = fs.screen(
            instrument="conventional_bond",
            context={"interest_rate": 0.05},
        )
        assert isinstance(report, FinanceReport)
        assert report.is_halal is False
        assert isinstance(report.alternatives, list)
        assert len(report.alternatives) > 0, (
            "Expected alternatives to be provided for prohibited instrument"
        )
        # Should suggest sukuk or other halal alternatives
        alt_text = " ".join(report.alternatives).lower()
        assert any(
            halal_alt in alt_text
            for halal_alt in ("sukuk", "mudarabah", "musharakah", "ijarah")
        ), f"Expected Shariah-compliant alternatives, got: {report.alternatives}"
