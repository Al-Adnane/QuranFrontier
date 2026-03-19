#!/usr/bin/env python3
"""ZulmatDarknessAbsorption: Darkness as total absorption (zero albedo) - Beer-Lambert law.

Zulmat (darkness/spiritual opacity) is modelled via the Beer-Lambert law:
I = I0 * exp(-alpha * x). As absorption coefficient alpha -> infinity,
transmitted intensity I -> 0, representing complete darkness (zulmat).
Spiritual opacity corresponds to large alpha in the moral medium.
"""
from typing import Any, Dict, List, Optional
import math


class ZulmatDarknessAbsorption:
    """Beer-Lambert absorption model of zulmat (spiritual darkness).

    Islamic sources: Quran 2:17 (Al-Baqarah:17); 6:1 (Al-An'am:1).
    """

    model_id = "QSM-545"
    islamic_source = "Quran 2:17 (Al-Baqarah:17); 6:1 (Al-An'am:1)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Zulmat Darkness Absorption"
        self.framework = (
            "Darkness as total absorption (zero albedo); Beer-Lambert law for "
            "spiritual opacity; alpha -> infinity gives zulmat"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Beer-Lambert law: I = I0 * exp(-alpha * x)",
            "Optical depth: tau = alpha * x",
            "Albedo: A = I/I0 = exp(-tau); zulmat when A -> 0",
            "Absorption coefficient: alpha = n * sigma (density * cross-section)",
            "Total darkness limit: lim_{alpha->inf} I = 0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I = I0 * exp(-alpha * x)",
            "alpha -> infinity gives zulmat (complete darkness)",
            "Opacity fraction: 1 - I/I0 = 1 - exp(-alpha*x)",
            "Half-depth: x_half = ln(2)/alpha",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Beer-Lambert transmission and darkness metrics.

        Parameters
        ----------
        inputs:
            I0    : float — incident intensity (default 1.0).
            alpha : float — absorption coefficient (default 1.0).
            x     : float — path length through medium (default 1.0).

        Returns
        -------
        dict with keys:
            transmitted_intensity: I = I0 * exp(-alpha * x).
            optical_depth        : tau = alpha * x.
            albedo               : I / I0 (fraction transmitted).
            opacity              : 1 - albedo (fraction absorbed).
            is_zulmat            : bool — albedo < 0.01 (>99% absorbed).
        """
        I0 = float(inputs.get("I0", 1.0))
        alpha = float(inputs.get("alpha", 1.0))
        x = float(inputs.get("x", 1.0))

        if I0 <= 0:
            I0 = 1.0
        if alpha < 0:
            alpha = 0.0
        if x < 0:
            x = 0.0

        tau = alpha * x
        # Cap tau to avoid underflow
        transmitted = I0 * math.exp(-min(tau, 700.0))
        albedo = transmitted / I0 if I0 > 0 else 0.0
        opacity = 1.0 - albedo
        is_zulmat = albedo < 0.01

        return {
            "transmitted_intensity": transmitted,
            "optical_depth": tau,
            "albedo": albedo,
            "opacity": opacity,
            "is_zulmat": is_zulmat,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_transparent = self.compute({"alpha": 0.0, "x": 10.0, "I0": 1.0})
        r_dark = self.compute({"alpha": 100.0, "x": 1.0, "I0": 1.0})
        r_half = self.compute({"alpha": math.log(2), "x": 1.0, "I0": 1.0})

        checks.append({
            "name": "zero_absorption_transparent",
            "passed": abs(r_transparent["albedo"] - 1.0) < 1e-9,
            "detail": "Zero absorption => full transmission",
        })
        checks.append({
            "name": "high_alpha_is_zulmat",
            "passed": r_dark["is_zulmat"] is True,
            "detail": "High absorption => zulmat (darkness)",
        })
        checks.append({
            "name": "half_depth_formula",
            "passed": abs(r_half["albedo"] - 0.5) < 1e-6,
            "detail": "alpha=ln(2), x=1 => half intensity",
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
