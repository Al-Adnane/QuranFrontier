#!/usr/bin/env python3
"""AlSaffFormationTheory: Formation geometry from Surah Al-Saff.

Quran 61:4 praises those who fight in rows like a solid structure.
This module computes geometric properties of military/organizational
formations: coverage area, perimeter, and compactness.
"""
from typing import Any, Dict, List, Optional
import math


class AlSaffFormationTheory:
    """Formation geometry model grounded in Surah Al-Saff.

    Islamic source: Quran 61:4 — 'Allah loves those who fight in His cause
    in rows as though they are a solid structure.'
    """

    model_id = "QSM-361"
    islamic_source = "Quran 61:4 — fight in rows as a solid structure"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Saff Formation Theory"
        self.framework = "Formation theory, optimal military/geometric formation analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Line formation: n units in a row, coverage = n*spacing, perimeter = 2*(n*s + s)",
            "Square formation: sqrt(n) x sqrt(n) grid, area = (sqrt(n)*s)^2",
            "Circle formation: units on circle of radius r = n*s/(2*pi)",
            "Compactness: C = 4*pi*Area / Perimeter^2",
            "Mutual support: inversely proportional to average neighbor distance",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "compactness = 4*pi*Area / Perimeter^2",
            "line: area = n*s*s, perimeter = 2*n*s + 2*s",
            "square: area = ceil(sqrt(n))^2 * s^2, perimeter = 4*ceil(sqrt(n))*s",
            "circle: radius = n*s/(2*pi), area = pi*r^2, perimeter = 2*pi*r",
            "saff_score = compactness (0 to 1, circle=1)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute formation geometry metrics.

        Parameters
        ----------
        inputs:
            n_units: int — number of units (default 16).
            formation_type: str — 'line', 'square', or 'circle' (default 'square').
            spacing: float — spacing between units in meters (default 1.0).

        Returns
        -------
        dict with keys: coverage_area, perimeter, compactness, saff_score
        """
        n_units: int = max(1, int(inputs.get("n_units", 16)))
        formation_type: str = inputs.get("formation_type", "square").lower()
        spacing: float = float(inputs.get("spacing", 1.0))
        if spacing <= 0:
            spacing = 1.0

        if formation_type == "line":
            coverage_area = n_units * spacing * spacing
            perimeter = 2 * n_units * spacing + 2 * spacing
        elif formation_type == "circle":
            if n_units == 1:
                radius = spacing / 2
            else:
                radius = n_units * spacing / (2 * math.pi)
            coverage_area = math.pi * radius ** 2
            perimeter = 2 * math.pi * radius
        else:  # square (default)
            side = math.ceil(math.sqrt(n_units))
            coverage_area = (side * spacing) ** 2
            perimeter = 4 * side * spacing

        # Compactness: isoperimetric ratio (circle = 1, less compact → lower)
        if perimeter > 0:
            compactness = 4 * math.pi * coverage_area / (perimeter ** 2)
        else:
            compactness = 0.0

        saff_score = min(1.0, compactness)

        return {
            "coverage_area": coverage_area,
            "perimeter": perimeter,
            "compactness": compactness,
            "saff_score": saff_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        circle = self.compute({"n_units": 100, "formation_type": "circle", "spacing": 1.0})
        square = self.compute({"n_units": 100, "formation_type": "square", "spacing": 1.0})
        checks.append({
            "name": "circle_most_compact",
            "passed": circle["compactness"] >= square["compactness"],
            "detail": "Circle formation is more compact than square",
        })
        checks.append({
            "name": "coverage_area_positive",
            "passed": circle["coverage_area"] > 0 and square["coverage_area"] > 0,
            "detail": "Coverage area is positive",
        })
        checks.append({
            "name": "saff_score_range",
            "passed": 0.0 <= circle["saff_score"] <= 1.0,
            "detail": "Saff score is in valid range",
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
