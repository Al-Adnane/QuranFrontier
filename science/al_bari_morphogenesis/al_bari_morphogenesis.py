#!/usr/bin/env python3
"""AlBariMorphogenesis: Al-Bari as morphogenetic field with Turing instability.

Al-Bari (البارئ) — The Originator/Shaper — appears in Al-Hashr:24. Bari derives
from bara'a: to originate distinct forms. This model formalises Al-Bari as a
Turing morphogenetic field: reaction-diffusion equations for activator u and
inhibitor v, where D_v/D_u >> 1 causes Turing instability that creates biological
patterns and forms from initially homogeneous states.
"""
from typing import Any, Dict, List, Optional
import math


class AlBariMorphogenesis:
    """Turing morphogenesis model of Al-Bari (The Originator of Forms).

    Islamic source: Quran Al-Hashr:24
    ('Al-Khaliq Al-Bari Al-Musawwir').
    """

    model_id = "QSM-583"
    islamic_source = "Quran Al-Hashr:24 ('Al-Khaliq Al-Bari Al-Musawwir')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Bari Morphogenesis"
        self.framework = "Turing reaction-diffusion, morphogenetic field, pattern formation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Activator: du/dt = D_u * nabla^2(u) + f(u, v)",
            "Inhibitor: dv/dt = D_v * nabla^2(v) + g(u, v)",
            "Turing condition: D_v / D_u >> 1 (long-range inhibition)",
            "Linear stability: eigenvalue lambda = D_k * k^2 + J_ij",
            "Pattern wavelength: lambda_T = 2*pi / k_T",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "du/dt = D_u * nabla^2(u) + f(u,v)",
            "dv/dt = D_v * nabla^2(v) + g(u,v)",
            "Turing ratio: d = D_v / D_u >> 1",
            "Critical wavenumber: k_c^2 = sqrt(det(J) / D_v)",
            "Pattern: u(x,t) ~ u* + A*cos(k_c*x)*exp(lambda_max*t)",
        ]

    def _turing_ratio(self, d_u: float, d_v: float) -> float:
        """Turing diffusion ratio D_v / D_u."""
        if d_u <= 0:
            return float("inf")
        return d_v / d_u

    def _turing_condition(self, d_u: float, d_v: float, threshold: float = 4.0) -> bool:
        """Turing instability requires D_v/D_u > threshold (typically >> 1)."""
        return self._turing_ratio(d_u, d_v) > threshold

    def _critical_wavenumber(self, d_u: float, d_v: float,
                              a: float = 1.0, b: float = -1.0,
                              c: float = 2.0, d_: float = -3.0) -> float:
        """Approximate critical wavenumber from Jacobian trace/det."""
        # Jacobian J = [[a, b], [c, d_]]
        det_j = a * d_ - b * c
        if det_j <= 0 or d_v <= 0:
            return 0.0
        return (det_j / d_v) ** 0.25

    def _pattern_wavelength(self, k: float) -> float:
        """Spatial wavelength of Turing pattern."""
        if k <= 0:
            return float("inf")
        return 2.0 * math.pi / k

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Turing morphogenesis metrics.

        Parameters
        ----------
        inputs:
            d_u       : float — activator diffusion coefficient (default 0.01).
            d_v       : float — inhibitor diffusion coefficient (default 1.0).
            u_star    : float — homogeneous steady state activator (default 1.0).
            v_star    : float — homogeneous steady state inhibitor (default 1.0).

        Returns
        -------
        dict with keys:
            turing_ratio    : D_v / D_u.
            turing_unstable : True if Turing condition met.
            critical_k      : critical wavenumber.
            pattern_wavelength: 2*pi/k_c.
            morphogenetic_power: dimensionless pattern amplitude proxy.
        """
        d_u: float = float(inputs.get("d_u", 0.01))
        d_v: float = float(inputs.get("d_v", 1.0))

        if d_u <= 0:
            d_u = 0.01
        if d_v <= 0:
            d_v = 1.0

        ratio = self._turing_ratio(d_u, d_v)
        unstable = self._turing_condition(d_u, d_v)
        k_c = self._critical_wavenumber(d_u, d_v)
        wavelength = self._pattern_wavelength(k_c)

        # Morphogenetic power: log of ratio (proxy for pattern richness)
        morph_power = math.log(ratio) if ratio > 1.0 else 0.0

        return {
            "turing_ratio": ratio,
            "turing_unstable": unstable,
            "critical_k": k_c,
            "pattern_wavelength": wavelength,
            "morphogenetic_power": morph_power,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"d_u": 0.01, "d_v": 1.0})
        checks.append({
            "name": "turing_ratio_large",
            "passed": r["turing_ratio"] > 4.0,
            "detail": "Turing ratio D_v/D_u = 100 >> 1",
        })
        checks.append({
            "name": "turing_unstable",
            "passed": r["turing_unstable"] is True,
            "detail": "System is Turing unstable with large ratio",
        })
        # Equal diffusion → no Turing instability
        r2 = self.compute({"d_u": 1.0, "d_v": 1.0})
        checks.append({
            "name": "equal_diffusion_stable",
            "passed": r2["turing_unstable"] is False,
            "detail": "Equal diffusion does not give Turing instability",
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
