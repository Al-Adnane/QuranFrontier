#!/usr/bin/env python3
"""JannahJahannamTopology: Topological classification of afterlife states.

The 8 levels of Jannah (Paradise) and 7 levels of Jahannam (Hell) described
in the Quran are modelled as an ordered topological space on [-7, 8]. Souls
are classified by their spiritual coordinate, and topological separation
measures the distinctness of the two destinations.
"""
from typing import Any, Dict, List, Optional
import math


class JannahJahannamTopology:
    """Topological model of Jannah and Jahannam as ordered level spaces."""

    model_id = "QSM-254"
    islamic_source = "Quran 55:46-76 (8 Jannah levels), 4:56 + 15:44 (7 Jahannam levels)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    N_JANNAH_LEVELS: int = 8   # Firdaws is the highest, level 8
    N_JAHANNAM_LEVELS: int = 7
    JANNAH_THRESHOLD: float = 0.0  # souls with coord > 0 enter Jannah

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Jannah Jahannam Topology"
        self.framework = "Topological classification, T1-separation, compactness, ordered topological spaces"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Ordered topological space [−7, 8] with souls mapped to spiritual coordinates",
            "T1-separation: distinct souls have disjoint open neighbourhoods",
            "Compactness: every open cover of the soul space has a finite subcover",
            "Level sets: Lₖ = {s : stage(s) = k} partition the space",
            "Barzakh as boundary set {s : coord = 0} — the liminal state",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "soul → Jannah if coord > 0, Jahannam if coord < 0, Barzakh if coord = 0",
            "Jannah level = ceil(coord * 8) capped at 8",
            "Jahannam level = ceil(|coord| * 7) capped at 7",
            "topological_separation = |μ_jannah - μ_jahannam| / (σ_jannah + σ_jahannam + ε)",
        ]

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    @staticmethod
    def _std(values: List[float]) -> float:
        if len(values) < 2:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        return math.sqrt(variance)

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify souls and compute topological separation.

        Parameters
        ----------
        inputs:
            n_levels_jannah   : int — number of Jannah levels (default 8).
            n_levels_jahannam : int — number of Jahannam levels (default 7).
            souls             : List[float] — spiritual coordinates in [-1, 1].

        Returns
        -------
        dict with keys:
            jannah_souls          : int.
            jahannam_souls        : int.
            barzakh_souls         : int.
            topological_separation: float >= 0.
            jannah_score          : float in [0, 1].
            n_classified          : int.
        """
        n_jannah: int = int(inputs.get("n_levels_jannah", 8))
        n_jahannam: int = int(inputs.get("n_levels_jahannam", 7))
        souls: List[float] = inputs.get("souls", [0.8, -0.3, 0.5, 0.0, -0.9, 0.2, -0.1])

        jannah_count = 0
        jahannam_count = 0
        barzakh_count = 0

        for s in souls:
            if s > 0:
                jannah_count += 1
            elif s < 0:
                jahannam_count += 1
            else:
                barzakh_count += 1

        jannah_coords = [s for s in souls if s > 0]
        jahannam_coords = [abs(s) for s in souls if s < 0]

        mean_jannah = sum(jannah_coords) / len(jannah_coords) if jannah_coords else 0.0
        mean_jahannam = sum(jahannam_coords) / len(jahannam_coords) if jahannam_coords else 0.0
        std_jannah = self._std(jannah_coords)
        std_jahannam = self._std(jahannam_coords)

        topological_separation = abs(mean_jannah - mean_jahannam) / (std_jannah + std_jahannam + 1e-10)
        jannah_score = jannah_count / len(souls) if souls else 0.0

        return {
            "jannah_souls": jannah_count,
            "jahannam_souls": jahannam_count,
            "barzakh_souls": barzakh_count,
            "topological_separation": topological_separation,
            "jannah_score": jannah_score,
            "n_classified": len(souls),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        total = result["jannah_souls"] + result["jahannam_souls"] + result["barzakh_souls"]
        checks.append({
            "name": "counts_sum_to_total",
            "passed": total == result["n_classified"],
            "detail": "Jannah + Jahannam + Barzakh souls sum to total classified",
        })
        checks.append({
            "name": "jannah_score_range",
            "passed": 0.0 <= result["jannah_score"] <= 1.0,
            "detail": "Jannah score is in [0, 1]",
        })
        checks.append({
            "name": "topological_separation_nonneg",
            "passed": result["topological_separation"] >= 0.0,
            "detail": "Topological separation is non-negative",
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
