#!/usr/bin/env python3
"""AlAlaqEmbryoDevelopment: Embryonic developmental stages.

Al-Alaq (العلق) means a clinging clot — the second stage of human embryonic
development described in Quran 96:2. This module models sequential embryonic
differentiation with exponential cell growth in early stages transitioning
to logistic saturation.
"""
from typing import Any, Dict, List, Optional
import math


class AlAlaqEmbryoDevelopment:
    """Embryonic development model grounded in sequential differentiation.

    Islamic source: Quran 96:2, "Created man from a clinging clot (alaq)".
    The six Quranic embryological stages (nutfah → alaqah → mudghah → izham
    → lahm → insan) are modelled with stage-specific growth kinetics.
    """

    model_id = "QSM-396"
    islamic_source = "Quran 96:2, 'Created man from a clinging clot (alaq)'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    STAGES = {
        1: "nutfah",
        2: "alaqah",
        3: "mudghah",
        4: "izham",
        5: "lahm",
        6: "insan",
    }

    # Stage-specific doubling times (days)
    DOUBLING_TIMES = {
        1: 1.0,
        2: 1.5,
        3: 2.0,
        4: 3.0,
        5: 4.0,
        6: 6.0,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Alaq Embryo Development"
        self.framework = "Embryonic developmental stages, sequential differentiation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Exponential growth: N(t) = N₀·2^(t/τ_doubling)",
            "Six Quranic stages: nutfah→alaqah→mudghah→izham→lahm→insan",
            "Stage-specific doubling times τ increase with development",
            "Differentiation index: fraction of stage-specific genes expressed",
            "Transition threshold: cell count triggers stage advancement",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "N(t) = N_0 * 2^(t/τ_doubling) for early stages",
            "τ_doubling varies by stage: 1.0→1.5→2.0→3.0→4.0→6.0 days",
            "differentiation_index = stage / 6",
            "alaq_score = tanh(log2(N_projected) / 20)",
            "stage_name from STAGES dict: {1:'nutfah',...,6:'insan'}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute embryonic development projection.

        Parameters
        ----------
        inputs:
            stage      : int   — current developmental stage 1-6 (default 2).
            cell_count : int   — current cell count (default 16).
            days       : float — days elapsed in current stage (default 3.0).

        Returns
        -------
        dict with keys: cell_count_projected, stage_name, differentiation_index, alaq_score.
        """
        stage = int(inputs.get("stage", 2))
        cell_count = int(inputs.get("cell_count", 16))
        days = float(inputs.get("days", 3.0))

        # Clamp stage to valid range
        stage = max(1, min(6, stage))
        if cell_count < 1:
            cell_count = 1
        if days < 0:
            days = 0.0

        tau = self.DOUBLING_TIMES.get(stage, 2.0)
        cell_count_projected = cell_count * (2 ** (days / tau))

        stage_name = self.STAGES.get(stage, "nutfah")
        differentiation_index = stage / 6.0

        # Alaq score based on projected cell count (log scale)
        log2_cells = math.log2(cell_count_projected) if cell_count_projected > 0 else 0.0
        alaq_score = math.tanh(log2_cells / 20.0)
        alaq_score = max(0.0, min(1.0, alaq_score))

        return {
            "cell_count_projected": round(cell_count_projected, 2),
            "stage_name": stage_name,
            "differentiation_index": round(differentiation_index, 6),
            "alaq_score": round(alaq_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"stage": 2, "cell_count": 8, "days": 1.5})
        checks.append({
            "name": "cell_count_doubles",
            "passed": abs(r["cell_count_projected"] - 16.0) < 0.1,
            "detail": "Cells double in one doubling time",
        })
        checks.append({
            "name": "stage_name_correct",
            "passed": r["stage_name"] == "alaqah",
            "detail": "Stage 2 is alaqah",
        })
        checks.append({
            "name": "differentiation_increases_with_stage",
            "passed": self.compute({"stage": 3})["differentiation_index"] >
                      self.compute({"stage": 1})["differentiation_index"],
            "detail": "Differentiation index increases with stage",
        })
        checks.append({
            "name": "alaq_score_range",
            "passed": 0.0 <= r["alaq_score"] <= 1.0,
            "detail": "Alaq score in [0,1]",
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
