"""
Bulma Engine Orchestrator — Main API Gateway

Coordinates:
  1. Defensible LLM Wrapper (query classification + source routing)
  2. Healthcare Vertical (diagnostics, dosing, drug interactions)
  3. Insurance Integration (premium calculation + claim assessment)
  4. Audit Logging (complete trail for compliance)

Exposes a single unified API for enterprise customers
"""

from typing import Dict, Any, Optional
from dataclasses import asdict
import json
from datetime import datetime

from research.bulma_engine.core.defensible_llm import DefensibleLLMWrapper, QueryType, ConfidenceLevel
from research.bulma_engine.healthcare.diagnostic_engine import HealthcareDefensibleAI
from research.bulma_engine.insurance.coverage_engine import InsurancePremiumCalculator, ClaimAssessment


class BulmaOrchestrator:
    """Main Bulma Engine API"""

    def __init__(self, domain: str, insurance_partner: str = "AIG",
                 llm_client=None):
        """
        Args:
            domain: "healthcare", "law", "finance"
            insurance_partner: Insurance company for coverage
            llm_client: Claude, GPT, Gemini client (optional fallback)
        """
        self.domain = domain
        self.insurance_partner = insurance_partner

        # Initialize domain-specific engines
        if domain == "healthcare":
            self.vertical = HealthcareDefensibleAI()
            self.vertical.initialize_clinical_databases()
        else:
            self.vertical = None

        # Initialize defensibility wrapper
        self.llm_wrapper = DefensibleLLMWrapper(
            llm_client, domain, insurance_partner
        )

        # Initialize insurance
        self.insurance = InsurancePremiumCalculator(insurance_partner)
        self.claims = ClaimAssessment(insurance_partner)

        # Audit log
        self.decisions: List[Dict[str, Any]] = []

    # ════════════════════════════════════════════════════════════════════════
    # HEALTHCARE APIs
    # ════════════════════════════════════════════════════════════════════════

    def diagnose(self, condition: str, symptoms: List[str],
                findings: List[str]) -> Dict[str, Any]:
        """
        Diagnostic API — returns diagnosis with audit trail

        Example:
          diagnose("Major Depressive Disorder",
                  ["sad mood", "loss of interest", "fatigue"],
                  ["sleep disturbance", "weight loss"])
        """
        if not self.vertical or self.domain != "healthcare":
            raise ValueError("diagnose() only available in healthcare domain")

        result = self.vertical.diagnose(condition, symptoms, findings)

        # Add defensibility assessment
        decision = {
            "query_id": self._generate_id(),
            "timestamp": datetime.now().isoformat(),
            "query_type": "RULE",  # Diagnostic rules are RULE category
            "domain": self.domain,
            "domain_vertical": "clinical_diagnosis",
            "diagnosis": condition,
            "result": result,
            "insurance_partner": self.insurance_partner,
            "defensibility_score": 0.95 if result["certainty"] == "definite" else (
                0.80 if result["certainty"] == "probable" else 0.60
            )
        }

        self.decisions.append(decision)
        return {
            "diagnosis": result,
            "defensibility": {
                "score": decision["defensibility_score"],
                "query_type": "RULE",
                "source": result["source"],
                "insurance_covered": decision["defensibility_score"] >= 0.70
            },
            "audit_trail_id": decision["query_id"]
        }

    def check_drug_safety(self, medications: List[str]) -> Dict[str, Any]:
        """
        Drug interaction check — returns safety assessment

        Example:
          check_drug_safety(["Warfarin", "Aspirin", "Metformin"])
        """
        if not self.vertical or self.domain != "healthcare":
            raise ValueError("check_drug_safety() only available in healthcare")

        result = self.vertical.check_drug_safety(medications)

        decision = {
            "query_id": self._generate_id(),
            "timestamp": datetime.now().isoformat(),
            "query_type": "RULE",  # Drug interactions are RULE (FDA database)
            "domain": self.domain,
            "domain_vertical": "drug_safety",
            "medications": medications,
            "result": result,
            "defensibility_score": 0.99 if result["safe"] else 0.95  # FDA data is highly defensible
        }

        self.decisions.append(decision)

        return {
            "safety": result,
            "defensibility": {
                "score": decision["defensibility_score"],
                "query_type": "RULE",
                "source": "FDA Drug Interaction Database",
                "insurance_covered": True
            },
            "audit_trail_id": decision["query_id"]
        }

    def calculate_dose(self, drug: str, indication: str, weight_kg: float,
                      **kwargs) -> Dict[str, Any]:
        """
        Dosing calculation — deterministic, FDA-approved

        Example:
          calculate_dose("Metformin", "Type 2 Diabetes", 80.5,
                        renal_function="normal")
        """
        if not self.vertical or self.domain != "healthcare":
            raise ValueError("calculate_dose() only available in healthcare")

        result = self.vertical.calculate_drug_dose(drug, indication, weight_kg, **kwargs)

        decision = {
            "query_id": self._generate_id(),
            "timestamp": datetime.now().isoformat(),
            "query_type": "RULE",  # Dosing formulas are RULE
            "domain": self.domain,
            "domain_vertical": "pharmacology",
            "drug": drug,
            "indication": indication,
            "result": result,
            "defensibility_score": 0.99  # FDA protocols are definitive
        }

        self.decisions.append(decision)

        return {
            "dosing": result,
            "defensibility": {
                "score": decision["defensibility_score"],
                "query_type": "RULE",
                "source": "FDA-approved protocol",
                "insurance_covered": True,
                "deductible": 0  # Deterministic rules never trigger deductibles
            },
            "audit_trail_id": decision["query_id"]
        }

    def generate_radiology_report(self, findings: List[str]) -> Dict[str, Any]:
        """
        Radiology report generation — structured, evidence-based

        Example:
          generate_radiology_report(["BREAST_BI_RADS_2", "LUNG_CT_NODULE_4"])
        """
        if not self.vertical or self.domain != "healthcare":
            raise ValueError("generate_radiology_report() only in healthcare")

        result = self.vertical.generate_radiology(findings)

        decision = {
            "query_id": self._generate_id(),
            "timestamp": datetime.now().isoformat(),
            "query_type": "RULE",  # ACR classifications are RULE
            "domain": self.domain,
            "domain_vertical": "radiology",
            "findings": findings,
            "result": result,
            "defensibility_score": 0.95  # ACR classifications are highly structured
        }

        self.decisions.append(decision)

        return {
            "report": result,
            "defensibility": {
                "score": decision["defensibility_score"],
                "query_type": "RULE",
                "source": "ACR (American College of Radiology)",
                "insurance_covered": True
            },
            "audit_trail_id": decision["query_id"]
        }

    # ════════════════════════════════════════════════════════════════════════
    # INSURANCE APIs
    # ════════════════════════════════════════════════════════════════════════

    def estimate_insurance_premium(self, expected_annual_queries: int,
                                  average_defensibility: float) -> Dict[str, Any]:
        """
        Calculate annual insurance premium

        Example:
          estimate_insurance_premium(5000, 0.88)  # 5000 queries, 88% defensibility
        """
        return self.insurance.calculate_annual_premium(
            expected_annual_queries,
            average_defensibility
        )

    def assess_claim(self, audit_trail_id: str,
                    harm_claimed: float) -> Dict[str, Any]:
        """
        Assess whether a claim is covered by insurance

        Example:
          assess_claim("abc123def456", 100000)  # $100k claim
        """
        # Look up decision by audit trail ID
        decision = None
        for d in self.decisions:
            if d["query_id"] == audit_trail_id:
                decision = d
                break

        if not decision:
            return {"error": f"No decision found with ID {audit_trail_id}"}

        return self.claims.assess_claim(
            audit_trail={"source_reference": decision.get("domain_vertical"),
                        "query_type": decision.get("query_type")},
            defensibility_score=decision["defensibility_score"],
            harm_claimed=harm_claimed
        )

    # ════════════════════════════════════════════════════════════════════════
    # COMPLIANCE APIs
    # ════════════════════════════════════════════════════════════════════════

    def export_audit_log(self, format: str = "json") -> str:
        """Export audit log for compliance/legal review"""
        if format == "json":
            return json.dumps(self.decisions, indent=2, default=str)
        elif format == "csv":
            # Simple CSV export
            if not self.decisions:
                return "query_id,timestamp,query_type,domain,defensibility_score\n"
            headers = list(self.decisions[0].keys())
            csv = ",".join(headers) + "\n"
            for d in self.decisions:
                csv += ",".join(str(d.get(h, "")) for h in headers) + "\n"
            return csv
        else:
            raise ValueError(f"Unknown format: {format}")

    def compliance_report(self) -> Dict[str, Any]:
        """Generate compliance report for insurance/regulators"""
        total = len(self.decisions)
        high_def = sum(1 for d in self.decisions if d["defensibility_score"] >= 0.85)
        medium_def = sum(1 for d in self.decisions if 0.70 <= d["defensibility_score"] < 0.85)
        low_def = sum(1 for d in self.decisions if d["defensibility_score"] < 0.70)

        return {
            "report_date": datetime.now().isoformat(),
            "domain": self.domain,
            "insurance_partner": self.insurance_partner,
            "total_decisions": total,
            "high_defensibility_decisions": high_def,
            "medium_defensibility_decisions": medium_def,
            "low_defensibility_decisions": low_def,
            "average_defensibility": (
                sum(d["defensibility_score"] for d in self.decisions) / total
                if total > 0 else 0.0
            ),
            "audit_log_hash": self._hash_decisions(),
            "query_types_distribution": self._query_type_distribution()
        }

    # ════════════════════════════════════════════════════════════════════════
    # Utilities
    # ════════════════════════════════════════════════════════════════════════

    def _generate_id(self) -> str:
        """Generate unique ID for audit trail"""
        import hashlib
        return hashlib.md5(
            f"{datetime.now().isoformat()}{len(self.decisions)}".encode()
        ).hexdigest()[:12]

    def _hash_decisions(self) -> str:
        """Hash entire decision log for integrity verification"""
        import hashlib
        return hashlib.sha256(
            json.dumps(self.decisions, default=str).encode()
        ).hexdigest()

    def _query_type_distribution(self) -> Dict[str, int]:
        """Count queries by type"""
        dist = {}
        for d in self.decisions:
            qtype = d.get("query_type", "unknown")
            dist[qtype] = dist.get(qtype, 0) + 1
        return dist
