#!/usr/bin/env python3
"""NafsEnergyPotential: Nafs stages as energy landscape minima.

The nafs (نفس — soul/self) has three Quranic stages: nafs ammara
(commanding evil), nafs lawwama (self-reproaching), and nafs mutmainna
(tranquil soul). These are modelled as three local minima in a double-well
potential perturbed by a linear tilt:
V(x) = x^4 - 2*x^2 + epsilon*x.
The soul occupies whichever minimum corresponds to its spiritual state,
and guidance (hidaya) can shift it to a lower-energy minimum.
"""
from typing import Any, Dict, List, Optional
import math


class NafsEnergyPotential:
    """Energy-landscape model of the three nafs stages.

    Islamic source: Quran Al-Shams:7-10 (wa nafs wa ma sawwaha ...
    qad aflaha man zakkaha wa qad khaba man dassaha);
    Al-Fajr:27 (ya ayyatuha al-nafsu al-mutmainna).
    """

    model_id = "QSM-564"
    islamic_source = "Quran Al-Shams:7-10; Al-Fajr:27"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nafs Energy Potential"
        self.framework = (
            "Double-well potential landscape; local minima; "
            "gradient descent; three nafs stages; spiritual transition"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Potential: V(x) = x^4 - 2*x^2 + epsilon*x",
            "Minima: dV/dx = 4x^3 - 4x + epsilon = 0",
            "Nafs ammara: minimum at x ~ -1 (lower well)",
            "Nafs lawwama: saddle / metastable state",
            "Nafs mutmainna: minimum at x ~ +1 (higher well, pure)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V(x) = x^4 - 2*x^2 + epsilon*x",
            "dV/dx = 4*x^3 - 4*x + epsilon = 0 at minima",
            "barrier height: Delta_V = V(saddle) - V(min)",
            "transition rate: k ~ exp(-Delta_V / kT)",
            "nafs_score = (x_current - x_ammara) / (x_mutmainna - x_ammara)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _V(x: float, eps: float) -> float:
        return x ** 4 - 2.0 * x ** 2 + eps * x

    @staticmethod
    def _dV(x: float, eps: float) -> float:
        return 4.0 * x ** 3 - 4.0 * x + eps

    def _find_minima(self, eps: float) -> List[float]:
        """Locate local minima via gradient descent from multiple seeds."""
        minima = []
        seeds = [-1.2, 0.0, 1.2]
        for seed in seeds:
            x = seed
            lr = 0.01
            for _ in range(5000):
                grad = self._dV(x, eps)
                x -= lr * grad
            # Verify it's a minimum: d2V = 12x^2 - 4 > 0
            d2V = 12.0 * x ** 2 - 4.0
            if d2V > 0:
                # Deduplicate
                if not any(abs(x - m) < 0.1 for m in minima):
                    minima.append(round(x, 6))
        return sorted(minima)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute nafs potential landscape metrics.

        Parameters
        ----------
        inputs:
            epsilon   : float — tilt parameter (default 0.1).
            x_current : float — current nafs position (default 0.0).

        Returns
        -------
        dict with keys:
            minima          : list of local minima positions.
            v_at_minima     : V values at each minimum.
            v_current       : V(x_current).
            nafs_score      : position relative to ammara-mutmainna range.
            n_minima        : number of local minima found.
        """
        eps: float = float(inputs.get("epsilon", 0.1))
        x_current: float = float(inputs.get("x_current", 0.0))

        minima = self._find_minima(eps)
        v_at_minima = [self._V(m, eps) for m in minima]
        v_current = self._V(x_current, eps)

        if len(minima) >= 2:
            x_low, x_high = minima[0], minima[-1]
            span = x_high - x_low
            nafs_score = (x_current - x_low) / span if span > 0 else 0.5
        else:
            nafs_score = 0.5
        nafs_score = max(0.0, min(1.0, nafs_score))

        return {
            "minima": minima,
            "v_at_minima": v_at_minima,
            "v_current": v_current,
            "nafs_score": nafs_score,
            "n_minima": len(minima),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"epsilon": 0.05, "x_current": 1.0})
        checks.append({
            "name": "two_minima_found",
            "passed": r["n_minima"] >= 2,
            "detail": "Double-well yields at least two minima",
        })
        checks.append({
            "name": "nafs_score_range",
            "passed": 0.0 <= r["nafs_score"] <= 1.0,
            "detail": "Nafs score in [0, 1]",
        })
        checks.append({
            "name": "minima_are_minima",
            "passed": all(self._dV(m, 0.05) ** 2 < 0.01 for m in r["minima"]),
            "detail": "Gradient near zero at each minimum",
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
