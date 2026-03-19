#!/usr/bin/env python3
"""BarqLightningElectrostatics: Barq (lightning) as electric discharge physics.

Barq (برق) — lightning mentioned in Al-Baqarah:19-20 and Ar-Ra'd:12. Modelled
as electric breakdown in air: stepped leader propagation, return stroke current,
and energy dissipation via Ohm's law and resistive heating.
"""
from typing import Any, Dict, List, Optional
import math


class BarqLightningElectrostatics:
    """Electric discharge model for lightning physics.

    Islamic source: Al-Baqarah:19-20; Ar-Ra'd:12.
    Framework: Dielectric breakdown, Ohm's law, capacitive discharge, stepped leader.
    """

    model_id = "QSM-628"
    islamic_source = "Quran Al-Baqarah:19-20; Ar-Ra'd:12"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    E_BREAKDOWN_AIR = 3.0e6   # V/m breakdown field of dry air

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Barq Lightning Electrostatics"
        self.framework = "Electric discharge, stepped leader, return stroke, Ohm's law"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Breakdown field: E_breakdown = 3e6 V/m (air at STP)",
            "Charge: Q = C * V",
            "Ohm's law: V = I * R",
            "Power dissipation: P = I^2 * R = V^2 / R",
            "Energy in capacitor: U = 0.5 * C * V^2",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "E_breakdown = 3.0e6 V/m",
            "Q = C * V",
            "V = I * R",
            "P = I^2 * R",
            "U = 0.5 * C * V^2",
        ]

    def charge_from_capacitance(self, C: float, V: float) -> float:
        """Q = C * V (Coulombs)."""
        return C * V

    def peak_power(self, I: float, R: float) -> float:
        """Peak power P = I^2 * R (Watts)."""
        return I * I * R

    def energy_stored(self, C: float, V: float) -> float:
        """Energy U = 0.5 * C * V^2 (Joules)."""
        return 0.5 * C * V * V

    def is_breakdown(self, E_field: float) -> bool:
        """Returns True if electric field exceeds breakdown threshold."""
        return E_field >= self.E_BREAKDOWN_AIR

    def channel_resistance(self, length_m: float, radius_m: float = 0.01,
                           resistivity: float = 1e-4) -> float:
        """Resistance of lightning channel R = rho * L / A (Ohms)."""
        area = math.pi * radius_m ** 2
        return resistivity * length_m / area

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute lightning discharge parameters.

        Parameters
        ----------
        inputs:
            voltage_V        : float — potential difference (default 1e8 V)
            capacitance_F    : float — cloud capacitance (default 1.0 F)
            peak_current_A   : float — return stroke current (default 3e4 A)
            channel_length_m : float — channel length (default 3000 m)

        Returns
        -------
        dict with charge_C, energy_J, peak_power_W, channel_resistance_Ohm,
        is_breakdown.
        """
        V = float(inputs.get("voltage_V", 1e8))
        C = float(inputs.get("capacitance_F", 1.0))
        I = float(inputs.get("peak_current_A", 3e4))
        L = float(inputs.get("channel_length_m", 3000.0))

        R = self.channel_resistance(L)
        Q = self.charge_from_capacitance(C, V)
        U = self.energy_stored(C, V)
        P = self.peak_power(I, R)
        E_avg = V / max(L, 1.0)

        return {
            "charge_C": Q,
            "energy_J": U,
            "peak_power_W": P,
            "channel_resistance_Ohm": R,
            "avg_field_V_per_m": E_avg,
            "is_breakdown": self.is_breakdown(E_avg),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Ohm's law consistency: V = I*R
        I, R = 1000.0, 50.0
        V_calc = I * R
        P_calc = self.peak_power(I, R)
        checks.append({
            "name": "ohms_law_consistency",
            "passed": abs(P_calc - V_calc * I) < 1e-6,
            "detail": "P = I^2*R = V*I holds",
        })

        # Energy in capacitor positive
        U = self.energy_stored(1e-6, 1e6)
        checks.append({
            "name": "energy_positive",
            "passed": U > 0,
            "detail": "Capacitive energy is positive",
        })

        # Breakdown check works
        checks.append({
            "name": "breakdown_threshold",
            "passed": self.is_breakdown(4e6) and not self.is_breakdown(1e6),
            "detail": "Breakdown correctly identified above/below 3e6 V/m",
        })

        # Islamic source present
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
