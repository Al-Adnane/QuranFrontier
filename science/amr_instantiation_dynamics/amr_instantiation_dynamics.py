#!/usr/bin/env python3
"""AmrInstantiationDynamics: The divine command 'Kun' modelled as an idempotent projection.

The Quranic 'kun fa-yakun' (Be! and it is) describes instantaneous actualization of
potentiality. This module formalises that process as an idempotent projection operator
A: H → H satisfying A² = A. The operator maps any quantum potentiality state |ψ⟩ to an
actualized state |φ⟩. The 'potentiality gap' ||A|ψ⟩ - |ψ⟩||₂ measures how far the
input state is from being already actualized, while the Kun score quantifies the degree
of instantiation achieved.
"""
from typing import Any, Dict, List, Optional
import math


class AmrInstantiationDynamics:
    """Idempotent projection model of divine creative instantiation.

    Islamic source: Quran 36:82 ('kun fa-yakun'), 40:68 — the divine command
    'Be!' is formalised as a projection operator satisfying A² = A, mapping
    potentiality states to actualized reality via fixed-point convergence.
    """

    model_id = "QSM-501"
    islamic_source = "Quran 36:82 ('kun fa-yakun'), 40:68"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Amr Instantiation Dynamics"
        self.framework = (
            "Idempotent projection operators, fixed-point actualization, "
            "non-commutative C*-algebra"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Idempotent operator: A² = A (projection property)",
            "Hilbert space projection: A|ψ⟩ = |φ⟩ (actualization map)",
            "Potentiality gap: ||A|ψ⟩ - |ψ⟩||₂ (distance to fixed point)",
            "C*-algebra self-adjointness: A = A† (orthogonal projection)",
            "Kun score: κ = 1 - exp(-||A|ψ⟩||₂) (actualization measure)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A² = A  (idempotency, core projection axiom)",
            "A|ψ⟩ = |φ⟩  (fixed-point actualization)",
            "gap = ||A|ψ⟩ - |ψ⟩||₂  (potentiality distance)",
            "κ = 1 - exp(-tanh(||A|ψ⟩||₂))  (Kun score)",
            "fixed_point ∈ span(e_1, ..., e_k)  (k = projection_dim)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _l2_norm(self, v: List[float]) -> float:
        return math.sqrt(sum(x * x for x in v))

    def _project(self, state: List[float], dim: int) -> List[float]:
        """Orthogonal projection onto the first `dim` standard basis vectors."""
        result = list(state)
        for i in range(len(result)):
            if i >= dim:
                result[i] = 0.0
        return result

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute idempotent projection and Kun actualization score.

        Parameters
        ----------
        inputs:
            state_vector   : List[float] — potentiality state |ψ⟩ (default [1.0, 0.0, 1.0, 0.0]).
            projection_dim : int         — dimension of projection subspace (default 2).

        Returns
        -------
        dict with keys:
            actualization_gap : ||A|ψ⟩ - |ψ⟩||₂, potentiality distance.
            projection_norm   : ||A|ψ⟩||₂, norm of the actualized state.
            kun_score         : 1 - exp(-tanh(projection_norm)), in [0, 1).
            fixed_point       : A|ψ⟩ as a list of floats.
        """
        state_vector: List[float] = [
            float(x) for x in inputs.get("state_vector", [1.0, 0.0, 1.0, 0.0])
        ]
        projection_dim: int = int(inputs.get("projection_dim", 2))
        projection_dim = max(1, min(projection_dim, len(state_vector)))

        # Apply idempotent projection A onto first projection_dim components
        fixed_point = self._project(state_vector, projection_dim)

        # Verify idempotency: A(A|ψ⟩) == A|ψ⟩ (applied internally)
        double_projected = self._project(fixed_point, projection_dim)
        assert all(
            abs(double_projected[i] - fixed_point[i]) < 1e-12
            for i in range(len(fixed_point))
        ), "Idempotency violation: A² ≠ A"

        # Potentiality gap: distance from state to its projection
        diff = [fixed_point[i] - state_vector[i] for i in range(len(state_vector))]
        actualization_gap = self._l2_norm(diff)

        # Norm of projected (actualized) state
        projection_norm = self._l2_norm(fixed_point)

        # Kun score — saturating measure of actualization
        kun_score = 1.0 - math.exp(-math.tanh(projection_norm))

        return {
            "actualization_gap": actualization_gap,
            "projection_norm": projection_norm,
            "kun_score": kun_score,
            "fixed_point": fixed_point,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: idempotency A² = A
        r = self.compute({"state_vector": [1.0, 0.5, 0.5, 1.0], "projection_dim": 2})
        fp = r["fixed_point"]
        fp2 = self._project(fp, 2)
        checks.append({
            "name": "idempotency",
            "passed": all(abs(fp2[i] - fp[i]) < 1e-12 for i in range(len(fp))),
            "detail": "A²|ψ⟩ = A|ψ⟩ holds exactly",
        })

        # Check 2: actualization_gap >= 0
        checks.append({
            "name": "gap_nonnegative",
            "passed": r["actualization_gap"] >= 0.0,
            "detail": "Potentiality gap is a non-negative real number",
        })

        # Check 3: kun_score in [0, 1)
        checks.append({
            "name": "kun_score_range",
            "passed": 0.0 <= r["kun_score"] < 1.0,
            "detail": "Kun score is bounded in [0, 1)",
        })

        # Check 4: fixed_point components match state_vector for projected dims
        r2 = self.compute({"state_vector": [3.0, 7.0, 2.0], "projection_dim": 2})
        checks.append({
            "name": "fixed_point_subset",
            "passed": r2["fixed_point"][0] == 3.0 and r2["fixed_point"][1] == 7.0
            and r2["fixed_point"][2] == 0.0,
            "detail": "Fixed point preserves projected components and zeros rest",
        })

        # Check 5: Islamic source declared
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
