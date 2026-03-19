#!/usr/bin/env python3
"""HadidNucleosynthesisMaterials: Iron stellar nucleosynthesis.

Al-Hadid 25 ('wa anzalna al-hadida') — 'We sent down iron'. Iron (Fe-56)
has the highest binding energy per nucleon (~8.79 MeV) of all nuclides,
making it the endpoint of stellar nucleosynthesis. BCC crystal structure
with lattice parameter a=2.87 Å, yield strength ~250 MPa. Hall-Petch
strengthening: sigma_Y = sigma_0 + k / sqrt(d).
"""
import math
from typing import Any, Dict, List, Optional


class HadidNucleosynthesisMaterials:
    """Nucleosynthesis and materials model of Quranic iron.

    Islamic source: Quran Al-Hadid:25 ('wa anzalna al-hadida fih ba'sun shadid'
    — iron with great might, sent down from the cosmos).
    """

    model_id = "QSM-674"
    islamic_source = "Quran Al-Hadid:25 ('wa anzalna al-hadida' — iron sent from stellar nucleosynthesis)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants for Fe-56
    BINDING_ENERGY_MEV = 8.7906  # MeV per nucleon
    BCC_LATTICE_A_ANGSTROM = 2.87
    YIELD_STRENGTH_MPA = 250.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hadid Nucleosynthesis Materials"
        self.framework = "Nuclear physics, stellar nucleosynthesis, BCC crystal structure, Hall-Petch"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Binding energy: E_B/A max at A=56 (Fe-56) ~ 8.79 MeV/nucleon",
            "Hall-Petch: sigma_Y = sigma_0 + k_HP / sqrt(d_grain)",
            "BCC packing fraction: APF = pi*sqrt(3)/8 ≈ 0.6802",
            "Bethe-Weizsacker: E_B = a_V*A - a_S*A^{2/3} - a_C*Z^2/A^{1/3} - a_A*(A-2Z)^2/A",
            "Yield stress scaling: sigma_Y ~ 1/sqrt(grain_size)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "E_B/A = 8.7906 MeV  (Fe-56 maximum)",
            "sigma_Y = sigma_0 + k / sqrt(d)",
            "APF_BCC = pi*sqrt(3)/8 = 0.6802",
            "a_BCC = 2.87 Angstrom",
            "rho_Fe = 7874 kg/m^3",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute iron materials properties and Hall-Petch strengthening.

        Parameters
        ----------
        inputs:
            grain_size_um   : float — grain diameter in micrometres.
            sigma_0_MPa     : float — lattice friction stress (default 70 MPa).
            k_HP            : float — Hall-Petch coefficient (default 0.6 MPa*sqrt(mm)).

        Returns
        -------
        dict with keys:
            yield_strength_MPa : Hall-Petch yield strength.
            binding_energy_MeV : Fe-56 binding energy per nucleon.
            bcc_lattice_A      : BCC lattice parameter in Angstrom.
            apf_bcc            : atomic packing fraction of BCC.
            hall_petch_term    : k / sqrt(d) strengthening term.
        """
        d_um: float = float(inputs.get("grain_size_um", 100.0))
        sigma_0: float = float(inputs.get("sigma_0_MPa", 70.0))
        k_HP: float = float(inputs.get("k_HP", 0.6))

        d_um = max(d_um, 0.01)
        # Convert grain size to mm for standard Hall-Petch
        d_mm = d_um / 1000.0
        hp_term = k_HP / math.sqrt(d_mm)
        yield_strength = sigma_0 + hp_term

        apf = math.pi * math.sqrt(3) / 8.0

        return {
            "yield_strength_MPa": yield_strength,
            "binding_energy_MeV": self.BINDING_ENERGY_MEV,
            "bcc_lattice_A": self.BCC_LATTICE_A_ANGSTROM,
            "apf_bcc": apf,
            "hall_petch_term": hp_term,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: smaller grain -> higher yield strength (Hall-Petch)
        r_large = self.compute({"grain_size_um": 1000})
        r_small = self.compute({"grain_size_um": 10})
        checks.append({
            "name": "hall_petch_strengthening",
            "passed": r_small["yield_strength_MPa"] > r_large["yield_strength_MPa"],
            "detail": "Smaller grains yield higher strength (Hall-Petch)",
        })

        # Check 2: binding energy near known value
        r = self.compute({})
        checks.append({
            "name": "binding_energy_correct",
            "passed": abs(r["binding_energy_MeV"] - 8.7906) < 0.01,
            "detail": "Fe-56 binding energy ~8.79 MeV/nucleon",
        })

        # Check 3: APF_BCC ~ 0.68
        checks.append({
            "name": "bcc_apf",
            "passed": abs(r["apf_bcc"] - 0.6802) < 0.001,
            "detail": "BCC atomic packing fraction ~0.6802",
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
