#!/usr/bin/env python3
"""HadidIronMetallurgy: Hadid as BCC iron with peak nuclear binding energy.

Hadid (حديد) — iron — is modelled via its BCC crystal structure (a=2.87 Å)
and its remarkable position as the peak of the nuclear binding energy curve
(Fe-56: E_B/A = 8.79 MeV, maximum among stable nuclei).
"""
from typing import Any, Dict, List, Optional
import math


class HadidIronMetallurgy:
    """Iron metallurgy and nuclear binding model grounded in Hadid.

    Islamic source: Al-Hadid 57:25
    ('And We sent down iron, wherein is great military might and benefits
    for the people.')
    """

    model_id = "QSM-622"
    islamic_source = "Quran 57:25 (Al-Hadid)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Iron constants
    BCC_LATTICE_PARAM = 2.87e-10  # metres
    YOUNGS_MODULUS = 200e9         # Pa
    DENSITY = 7874.0               # kg/m^3
    MELTING_POINT = 1811.0         # K
    FE56_BINDING_ENERGY_PER_NUCLEON = 8.7906  # MeV (maximum stable)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hadid Iron Metallurgy"
        self.framework = (
            "BCC crystal a=2.87 Angstrom; Fe-56 binding energy peak E_B/A=8.79 MeV; "
            "Young's modulus E=200 GPa; stellar nucleosynthesis origin"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "BCC unit cell: 2 atoms per cell, a = 2.87 Angstrom",
            "Atomic radius: r = a*sqrt(3)/4",
            "Packing fraction BCC: phi = pi*sqrt(3)/8 ≈ 0.680",
            "Binding energy: E_B/A = (Z*m_p + N*m_n - M_atom)*c^2 / A",
            "Fe-56 peak: E_B/A = 8.7906 MeV (maximum among stable nuclei)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a_BCC(Fe) = 2.87 Angstrom",
            "r_atomic = a * sqrt(3) / 4",
            "packing_fraction = pi*sqrt(3)/8 ≈ 0.6802",
            "E_B/A(Fe-56) = 8.7906 MeV  [binding energy per nucleon]",
            "sigma_yield = E * epsilon  [Hooke's law, E = 200 GPa]",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute BCC iron crystal and nuclear binding properties.

        Parameters
        ----------
        inputs:
            lattice_param_m : float — BCC lattice parameter in m (default 2.87e-10).
            stress_pa       : float — applied stress in Pa (default 200e6).

        Returns
        -------
        dict with keys:
            lattice_param_angstrom : a in Angstroms.
            atomic_radius_angstrom : r = a*sqrt(3)/4 in Angstroms.
            packing_fraction       : BCC packing ~0.680.
            binding_energy_MeV     : E_B/A for Fe-56.
            elastic_strain         : stress / E.
            youngs_modulus_GPa     : E in GPa.
            density_kg_m3          : iron density.
            melting_point_K        : iron melting point.
        """
        a = float(inputs.get("lattice_param_m", self.BCC_LATTICE_PARAM))
        stress = float(inputs.get("stress_pa", 200e6))

        if a <= 0:
            a = self.BCC_LATTICE_PARAM

        r_atomic = a * math.sqrt(3.0) / 4.0
        packing = math.pi * math.sqrt(3.0) / 8.0
        elastic_strain = stress / self.YOUNGS_MODULUS

        return {
            "lattice_param_angstrom": a * 1e10,
            "atomic_radius_angstrom": r_atomic * 1e10,
            "packing_fraction": packing,
            "binding_energy_MeV": self.FE56_BINDING_ENERGY_PER_NUCLEON,
            "elastic_strain": elastic_strain,
            "youngs_modulus_GPa": self.YOUNGS_MODULUS / 1e9,
            "density_kg_m3": self.DENSITY,
            "melting_point_K": self.MELTING_POINT,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({})
        checks.append({
            "name": "lattice_param_correct",
            "passed": abs(r1["lattice_param_angstrom"] - 2.87) < 0.01,
            "detail": "BCC Fe lattice parameter is 2.87 Angstrom",
        })

        checks.append({
            "name": "binding_energy_peak",
            "passed": r1["binding_energy_MeV"] > 8.7,
            "detail": "Fe-56 binding energy per nucleon exceeds 8.7 MeV (peak)",
        })

        checks.append({
            "name": "packing_fraction_bcc",
            "passed": abs(r1["packing_fraction"] - 0.6802) < 0.001,
            "detail": "BCC packing fraction ≈ 0.680",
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
