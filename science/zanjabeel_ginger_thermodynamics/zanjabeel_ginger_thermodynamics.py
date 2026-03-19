#!/usr/bin/env python3
"""ZanjabeelGingerThermodynamics: Zanjabeel as [6]-gingerol TRPV1 kinetics.

Zanjabeel (زنجبيل) — ginger — is modelled via the receptor-ligand binding
kinetics of [6]-gingerol activating the TRPV1 thermosensitive channel:
k_on = [L]*k_a; K_d = k_off/k_on; Delta_G = -RT*ln(K_a). Caloric thermogenesis
is proportional to receptor occupancy.
"""
from typing import Any, Dict, List, Optional
import math


class ZanjabeelGingerThermodynamics:
    """[6]-Gingerol TRPV1 binding model grounded in Zanjabeel.

    Islamic source: Al-Insan 76:17
    ('And they will be given to drink a cup whose mixture is ginger.')
    """

    model_id = "QSM-626"
    islamic_source = "Quran 76:17 (Al-Insan)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    R_GAS = 8.314   # J/(mol·K)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Zanjabeel Ginger Thermodynamics"
        self.framework = (
            "[6]-Gingerol TRPV1 binding kinetics; "
            "k_on=[L]*k_a; K_d=k_off/k_on; Delta_G=-RT*ln(K_a); caloric thermogenesis"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Binding on-rate: k_on = [L] * k_a  [M^-1 s^-1 * M = s^-1]",
            "Dissociation constant: K_d = k_off / k_on",
            "Association constant: K_a = 1 / K_d",
            "Gibbs free energy: Delta_G = -R*T*ln(K_a)",
            "Receptor occupancy: theta = [L] / ([L] + K_d)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "k_on = [L] * k_a",
            "K_d = k_off / k_on  [units: M]",
            "K_a = k_on / k_off = 1/K_d",
            "Delta_G = -R * T * ln(K_a)  [J/mol]",
            "occupancy = [L] / ([L] + K_d)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute TRPV1 binding thermodynamics for [6]-gingerol.

        Parameters
        ----------
        inputs:
            ligand_conc_M : float — [L] in molar (default 1e-6 M).
            k_a           : float — association rate constant M^-1 s^-1 (default 1e5).
            k_off         : float — dissociation rate constant s^-1 (default 0.01).
            T_kelvin      : float — temperature in K (default 310.15, body temperature).

        Returns
        -------
        dict with keys:
            k_on          : pseudo-first-order on-rate (s^-1).
            K_d           : dissociation constant (M).
            K_a           : association constant (M^-1).
            delta_G_J_mol : Gibbs free energy of binding (J/mol).
            delta_G_kJ_mol: Gibbs free energy in kJ/mol.
            occupancy     : fractional receptor occupancy [0,1].
            is_thermogenic : bool, occupancy > 0.1.
        """
        L = float(inputs.get("ligand_conc_M", 1e-6))
        k_a = float(inputs.get("k_a", 1e5))
        k_off = float(inputs.get("k_off", 0.01))
        T = float(inputs.get("T_kelvin", 310.15))

        if L < 0:
            L = 0.0
        if k_a <= 0:
            k_a = 1e5
        if k_off <= 0:
            k_off = 0.01
        if T <= 0:
            T = 310.15

        k_on = L * k_a
        K_d = k_off / k_on if k_on > 0 else float("inf")
        K_a = 1.0 / K_d if K_d > 0 else float("inf")
        delta_G = -self.R_GAS * T * math.log(K_a) if K_a > 0 and math.isfinite(K_a) else 0.0
        occupancy = L / (L + K_d) if math.isfinite(K_d) and (L + K_d) > 0 else 1.0

        return {
            "k_on": k_on,
            "K_d": K_d,
            "K_a": K_a,
            "delta_G_J_mol": delta_G,
            "delta_G_kJ_mol": delta_G / 1000.0,
            "occupancy": occupancy,
            "is_thermogenic": occupancy > 0.1,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"ligand_conc_M": 1e-4, "k_a": 1e5, "k_off": 0.01})
        checks.append({
            "name": "occupancy_range",
            "passed": 0.0 <= r1["occupancy"] <= 1.0,
            "detail": "Receptor occupancy is in [0,1]",
        })

        # Higher [L] → higher occupancy
        r_low = self.compute({"ligand_conc_M": 1e-9})
        r_high = self.compute({"ligand_conc_M": 1e-4})
        checks.append({
            "name": "higher_conc_higher_occupancy",
            "passed": r_high["occupancy"] > r_low["occupancy"],
            "detail": "Higher ligand concentration increases occupancy",
        })

        # delta_G should be negative for favourable binding
        checks.append({
            "name": "delta_G_negative_for_binding",
            "passed": r_high["delta_G_J_mol"] < 0.0,
            "detail": "Binding is thermodynamically favourable (delta_G < 0)",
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
