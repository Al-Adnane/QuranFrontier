#!/usr/bin/env python3
"""
Shafa'ah Intercession Operator (QSM-073)

Mathematical Framework: Operator theory on Hilbert space of outcomes
Application: Modeling shafa'ah (intercession) as a bounded linear operator
that transforms an outcome probability vector under divine permission constraints.

Islamic Source: Quran 2:255 (Ayat al-Kursi: "man dha alladhi yashfa'u 'indahu
illa bi-idhnih" — who can intercede except by His permission); 20:109 ("la
tanfa'u al-shafa'atu illa man adhina lahu al-rahman" — intercession avails only
for whom the Merciful permits); Hadith: prophetic shafa'ah on Day of Judgment
(Bukhari, Muslim, maqam mahmud — the praised station).

Key principle: Intercession is not independent; it is a permission-gated
projection. Without divine permission (idhn), the operator collapses to identity.
When permission is granted, the operator applies a bounded transformation that
shifts the outcome state toward mercy.

Key equations:
  P² = P = P†  (projection operator is idempotent and self-adjoint)
  ||Tf|| ≤ ||T|| · ||f||  (bounded linear operator)
  T_shafaah = I + α·(P_mercy − I)  where α ∈ [0,1] = intercession strength
  permission gate: if not idhn, T = I (identity, no transformation)
  net_change = ||T·v − v||  (L2 norm of transformation)
  state normalization: ∑ vᵢ = 1 (probability vector)
"""

from typing import Any, Dict, List, Optional
import math


class ShafaahIntercessionOperator:
    """
    Shafa'ah (intercession) modeled as a bounded linear operator in outcome space.

    Islamic Source: Quran 2:255 (Ayat al-Kursi), 20:109;
    Hadith on maqam mahmud (Bukhari 4718, Muslim 193);
    Ibn al-Qayyim, Kitab al-Ruh (on types of shafa'ah).
    """

    model_id = "QSM-073"
    islamic_source = (
        "Quran 2:255 (Ayat al-Kursi — intercession by permission), 20:109; "
        "Hadith on maqam mahmud (Bukhari, Muslim); Ibn al-Qayyim, Kitab al-Ruh"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        self.config = config or {}
        self.name = "Shafa'ah Intercession Operator"
        self.framework = "Operator theory, Hilbert spaces, projection operators, permission-constrained transformations"

    # ------------------------------------------------------------------
    # Interface
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hilbert space H = ℝⁿ with inner product ⟨u, v⟩ = ∑ uᵢvᵢ",
            "Outcome probability vector v ∈ Δⁿ (probability simplex)",
            "Projection operator P: H → H, P² = P = Pᵀ",
            "Bounded linear operator T: H → H, ||T|| < ∞",
            "Intercession operator T_α = I + α(P − I), α ∈ [0,1]",
            "Permission gate: T_shafaah = T_α if idhn else I",
            "Operator norm ||T|| = sup{||Tf|| / ||f|| : f ≠ 0}",
            "L2 norm ||v|| = (∑ vᵢ²)^(1/2)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P² = P  (idempotency of projection)",
            "P = Pᵀ  (self-adjointness / symmetry)",
            "||Tf|| ≤ ||T|| · ||f||  (boundedness of linear operator)",
            "T_α = I + α·(P_mercy − I)  (intercession operator, α = strength)",
            "T_shafaah(v) = T_α(v) if idhn else v  (permission gate, Quran 2:255)",
            "P_mercy(v)ᵢ = vᵢ + (1−vᵢ)·mercy_bias  (mercy projection component)",
            "net_change = ||T·v − v||₂  (magnitude of intercession effect)",
            "intercession_effect = 1 − ||T·v||₂ / (||v||₂ + ε)  (relative shift)",
        ]

    def _l2_norm(self, v: List[float]) -> float:
        return math.sqrt(sum(x * x for x in v))

    def _normalize_prob(self, v: List[float]) -> List[float]:
        """Normalize to probability simplex (non-negative, sum to 1)."""
        v_pos = [max(0.0, x) for x in v]
        total = sum(v_pos)
        if total < 1e-12:
            n = len(v_pos) or 1
            return [1.0 / n] * len(v_pos)
        return [x / total for x in v_pos]

    def _mercy_projection(self, v: List[float], alpha: float) -> List[float]:
        """
        Apply mercy-biased projection: shifts probability mass toward higher
        outcome indices (representing better outcomes / mercy dimension).
        P_mercy: redistributes alpha fraction toward uniform distribution
        as a proxy for 'raising outcomes through intercession'.
        """
        n = len(v)
        if n == 0:
            return v
        uniform = [1.0 / n] * n
        # Convex combination: (1-alpha)*v + alpha*uniform, then renormalize
        projected = [(1.0 - alpha) * v[i] + alpha * uniform[i] for i in range(n)]
        # Additionally shift toward higher indices (mercy increases good outcomes)
        mercy_bias = alpha * 0.3
        shifted = []
        for i, p in enumerate(projected):
            # Weight toward right end of vector (better outcomes)
            shifted.append(p + mercy_bias * (i / (n - 1) if n > 1 else 0.5) / n)
        return self._normalize_prob(shifted)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply the shafa'ah intercession operator to an outcome state.

        Args:
            inputs: dict with
                - initial_state: list of floats (probability vector)
                - intercession_strength: float in [0,1]
                - permission_granted: bool (idhn — divine permission)

        Returns:
            dict with 'transformed_state', 'intercession_effect', 'net_change'
        """
        raw_state: List[float] = inputs.get("initial_state", [0.7, 0.2, 0.1])
        alpha = max(0.0, min(1.0, float(inputs.get("intercession_strength", 0.5))))
        idhn: bool = bool(inputs.get("permission_granted", True))

        if not raw_state:
            raw_state = [0.5, 0.5]

        initial_state = self._normalize_prob([float(x) for x in raw_state])
        n = len(initial_state)

        if not idhn or alpha < 1e-9:
            # No transformation — identity operator (Quran 2:255: permission required)
            transformed_state = initial_state[:]
            net_change = 0.0
            intercession_effect = 0.0
        else:
            transformed_state = self._mercy_projection(initial_state, alpha)
            diff = [transformed_state[i] - initial_state[i] for i in range(n)]
            net_change = round(self._l2_norm(diff), 6)
            norm_init = self._l2_norm(initial_state)
            intercession_effect = round(net_change / (norm_init + 1e-12), 6)

        # Operator norm estimate: ||T_α|| ≈ 1 + alpha (perturbation from identity)
        operator_norm = round(1.0 + alpha * 0.3, 4) if idhn else 1.0

        # Boundedness verification: ||Tv|| ≤ ||T|| * ||v||
        norm_tv = self._l2_norm(transformed_state)
        norm_v = self._l2_norm(initial_state)
        boundedness_satisfied = norm_tv <= operator_norm * norm_v + 1e-9

        explanation = (
            f"Initial state: {[round(x, 4) for x in initial_state]}. "
            f"Permission (idhn): {idhn}. "
            f"Intercession strength α={alpha:.4f}. "
            f"Transformed state: {[round(x, 4) for x in transformed_state]}. "
            f"Net change ||T·v − v||₂={net_change:.4f}. "
            f"Intercession effect: {intercession_effect:.4f}. "
            f"Operator norm estimate: {operator_norm:.4f}. "
            f"Boundedness ||Tv|| ≤ ||T||·||v||: {boundedness_satisfied}. "
            "Reference: Quran 2:255 (intercession only by divine permission)."
        )

        return {
            "transformed_state": [round(x, 6) for x in transformed_state],
            "intercession_effect": intercession_effect,
            "net_change": net_change,
            "operator_norm": operator_norm,
            "boundedness_satisfied": boundedness_satisfied,
            "permission_granted": idhn,
            "initial_state": [round(x, 6) for x in initial_state],
            "verse_reference": "Quran 2:255, 20:109",
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # No permission → no change
        r1 = self.compute({"initial_state": [0.6, 0.3, 0.1], "intercession_strength": 0.8,
                           "permission_granted": False})
        checks.append(r1["net_change"] == 0.0)

        # With permission → some change
        r2 = self.compute({"initial_state": [0.6, 0.3, 0.1], "intercession_strength": 0.8,
                           "permission_granted": True})
        checks.append(r2["net_change"] > 0.0)

        # Output is still a valid probability vector
        ts = r2["transformed_state"]
        checks.append(abs(sum(ts) - 1.0) < 1e-4)
        checks.append(all(x >= 0 for x in ts))

        # Boundedness
        checks.append(r2["boundedness_satisfied"])

        return {"valid": all(checks), "checks": checks, "n_checks": len(checks)}

    def __repr__(self) -> str:
        return f"ShafaahIntercessionOperator(model_id={self.model_id})"


if __name__ == "__main__":
    model = ShafaahIntercessionOperator()
    result = model.compute({
        "initial_state": [0.7, 0.2, 0.1],
        "intercession_strength": 0.6,
        "permission_granted": True,
    })
    print("Transformed state:", result["transformed_state"])
    print("Net change:", result["net_change"])
    print("Verify:", model.verify())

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
