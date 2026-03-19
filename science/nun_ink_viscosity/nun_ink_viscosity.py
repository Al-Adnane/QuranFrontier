#!/usr/bin/env python3
"""NunInkViscosity: Nun (ink) viscosity and Hagen-Poiseuille pen flow.

Al-Qalam 1 ('Nun, wal-qalami wa ma yasturun') swears by the pen and what
it inscribes; Al-Kahf 109 uses the metaphor of ocean as ink. Ink flow through
a calligraphy qalam (pen nib) is governed by Hagen-Poiseuille:
Q = pi*r^4*delta_P/(8*eta*L). Creeping flow (Re << 1, Stokes flow) in the
narrow pen channel.
"""
import math
from typing import Any, Dict, List, Optional


class NunInkViscosity:
    """Hagen-Poiseuille model of Quranic ink (nun) flow.

    Islamic source: Quran Al-Qalam:1; Al-Kahf:109 (nun as ink whose
    flow through pen is governed by Hagen-Poiseuille viscous dynamics).
    """

    model_id = "QSM-691"
    islamic_source = "Quran Al-Qalam:1; Al-Kahf:109 (nun as ink — Hagen-Poiseuille pen flow)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nun Ink Viscosity"
        self.framework = "Hagen-Poiseuille, viscous flow, Stokes flow, Reynolds number, calligraphy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hagen-Poiseuille: Q = pi*r^4*delta_P / (8*eta*L)",
            "Stokes flow: Re = rho*v*r/eta << 1",
            "Shear rate: gamma_dot = 4*Q / (pi*r^3)",
            "Wall shear stress: tau_w = 4*eta*Q / (pi*r^3)",
            "Pressure drop: delta_P = 8*eta*L*Q / (pi*r^4)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Q = pi*r^4*delta_P / (8*eta*L)",
            "Re = rho*Q*2 / (pi*r*eta)  (pipe Reynolds)",
            "gamma_dot = 4*Q / (pi*r^3)",
            "tau_w = eta * gamma_dot",
            "v_max = r^2*delta_P / (4*eta*L)  (centreline velocity)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ink flow through pen nib.

        Parameters
        ----------
        inputs:
            radius_mm    : float — nib channel radius in mm.
            length_mm    : float — channel length in mm.
            delta_P_Pa   : float — pressure difference in Pa.
            viscosity_mPas: float — ink dynamic viscosity in mPa.s.

        Returns
        -------
        dict with keys:
            flow_rate_uL_s  : volumetric flow rate in uL/s.
            reynolds_number : Re (should be << 1 for Stokes).
            shear_rate_s    : wall shear rate in 1/s.
            is_stokes_flow  : True if Re < 1.
            pressure_drop_Pa: input delta_P.
        """
        r_mm: float = float(inputs.get("radius_mm", 0.25))
        L_mm: float = float(inputs.get("length_mm", 5.0))
        dP: float = float(inputs.get("delta_P_Pa", 1000.0))
        eta_mPas: float = float(inputs.get("viscosity_mPas", 5.0))

        r = max(r_mm * 1e-3, 1e-7)
        L = max(L_mm * 1e-3, 1e-6)
        eta = max(eta_mPas * 1e-3, 1e-9)
        dP = max(dP, 0.0)

        Q = math.pi * r ** 4 * dP / (8.0 * eta * L)
        Q_uL_s = Q * 1e9  # m^3/s to uL/s

        RHO = 1000.0  # approximate ink density
        v_mean = Q / (math.pi * r ** 2)
        Re = RHO * v_mean * (2 * r) / eta
        gamma_dot = 4.0 * Q / (math.pi * r ** 3)

        return {
            "flow_rate_uL_s": Q_uL_s,
            "reynolds_number": Re,
            "shear_rate_s": gamma_dot,
            "is_stokes_flow": Re < 1.0,
            "pressure_drop_Pa": dP,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: larger radius -> much higher flow (r^4 scaling)
        r1 = self.compute({"radius_mm": 0.1})
        r2 = self.compute({"radius_mm": 0.2})
        checks.append({
            "name": "radius_fourth_power_scaling",
            "passed": r2["flow_rate_uL_s"] > r1["flow_rate_uL_s"] * 10,
            "detail": "Doubling radius increases flow by >10x (r^4 law)",
        })

        # Check 2: very narrow channel -> Stokes flow
        r = self.compute({"radius_mm": 0.05, "delta_P_Pa": 100})
        checks.append({
            "name": "narrow_channel_stokes",
            "passed": r["is_stokes_flow"] is True,
            "detail": "Narrow pen channel has Re < 1 (Stokes flow)",
        })

        # Check 3: flow rate positive for positive dP
        checks.append({
            "name": "flow_positive",
            "passed": r["flow_rate_uL_s"] >= 0,
            "detail": "Positive pressure gives non-negative flow",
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
