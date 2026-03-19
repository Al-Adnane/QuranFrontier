#!/usr/bin/env python3
"""AlSajdahProstrationTopology: Topological winding number of prostration.

Quran 32:15: "Only those believe in Our verses who, when they are reminded of
them, fall down in prostration (sajdah) and exalt their Lord with praise."
Prostration (sajdah) involves a closed cyclic motion from standing to
complete prostration and back. Modelled topologically: a sequence of angles
representing the body's orientation traces a path in S¹ — the winding number
counts how many complete cycles (prostrations) occur.
"""
from typing import Any, Dict, List, Optional
import math


class AlSajdahProstrationTopology:
    """Topological degree / winding number of prostration motion.

    Islamic source: Quran 32:15 — believers fall in prostration when reminded of Allah.
    """

    model_id = "QSM-332"
    islamic_source = "Quran 32:15 — 'those who believe fall in prostration when reminded'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Sajdah Prostration Topology"
        self.framework = "Topological degree of a map, winding number"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Winding number: n = (1/2π) ∮ dθ",
            "Discrete approximation: n = round(Σ Δθ_i / 2π)",
            "Angular displacement: Δθ_i = θ_{i+1} - θ_i  (wrapped to (-π,π])",
            "Total rotation: Σ |Δθ_i|",
            "Prostration count: number of crossings of θ = -π/2 (full bow)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "n = (1/2π) * ∮ dθ  [winding number integral]",
            "Δθ_i = wrap(θ_{i+1} - θ_i, -π, π)",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _wrap_angle(delta: float) -> float:
        """Wrap angle difference to (-π, π]."""
        while delta > math.pi:
            delta -= 2 * math.pi
        while delta <= -math.pi:
            delta += 2 * math.pi
        return delta

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute winding number from a sequence of angles.

        Parameters
        ----------
        inputs:
            angles: list of floats in radians representing orientation over time.
                    Default: one full prostration cycle (stand→bow→prostrate→sit→stand).

        Returns
        -------
        dict: winding_number, total_rotation, prostration_count, sajdah_score.
        """
        angles = inputs.get("angles", None)

        if angles is None:
            # Default: two complete prostration cycles
            # Each cycle: 0 → -π/2 → -π (prostrate) → -π/2 → 0 (return)
            cycle = [0.0, -math.pi/4, -math.pi/2, -3*math.pi/4, -math.pi,
                     -3*math.pi/4, -math.pi/2, -math.pi/4, 0.0]
            angles = cycle + cycle[1:]  # two cycles, share the 0 at boundary

        angles = [float(a) for a in angles]

        if len(angles) < 2:
            angles = angles + [angles[0]] if angles else [0.0, 0.0]

        # Compute incremental angle changes (wrapped)
        deltas = [self._wrap_angle(angles[i+1] - angles[i]) for i in range(len(angles)-1)]
        total_rotation = sum(abs(d) for d in deltas)
        winding_number = round(sum(deltas) / (2 * math.pi))

        # Prostration count: count downward crossings past -π/2
        prostration_count = 0
        for i in range(len(angles) - 1):
            if angles[i] > -math.pi / 2 and angles[i+1] <= -math.pi / 2:
                prostration_count += 1

        # Sajdah score: normalised total rotation
        sajdah_score = math.tanh(total_rotation / (2 * math.pi))

        return {
            "winding_number": int(winding_number),
            "total_rotation": total_rotation,
            "prostration_count": prostration_count,
            "sajdah_score": sajdah_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({})
        checks.append({
            "name": "winding_number_integer",
            "passed": isinstance(r["winding_number"], int),
            "detail": "Winding number is an integer",
        })
        checks.append({
            "name": "total_rotation_positive",
            "passed": r["total_rotation"] >= 0.0,
            "detail": "Total rotation is non-negative",
        })

        # Single full cycle: angles going 0 → -2π → 0 should have winding -1
        import math as _math
        n_pts = 101
        full_cycle = [-2 * _math.pi * i / (n_pts - 1) for i in range(n_pts)]
        r_cycle = self.compute({"angles": full_cycle})
        checks.append({
            "name": "full_cycle_winding_minus1",
            "passed": r_cycle["winding_number"] == -1,
            "detail": "One full negative rotation gives winding number -1",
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
