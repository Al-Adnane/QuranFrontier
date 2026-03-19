#!/usr/bin/env python3
"""FalaqDawnPhotonicTransition: Dawn as photonic phase transition at percolation threshold.

Falaq (the breaking of dawn) is modelled as a photonic phase transition: solar
irradiance overcomes atmospheric opacity when the photon density n(t) crosses
the percolation threshold n_c at dawn. The Beer-Lambert law governs transmitted
intensity, and a sigmoidal crossing function marks the transition.
"""
from typing import Any, Dict, List, Optional
import math


class FalaqDawnPhotonicTransition:
    """Photonic phase-transition model of falaq (dawn).

    Islamic sources: Quran 6:96 (Al-An'am) and 113:1 (Al-Falaq).
    """

    model_id = "QSM-534"
    islamic_source = "Quran 6:96 (Al-An'am:96); 113:1 (Al-Falaq:1)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Falaq Dawn Photonic Transition"
        self.framework = (
            "Dawn as photonic phase transition - solar radiation overcomes atmospheric "
            "opacity at percolation threshold; Beer-Lambert law"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Beer-Lambert law: I(x) = I0 * exp(-sigma * n * L)",
            "Percolation threshold: n_c = 1 / (sigma * L)",
            "Transmitted intensity: I(t) = I0 * (1 - exp(-sigma * n(t) * L))",
            "Photon density growth: n(t) = n_max * sigmoid(k*(t - t_dawn))",
            "Phase transition: n crosses n_c at t = t_dawn",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(t) = I0 * (1 - exp(-sigma * n(t) * L))",
            "n_c = 1 / (sigma * L)  [percolation threshold]",
            "Transition sharpness: dI/dt|_{t=t_dawn} maximised",
            "Opacity tau = sigma * n * L; dawn when tau > 1",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute transmitted intensity via Beer-Lambert at given photon density.

        Parameters
        ----------
        inputs:
            I0          : float — initial solar irradiance (default 1000.0 W/m^2).
            sigma       : float — absorption cross-section (default 0.01).
            n_density   : float — photon/scatterer number density (default 80.0).
            path_length : float — atmospheric path length L (default 1.0).

        Returns
        -------
        dict with keys:
            transmitted_intensity : I(t) via Beer-Lambert.
            optical_depth         : tau = sigma * n * L.
            percolation_threshold : n_c = 1 / (sigma * L).
            dawn_occurred         : bool — n_density >= n_c.
            transition_fraction   : fraction of peak intensity achieved.
        """
        I0 = float(inputs.get("I0", 1000.0))
        sigma = float(inputs.get("sigma", 0.01))
        n = float(inputs.get("n_density", 80.0))
        L = float(inputs.get("path_length", 1.0))

        if sigma <= 0:
            sigma = 1e-9
        if L <= 0:
            L = 1.0
        if I0 <= 0:
            I0 = 1.0

        tau = sigma * n * L
        transmitted = I0 * (1.0 - math.exp(-tau))
        n_c = 1.0 / (sigma * L)
        dawn_occurred = n >= n_c
        transition_fraction = transmitted / I0 if I0 > 0 else 0.0

        return {
            "transmitted_intensity": transmitted,
            "optical_depth": tau,
            "percolation_threshold": n_c,
            "dawn_occurred": dawn_occurred,
            "transition_fraction": transition_fraction,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_dark = self.compute({"n_density": 0.0, "sigma": 0.01, "path_length": 1.0, "I0": 1000.0})
        r_dawn = self.compute({"n_density": 1000.0, "sigma": 0.01, "path_length": 1.0, "I0": 1000.0})

        checks.append({
            "name": "zero_density_zero_transmission",
            "passed": r_dark["transmitted_intensity"] < 1e-9,
            "detail": "No photons => no transmission",
        })
        checks.append({
            "name": "high_density_high_transmission",
            "passed": r_dawn["transmitted_intensity"] > 900.0,
            "detail": "High photon density => near-full transmission",
        })
        checks.append({
            "name": "dawn_occurred_at_high_density",
            "passed": r_dawn["dawn_occurred"] is True,
            "detail": "n >> n_c signals dawn",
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
