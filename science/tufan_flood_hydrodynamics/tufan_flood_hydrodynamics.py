#!/usr/bin/env python3
"""TufanFloodHydrodynamics: Tufan (flood/Noah's deluge) as hydrodynamic surge.

Al-A'raf 133 describes the tufan (flood) as a divine sign; Hud 40 records
the opening of celestial and terrestrial waters in Noah's flood. Modelled as
dam-break wave theory (Saint-Venant shallow water equations):
wave front velocity v_f = 2*sqrt(g*h0); flood height profile
h(x,t) = (2/3*(sqrt(g*h0) - x/(2t)))^2/g.
"""
import math
from typing import Any, Dict, List, Optional


class TufanFloodHydrodynamics:
    """Dam-break wave model of Quranic tufan (flood).

    Islamic source: Quran Al-A'raf:133; Hud:40 (tufan as hydrodynamic
    surge — Saint-Venant dam-break shallow water wave).
    """

    model_id = "QSM-690"
    islamic_source = "Quran Al-A'raf:133; Hud:40 (tufan as dam-break hydrodynamic surge)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    G = 9.81  # m/s^2

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tufan Flood Hydrodynamics"
        self.framework = "Saint-Venant equations, dam-break wave, shallow water, flood dynamics"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Dam-break wave: h(x,t) = (2/3 * (sqrt(g*h0) - x/(2t)))^2 / g",
            "Front velocity: v_f = 2 * sqrt(g * h0)",
            "Saint-Venant: d(h)/dt + d(hu)/dx = 0",
            "Momentum: d(hu)/dt + d(hu^2 + gh^2/2)/dx = 0",
            "Froude number: Fr = u / sqrt(g*h)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v_f = 2 * sqrt(g * h0)  (front velocity)",
            "h(x,t) = (2/3 * (c0 - x/(2t)))^2 / g  (c0 = sqrt(g*h0))",
            "Fr = u / sqrt(g*h)",
            "wave_energy = rho*g*h^2/2 per unit area",
            "inundation_area = v_f * t  (1D approximation)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute dam-break flood wave metrics.

        Parameters
        ----------
        inputs:
            initial_depth_m: float — reservoir depth h0 in metres.
            time_s         : float — time after dam break in seconds.
            position_m     : float — downstream position x in metres.

        Returns
        -------
        dict with keys:
            front_velocity_ms : v_f = 2*sqrt(g*h0).
            wave_height_m     : h(x,t) at given position and time.
            froude_number     : Fr at that point.
            inundation_dist_m : v_f * t.
            wave_celerity_ms  : c0 = sqrt(g*h0).
        """
        h0: float = float(inputs.get("initial_depth_m", 10.0))
        t: float = float(inputs.get("time_s", 60.0))
        x: float = float(inputs.get("position_m", 100.0))

        h0 = max(h0, 0.01)
        t = max(t, 0.01)

        c0 = math.sqrt(self.G * h0)
        v_f = 2.0 * c0
        inundation = v_f * t

        # Wave height at position x and time t
        inner = (2.0 / 3.0) * (c0 - x / (2.0 * t))
        if inner <= 0:
            h_xt = 0.0
            u_xt = 0.0
        else:
            h_xt = inner ** 2 / self.G
            u_xt = (2.0 / 3.0) * (c0 + x / t)

        Fr = u_xt / math.sqrt(self.G * max(h_xt, 1e-9)) if h_xt > 0 else 0.0

        return {
            "front_velocity_ms": v_f,
            "wave_height_m": h_xt,
            "froude_number": Fr,
            "inundation_dist_m": inundation,
            "wave_celerity_ms": c0,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: deeper reservoir -> faster front
        r1 = self.compute({"initial_depth_m": 5.0})
        r2 = self.compute({"initial_depth_m": 20.0})
        checks.append({
            "name": "deeper_faster_front",
            "passed": r2["front_velocity_ms"] > r1["front_velocity_ms"],
            "detail": "Deeper reservoir produces faster wave front",
        })

        # Check 2: front velocity = 2*c0
        r = self.compute({"initial_depth_m": 10.0})
        c0 = math.sqrt(self.G * 10.0)
        checks.append({
            "name": "front_velocity_relation",
            "passed": abs(r["front_velocity_ms"] - 2.0 * c0) < 1e-9,
            "detail": "Front velocity = 2*sqrt(g*h0)",
        })

        # Check 3: inundation increases with time
        r3 = self.compute({"initial_depth_m": 10.0, "time_s": 30.0})
        r4 = self.compute({"initial_depth_m": 10.0, "time_s": 120.0})
        checks.append({
            "name": "inundation_grows_with_time",
            "passed": r4["inundation_dist_m"] > r3["inundation_dist_m"],
            "detail": "Inundation distance grows with time",
        })

        # Check 4: islamic source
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
