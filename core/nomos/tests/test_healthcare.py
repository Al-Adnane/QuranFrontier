"""Tests for nomos.applications.healthcare — HealthcareConsultant."""

import os
import sys

# Wire project root so imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest
from core.nomos.applications.healthcare import HealthcareConsultant, HealthcareReport


class TestHealthcareConsultant:

    def test_healthcare_consultant_initializes(self):
        """HealthcareConsultant instantiates without error."""
        hc = HealthcareConsultant()
        assert hc is not None
        assert repr(hc).startswith("HealthcareConsultant")

    def test_consult_returns_report(self):
        """Basic consult() returns a HealthcareReport with expected fields."""
        hc = HealthcareConsultant()
        report = hc.consult(
            condition="diabetes",
            treatment="insulin therapy",
            patient_context={"age": 45, "consent": True},
        )
        assert isinstance(report, HealthcareReport)
        assert report.condition == "diabetes"
        assert report.treatment == "insulin therapy"
        assert report.ethical_status in ("APPROVED", "CONTESTED", "REQUIRES_NECESSITY")
        assert isinstance(report.islamic_perspective, str)
        assert len(report.islamic_perspective) > 0
        assert isinstance(report.recommendation, str)
        assert len(report.recommendation) > 0

    def test_necessity_principle_applies(self):
        """Life-threatening condition triggers necessity (darura) — status should be APPROVED."""
        hc = HealthcareConsultant()
        # Blood transfusion ordinarily REQUIRES_NECESSITY, but with life_threatening=True → APPROVED
        report = hc.consult(
            condition="hemorrhage",
            treatment="blood transfusion",
            patient_context={"life_threatening": True, "consent": True},
        )
        assert isinstance(report, HealthcareReport)
        assert report.ethical_status == "APPROVED", (
            f"Expected APPROVED under necessity, got {report.ethical_status}"
        )
        # Islamic perspective should mention necessity / darura / preservation
        perspective_lower = report.islamic_perspective.lower()
        assert any(
            kw in perspective_lower
            for kw in ("darura", "necessity", "preservation", "life", "permitted")
        ), f"Expected necessity language in islamic_perspective, got: {report.islamic_perspective}"

    def test_classical_sources_populated(self):
        """classical_sources list is non-empty for any consultation."""
        hc = HealthcareConsultant()
        report = hc.consult(
            condition="headache",
            treatment="hijama",
            patient_context={},
        )
        assert isinstance(report.classical_sources, list)
        assert len(report.classical_sources) > 0, "Expected at least one classical source"
        # Each source should be a non-empty string
        for src in report.classical_sources:
            assert isinstance(src, str)
            assert len(src) > 0

    def test_tibb_al_nabawi_treatments(self):
        """Honey and black seed are recognized as Islamic (Tibb al-Nabawi) medicine."""
        hc = HealthcareConsultant()

        # Test honey
        honey_report = hc.consult(
            condition="sore throat",
            treatment="honey",
            patient_context={},
        )
        assert honey_report.ethical_status == "APPROVED"
        # Should reference Tibb al-Nabawi or Quran/hadith
        perspective_lower = honey_report.islamic_perspective.lower()
        assert any(
            kw in perspective_lower
            for kw in ("tibb", "nabawi", "prophetic", "quran", "16:69", "healing", "honey")
        ), f"Honey should reference prophetic medicine: {honey_report.islamic_perspective}"

        # Test black seed
        black_seed_report = hc.consult(
            condition="immune support",
            treatment="black seed",
            patient_context={},
        )
        assert black_seed_report.ethical_status == "APPROVED"
        assert isinstance(black_seed_report.classical_sources, list)
        assert len(black_seed_report.classical_sources) > 0

        # Verify get_tibb_al_nabawi_remedies works
        remedies = hc.get_tibb_al_nabawi_remedies()
        assert "honey" in remedies
        assert "black_seed" in remedies
        assert "hijama" in remedies
