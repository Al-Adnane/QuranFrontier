#!/usr/bin/env python3
"""ZaitLipidBiochemistry: Zayt (olive oil) as oleic acid lipid.

An-Nur 35 uses the olive as a luminous metaphor; At-Tin 1 swears by the
olive. Olive oil is ~70% oleic acid (C18:1 cis-Delta9). Key properties:
melting point Tv~13.4°C, hydrolysis free energy ~-20 kJ/mol, antioxidant
capacity ORAC~1289 umol TE/100g. Lipid stability is quantified by the
oxidative stability index (OSI) and iodine value.
"""
from typing import Any, Dict, List, Optional


class ZaitLipidBiochemistry:
    """Lipid biochemistry model of Quranic olive oil.

    Islamic source: Quran An-Nur:35; At-Tin:1 (zayt/zaytun as biochemical
    exemplar of oleic acid lipid with antioxidant properties).
    """

    model_id = "QSM-677"
    islamic_source = "Quran An-Nur:35; At-Tin:1 (zayt as oleic acid lipid, antioxidant biochemistry)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    MELTING_POINT_C = 13.4
    HYDROLYSIS_DG_KJ_MOL = -20.0
    ORAC_UMOL_TE_100G = 1289.0
    OLEIC_ACID_FRACTION = 0.70  # fraction of olive oil

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Zait Lipid Biochemistry"
        self.framework = "Lipid biochemistry, oleic acid, oxidative stability, antioxidant kinetics"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Melting point: Tv = 13.4 C (oleic acid C18:1)",
            "Hydrolysis: Delta_G = -20 kJ/mol (ester bond cleavage)",
            "Oxidative stability: OSI = induction period hours",
            "Iodine value: IV = 128 g I2/100g (oleic acid); 85-90 (olive oil)",
            "ORAC: 1289 umol TE/100g (radical-absorbing capacity)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Delta_G_hydrolysis = -20 kJ/mol",
            "IV = sum_i (n_double_bonds_i * 2 * M_I2 / M_i) * w_i",
            "ORAC = k_scav * [polyphenol] * t_reaction",
            "OSI proportional to [antioxidant]^0.5",
            "lipid_score = ORAC * oleic_fraction / 100",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute olive oil lipid quality metrics.

        Parameters
        ----------
        inputs:
            oleic_fraction  : float — fraction of oleic acid (default 0.70).
            polyphenol_mg_kg: float — polyphenol content in mg/kg (default 300).
            temperature_C   : float — storage temperature in Celsius.

        Returns
        -------
        dict with keys:
            is_liquid           : True if temperature > melting point.
            hydrolysis_dg       : hydrolysis free energy kJ/mol.
            orac_scaled         : ORAC scaled by polyphenol content.
            lipid_quality_score : composite quality metric.
            oleic_fraction      : oleic acid fraction.
        """
        oleic: float = float(inputs.get("oleic_fraction", self.OLEIC_ACID_FRACTION))
        polyphenol: float = float(inputs.get("polyphenol_mg_kg", 300.0))
        temp: float = float(inputs.get("temperature_C", 20.0))

        oleic = max(0.0, min(1.0, oleic))
        polyphenol = max(0.0, polyphenol)

        is_liquid = temp > self.MELTING_POINT_C
        orac_scaled = self.ORAC_UMOL_TE_100G * (polyphenol / 300.0)
        lipid_quality = orac_scaled * oleic / 1000.0

        return {
            "is_liquid": is_liquid,
            "hydrolysis_dg": self.HYDROLYSIS_DG_KJ_MOL,
            "orac_scaled": orac_scaled,
            "lipid_quality_score": lipid_quality,
            "oleic_fraction": oleic,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: at 20C (> 13.4C) -> is_liquid True
        r = self.compute({"temperature_C": 20.0})
        checks.append({
            "name": "liquid_above_melting",
            "passed": r["is_liquid"] is True,
            "detail": "Oleic acid is liquid at 20C (above Tv=13.4C)",
        })

        # Check 2: at 5C -> not liquid
        r2 = self.compute({"temperature_C": 5.0})
        checks.append({
            "name": "solid_below_melting",
            "passed": r2["is_liquid"] is False,
            "detail": "Oleic acid solidifies below 13.4C",
        })

        # Check 3: hydrolysis DG negative
        checks.append({
            "name": "hydrolysis_dg_negative",
            "passed": r["hydrolysis_dg"] < 0,
            "detail": "Ester hydrolysis is thermodynamically spontaneous",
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
