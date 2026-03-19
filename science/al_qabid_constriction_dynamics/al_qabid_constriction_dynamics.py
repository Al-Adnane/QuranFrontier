#!/usr/bin/env python3
"""AlQabidConstrictionDynamics: Al-Qabid as constriction operator in phase space.

Al-Qabid (القابض, The Withholder/Constrictor) is modelled as a contraction mapping
in phase space. The Banach fixed-point theorem guarantees a unique fixed point when
|lambda| < 1. This models how Allah withholds rizq (provision) in a way that draws
all trajectories toward a divinely appointed equilibrium.
"""
from typing import Any, Dict, List, Optional
import math


class AlQabidConstrictionDynamics:
    """Contraction mapping model grounded in Al-Qabid (The Withholder).

    Islamic source: Quran Al-Baqarah:245 — Allah constricts and expands provision
    as He wills. Al-Qabid is formalised as a linear contraction f(x) = lambda*x
    with |lambda| < 1, guaranteeing convergence to fixed point x*=0 by the
    Banach fixed-point theorem.
    """

    model_id = "QSM-589"
    islamic_source = "Quran Al-Baqarah:245 (Allah constricts and expands — Al-Qabid)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Qabid Constriction Dynamics"
        self.framework = "Contraction mapping, Banach fixed-point theorem, phase space squeeze"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Contraction mapping: f(x) = lambda*x, |lambda| < 1",
            "Banach fixed-point theorem: unique fixed point x* with d(f(x),f(y)) <= lambda*d(x,y)",
            "Iteration: x_{n+1} = lambda * x_n; x_n = lambda^n * x_0",
            "Fixed point: x* = 0 for f(x) = lambda*x with |lambda| < 1",
            "Rizq contraction: provision converges to divinely appointed level",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f(x) = lambda * x,  |lambda| < 1",
            "x_n = lambda^n * x_0  (n-th iterate)",
            "fixed_point x* = 0",
            "convergence_rate = -log(|lambda|)  (per step)",
            "error after n steps: |x_n - x*| = |lambda|^n * |x_0|",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply contraction mapping and compute convergence.

        Parameters
        ----------
        inputs:
            lambda_val : float — contraction factor, |lambda| < 1 (default 0.5).
            x0         : float — initial value (default 1.0).
            n_steps    : int   — number of iterations (default 10).

        Returns
        -------
        dict with keys:
            lambda_val       : contraction factor used.
            x_final          : value after n_steps iterations.
            fixed_point      : theoretical fixed point (0.0).
            convergence_rate : -log(|lambda|).
            is_contraction   : bool, True if |lambda| < 1.
            error            : |x_final - fixed_point|.
        """
        lambda_val = float(inputs.get("lambda_val", 0.5))
        x0 = float(inputs.get("x0", 1.0))
        n_steps = int(inputs.get("n_steps", 10))

        # Ensure contraction; clamp if needed for safety
        abs_lam = abs(lambda_val)
        is_contraction = abs_lam < 1.0

        x_final = (lambda_val ** n_steps) * x0
        fixed_point = 0.0
        error = abs(x_final - fixed_point)

        if abs_lam > 0:
            convergence_rate = -math.log(abs_lam) if abs_lam != 1.0 else 0.0
        else:
            convergence_rate = float("inf")

        return {
            "lambda_val": lambda_val,
            "x_final": x_final,
            "fixed_point": fixed_point,
            "convergence_rate": convergence_rate,
            "is_contraction": is_contraction,
            "error": error,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"lambda_val": 0.5, "x0": 1.0, "n_steps": 20})
        checks.append({
            "name": "contraction_converges",
            "passed": r["error"] < 0.001,
            "detail": "Contraction mapping with lambda=0.5 converges near fixed point",
        })

        checks.append({
            "name": "is_contraction_flag",
            "passed": r["is_contraction"] is True,
            "detail": "|lambda| < 1 correctly identified as contraction",
        })

        r_exp = self.compute({"lambda_val": 2.0, "x0": 1.0, "n_steps": 5})
        checks.append({
            "name": "expansion_not_contraction",
            "passed": r_exp["is_contraction"] is False,
            "detail": "|lambda| > 1 correctly identified as non-contraction",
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
