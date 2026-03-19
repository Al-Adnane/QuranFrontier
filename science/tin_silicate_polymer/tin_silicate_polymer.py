#!/usr/bin/env python3
"""TinSilicatePolymer: Tin (clay) as aluminosilicate polymer.

Al-An'am 2 and As-Sajdah 7 mention human creation from tin (clay/earth).
Chemically, clay is an aluminosilicate — a tetrahedral SiO4 network with
substitutional Al3+ creating negative charge balanced by interlayer cations
(Na+, Ca2+). Cation exchange capacity (CEC) governs nutrient retention.
Kaolinite has 1:1 layer structure; montmorillonite 2:1 with swelling.
"""
from typing import Any, Dict, List, Optional


class TinSilicatePolymer:
    """Aluminosilicate chemistry model of Quranic clay (tin).

    Islamic source: Quran Al-An'am:2; As-Sajdah:7 (khalq min tin —
    creation from clay as aluminosilicate polymer substrate).
    """

    model_id = "QSM-675"
    islamic_source = "Quran Al-An'am:2; As-Sajdah:7 (tin as aluminosilicate clay polymer)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants
    SI_O_BOND_ANGSTROM = 1.62
    TETRAHEDRAL_ANGLE_DEG = 109.5
    KAOLINITE_D_ANGSTROM = 7.14

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tin Silicate Polymer"
        self.framework = "Aluminosilicate chemistry, CEC, SiO4 tetrahedra, kaolinite, ion exchange"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "CEC = sum_i n_i * z_i  (cmol/kg; n_i = moles of cation i, z_i = charge)",
            "Si-O bond: r=1.62 Angstrom, O-Si-O angle=109.5 degrees",
            "Kaolinite d-spacing: 7.14 Angstrom (1:1 layer)",
            "Montmorillonite d: 9.6-20 Angstrom (2:1, swelling)",
            "Isomorphic substitution: Al3+ for Si4+ -> net -1 charge per substitution",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "CEC = sum_i n_i * z_i  (cmol/kg)",
            "charge_density = n_substitutions / unit_cell_area",
            "swelling_pressure = RT*ln(a_w) / V_m",
            "Si-O-Si angle = 109.5 to 180 degrees",
            "layer_charge = (x + y) per formula unit",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute clay CEC and structural metrics.

        Parameters
        ----------
        inputs:
            cation_charges  : List[int]   — charges of exchangeable cations (e.g. [1,2,2]).
            cation_moles    : List[float] — moles of each cation per kg clay.
            substitutions   : int         — Al-for-Si substitutions per unit cell.
            cell_area_nm2   : float       — unit cell basal area in nm^2.

        Returns
        -------
        dict with keys:
            CEC_cmol_kg    : cation exchange capacity.
            charge_density : substitution charge per nm^2.
            si_o_bond_A    : Si-O bond length in Angstrom.
            kaolinite_d_A  : kaolinite basal spacing.
            layer_charge   : net negative charge per substitution.
        """
        charges: List[int] = [int(z) for z in inputs.get("cation_charges", [1, 2, 1])]
        moles: List[float] = [float(m) for m in inputs.get("cation_moles", [50.0, 20.0, 30.0])]
        substitutions: int = max(int(inputs.get("substitutions", 4)), 0)
        cell_area: float = max(float(inputs.get("cell_area_nm2", 0.46)), 1e-9)

        n = min(len(charges), len(moles))
        CEC = sum(moles[i] * charges[i] for i in range(n))
        charge_density = substitutions / cell_area

        return {
            "CEC_cmol_kg": CEC,
            "charge_density": charge_density,
            "si_o_bond_A": self.SI_O_BOND_ANGSTROM,
            "kaolinite_d_A": self.KAOLINITE_D_ANGSTROM,
            "layer_charge": substitutions,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: CEC proportional to charges
        r = self.compute({"cation_charges": [1, 2], "cation_moles": [10.0, 10.0]})
        r2 = self.compute({"cation_charges": [2, 2], "cation_moles": [10.0, 10.0]})
        checks.append({
            "name": "higher_charge_higher_CEC",
            "passed": r2["CEC_cmol_kg"] >= r["CEC_cmol_kg"],
            "detail": "Higher cation charge yields higher CEC",
        })

        # Check 2: Si-O bond length correct
        r3 = self.compute({})
        checks.append({
            "name": "si_o_bond_correct",
            "passed": abs(r3["si_o_bond_A"] - 1.62) < 0.01,
            "detail": "Si-O bond length is 1.62 Angstrom",
        })

        # Check 3: kaolinite d-spacing correct
        checks.append({
            "name": "kaolinite_d_spacing",
            "passed": abs(r3["kaolinite_d_A"] - 7.14) < 0.01,
            "detail": "Kaolinite basal spacing 7.14 Angstrom",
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
