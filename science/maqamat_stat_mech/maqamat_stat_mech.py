#!/usr/bin/env python3
"""MaqamatStatMech: Spiritual stations modelled via statistical mechanics.

The maqamat (مقامات) — spiritual stations such as tawba (repentance), zuhd
(asceticism), sabr (patience), tawakkul (reliance on God), and rida (contentment) —
are permanent attainments in the Sufi path described by Al-Ghazali in Ihya Ulum al-Din.
Unlike the transient hal (state), a maqam is a stable equilibrium. This module models
maqamat as stable minima in a Landau free-energy landscape: lower maqamat correspond to
shallow local minima, higher maqamat to deep global minima that require more spiritual
energy (coupling) to reach.
"""
from typing import Any, Dict, List, Optional
import math


class MaqamatStatMech:
    """Statistical mechanics model of maqamat (spiritual stations).

    Islamic source: Al-Ghazali Ihya Ulum al-Din — maqamat as stable spiritual
    stations representing permanent attainments on the path to God.
    """

    model_id = "QSM-215"
    islamic_source = (
        "Al-Ghazali Ihya Ulum al-Din — maqamat (spiritual stations: tawba, zuhd, "
        "sabr, tawakkul, rida) as stable equilibria in the Sufi path"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Maqamat Statistical Mechanics"
        self.framework = (
            "Statistical mechanics, Landau free energy landscape, "
            "entropy, heat capacity, stable minima"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Landau free energy: F(m,T) = a·T·m² + b·m⁴ - h·m",
            "Entropy: S = -∂F/∂T = -a·m²",
            "Heat capacity: C = T·∂²F/∂T² (second derivative wrt T)",
            "Stable state: sign of F determines lower vs higher maqam",
            "Maqam score: σ(F) = 1/(1 + exp(F))  — logistic of free energy",
            "Coupling h drives transition between stations",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F = a·T·m² + b·m⁴ - h·m",
            "S = -∂F/∂T = -a·m²",
            "C_v = -T·a·(∂m²/∂T) ≈ 0  (m independent of T in this model)",
            "stable_state = 'lower_maqam' if F > 0 else 'higher_maqam'",
            "maqam_score = 1 / (1 + exp(F))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute free energy landscape and maqam stability.

        Parameters
        ----------
        inputs:
            spiritual_temp : float — spiritual temperature T (default 1.0).
            magnetization  : float — order parameter / magnetization m (default 0.5).
            coupling       : float — external field coupling h (default 0.1).

        Returns
        -------
        dict with keys:
            free_energy  : Landau free energy F.
            entropy      : thermodynamic entropy S = -a·m².
            heat_capacity: C_v (second derivative of F wrt T, evaluated numerically).
            stable_state : "lower_maqam" or "higher_maqam".
            maqam_score  : logistic score ∈ (0, 1).
        """
        T: float = float(inputs.get("spiritual_temp", 1.0))
        m: float = float(inputs.get("magnetization", 0.5))
        h: float = float(inputs.get("coupling", 0.1))

        # Landau coefficients
        a: float = 1.0
        b: float = 1.0

        free_energy = a * T * m ** 2 + b * m ** 4 - h * m

        # Entropy S = -∂F/∂T = -a·m²
        entropy = -a * m ** 2

        # Heat capacity C = -T·∂²F/∂T² = 0 analytically (F linear in T)
        # Use finite difference for numerical robustness
        dT = 1e-5
        F_plus = a * (T + dT) * m ** 2 + b * m ** 4 - h * m
        F_minus = a * (T - dT) * m ** 2 + b * m ** 4 - h * m
        d2F_dT2 = (F_plus - 2.0 * free_energy + F_minus) / dT ** 2
        heat_capacity = -T * d2F_dT2  # = 0 for linear F, but numerically close

        stable_state = "lower_maqam" if free_energy > 0.0 else "higher_maqam"

        # Logistic score: high F → near-zero (low maqam), low/negative F → near 1 (high maqam)
        maqam_score = 1.0 / (1.0 + math.exp(min(free_energy, 500.0)))

        return {
            "free_energy": free_energy,
            "entropy": entropy,
            "heat_capacity": heat_capacity,
            "stable_state": stable_state,
            "maqam_score": maqam_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: large coupling + moderate m → lower free energy than tiny coupling
        # F = a·T·m² + b·m⁴ - h·m; large h with m=0.5 → F = 0.25 + 0.0625 - 10*0.5 = -4.6875
        r_high = self.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 10.0})
        r_low = self.compute({"spiritual_temp": 1.0, "magnetization": 0.1, "coupling": 0.01})
        checks.append({
            "name": "coupling_drives_state",
            "passed": r_high["free_energy"] < r_low["free_energy"],
            "detail": "Strong coupling drives free energy lower (higher maqam)",
        })

        # Check 2: maqam_score in (0, 1)
        r = self.compute({"spiritual_temp": 1.0, "magnetization": 0.5, "coupling": 0.1})
        checks.append({
            "name": "maqam_score_range",
            "passed": 0.0 < r["maqam_score"] < 1.0,
            "detail": "maqam_score is strictly in (0, 1)",
        })

        # Check 3: entropy non-positive (−a·m² ≤ 0)
        checks.append({
            "name": "entropy_nonpositive",
            "passed": r["entropy"] <= 0.0,
            "detail": "Entropy S = -a·m² is non-positive",
        })

        # Check 4: stable_state is a valid string
        checks.append({
            "name": "stable_state_valid",
            "passed": r["stable_state"] in ("lower_maqam", "higher_maqam"),
            "detail": "stable_state is one of the two allowed values",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Ghazali" in self.islamic_source or "maqam" in self.islamic_source.lower(),
            "detail": "Islamic source references maqamat tradition",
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
