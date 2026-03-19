#!/usr/bin/env python3
"""AlLatifPerturbation: Perturbation theory for subtle sensitivity analysis.

Quran 6:103 — "Vision cannot grasp Him but He grasps all vision — He is
Al-Latif (Subtle)." Subtlety is formalised as the ability to detect and
respond to infinitesimally small perturbations; modelled via perturbation
expansion f(x,eps) = f_0(x) + eps*f_1(x) + eps^2*f_2(x).
"""
import math
from typing import Any, Dict, List, Optional


class AlLatifPerturbation:
    """Perturbation theory sensitivity model grounded in Quran 6:103.

    Islamic source: Quran 6:103 — 'Vision cannot grasp Him but He grasps
    all vision — He is Al-Latif (Subtle).'
    """

    model_id = "QSM-425"
    islamic_source = (
        "Quran 6:103 — 'Vision cannot grasp Him but He grasps all vision "
        "— He is Al-Latif (Subtle)'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Latif Perturbation"
        self.framework = "Perturbation theory, sensitivity analysis"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Perturbation expansion: f(x,eps) = sum_n eps^n * f_n(x)",
            "Zeroth order: f_0(x) = f_params[0] * x^2 + f_params[1] * x + f_params[2]",
            "First order: f_1(x) = derivative of f_0 w.r.t. x",
            "Second order: f_2(x) = second derivative of f_0 / 2",
            "Sensitivity: |df/deps| at eps=0 = |f_1(x)|",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f(x,eps) = f_0(x) + eps*f_1(x) + eps^2*f_2(x)",
            "f_0(x) = a*x^2 + b*x + c",
            "f_1(x) = 2*a*x + b  (first perturbation)",
            "f_2(x) = a  (second perturbation / half second derivative)",
            "latif_score = tanh(|sensitivity| / (1 + |f_0(x)|))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate perturbation expansion at given x and epsilon.

        Parameters
        ----------
        inputs:
            f_params : List[float] — [a, b, c] coefficients of f_0(x) = a*x^2+b*x+c.
            epsilon  : float — perturbation size.
            x        : float — evaluation point.

        Returns
        -------
        dict with keys:
            zeroth_order : float — f_0(x).
            first_order  : float — eps * f_1(x).
            second_order : float — eps^2 * f_2(x).
            sensitivity  : float — |f_1(x)| (sensitivity at eps=0).
            latif_score  : float.
        """
        f_params: List[float] = inputs.get("f_params", [1.0, 0.0, 0.0])
        epsilon: float = float(inputs.get("epsilon", 0.1))
        x: float = float(inputs.get("x", 1.0))

        # Ensure 3 coefficients
        while len(f_params) < 3:
            f_params = list(f_params) + [0.0]
        a, b, c = float(f_params[0]), float(f_params[1]), float(f_params[2])

        # Zeroth order
        f0 = a * x ** 2 + b * x + c

        # First perturbation: d/dx f_0 — captures sensitivity to x via linear response
        f1_at_x = 2.0 * a * x + b
        first_order = epsilon * f1_at_x

        # Second perturbation: d^2/dx^2 f_0 / 2
        f2_at_x = a  # second derivative / 2 of a*x^2+b*x+c is a
        second_order = (epsilon ** 2) * f2_at_x

        sensitivity = abs(f1_at_x)

        latif_score = math.tanh(sensitivity / (1.0 + abs(f0)))

        return {
            "zeroth_order": f0,
            "first_order": first_order,
            "second_order": second_order,
            "sensitivity": sensitivity,
            "latif_score": latif_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: zero perturbation -> first_order == 0 and second_order == 0
        r1 = self.compute({"f_params": [1.0, 2.0, 3.0], "epsilon": 0.0, "x": 2.0})
        checks.append({
            "name": "zero_epsilon_no_correction",
            "passed": abs(r1["first_order"]) < 1e-12 and abs(r1["second_order"]) < 1e-12,
            "detail": "Zero perturbation gives zero correction terms",
        })

        # Check 2: sensitivity equals |df_0/dx|
        r2 = self.compute({"f_params": [1.0, 0.0, 0.0], "epsilon": 0.1, "x": 3.0})
        # f0 = x^2, f1 = 2x = 6 at x=3
        checks.append({
            "name": "sensitivity_correct",
            "passed": abs(r2["sensitivity"] - 6.0) < 1e-9,
            "detail": "Sensitivity matches |2*a*x + b|",
        })

        # Check 3: latif_score in (0, 1)
        r3 = self.compute({"f_params": [1.0, 1.0, 0.0], "epsilon": 0.1, "x": 1.0})
        checks.append({
            "name": "latif_score_range",
            "passed": 0.0 < r3["latif_score"] < 1.0,
            "detail": "Latif score is in (0, 1)",
        })

        # Check 4: Quranic source present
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
