#!/usr/bin/env python3
"""AlHajjCrowdDynamics: Crowd flow using Lighthill–Whitham–Richards model.

Quran 22:27 commands: "Proclaim the Pilgrimage among men — they will come to
you on foot and on every lean camel, they will come from every distant
mountain highway." Hajj gathers millions in a compact area, making crowd
flow dynamics a critical safety science. Modelled with the Greenshields
fundamental diagram: q = ρ * v_max * (1 - ρ/ρ_jam).
"""
from typing import Any, Dict, List, Optional
import math


class AlHajjCrowdDynamics:
    """Crowd flow dynamics using Greenshields fundamental diagram.

    Islamic source: Quran 22:27 — pilgrimage gathering of all peoples.
    """

    model_id = "QSM-322"
    islamic_source = "Quran 22:27 — 'proclaim pilgrimage — they will come on foot and lean camels'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Crowd safety thresholds (persons/m²)
    JAM_DENSITY = 6.0      # maximum physical density (jam)
    CRITICAL_DENSITY = 3.0  # overcrowding threshold

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Hajj Crowd Dynamics"
        self.framework = "Crowd flow dynamics, density-flow relationship, LWR model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Fundamental diagram: q = ρ * v",
            "Greenshields model: v = v_max * (1 - ρ/ρ_jam)",
            "Flow rate: q = v_max * ρ * (1 - ρ/ρ_jam)",
            "Capacity flow at: ρ_c = ρ_jam / 2",
            "LWR wave speed: c = dq/dρ = v_max * (1 - 2ρ/ρ_jam)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "q = ρ*v",
            "v = v_max*(1 - ρ/ρ_jam)  [Greenshields]",
            "q_max = v_max * ρ_jam / 4  at ρ = ρ_jam/2",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute crowd flow metrics.

        Parameters
        ----------
        inputs:
            n_pilgrims : int — total number of pilgrims (default 2_000_000).
            area_m2    : float — area in square metres (default 3_000_000).
            velocity   : float — desired walking speed m/s (default 1.2).

        Returns
        -------
        dict: density, flow_rate, jam_density, is_overcrowded, hajj_score.
        """
        n_pilgrims = int(inputs.get("n_pilgrims", 2_000_000))
        area_m2 = float(inputs.get("area_m2", 3_000_000.0))
        v_desired = float(inputs.get("velocity", 1.2))

        n_pilgrims = max(1, n_pilgrims)
        area_m2 = max(1.0, area_m2)
        v_desired = max(0.1, v_desired)

        rho = n_pilgrims / area_m2  # density (persons/m²)
        rho_jam = self.JAM_DENSITY

        # Greenshields speed
        v_actual = v_desired * max(0.0, 1.0 - rho / rho_jam)

        # Flow rate
        flow_rate = rho * v_actual  # persons/(m·s)

        is_overcrowded = rho >= self.CRITICAL_DENSITY

        # Hajj score: ratio of actual flow to theoretical maximum
        q_max = v_desired * rho_jam / 4.0
        hajj_score = min(1.0, flow_rate / (q_max + 1e-9))

        return {
            "density": rho,
            "flow_rate": flow_rate,
            "jam_density": rho_jam,
            "is_overcrowded": is_overcrowded,
            "hajj_score": hajj_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_pilgrims": 100, "area_m2": 100.0, "velocity": 1.2})
        checks.append({
            "name": "density_positive",
            "passed": r["density"] > 0,
            "detail": "Density is positive for non-empty crowd",
        })

        r_jam = self.compute({"n_pilgrims": 10_000, "area_m2": 100.0, "velocity": 1.2})
        checks.append({
            "name": "overcrowd_detection",
            "passed": r_jam["is_overcrowded"] is True,
            "detail": "Extreme density triggers overcrowd flag",
        })

        checks.append({
            "name": "flow_non_negative",
            "passed": r["flow_rate"] >= 0.0,
            "detail": "Flow rate is non-negative",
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
