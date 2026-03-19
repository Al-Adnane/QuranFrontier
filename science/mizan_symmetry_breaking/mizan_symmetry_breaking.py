#!/usr/bin/env python3
"""MizanSymmetryBreaking: The cosmic Balance as an order parameter of SSB.

Quran 55:7-9 commands humanity not to transgress the Mizan (Balance) that Allah
set up with the heavens. This module models the Mizan as the vacuum expectation
value (VEV) of a scalar field in a Landau-Ginzburg / Higgs-type potential:
V(φ) = (a/2)φ² + (b/4)φ⁴. When a < 0 and b > 0, spontaneous symmetry breaking
(SSB) occurs and the field acquires a VEV v = sqrt(-a/(2b)), establishing
'balance'. Deviation from v measures transgression of the Mizan.
"""
from typing import Any, Dict, List, Optional
import math


class MizanSymmetryBreaking:
    """Cosmic Balance (Mizan) as an SSB order parameter.

    Islamic source: Quran 55:7-9 ('He raised the heaven and set up the Balance
    (Mizan)... do not transgress the Balance'), 57:25. The Mizan is formalised
    as the VEV of a Landau-Ginzburg scalar field; transgression is the order
    parameter |⟨φ⟩ - v|.
    """

    model_id = "QSM-510"
    islamic_source = (
        "Quran 55:7-9 ('He raised the heaven and set up the Balance (Mizan)... "
        "do not transgress the Balance'), 57:25"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mizan Symmetry Breaking"
        self.framework = (
            "Spontaneous symmetry breaking, Higgs mechanism, "
            "order parameter, Landau-Ginzburg theory"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Landau-Ginzburg potential: V(φ) = (a/2)φ² + (b/4)φ⁴",
            "VEV: v = sqrt(-a / (2b))  for a < 0, b > 0  (SSB condition)",
            "Order parameter: OP = |⟨φ⟩ - v|",
            "Balance score: 1 - tanh(OP)  — maximum when ⟨φ⟩ = v",
            "SSB fraction: |a| / (|a| + |b|)",
            "Mean field: ⟨φ⟩ = (1/N) Σ φ_i",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v = sqrt(-a / (2b))  if a < 0 and b > 0  else 0",
            "V_i = (a/2)φ_i² + (b/4)φ_i⁴",
            "φ_mean = Σφ_i / N",
            "OP = |φ_mean - v|",
            "balance_score = 1 - tanh(OP)",
            "symmetry_breaking = |a| / (|a| + |b|)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Landau-Ginzburg / Higgs SSB observables.

        Parameters
        ----------
        inputs:
            phi_field          : List[float] — field values at sample points
                                 (default [0.5, 0.8, 1.0, 0.9, 0.7]).
            potential_coeff_a  : float — quadratic coefficient (default -1.0).
            potential_coeff_b  : float — quartic coefficient (default 0.5).

        Returns
        -------
        dict with keys:
            vev               : float — vacuum expectation value.
            order_parameter   : float — |⟨φ⟩ - v|.
            balance_score     : float — 1 - tanh(OP) in [0, 1].
            symmetry_breaking : float — |a|/(|a|+|b|) in [0, 1].
            mean_field        : float — sample mean of phi_field.
        """
        phi_field: List[float] = list(
            inputs.get("phi_field", [0.5, 0.8, 1.0, 0.9, 0.7])
        )
        a: float = float(inputs.get("potential_coeff_a", -1.0))
        b: float = float(inputs.get("potential_coeff_b", 0.5))

        if not phi_field:
            phi_field = [0.0]

        # VEV: only real when a < 0 and b > 0
        if a < 0 and b > 0:
            vev = math.sqrt(-a / (2.0 * b))
        else:
            vev = 0.0

        # Mean field
        phi_mean = sum(phi_field) / len(phi_field)

        # Order parameter
        order_parameter = abs(phi_mean - vev)

        # Balance score: maximum (= 1) when field is exactly at VEV
        balance_score = 1.0 - math.tanh(order_parameter)

        # Symmetry-breaking fraction
        abs_a = abs(a)
        abs_b = abs(b)
        symmetry_breaking = abs_a / (abs_a + abs_b) if (abs_a + abs_b) > 0 else 0.0

        return {
            "vev": vev,
            "order_parameter": order_parameter,
            "balance_score": balance_score,
            "symmetry_breaking": symmetry_breaking,
            "mean_field": phi_mean,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "vev_positive_for_ssb",
            "passed": result["vev"] > 0,
            "detail": "Default a=-1, b=0.5 gives positive VEV via SSB",
        })

        checks.append({
            "name": "balance_score_range",
            "passed": 0.0 <= result["balance_score"] <= 1.0,
            "detail": "Balance score must be in [0, 1]",
        })

        checks.append({
            "name": "symmetry_breaking_range",
            "passed": 0.0 <= result["symmetry_breaking"] <= 1.0,
            "detail": "Symmetry-breaking fraction must be in [0, 1]",
        })

        checks.append({
            "name": "order_parameter_nonneg",
            "passed": result["order_parameter"] >= 0,
            "detail": "Order parameter is an absolute value, must be non-negative",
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
