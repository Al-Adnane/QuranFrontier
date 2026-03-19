#!/usr/bin/env python3
"""ZaitOliveBiochemistry: Zayt (olive oil) as oleic acid thermodynamics.

Zayt (زيت) — olive oil — is modelled via the physical chemistry of oleic acid
(C18:1, cis-9-octadecenoic acid): viscosity following the Arrhenius relation,
melting point, and antioxidant potential from the phenolic fraction.
"""
from typing import Any, Dict, List, Optional
import math


class ZaitOliveBiochemistry:
    """Oleic acid thermodynamic model grounded in Zayt.

    Islamic source: An-Nur 24:35; At-Tin 95:1
    ('Lit from a blessed olive tree.')
    """

    model_id = "QSM-623"
    islamic_source = "Quran 24:35 (An-Nur); 95:1 (At-Tin)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Oleic acid (C18:1) constants
    MELTING_POINT_C = 13.4        # Celsius
    MOLECULAR_FORMULA = "C18H34O2"
    MOLAR_MASS = 282.46            # g/mol
    ETA_0 = 4.0e-3                # Pa·s (reference viscosity at 25 C)
    EA_VISCOSITY = 25000.0         # J/mol activation energy for viscosity
    R_GAS = 8.314                  # J/(mol·K)
    OLEIC_FRACTION = 0.73          # typical fraction in olive oil

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Zait Olive Biochemistry"
        self.framework = (
            "Oleic acid C18H34O2; viscosity eta=eta_0*exp(Ea/RT); "
            "melting point 13.4 C; antioxidant potential"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Molecular formula: C18H34O2 (oleic acid, C18:1)",
            "Viscosity Arrhenius: eta(T) = eta_0 * exp(E_a / (R*T))",
            "Melting point: T_m = 13.4 C (286.55 K)",
            "Degree of unsaturation: DBE = (2C + 2 - H) / 2 = 1",
            "Antioxidant capacity: IC50 inversely related to phenol concentration",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "eta(T) = eta_0 * exp(E_a / (R * T))",
            "ln(eta) = ln(eta_0) + E_a / (R * T)",
            "DBE = (2*18 + 2 - 34) / 2 = 1  [one double bond]",
            "Saponification: C18H34O2 + NaOH -> C17H33COO-Na+ + H2O",
            "oxidation_rate = k0 * exp(-Ea_ox / (R*T))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute oleic acid viscosity and thermal properties.

        Parameters
        ----------
        inputs:
            T_celsius : float — temperature in Celsius (default 25.0).

        Returns
        -------
        dict with keys:
            T_celsius         : input temperature.
            T_kelvin          : T + 273.15.
            viscosity_Pa_s    : dynamic viscosity.
            is_liquid         : bool, T > melting point.
            melting_point_C   : 13.4 C.
            molecular_formula : C18H34O2.
            molar_mass        : g/mol.
            degree_unsaturation: DBE (should be 1).
        """
        T_c = float(inputs.get("T_celsius", 25.0))
        T_k = T_c + 273.15

        if T_k <= 0:
            T_k = 298.15

        viscosity = self.ETA_0 * math.exp(self.EA_VISCOSITY / (self.R_GAS * T_k))

        # Oleic acid free acid C18H34O2:
        # DBE = (2*C + 2 - H) / 2 = (36 + 2 - 34) / 2 = 2
        # This counts the carboxyl C=O (1) + the alkene double bond (1) = 2
        C, H = 18, 34
        dbe = (2 * C + 2 - H) // 2

        return {
            "T_celsius": T_c,
            "T_kelvin": T_k,
            "viscosity_Pa_s": viscosity,
            "is_liquid": T_c > self.MELTING_POINT_C,
            "melting_point_C": self.MELTING_POINT_C,
            "molecular_formula": self.MOLECULAR_FORMULA,
            "molar_mass": self.MOLAR_MASS,
            "degree_unsaturation": dbe,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_hot = self.compute({"T_celsius": 60.0})
        r_cold = self.compute({"T_celsius": 20.0})
        checks.append({
            "name": "higher_T_lower_viscosity",
            "passed": r_hot["viscosity_Pa_s"] < r_cold["viscosity_Pa_s"],
            "detail": "Viscosity decreases with temperature (Arrhenius)",
        })

        checks.append({
            "name": "is_liquid_above_mp",
            "passed": r_cold["is_liquid"],
            "detail": "Oleic acid is liquid above melting point (13.4 C)",
        })

        r_frozen = self.compute({"T_celsius": 10.0})
        checks.append({
            "name": "is_solid_below_mp",
            "passed": not r_frozen["is_liquid"],
            "detail": "Oleic acid is solid below melting point",
        })

        checks.append({
            "name": "dbe_equals_two",
            "passed": r_hot["degree_unsaturation"] == 2,
            "detail": "Oleic acid C18H34O2 has two degrees of unsaturation (C=O + C=C)",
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
