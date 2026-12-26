#!/usr/bin/env python3
"""
Qisas Retribution Optimal Control (QSM-072)

Mathematical Framework: Optimal control theory + deterrence theory
Application: Modeling qisas (just retribution) as an optimal control problem
that minimizes total social harm while satisfying proportionality constraints.

Islamic Source: Quran 2:178-179 ("wa lakum fi al-qisas hayatun ya uli al-albab"
— in qisas there is life, O people of understanding); 17:33 ("wa la taqtulu
al-nafs allati harrama Allah illa bi-al-haqq" — do not take life unlawfully);
Ibn Rushd, Bidayat al-Mujtahid (on conditions for qisas);
al-Nawawi, al-Majmu' (proportionality and 'afw — pardon alternative).

Key insight: Quran 2:179 frames qisas not as vengeance but as life-preserving
— the existence of a proportional deterrent reduces future harm. This is
modeled via Pontryagin's minimum principle: find the control u*(t) that
minimizes the Hamiltonian H = L(x,u) + λᵀf(x,u).

Key equations:
  H(x, u, λ, t) = L(x, u) + λᵀ f(x, u)    (Hamiltonian)
  dλ/dt = −∂H/∂x                             (co-state equation)
  u* = argmin_u H                             (Pontryagin minimum principle)
  proportionality constraint: u ≤ harm_severity
  deterrence value: D(u) = 1 − exp(−α·u)
  social harm reduction: R = harm_severity × deterrence_value − response_cost
"""

from typing import Any, Dict, List, Optional
import math


class QisasRetributionOptimal:
    """
    Qisas (just retribution) modeled as an optimal control problem.

    Islamic Source: Quran 2:178-179, 17:33; Ibn Rushd, Bidayat al-Mujtahid;
    al-Nawawi, al-Majmu'; Hanafi, Maliki, Shafi'i, Hanbali schools on qisas.
    """

    model_id = "QSM-072"
    islamic_source = (
        "Quran 2:178-179 (qisas hayatun), 17:33 (sanctity of life); "
        "Ibn Rushd, Bidayat al-Mujtahid; al-Nawawi, al-Majmu'"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Cost coefficient for applying retributive response
    RESPONSE_COST_COEFF = 0.15
    # Deterrence decay constant (higher = faster saturation)
    DETERRENCE_ALPHA = 3.0
    # Recidivism weight in social harm calculation
    RECIDIVISM_WEIGHT = 0.40

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        self.config = config or {}
        self.name = "Qisas Retribution Optimal Control"
        self.framework = "Optimal control theory, deterrence theory, proportionality constraints"

    # ------------------------------------------------------------------
    # Interface
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "State space X ⊂ ℝⁿ representing social harm levels",
            "Control space U = [0, harm_severity] (proportionality constraint)",
            "Hamiltonian H: X × U × ℝⁿ × ℝ → ℝ",
            "Co-state (adjoint) variable λ ∈ ℝⁿ",
            "Pontryagin minimum principle: u* = argmin_u H",
            "Deterrence function D: U → [0,1] (concave, saturating)",
            "Proportionality set P = {u : u ≤ harm_severity}",
            "Pardon (ʿafw) operator: alternative u = 0 branch",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(x, u, λ, t) = L(x, u) + λᵀ f(x, u)  (Hamiltonian)",
            "dλ/dt = −∂H/∂x  (co-state / adjoint equation)",
            "u* = argmin_{u∈U} H  (Pontryagin minimum principle)",
            "proportionality: 0 ≤ u ≤ harm_severity",
            "D(u) = 1 − exp(−α·u)  (deterrence saturation, α > 0)",
            "R(u) = h·D(u) − c·u  (net harm reduction, c = response cost)",
            "qisas_score = deterrence_weight·D(u*) + (1−deterrence_weight)·(h−u*)/h",
            "social_harm_reduction = harm_severity × D(u*) − c·u*",
        ]

    def _deterrence(self, u: float, alpha: float = None) -> float:
        """D(u) = 1 − exp(−α·u), saturating deterrence function."""
        a = alpha or self.DETERRENCE_ALPHA
        return 1.0 - math.exp(-a * u)

    def _optimal_response(
        self, harm: float, recidivism: float, dw: float
    ) -> float:
        """
        Find u* ∈ [0, harm] that maximises net social benefit.
        Net benefit = dw * D(u) + (1-dw)*(harm - recidivism*u)/harm - cost*u
        Solved numerically via grid search (analytical optima requires Lambert W).
        """
        best_u = 0.0
        best_val = -math.inf
        steps = 200
        for i in range(steps + 1):
            u = harm * i / steps
            d = self._deterrence(u)
            future_harm = harm * (1.0 - recidivism * u / (harm + 1e-9))
            benefit = dw * d + (1.0 - dw) * (1.0 - future_harm / (harm + 1e-9))
            cost = self.RESPONSE_COST_COEFF * u / (harm + 1e-9)
            val = benefit - cost
            if val > best_val:
                best_val = val
                best_u = u
        return best_u

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute optimal qisas response.

        Args:
            inputs: dict with
                - harm_severity: float in [0,1] (magnitude of the harm)
                - recidivism_risk: float in [0,1] (probability of repeat harm)
                - deterrence_weight: float in [0,1] (weight on deterrence vs restoration)

        Returns:
            dict with 'proportional_response', 'deterrence_value',
            'social_harm_reduction', 'qisas_score'
        """
        harm = max(0.0, min(1.0, float(inputs.get("harm_severity", 0.5))))
        recidivism = max(0.0, min(1.0, float(inputs.get("recidivism_risk", 0.3))))
        dw = max(0.0, min(1.0, float(inputs.get("deterrence_weight", 0.5))))

        # Proportional response (bounded by harm_severity — Quran 2:178)
        u_star = self._optimal_response(harm, recidivism, dw)
        proportional_response = round(min(u_star, harm), 6)

        deterrence_value = round(self._deterrence(proportional_response), 6)

        # Social harm reduction: avoided future harm minus response cost
        avoided_harm = harm * deterrence_value * (1.0 + self.RECIDIVISM_WEIGHT * recidivism)
        response_cost = self.RESPONSE_COST_COEFF * proportional_response
        social_harm_reduction = round(avoided_harm - response_cost, 6)

        # Qisas score: composite index in [0,1]
        proportionality_score = 1.0 - abs(proportional_response - harm) / (harm + 1e-9)
        qisas_score = round(
            dw * deterrence_value
            + (1.0 - dw) * proportionality_score,
            6,
        )

        # Hamiltonian value at optimum (simplified)
        lambda_costate = dw  # co-state approximation
        H_star = round(
            response_cost + lambda_costate * (harm - harm * deterrence_value),
            6,
        )

        explanation = (
            f"Harm severity: {harm:.4f}. "
            f"Recidivism risk: {recidivism:.4f}. "
            f"Deterrence weight: {dw:.4f}. "
            f"Optimal response u*={proportional_response:.4f} (≤ harm={harm:.4f}). "
            f"Deterrence D(u*)={deterrence_value:.4f}. "
            f"Social harm reduction: {social_harm_reduction:.4f}. "
            f"Qisas score: {qisas_score:.4f}. "
            f"Hamiltonian H*={H_star:.4f}. "
            "Reference: Quran 2:178-179 ('wa lakum fi al-qisas hayatun')."
        )

        return {
            "proportional_response": proportional_response,
            "deterrence_value": deterrence_value,
            "social_harm_reduction": social_harm_reduction,
            "qisas_score": qisas_score,
            "hamiltonian_value": H_star,
            "proportionality_satisfied": proportional_response <= harm + 1e-6,
            "verse_reference": "Quran 2:178-179, 17:33",
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Proportionality: response must not exceed harm
        r1 = self.compute({"harm_severity": 0.7, "recidivism_risk": 0.4, "deterrence_weight": 0.6})
        checks.append(r1["proportional_response"] <= 0.7 + 1e-6)

        # Zero harm → zero response
        r2 = self.compute({"harm_severity": 0.0, "recidivism_risk": 0.0, "deterrence_weight": 0.5})
        checks.append(r2["proportional_response"] == 0.0)

        # Deterrence value in [0,1]
        checks.append(0.0 <= r1["deterrence_value"] <= 1.0)

        # Qisas score in [0,1]
        checks.append(0.0 <= r1["qisas_score"] <= 1.0)

        return {"valid": all(checks), "checks": checks, "n_checks": len(checks)}

    def __repr__(self) -> str:
        return f"QisasRetributionOptimal(model_id={self.model_id})"

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    model = QisasRetributionOptimal()
    result = model.compute({"harm_severity": 0.8, "recidivism_risk": 0.5, "deterrence_weight": 0.6})
    print("Response:", result["proportional_response"])
    print("Qisas score:", result["qisas_score"])
    print("Verify:", model.verify())

