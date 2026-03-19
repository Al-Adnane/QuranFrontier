#!/usr/bin/env python3
"""SunnahContinuityCondensed: Sunnah as a condensed-matter order parameter.

The Sunnah (سنة) — the continuous normative practice of the Prophet — provides
coherence across the Muslim community analogous to how an order parameter
describes collective alignment in a condensed-matter system. Below a "social
critical temperature", the community spontaneously orders around Sunnah
adherence; above it, disorder prevails.

The order parameter φ is computed as the population mean of adherence levels.
Phase is determined by comparing φ to a critical threshold. Correlation length
diverges near the critical point, reflecting the sociological sensitivity of
communities at the boundary of adherence.
"""
from typing import Any, Dict, List, Optional
import math


class SunnahContinuityCondensed:
    """Condensed-matter model of Sunnah as community order parameter.

    Islamic source: Hadith on following the Sunnah (Sahih Muslim, Book 7,
    Hadith 30: "Whoever holds firmly to my sunnah..."); concept of ijma'
    (scholarly consensus) as a phase-transition symmetry-breaking mechanism.
    """

    model_id = "QSM-075"
    islamic_source = (
        "Sahih Muslim 7:30 (hold firmly to my sunnah); "
        "concept of ijma' — scholarly consensus as symmetry breaking"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sunnah Continuity Condensed"
        self.framework = (
            "Landau order parameter theory, Ising-like phase transition, "
            "mean-field correlation length"
        )

    # ------------------------------------------------------------------
    def get_mathematical_structures(self) -> List[str]:
        return [
            "Order parameter: φ = (1/N) Σ adherence_i  ∈ [0,1]",
            "Free energy: F(φ,T) = a(T-Tc)φ² + bφ⁴  (Landau expansion)",
            "Phase boundary: T_c (critical social temperature)",
            "Correlation length: ξ = ξ₀ / |1 - T/T_c|^ν  (ν ≈ 0.5 mean-field)",
            "Spontaneous order for T < T_c: φ_eq = sqrt(a(Tc-T)/(2b))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "phi = mean(adherence_levels)",
            "T_c = 0.5  (normalised critical temperature)",
            "phase = 'ordered' if social_temperature < T_c else 'disordered'",
            "reduced_t = |social_temperature - T_c| + epsilon",
            "correlation_length = 1.0 / sqrt(reduced_t)  (mean-field exponent 0.5)",
        ]

    # ------------------------------------------------------------------
    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute order parameter and phase of Sunnah adherence.

        Parameters
        ----------
        inputs:
            practice_observations / adherence_levels : List[float]
                Individual adherence values in [0,1].
            temperature / social_temperature : float
                Normalised community disorder temperature; critical point at 0.5.

        Returns
        -------
        dict with keys:
            order_parameter    : float — mean adherence phi in [0,1].
            phase              : str   — 'ordered' | 'critical' | 'disordered'.
            correlation_length : float — diverges near critical temperature.
            crystallinity      : float — fraction of observations above 0.5 threshold.
        """
        # Accept canonical keys from spec as well as legacy keys
        adherence_levels: List[float] = inputs.get(
            "practice_observations", inputs.get("adherence_levels", [0.8, 0.9, 0.7, 0.85])
        )
        social_temperature: float = float(
            inputs.get("temperature", inputs.get("social_temperature", 0.3))
        )

        # Clamp adherence to [0,1]
        adherence_levels = [max(0.0, min(1.0, a)) for a in adherence_levels]
        if not adherence_levels:
            adherence_levels = [0.5]

        order_parameter = sum(adherence_levels) / len(adherence_levels)

        T_c = float(self.config.get("critical_temperature", 0.5))
        epsilon = 1e-6

        reduced_t = abs(social_temperature - T_c) + epsilon

        if social_temperature < T_c - 0.05:
            phase = "ordered"
        elif social_temperature > T_c + 0.05:
            phase = "disordered"
        else:
            phase = "critical"

        # Mean-field correlation length exponent ν = 0.5
        correlation_length = 1.0 / math.sqrt(reduced_t)

        # Scale correlation length by order parameter (stronger adherence → longer range)
        correlation_length *= (0.5 + 0.5 * order_parameter)

        # Crystallinity: fraction of observations exceeding 0.5 (crystalline adherence)
        crystallinity = sum(1 for a in adherence_levels if a >= 0.5) / len(adherence_levels)

        return {
            "order_parameter": order_parameter,
            "phase": phase,
            "correlation_length": correlation_length,
            "crystallinity": crystallinity,
            "verse_reference": "Hadith: man ahya sunnati...; mutawatir transmission",
            "islamic_source": self.islamic_source,
        }

    # ------------------------------------------------------------------
    def verify(self) -> Dict[str, Any]:
        checks = []

        # Check 1: perfect adherence → order_parameter = 1
        r1 = self.compute({"adherence_levels": [1.0, 1.0, 1.0], "social_temperature": 0.1})
        checks.append({
            "name": "perfect_adherence_order",
            "passed": abs(r1["order_parameter"] - 1.0) < 1e-9,
            "detail": "Uniform perfect adherence yields order parameter 1",
        })

        # Check 2: low temperature → ordered phase
        checks.append({
            "name": "low_temp_ordered",
            "passed": r1["phase"] == "ordered",
            "detail": "Social temperature below critical → ordered phase",
        })

        # Check 3: high temperature → disordered
        r2 = self.compute({"adherence_levels": [0.2, 0.3], "social_temperature": 0.9})
        checks.append({
            "name": "high_temp_disordered",
            "passed": r2["phase"] == "disordered",
            "detail": "High social temperature → disordered phase",
        })

        # Check 4: correlation_length positive
        checks.append({
            "name": "correlation_length_positive",
            "passed": r1["correlation_length"] > 0,
            "detail": "Correlation length must be positive",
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
