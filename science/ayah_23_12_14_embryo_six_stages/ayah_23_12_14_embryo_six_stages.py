#!/usr/bin/env python3
"""Ayah231214EmbryoSixStages: 6-stage embryological growth ODE.

Models the Quranic description of human embryological development through
six distinct stages: sulala (extract) -> nutfa (drop) -> alaqa (clinging clot)
-> mudgha (chewed flesh) -> izam (bones) -> lahm (muscle/flesh covering).
Each stage has specific growth rates modelled as exponential growth ODEs.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah231214EmbryoSixStages:
    """Six-stage embryological growth model from Quran 23:12-14.

    Islamic source: The Quran describes creation from sulala (extract of clay),
    then nutfa in a secure lodging, then alaqa, mudgha, izam, and lahm.
    """

    model_id = "QSM-820"
    islamic_source = (
        "وَلَقَدْ خَلَقْنَا الْإِنسَانَ مِن سُلَالَةٍ مِّن طِينٍ ثُمَّ جَعَلْنَاهُ نُطْفَةً فِي قَرَارٍ مَّكِينٍ "
        "ثُمَّ خَلَقْنَا النُّطْفَةَ عَلَقَةً فَخَلَقْنَا الْعَلَقَةَ مُضْغَةً فَخَلَقْنَا الْمُضْغَةَ عِظَامًا "
        "فَكَسَوْنَا الْعِظَامَ لَحْمًا — المؤمنون:١٢-١٤"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Stage definitions: (name, start_day, end_day, growth_rate)
    STAGES = [
        ("sulala", 0, 1, 0.0),
        ("nutfa", 1, 14, 0.15),
        ("alaqa", 15, 28, 0.25),
        ("mudgha", 28, 42, 0.35),
        ("izam", 42, 56, 0.20),
        ("lahm", 56, 84, 0.30),
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 23:12-14 Embryo Six Stages"
        self.framework = (
            "6-stage embryological growth ODE: sulala->nutfa->alaqa->mudgha->izam->lahm "
            "with stage-specific growth rates"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Exponential growth ODE: dM/dt = r_i * M within stage i",
            "Stage transitions at fixed day boundaries",
            "M(t) = M_0 * exp(r_i * (t - t_start_i))",
            "Growth rate vector: r = [0.0, 0.15, 0.25, 0.35, 0.20, 0.30]",
            "Continuity condition: M(t_end_i) = M(t_start_{i+1})",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "M(t) = M_prev * exp(r_i * days_in_stage)",
            "stage_index = f(day) based on boundary thresholds",
            "total_growth = product of exp(r_i * duration_i) across stages",
        ]

    def _get_stage(self, day: int) -> tuple:
        """Return (stage_name, stage_index, start_day, growth_rate)."""
        for i, (name, start, end, rate) in enumerate(self.STAGES):
            if start <= day <= end:
                return (name, i, start, rate)
        # Beyond defined stages
        return ("lahm", 5, 56, 0.30)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute embryo stage and mass at a given day.

        Parameters
        ----------
        inputs:
            day            : int   — day of development (0-84+)
            initial_mass_mg: float — initial mass in mg (default 0.001)

        Returns
        -------
        dict with stage, mass_mg, growth_rate, stage_index, days_in_stage
        """
        day = int(inputs.get("day", 30))
        initial_mass = float(inputs.get("initial_mass_mg", 0.001))

        if day < 0:
            day = 0
        if initial_mass <= 0:
            initial_mass = 0.001

        stage_name, stage_index, stage_start, growth_rate = self._get_stage(day)

        # Compute mass by propagating through all stages up to current day
        mass = initial_mass
        for i, (name, start, end, rate) in enumerate(self.STAGES):
            if day < start:
                break
            days_in = min(day, end) - start
            if days_in > 0:
                mass = mass * math.exp(rate * days_in)

        days_in_stage = day - stage_start

        return {
            "stage": stage_name,
            "mass_mg": round(mass, 6),
            "growth_rate": growth_rate,
            "stage_index": stage_index,
            "days_in_stage": days_in_stage,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Check 1: Stage progression
        r1 = self.compute({"day": 5, "initial_mass_mg": 0.001})
        r2 = self.compute({"day": 20, "initial_mass_mg": 0.001})
        checks.append({
            "name": "stage_progression",
            "passed": r2["stage_index"] > r1["stage_index"],
            "detail": "Later days yield later developmental stages",
        })

        # Check 2: Mass increases over time
        checks.append({
            "name": "mass_growth",
            "passed": r2["mass_mg"] > r1["mass_mg"],
            "detail": "Embryo mass increases with development",
        })

        # Check 3: Six stages exist
        stages = set()
        for d in [0, 5, 20, 35, 50, 70]:
            stages.add(self.compute({"day": d, "initial_mass_mg": 0.001})["stage"])
        checks.append({
            "name": "six_stages",
            "passed": len(stages) == 6,
            "detail": "All six Quranic stages are represented",
        })

        # Check 4: Islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "المؤمنون" in self.islamic_source,
            "detail": "Quranic grounding is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                surah, ayah = int(m.group(1)), int(m.group(2))
                verse = cc.get_verse(surah, ayah)
                qiraat = cc.get_qiraat_variants(f"{surah}:{ayah}")
                asbab = cc.get_asbab(f"{surah}:{ayah}")
                return {'verse': verse, 'qiraat_variants': qiraat, 'asbab': asbab}
            return {}
        except Exception:
            return {}
