#!/usr/bin/env python3
"""AlDukhanSmokeDiffusion: Atmospheric smoke diffusion from Surah Al-Dukhan.

Surah Al-Dukhan (44:10-11) warns: 'Watch for the day when the sky will bring
a visible smoke (dukhan) that will envelop the people.' This module models
atmospheric plume dispersion using the Gaussian plume model — the standard
engineering approach to estimating ground-level concentrations downwind of an
emission source.
"""
from typing import Any, Dict, List, Optional
import math


# Pasquill-Gifford stability class dispersion parameters (σ_y ≈ a*x^b, σ_z ≈ c*x^d)
_STABILITY_PARAMS: Dict[str, Dict[str, float]] = {
    "A": {"a": 0.22, "b": 0.90, "c": 0.20, "d": 0.89},
    "B": {"a": 0.16, "b": 0.88, "c": 0.12, "d": 0.85},
    "C": {"a": 0.11, "b": 0.84, "c": 0.08, "d": 0.81},
    "D": {"a": 0.08, "b": 0.81, "c": 0.06, "d": 0.75},
    "E": {"a": 0.06, "b": 0.78, "c": 0.03, "d": 0.71},
    "F": {"a": 0.04, "b": 0.74, "c": 0.016, "d": 0.67},
}


class AlDukhanSmokeDiffusion:
    """Gaussian plume atmospheric dispersion model.

    Islamic source: Quran 44:10-11, 'Watch for the day when the sky will bring
    a visible smoke'.
    """

    model_id = "QSM-344"
    islamic_source = "Quran 44:10-11 ('Watch for the day when the sky will bring a visible smoke')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Dukhan Smoke Diffusion"
        self.framework = "Atmospheric diffusion, Gaussian plume model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gaussian plume: C(x,y,z) = Q/(2π σ_y σ_z u) * exp(-y²/2σ_y²) * [exp(...) + exp(...)]",
            "σ_y(x) = a * x^b  (crosswind dispersion, Pasquill-Gifford)",
            "σ_z(x) = c * x^d  (vertical dispersion)",
            "Ground-level centre-line: C(x,0,0) = Q/(π σ_y σ_z u) * exp(-H²/2σ_z²)",
            "Dukhan score = tanh(max_concentration / (emission_rate + 1e-9))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C(x) ≈ Q/(2π*σ_y*σ_z*u) * exp(-y²/2σ_y²)",
            "σ_y = a * x^b",
            "σ_z = c * x^d",
            "max C at x where σ_z = H/√2",
            "dukhan_score = tanh(C_max * u / Q)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Gaussian plume concentrations along centreline.

        Parameters
        ----------
        inputs:
            emission_rate   : float      — source emission rate Q (g/s).
            wind_speed      : float      — mean wind speed u (m/s).
            x_values        : List[float] — downwind distances (m).
            stability_class : str        — Pasquill-Gifford class A-F.

        Returns
        -------
        dict with keys: concentrations, max_concentration, spread_sigma, dukhan_score.
        """
        Q: float = float(inputs.get("emission_rate", 1.0))
        u: float = float(inputs.get("wind_speed", 5.0))
        x_values: List[float] = inputs.get("x_values", [100.0, 500.0, 1000.0, 2000.0])
        stability: str = inputs.get("stability_class", "D").upper()

        Q = max(1e-9, Q)
        u = max(0.1, u)
        if stability not in _STABILITY_PARAMS:
            stability = "D"

        params = _STABILITY_PARAMS[stability]
        a, b, c, d = params["a"], params["b"], params["c"], params["d"]

        concentrations = []
        for x in x_values:
            x = max(1.0, float(x))
            sigma_y = a * (x ** b)
            sigma_z = c * (x ** d)
            # Ground-level centreline (y=0, z=0, ground reflection, H=0)
            if sigma_y > 0 and sigma_z > 0:
                conc = Q / (math.pi * sigma_y * sigma_z * u)
            else:
                conc = 0.0
            concentrations.append(conc)

        max_conc = max(concentrations) if concentrations else 0.0

        # Representative spread sigma at farthest point
        x_last = max(1.0, float(x_values[-1])) if x_values else 1.0
        spread_sigma = a * (x_last ** b)

        dukhan_score = math.tanh(max_conc * u / (Q + 1e-9))

        return {
            "concentrations": concentrations,
            "max_concentration": max_conc,
            "spread_sigma": spread_sigma,
            "dukhan_score": dukhan_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"emission_rate": 1.0, "wind_speed": 3.0,
                          "x_values": [100.0, 500.0, 1000.0], "stability_class": "C"})
        checks.append({
            "name": "concentrations_length",
            "passed": len(r["concentrations"]) == 3,
            "detail": "One concentration per x value",
        })
        checks.append({
            "name": "concentrations_positive",
            "passed": all(c > 0 for c in r["concentrations"]),
            "detail": "All concentrations are positive",
        })
        checks.append({
            "name": "concentration_decreases_with_x",
            "passed": r["concentrations"][0] > r["concentrations"][-1],
            "detail": "Concentration decreases with downwind distance",
        })
        checks.append({
            "name": "dukhan_score_range",
            "passed": 0.0 <= r["dukhan_score"] <= 1.0,
            "detail": "Dukhan score in [0, 1]",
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
