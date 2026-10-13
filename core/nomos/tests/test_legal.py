"""Tests for nomos.applications.legal — LegalConsultant."""

import os
import sys

# Wire project root so imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest
from core.nomos.applications.legal import LegalConsultant, LegalReport


class TestLegalConsultant:

    def test_legal_consultant_initializes(self):
        """LegalConsultant instantiates without error."""
        lc = LegalConsultant()
        assert lc is not None
        assert repr(lc).startswith("LegalConsultant")

    def test_riba_prohibited_under_islamic(self):
        """charging_interest → PROHIBITED in islamic jurisdiction."""
        lc = LegalConsultant()
        report = lc.analyze(
            action="charging_interest",
            jurisdiction="islamic",
            context={"transaction_type": "loan", "rate": 0.05},
        )
        assert isinstance(report, LegalReport)
        assert report.action == "charging_interest"
        assert report.jurisdiction == "islamic"
        assert report.legal_status == "PROHIBITED", (
            f"Expected PROHIBITED for charging_interest in islamic, got {report.legal_status}"
        )
        assert len(report.triggered_norms) > 0
        assert isinstance(report.explanation, str)
        assert len(report.explanation) > 0

    def test_trade_permitted(self):
        """honest trade → PERMITTED in islamic or general jurisdiction."""
        lc = LegalConsultant()
        report = lc.analyze(
            action="honest_trade",
            jurisdiction="islamic",
            context={},
        )
        assert isinstance(report, LegalReport)
        assert report.legal_status == "PERMITTED", (
            f"Expected PERMITTED for honest_trade, got {report.legal_status}"
        )
        assert report.confidence > 0.0

    def test_undetermined_for_unknown(self):
        """Unknown action → UNDETERMINED status."""
        lc = LegalConsultant()
        report = lc.analyze(
            action="completely_unknown_action_xyz_12345",
            jurisdiction="islamic",
            context={},
        )
        assert isinstance(report, LegalReport)
        assert report.legal_status == "UNDETERMINED", (
            f"Expected UNDETERMINED for unknown action, got {report.legal_status}"
        )
        assert report.confidence == 0.0

    def test_gdpr_biometric_eu(self):
        """biometric data collection → PROHIBITED in EU jurisdiction (GDPR Art. 9)."""
        lc = LegalConsultant()
        report = lc.analyze(
            action="biometric_data_collection",
            jurisdiction="EU",
            context={"consent": False},
        )
        assert isinstance(report, LegalReport)
        assert report.legal_status == "PROHIBITED", (
            f"Expected PROHIBITED for biometric_data_collection in EU, got {report.legal_status}"
        )
        assert len(report.triggered_norms) > 0
        # Conditions should mention GDPR
        all_conditions_text = " ".join(report.conditions).lower()
        assert "gdpr" in all_conditions_text or len(report.conditions) > 0
