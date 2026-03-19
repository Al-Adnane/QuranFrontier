#!/usr/bin/env python3
"""AlHijrGeologicalStrata: Stratigraphic layering model for Al-Hijr.

The people of Al-Hijr (Thamud) carved their homes into mountains
(Quran 15:80-84). This model simulates geological stratigraphy:
the deposition of sediment layers over time, compaction under pressure,
and age estimation of each stratum based on deposition rates.
"""
from typing import Any, Dict, List, Optional
import math


class AlHijrGeologicalStrata:
    """Stratigraphic layering and pressure-time geology model.

    Islamic source: Quran 15:80-84, people of Al-Hijr who carved into mountains.
    """

    model_id = "QSM-315"
    islamic_source = "Quran 15:80-84, people of Al-Hijr who carved into mountains"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Hijr Geological Strata"
        self.framework = "Stratigraphic layering, pressure-time geology, compaction model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Layer deposition: thickness_i = raw_thickness_i / compaction_factor_i",
            "Cumulative depth: total_depth = sum(layer_thicknesses)",
            "Age estimate: layer_age = depth / deposition_rate (in years)",
            "Compression ratio: original_thickness / compacted_thickness",
            "Pressure: P_i proportional to weight of overlying layers",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "layer_age_i = depth_i / deposition_rate_i  (in years)",
            "layer_thickness_i = raw_i / compaction_factor_i",
            "total_depth = sum(layer_thickness_i)",
            "compression_ratio = sum(raw_i) / total_depth",
            "hijr_score = log1p(total_depth) / log1p(total_depth + age_estimate)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute stratigraphic layering statistics.

        Parameters
        ----------
        inputs:
            n_layers          : int        — number of layers (default 5).
            deposition_rates  : list[float] — mm/year per layer (default 0.1 each).
            compaction_factors: list[float] — dimensionless (default 1.2 each).

        Returns
        -------
        dict with keys:
            layer_thicknesses: list  — compacted thickness per layer (mm).
            total_depth      : float — total stratigraphic depth (mm).
            compression_ratio: float — raw to compacted thickness ratio.
            age_estimate     : float — age of deepest layer (years).
            hijr_score       : float — normalised geological complexity [0,1].
        """
        n_layers: int = max(1, int(inputs.get("n_layers", 5)))
        deposition_rates: List[float] = inputs.get("deposition_rates", None)
        compaction_factors: List[float] = inputs.get("compaction_factors", None)

        # Default rates and factors
        if deposition_rates is None or len(deposition_rates) == 0:
            deposition_rates = [0.1] * n_layers
        if compaction_factors is None or len(compaction_factors) == 0:
            compaction_factors = [1.2] * n_layers

        # Pad or truncate to n_layers
        while len(deposition_rates) < n_layers:
            deposition_rates = list(deposition_rates) + [deposition_rates[-1]]
        while len(compaction_factors) < n_layers:
            compaction_factors = list(compaction_factors) + [compaction_factors[-1]]
        deposition_rates = [max(1e-9, float(r)) for r in deposition_rates[:n_layers]]
        compaction_factors = [max(1.0, float(c)) for c in compaction_factors[:n_layers]]

        # Raw thicknesses (assume 1 unit each before compaction)
        raw_thicknesses = [1.0] * n_layers

        # Compacted thicknesses
        layer_thicknesses = [raw_thicknesses[i] / compaction_factors[i] for i in range(n_layers)]

        total_depth = sum(layer_thicknesses)
        total_raw = sum(raw_thicknesses)
        compression_ratio = total_raw / total_depth if total_depth > 0 else 1.0

        # Age of deepest layer: sum of all layers' deposition time
        # time_i = raw_thickness_i / deposition_rate_i
        age_estimate = sum(raw_thicknesses[i] / deposition_rates[i] for i in range(n_layers))

        hijr_score = min(1.0, math.log1p(total_depth) / math.log1p(total_depth + age_estimate + 1.0))

        return {
            "layer_thicknesses": layer_thicknesses,
            "total_depth": total_depth,
            "compression_ratio": compression_ratio,
            "age_estimate": age_estimate,
            "hijr_score": hijr_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "n_layers": 5,
            "deposition_rates": [0.1] * 5,
            "compaction_factors": [1.2] * 5,
        })

        checks.append({
            "name": "layer_count",
            "passed": len(r["layer_thicknesses"]) == 5,
            "detail": "Number of layers matches input",
        })
        checks.append({
            "name": "compression_ratio_above_one",
            "passed": r["compression_ratio"] >= 1.0,
            "detail": "Compaction always reduces thickness (ratio >= 1)",
        })
        checks.append({
            "name": "age_positive",
            "passed": r["age_estimate"] > 0,
            "detail": "Age estimate is positive",
        })
        checks.append({
            "name": "hijr_score_range",
            "passed": 0.0 <= r["hijr_score"] <= 1.0,
            "detail": "Hijr score is in [0,1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
