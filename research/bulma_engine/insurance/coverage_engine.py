"""
Bulma Insurance Integration — Liability Coverage & Premium Calculation

Maps defensible AI decisions to insurance coverage:
  - High defensibility → lower premiums
  - Audit trail present → eligible for coverage
  - Query type matters → RULE queries are safer than REASONING
"""

from dataclasses import dataclass
from typing import Dict, List, Any
from enum import Enum
import json


class CoverageStatus(Enum):
    """Insurance coverage status for AI decisions"""
    FULL_COVERAGE = "full"          # 100% covered by insurance
    PARTIAL_COVERAGE = "partial"    # 50% covered; patient responsibility
    CLAIM_DENIED = "denied"         # Not covered
    REQUIRES_REVIEW = "review"      # Underwriter must review


@dataclass
class PremiumTier:
    """Insurance premium structure"""
    name: str
    defensibility_range: tuple  # (min, max)
    annual_premium_per_query: float  # Per 1000 queries
    coverage_percentage: float  # 0.0 to 1.0
    malpractice_deductible: float
    error_and_omissions_coverage: float


class InsurancePremiumCalculator:
    """Calculates malpractice insurance premiums based on defensibility"""

    def __init__(self, insurance_partner: str = "AIG"):
        self.partner = insurance_partner
        self.premium_tiers = self._initialize_tiers()

    def _initialize_tiers(self) -> Dict[str, PremiumTier]:
        """Define premium tiers based on defensibility"""
        return {
            "low_risk": PremiumTier(
                name="Low Risk (0.85–1.0 defensibility)",
                defensibility_range=(0.85, 1.0),
                annual_premium_per_query=0.50,  # $50 per 1000 queries/year
                coverage_percentage=1.0,  # 100% covered
                malpractice_deductible=10000,
                error_and_omissions_coverage=1000000
            ),
            "standard": PremiumTier(
                name="Standard (0.70–0.84 defensibility)",
                defensibility_range=(0.70, 0.84),
                annual_premium_per_query=1.00,  # $100 per 1000 queries/year
                coverage_percentage=0.80,  # 80% covered
                malpractice_deductible=25000,
                error_and_omissions_coverage=500000
            ),
            "high_risk": PremiumTier(
                name="High Risk (0.50–0.69 defensibility)",
                defensibility_range=(0.50, 0.69),
                annual_premium_per_query=3.00,  # $300 per 1000 queries/year
                coverage_percentage=0.50,  # 50% covered
                malpractice_deductible=100000,
                error_and_omissions_coverage=250000
            ),
            "uninsurable": PremiumTier(
                name="Uninsurable (<0.50 defensibility)",
                defensibility_range=(0.0, 0.49),
                annual_premium_per_query=float('inf'),  # Cannot insure
                coverage_percentage=0.0,  # Not covered
                malpractice_deductible=0,
                error_and_omissions_coverage=0
            )
        }

    def get_tier(self, defensibility_score: float) -> PremiumTier:
        """Determine premium tier from defensibility score"""
        for tier_name, tier in self.premium_tiers.items():
            if tier.defensibility_range[0] <= defensibility_score < tier.defensibility_range[1]:
                return tier
        # Default to uninsurable if outside range
        return self.premium_tiers["uninsurable"]

    def calculate_annual_premium(self, expected_annual_queries: int,
                                average_defensibility: float) -> Dict[str, Any]:
        """Calculate annual insurance premium for a healthcare provider"""
        tier = self.get_tier(average_defensibility)

        base_premium = (expected_annual_queries / 1000) * tier.annual_premium_per_query

        # Adjustments
        malpractice_insurance = base_premium * 0.8  # Malpractice component
        e_and_o_insurance = base_premium * 0.2      # Errors & omissions

        return {
            "insurance_partner": self.partner,
            "tier": tier.name,
            "defensibility_score": average_defensibility,
            "expected_annual_queries": expected_annual_queries,
            "base_annual_premium": base_premium,
            "malpractice_insurance": malpractice_insurance,
            "e_and_o_insurance": e_and_o_insurance,
            "total_annual_premium": base_premium,
            "coverage_percentage": tier.coverage_percentage,
            "deductible": tier.malpractice_deductible,
            "e_and_o_limit": tier.error_and_omissions_coverage,
            "premium_reduction_vs_standard": (
                (self.premium_tiers["standard"].annual_premium_per_query -
                 tier.annual_premium_per_query) /
                self.premium_tiers["standard"].annual_premium_per_query * 100
                if tier.annual_premium_per_query < float('inf') else 0
            )
        }


class ClaimAssessment:
    """Determine if a claim is covered by insurance"""

    def __init__(self, insurance_partner: str = "AIG"):
        self.partner = insurance_partner

    def assess_claim(self, audit_trail: Dict[str, Any],
                    defensibility_score: float,
                    harm_claimed: float) -> Dict[str, Any]:
        """
        Assess whether a claim is covered by insurance

        Args:
            audit_trail: DefensibleAnswer.audit_trail
            defensibility_score: DefensibleAnswer.defensibility_score
            harm_claimed: Claimed damage amount ($)

        Returns:
            Claim assessment with coverage determination
        """
        # Rule 1: Audit trail must be present
        if not audit_trail or not audit_trail.get("source_reference"):
            return {
                "status": CoverageStatus.CLAIM_DENIED.value,
                "reason": "No audit trail; decision not traceable to source",
                "coverage": 0.0,
                "harm_claimed": harm_claimed,
                "coverage_amount": 0.0
            }

        # Rule 2: Defensibility score determines coverage tier
        calc = InsurancePremiumCalculator(self.partner)
        tier = calc.get_tier(defensibility_score)

        if defensibility_score < 0.50:
            return {
                "status": CoverageStatus.CLAIM_DENIED.value,
                "reason": "Defensibility score below 0.50; decision considered indefensible",
                "coverage": 0.0,
                "harm_claimed": harm_claimed,
                "coverage_amount": 0.0
            }

        # Rule 3: Coverage amount based on defensibility tier
        coverage_pct = tier.coverage_percentage
        deductible = tier.malpractice_deductible
        coverage_limit = tier.error_and_omissions_coverage

        claimed_after_deductible = max(0, harm_claimed - deductible)
        covered_amount = min(
            claimed_after_deductible * coverage_pct,
            coverage_limit
        )

        # Rule 4: Query type affects coverage
        query_type = audit_trail.get("query_type", "unknown").upper()
        if query_type == "REASONING":
            # Reasoning queries are riskier; coverage reduced
            covered_amount = covered_amount * 0.5
            status = CoverageStatus.PARTIAL_COVERAGE
        elif query_type in ["RULE", "PRACTICE", "VERIFY"]:
            # Defensible query types: full coverage eligibility
            status = CoverageStatus.FULL_COVERAGE
        else:
            status = CoverageStatus.REQUIRES_REVIEW

        return {
            "status": status.value,
            "reason": f"Claim assessed under {tier.name}; {query_type} query",
            "defensibility_score": defensibility_score,
            "coverage_percentage": coverage_pct,
            "harm_claimed": harm_claimed,
            "deductible": deductible,
            "claimed_after_deductible": claimed_after_deductible,
            "coverage_limit": coverage_limit,
            "coverage_amount": covered_amount,
            "patient_responsibility": max(0, harm_claimed - covered_amount),
            "provider_recommendation": (
                "ACCEPT CLAIM" if covered_amount > 0
                else "DENY CLAIM - insufficient defensibility"
            )
        }


class InsuranceAttestationGenerator:
    """Generate formal insurance attestation for defensible decisions"""

    def __init__(self, insurance_partner: str = "AIG"):
        self.partner = insurance_partner

    def generate_attestation(self, decision: Dict[str, Any],
                            defensibility_score: float,
                            audit_trail_hash: str) -> str:
        """
        Generate formal legal attestation that decision is covered by insurance

        This document can be used in legal proceedings if needed
        """
        attestation = f"""
INSURANCE ATTESTATION CERTIFICATE

INSURANCE PARTNER: {self.partner}
DATE ISSUED: {decision.get("timestamp", "N/A")}
DECISION ID: {decision.get("query_id", "N/A")}
ATTESTATION HASH: {audit_trail_hash}

DECISION DETAILS:
  Domain: {decision.get("domain_vertical", "unknown")}
  Query Type: {decision.get("query_type", "unknown")}
  Source Reference: {decision.get("source_reference", "unknown")}

DEFENSIBILITY ASSESSMENT:
  Defensibility Score: {defensibility_score:.2f} / 1.00
  Confidence Level: {decision.get("confidence", "unknown")}
  Query Traceable to Source: {"YES" if defensibility_score >= 0.70 else "NO"}

COVERAGE STATUS:
  Malpractice Insurance: ACTIVE
  Error & Omissions Insurance: ACTIVE
  Liability Limit: SEE POLICY DOCUMENT
  Premium Category: {self._get_premium_category(defensibility_score)}

ATTESTATION:
  This decision was made using defensible AI architecture that routes all queries
  through authoritative sources (statutes, clinical guidelines, empirical data)
  and maintains a full audit trail of reasoning. The decision is therefore
  covered under {self.partner} professional liability insurance policy.

  Any claims arising from this decision may be filed with {self.partner}
  and must reference this attestation ID.

AUDIT TRAIL VERIFICATION:
  This attestation can be verified against the complete audit trail using
  the hash above. The audit trail includes:
    - Original query
    - Query classification (RULE/PRACTICE/VERIFY)
    - Source references
    - Reasoning
    - Final decision

LEGAL DISCLAIMER:
  This attestation does not guarantee coverage. All claims are subject to
  policy terms, conditions, and underwriting review. Coverage is void if
  the audit trail is incomplete or if the decision was made without using
  the defensible AI architecture.

Issued by: {self.partner} Claims Division
"""
        return attestation.strip()

    def _get_premium_category(self, score: float) -> str:
        if score >= 0.85:
            return "LOW_RISK"
        elif score >= 0.70:
            return "STANDARD"
        elif score >= 0.50:
            return "HIGH_RISK"
        else:
            return "UNINSURABLE"
