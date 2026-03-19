#!/usr/bin/env python3
"""MaaWaterPhaseDiagram: Maa as water with anomalous phase properties.

Maa (الماء) — water — is modelled via the Clausius-Clapeyron equation relating
pressure and temperature along phase boundaries, plus water's anomalous
density maximum at 4 C and triple-point properties.
"""
from typing import Any, Dict, List, Optional
import math


class MaaWaterPhaseDiagram:
    """Water phase diagram and thermodynamics model grounded in Maa.

    Islamic source: Al-Anbiya 21:30; Al-Furqan 25:54
    ('We made from water every living thing.')
    """

    model_id = "QSM-619"
    islamic_source = "Quran 21:30 (Al-Anbiya); 25:54 (Al-Furqan)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants
    TRIPLE_POINT_T = 273.16   # K
    TRIPLE_POINT_P = 611.657  # Pa
    L_VAPORISATION = 2.257e6  # J/kg at 100 C
    L_FUSION = 3.34e5         # J/kg
    R_SPECIFIC = 461.5        # J/(kg·K) for water vapour
    DENSITY_MAX_T = 277.15    # K (4 C)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Maa Water Phase Diagram"
        self.framework = (
            "Clausius-Clapeyron: dP/dT = L/(T*DeltaV); "
            "triple point T=273.16 K; anomalous density maximum at 4 C"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Clausius-Clapeyron: dP/dT = L / (T * Delta_V)",
            "Ideal-gas approximation: dP/dT ≈ L*P / (R*T^2)",
            "Integrated form: ln(P2/P1) = -(L/R)*(1/T2 - 1/T1)",
            "Density anomaly: rho(4 C) = 999.97 kg/m^3 (maximum)",
            "Triple point: (T_tp, P_tp) = (273.16 K, 611.657 Pa)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dP/dT = L * P / (R_specific * T^2)  [Clausius-Clapeyron]",
            "P(T) = P_ref * exp(-L/R * (1/T - 1/T_ref))",
            "Delta_H_vap = 40.7 kJ/mol at 100 C",
            "density(T) ~ 1000 - 0.0036*(T_C - 4)^2  [near 4 C, kg/m^3]",
            "triple_point: T=273.16 K, P=611.657 Pa",
        ]

    def clausius_clapeyron(
        self, T: float, T_ref: float = 373.15, P_ref: float = 101325.0,
        L: float = None
    ) -> float:
        """Saturated vapour pressure at temperature T using Clausius-Clapeyron."""
        if L is None:
            L = self.L_VAPORISATION
        if T <= 0 or T_ref <= 0:
            return P_ref
        return P_ref * math.exp(-(L / self.R_SPECIFIC) * (1.0 / T - 1.0 / T_ref))

    def density_approx(self, T_celsius: float) -> float:
        """Approximate liquid water density near 4 C (kg/m^3)."""
        return 1000.0 - 0.0036 * (T_celsius - 4.0) ** 2

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute phase-diagram properties for water.

        Parameters
        ----------
        inputs:
            T_kelvin : float — temperature in Kelvin (default 300.0).

        Returns
        -------
        dict with keys:
            T_kelvin         : input temperature.
            T_celsius        : T - 273.15.
            sat_pressure_Pa  : saturated vapour pressure via Clausius-Clapeyron.
            liquid_density   : approx density (kg/m^3) if near 4 C range.
            is_near_triple   : bool, |T - T_triple| < 5 K.
            density_at_max_T : density at 4 C reference.
            triple_point_T   : 273.16 K.
            triple_point_P   : 611.657 Pa.
        """
        T = float(inputs.get("T_kelvin", 300.0))
        if T <= 0:
            T = 300.0

        T_c = T - 273.15
        sat_P = self.clausius_clapeyron(T)
        density = self.density_approx(T_c)

        return {
            "T_kelvin": T,
            "T_celsius": T_c,
            "sat_pressure_Pa": sat_P,
            "liquid_density": density,
            "is_near_triple": abs(T - self.TRIPLE_POINT_T) < 5.0,
            "density_at_max_T": self.density_approx(4.0),
            "triple_point_T": self.TRIPLE_POINT_T,
            "triple_point_P": self.TRIPLE_POINT_P,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_bp = self.compute({"T_kelvin": 373.15})
        checks.append({
            "name": "boiling_point_pressure",
            "passed": abs(r_bp["sat_pressure_Pa"] - 101325.0) < 1.0,
            "detail": "Clausius-Clapeyron gives 1 atm at 100 C (reference point)",
        })

        r_4c = self.compute({"T_kelvin": 277.15})
        checks.append({
            "name": "density_max_at_4C",
            "passed": abs(r_4c["density_at_max_T"] - 1000.0) < 1.0,
            "detail": "Density maximum at 4 C is approximately 1000 kg/m^3",
        })

        r_tp = self.compute({"T_kelvin": 273.16})
        checks.append({
            "name": "triple_point_detected",
            "passed": r_tp["is_near_triple"],
            "detail": "Temperature near triple point flagged correctly",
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
