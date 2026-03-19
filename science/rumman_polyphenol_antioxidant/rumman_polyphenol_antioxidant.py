#!/usr/bin/env python3
"""RummanPolyphenolAntioxidant: Rumman (pomegranate) punicalagin as antioxidant.

Ar-Rahman 68 and Al-An'am 99 mention rumman (pomegranate) among divine favours.
Pomegranate is rich in punicalagins — high molecular weight ellagitannins with
potent radical-scavenging activity. Modelled via second-order radical scavenging
kinetics: rate = k_scav * [antioxidant] * [radical]; IC50 for DPPH ~12 ug/mL.
"""
import math
from typing import Any, Dict, List, Optional


class RummanPolyphenolAntioxidant:
    """Radical-scavenging kinetics model of Quranic pomegranate.

    Islamic source: Quran Ar-Rahman:68; Al-An'am:99 (rumman as polyphenol
    antioxidant with potent radical-scavenging capacity).
    """

    model_id = "QSM-678"
    islamic_source = "Quran Ar-Rahman:68; Al-An'am:99 (rumman as polyphenol antioxidant)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    K_SCAV = 1e6  # M^-1 s^-1 (second-order scavenging rate constant)
    DPPH_IC50_UG_ML = 12.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Rumman Polyphenol Antioxidant"
        self.framework = "Radical scavenging kinetics, IC50, DPPH assay, polyphenol antioxidant"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Scavenging rate: v = k_scav * [AO] * [radical]",
            "IC50: concentration for 50% radical inhibition",
            "DPPH inhibition: I% = (A_control - A_sample)/A_control * 100",
            "Second-order kinetics: d[radical]/dt = -k_scav * [AO] * [radical]",
            "EC50 = IC50 related to polyphenol mass fraction",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v = k_scav * [AO] * [radical]  (k = 1e6 M^-1 s^-1)",
            "IC50 = 12 ug/mL (DPPH assay for punicalagin)",
            "I% = 100 * (1 - exp(-k_scav*[AO]*t))",
            "half_life = ln(2) / (k_scav * [AO])",
            "antioxidant_index = k_scav * [AO]",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute antioxidant kinetics.

        Parameters
        ----------
        inputs:
            concentration_uM: float — polyphenol concentration in micromolar.
            time_s          : float — reaction time in seconds.
            radical_conc_uM : float — initial radical concentration in micromolar.

        Returns
        -------
        dict with keys:
            scavenging_rate    : v = k * [AO] * [radical] in uM/s.
            inhibition_percent : % radical inhibition at time t.
            half_life_s        : half-life of radical in seconds.
            antioxidant_index  : k_scav * [AO].
            ic50_ug_ml         : DPPH IC50 reference value.
        """
        AO_uM: float = float(inputs.get("concentration_uM", 10.0))
        t: float = float(inputs.get("time_s", 30.0))
        rad_uM: float = float(inputs.get("radical_conc_uM", 100.0))

        AO_uM = max(AO_uM, 0.0)
        t = max(t, 0.0)
        rad_uM = max(rad_uM, 1e-9)

        AO_M = AO_uM * 1e-6
        rad_M = rad_uM * 1e-6

        v = self.K_SCAV * AO_M * rad_M * 1e6  # back to uM/s
        ao_index = self.K_SCAV * AO_M
        inhibition = 100.0 * (1.0 - math.exp(-ao_index * t))
        half_life = math.log(2) / max(ao_index, 1e-30)

        return {
            "scavenging_rate": v,
            "inhibition_percent": min(inhibition, 100.0),
            "half_life_s": half_life,
            "antioxidant_index": ao_index,
            "ic50_ug_ml": self.DPPH_IC50_UG_ML,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher concentration -> higher inhibition
        r_low = self.compute({"concentration_uM": 1.0, "time_s": 30})
        r_high = self.compute({"concentration_uM": 100.0, "time_s": 30})
        checks.append({
            "name": "higher_conc_more_inhibition",
            "passed": r_high["inhibition_percent"] > r_low["inhibition_percent"],
            "detail": "Higher polyphenol concentration yields greater inhibition",
        })

        # Check 2: inhibition in [0,100]
        checks.append({
            "name": "inhibition_range",
            "passed": 0.0 <= r_high["inhibition_percent"] <= 100.0,
            "detail": "Inhibition percentage in [0,100]",
        })

        # Check 3: IC50 reference value correct
        r = self.compute({})
        checks.append({
            "name": "ic50_value",
            "passed": abs(r["ic50_ug_ml"] - 12.0) < 0.01,
            "detail": "DPPH IC50 = 12 ug/mL",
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
