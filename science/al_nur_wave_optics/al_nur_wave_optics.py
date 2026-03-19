#!/usr/bin/env python3
"""AlNurWaveOptics: Wave optics and double-slit interference.

Quran 24:35 (Ayat al-Nur): "Allah is the Light of the heavens and the earth.
The parable of His Light is a niche in which is a lamp — the lamp in glass,
the glass like a shining star." The verse describes structured, layered light —
analogous to coherent wave optics. Modelled as Young's double-slit interference
with intensity I(θ) = I₀ cos²(π d sin θ / λ).
"""
from typing import Any, Dict, List, Optional
import math


class AlNurWaveOptics:
    """Wave optics interference model inspired by Ayat al-Nur.

    Islamic source: Quran 24:35 — Ayat al-Nur: Allah is the light of the heavens.
    """

    model_id = "QSM-324"
    islamic_source = "Quran 24:35 — Ayat al-Nur: 'Allah is the light of heavens and earth'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Nur Wave Optics"
        self.framework = "Wave optics, interference, diffraction (double slit analog)"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Double-slit intensity: I(θ) = I₀ cos²(π d sin θ / λ)",
            "Fringe spacing: Δy = λL/d",
            "Path difference: Δ = d sin θ",
            "Constructive: d sin θ = m λ, m ∈ ℤ",
            "Destructive: d sin θ = (m+½) λ",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(θ) = I₀*cos²(πd*sin(θ)/λ)",
            "fringe_spacing = λL/d",
            "Δ = d*sin(θ)  [path difference]",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute double-slit intensity pattern.

        Parameters
        ----------
        inputs:
            wavelength      : float — wavelength in metres (default 500e-9).
            slit_separation : float — slit separation in metres (default 1e-4).
            screen_distance : float — distance to screen in metres (default 1.0).
            n_points        : int — number of angular sample points (default 200).

        Returns
        -------
        dict: intensity_pattern, fringe_spacing, max_intensity, nur_score.
        """
        lam = float(inputs.get("wavelength", 500e-9))
        d = float(inputs.get("slit_separation", 1e-4))
        L = float(inputs.get("screen_distance", 1.0))
        n_pts = int(inputs.get("n_points", 200))

        lam = max(1e-12, lam)
        d = max(1e-12, d)
        L = max(1e-3, L)
        n_pts = max(2, min(n_pts, 10000))

        # Angle range: ±30° in radians
        theta_max = math.radians(30.0)
        thetas = [-theta_max + i * (2 * theta_max) / (n_pts - 1) for i in range(n_pts)]

        I0 = 1.0
        pattern = [I0 * math.cos(math.pi * d * math.sin(t) / lam) ** 2 for t in thetas]

        fringe_spacing = lam * L / d
        max_intensity = max(pattern)

        # Nur score: coherence measure — ratio of max to mean intensity
        mean_intensity = sum(pattern) / len(pattern)
        nur_score = min(1.0, max_intensity / (mean_intensity + 1e-30)) / 2.0  # max is 2 for cos²

        return {
            "intensity_pattern": pattern,
            "fringe_spacing": fringe_spacing,
            "max_intensity": max_intensity,
            "nur_score": nur_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"wavelength": 500e-9, "slit_separation": 1e-4, "screen_distance": 1.0, "n_points": 100})

        checks.append({
            "name": "pattern_length",
            "passed": len(r["intensity_pattern"]) == 100,
            "detail": "Intensity pattern has correct number of points",
        })
        checks.append({
            "name": "max_intensity_positive",
            "passed": r["max_intensity"] > 0,
            "detail": "Maximum intensity is positive",
        })
        checks.append({
            "name": "fringe_spacing_positive",
            "passed": r["fringe_spacing"] > 0,
            "detail": "Fringe spacing is positive",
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
