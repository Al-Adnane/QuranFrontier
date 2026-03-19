#!/usr/bin/env python3
"""RaqibAtidDualObservation: Recording angels as redundant error-checking system.

Raqib and Atid (رقيب وعتيد) — mentioned in Qaf:17-18. Two recording angels
are modelled as a dual-redundant observer system: reliability engineering with
independent error correction.
"""
from typing import Any, Dict, List, Optional
import math


class RaqibAtidDualObservation:
    """Redundant observer reliability model for dual recording angels.

    Islamic source: Qaf:17-18.
    Framework: Reliability engineering, independent observers, error probability reduction.
    """

    model_id = "QSM-659"
    islamic_source = "Quran Qaf:17-18"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Raqib Atid Dual Observation"
        self.framework = "Redundant observer reliability, independent error checking, dual recording"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Single observer error: P_e",
            "Independent dual error: P_e12 = P_e1 * P_e2",
            "System reliability: R = 1 - (1-r)^n  (n observers)",
            "Agreement probability: P_agree = r^2 + (1-r)^2",
            "Cross-check gain: P_correct_dual = 1 - P_e1*P_e2",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P_e_single = p_error",
            "P_e_dual = P_e1 * P_e2  (independent)",
            "R_system = 1 - (1-r)^2  (parallel redundancy)",
            "Agreement: P_agree = r^2 + (1-r)^2",
            "Mutual info: I(O1; O2) >= 0",
        ]

    def single_reliability(self, p_error: float) -> float:
        """Reliability of single observer r = 1 - p_error."""
        return 1.0 - p_error

    def dual_error_probability(self, p_e1: float, p_e2: float) -> float:
        """Joint error probability for independent observers."""
        return p_e1 * p_e2

    def system_reliability(self, r: float, n: int = 2) -> float:
        """Parallel redundancy reliability: R = 1 - (1-r)^n."""
        return 1.0 - (1.0 - r) ** n

    def agreement_probability(self, r: float) -> float:
        """P(both agree) = r^2 + (1-r)^2."""
        return r ** 2 + (1 - r) ** 2

    def cross_check_accuracy(self, r1: float, r2: float) -> float:
        """P(at least one correct) = 1 - (1-r1)*(1-r2)."""
        return 1.0 - (1.0 - r1) * (1.0 - r2)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute dual observer reliability parameters.

        Parameters
        ----------
        inputs:
            p_error_1   : float — error rate of observer 1 (default 0.01)
            p_error_2   : float — error rate of observer 2 (default 0.01)

        Returns
        -------
        dict with single_reliability, dual_error_prob, system_reliability,
        agreement_prob, cross_check_accuracy.
        """
        pe1 = float(inputs.get("p_error_1", 0.01))
        pe2 = float(inputs.get("p_error_2", 0.01))

        r1 = self.single_reliability(pe1)
        r2 = self.single_reliability(pe2)
        dual_err = self.dual_error_probability(pe1, pe2)
        sys_r = self.system_reliability((r1 + r2) / 2.0)
        agree = self.agreement_probability((r1 + r2) / 2.0)
        cc = self.cross_check_accuracy(r1, r2)

        return {
            "single_reliability_1": r1,
            "single_reliability_2": r2,
            "dual_error_probability": dual_err,
            "system_reliability": sys_r,
            "agreement_probability": agree,
            "cross_check_accuracy": cc,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Dual error << single error
        pe = 0.05
        pe_dual = self.dual_error_probability(pe, pe)
        checks.append({
            "name": "dual_reduces_error",
            "passed": pe_dual < pe,
            "detail": "Independent dual observers have much lower joint error",
        })

        # System reliability > single
        r = 0.9
        r_sys = self.system_reliability(r)
        checks.append({
            "name": "redundancy_improves_reliability",
            "passed": r_sys > r,
            "detail": "Parallel redundancy improves system reliability",
        })

        # Agreement probability in [0, 1]
        Pa = self.agreement_probability(0.9)
        checks.append({
            "name": "agreement_prob_range",
            "passed": 0.0 <= Pa <= 1.0,
            "detail": "Agreement probability is in [0, 1]",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
