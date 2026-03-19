#!/usr/bin/env python3
"""HayyQayyumFixedPoint: Divine self-subsistence as a Banach fixed-point attractor.

Al-Hayy (Ever-Living) and Al-Qayyum (Self-Sustaining) are two of the greatest
Names of Allah appearing in Ayat al-Kursi (Quran 2:255). The Banach fixed-point
theorem guarantees a unique, stable equilibrium for any contraction mapping —
an evocative mathematical parallel to the concept of a self-sustaining,
eternal existential anchor.
"""
import math
from typing import Any, Dict, List, Optional


class HayyQayyumFixedPoint:
    """Fixed-point attractor model grounded in the Banach contraction theorem.

    Islamic source: Quran 2:255 — Ayat al-Kursi: 'Allah — there is no deity
    except Him, the Ever-Living (Al-Hayy), the Self-Sustaining (Al-Qayyum).'
    """

    model_id = "QSM-259"
    islamic_source = "Quran 2:255 — Ayat al-Kursi: 'Allah — there is no deity except Him, the Ever-Living (Al-Hayy), the Self-Sustaining (Al-Qayyum)'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hayy Qayyum Fixed Point"
        self.framework = "Banach fixed-point theorem, contraction mappings, attractor dynamics, Lipschitz continuity"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Metric space (X, d) with complete metric d",
            "Contraction f: X→X with d(f(x),f(y)) ≤ k·d(x,y), k < 1",
            "Unique fixed point x* = f(x*) guaranteed by Banach theorem",
            "Convergence rate geometric: d(xₙ,x*) ≤ kⁿ/(1-k)·d(x₁,x₀)",
            "Picard iteration: xₙ₊₁ = f(xₙ) → x* as n → ∞",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d(f(x),f(y)) ≤ k·d(x,y), k < 1 (Lipschitz contraction)",
            "x* = f(x*) (fixed point condition)",
            "d(xₙ,x*) ≤ kⁿ/(1-k)·d(x₁,x₀) (convergence bound)",
            "hayy_qayyum_score = tanh(1/(1-lipschitz_constant + ε))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run Picard iteration and analyse convergence to fixed point.

        Parameters
        ----------
        inputs:
            mapping_func_coeffs: List[float] — [a, b] for f(x) = a*x + b (default [0.5, 0.1]).
            initial_point      : float        — starting point x₀ (default 2.0).
            n_iterations       : int          — number of Picard steps (default 50).

        Returns
        -------
        dict with keys:
            fixed_point          : float — converged value after n_iterations.
            convergence_rate     : float — kⁿ (geometric decay) or inf.
            is_contraction       : bool  — |a| < 1.
            lipschitz_constant   : float — |a|.
            hayy_qayyum_score    : float — tanh-score rewarding strong contractions.
            n_iterations         : int   — iterations performed.
        """
        coeffs: List[float] = inputs.get("mapping_func_coeffs", [0.5, 0.1])
        x0: float = float(inputs.get("initial_point", 2.0))
        n_iter: int = int(inputs.get("n_iterations", 50))

        a = float(coeffs[0])
        b = float(coeffs[1]) if len(coeffs) > 1 else 0.0

        def f(x: float) -> float:
            return a * x + b

        # Picard iteration
        x = x0
        for _ in range(n_iter):
            x = f(x)
        fixed_point = x

        lipschitz_constant = abs(a)
        is_contraction = lipschitz_constant < 1.0

        if is_contraction:
            convergence_rate = lipschitz_constant ** n_iter
            hayy_qayyum_score = math.tanh(1.0 / (1.0 - lipschitz_constant + 1e-6))
        else:
            convergence_rate = float("inf")
            hayy_qayyum_score = 0.0

        return {
            "fixed_point": float(fixed_point),
            "convergence_rate": convergence_rate,
            "is_contraction": bool(is_contraction),
            "lipschitz_constant": float(lipschitz_constant),
            "hayy_qayyum_score": float(hayy_qayyum_score),
            "n_iterations": n_iter,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks with default coefficients [0.5, 0.1]."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "is_contraction",
            "passed": result["is_contraction"] is True,
            "detail": "Default coeffs [0.5, 0.1] give |a|=0.5 < 1 (contraction)",
        })
        checks.append({
            "name": "lipschitz_below_one",
            "passed": result["lipschitz_constant"] < 1.0,
            "detail": "Lipschitz constant must be strictly less than 1 for default",
        })
        checks.append({
            "name": "fixed_point_approx",
            "passed": abs(result["fixed_point"] - 0.2) < 0.01,
            "detail": "Analytical fixed point = 0.1/(1-0.5) = 0.2",
        })
        checks.append({
            "name": "hayy_qayyum_score_positive",
            "passed": result["hayy_qayyum_score"] > 0.0,
            "detail": "Score must be positive for a contraction mapping",
        })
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
