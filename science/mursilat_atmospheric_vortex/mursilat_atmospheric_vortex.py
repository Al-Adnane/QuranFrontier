#!/usr/bin/env python3
"""MursilatAtmosphericVortex: Winds sent forth as Rankine vortex dynamics.

Al-Mursalat (المرسلات, winds sent forth) is modelled as a Rankine vortex — the
standard model for atmospheric vortices. Inside radius R: solid-body rotation
v_theta = omega*r. Outside: irrotational flow v_theta = omega*R^2/r. Total
circulation Gamma = 2*pi*omega*R^2.
"""
from typing import Any, Dict, List, Optional
import math


class MursilatAtmosphericVortex:
    """Rankine vortex model grounded in Al-Mursalat (winds sent forth).

    Islamic source: Quran Al-Mursalat:1-3 — by those winds sent forth in succession,
    blowing violently, and scattering widely. Modelled as Rankine vortex with
    solid-body core and irrotational outer flow.
    """

    model_id = "QSM-606"
    islamic_source = "Quran Al-Mursalat:1-3 (winds sent forth — Rankine vortex dynamics)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mursilat Atmospheric Vortex"
        self.framework = "Rankine vortex, atmospheric circulation, solid-body core, irrotational exterior"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Rankine vortex: v_theta = omega*r for r < R (solid-body rotation)",
            "Irrotational exterior: v_theta = omega*R^2/r for r >= R",
            "Circulation: Gamma = 2*pi*omega*R^2 (conserved)",
            "Vorticity: zeta = 2*omega inside core; 0 outside",
            "Pressure: P(r) = P_inf - 0.5*rho*v_theta^2 (from Bernoulli)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v_theta(r) = omega * r,         r < R  (core)",
            "v_theta(r) = omega * R^2 / r,   r >= R  (exterior)",
            "Gamma = 2 * pi * omega * R^2",
            "vorticity_core = 2 * omega",
            "v_max = omega * R  (at r = R)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Rankine vortex velocity profile at radius r.

        Parameters
        ----------
        inputs:
            omega : float — angular velocity of core (default 1.0 rad/s).
            R     : float — core radius (default 1.0).
            r     : float — radial position to evaluate (default 0.5).
            rho   : float — fluid density (default 1.0).

        Returns
        -------
        dict with keys:
            v_theta      : tangential velocity at r.
            circulation  : Gamma = 2*pi*omega*R^2.
            v_max        : maximum velocity at r=R.
            is_core      : bool, r < R.
            vorticity    : 2*omega inside core, 0 outside.
        """
        omega = float(inputs.get("omega", 1.0))
        R = float(inputs.get("R", 1.0))
        r = float(inputs.get("r", 0.5))
        rho = float(inputs.get("rho", 1.0))

        if R <= 0:
            R = 1e-10

        is_core = r < R
        if is_core:
            v_theta = omega * r
            vorticity = 2 * omega
        else:
            v_theta = omega * R ** 2 / max(r, 1e-10)
            vorticity = 0.0

        circulation = 2 * math.pi * omega * R ** 2
        v_max = omega * R

        return {
            "v_theta": v_theta,
            "circulation": circulation,
            "v_max": v_max,
            "is_core": is_core,
            "vorticity": vorticity,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_core = self.compute({"omega": 1.0, "R": 1.0, "r": 0.5})
        r_edge = self.compute({"omega": 1.0, "R": 1.0, "r": 1.0})
        r_ext = self.compute({"omega": 1.0, "R": 1.0, "r": 2.0})

        checks.append({
            "name": "velocity_continuous_at_R",
            "passed": abs(r_edge["v_theta"] - r_edge["v_max"]) < 1e-10,
            "detail": "v_theta = v_max at r = R (continuity)",
        })

        checks.append({
            "name": "exterior_slower_than_edge",
            "passed": r_ext["v_theta"] < r_edge["v_theta"],
            "detail": "Exterior velocity decays as 1/r",
        })

        checks.append({
            "name": "core_vorticity_nonzero",
            "passed": r_core["vorticity"] > 0,
            "detail": "Vorticity = 2*omega inside core",
        })

        checks.append({
            "name": "exterior_vorticity_zero",
            "passed": r_ext["vorticity"] == 0.0,
            "detail": "Vorticity = 0 outside core (irrotational)",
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
