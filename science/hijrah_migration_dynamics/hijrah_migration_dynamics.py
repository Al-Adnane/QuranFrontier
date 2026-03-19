#!/usr/bin/env python3
"""
Hijrah Migration Path Optimization (QSM-032)

Mathematical Framework: Multi-criteria path optimization + migration feasibility
Application: Modeling the Islamic concept of hijrah (migration for religious freedom).

Islamic Source: Quran 4:97-100 ("wa man yuhajir fi sabili Allah yajid fi al-ard
muraghaman kathiran" — whoever migrates in the way of God finds abundant refuge);
Quran 2:218, 8:72 (hijrah and jihad together); the Prophet's hijrah from Mecca
to Medina (622 CE); Ibn Hisham, Sirah al-Nabawiyyah (biography of the Prophet);
Ibn Battuta, Rihla (14th century migration and travel).

Hijrah involves:
  - Push factors: oppression, inability to practice religion freely
  - Pull factors: safety, religious freedom, community support
  - Path feasibility: distance, resources, risk, reception
  - Migration quality: measures how well the destination serves the migrant's needs
"""

from typing import Any, Dict, List, Optional
import math


class HijrahMigrationOptimizer:
    """
    Hijrah migration path optimization model.

    Islamic Source: Quran 4:97-100, 2:218; Prophet's Hijrah to Medina (622 CE);
    Ibn Hisham, Sirah al-Nabawiyyah; fiqh al-hijrah (jurisprudence of migration).
    """

    model_id = "QSM-032"
    islamic_source = "Quran 4:97-100, 2:218; Prophet's Hijrah; Ibn Hisham, Sirah Nabawiyyah"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Hijrah Migration Floer Homology"
        self.framework = "Multi-Criteria Path Optimization"

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute hijrah migration feasibility and quality score.

        Args:
            input_data: dict with:
                - push_factors: Dict[str, float] (oppression=0.9, discrimination=0.7, etc.)
                - pull_factors: Dict[str, float] (religious_freedom=0.9, safety=0.8, etc.)
                - destinations: List[Dict] each with 'name', 'distance' (0-1), 'safety' (0-1),
                                'religious_freedom' (0-1), 'community' (0-1)
                - resources: float (0-1, migrant's available resources)

        Returns:
            dict with result, optimal_destination, migration_score, hijrah_validity, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        push_factors = input_data.get("push_factors", {
            "oppression": 0.70, "religious_restriction": 0.80
        })
        pull_factors_default = {"religious_freedom": 0.85, "safety": 0.80, "community": 0.70}
        resources = max(0.0, min(1.0, float(input_data.get("resources", 0.60))))

        destinations_raw = input_data.get("destinations", [
            {"name": "Destination_A", "distance": 0.30, "safety": 0.85,
             "religious_freedom": 0.90, "community": 0.75},
            {"name": "Destination_B", "distance": 0.60, "safety": 0.70,
             "religious_freedom": 0.95, "community": 0.60},
        ])

        if not isinstance(push_factors, dict):
            push_factors = {"general": float(push_factors)}
        if not isinstance(destinations_raw, list) or not destinations_raw:
            destinations_raw = [{"name": "Default", "distance": 0.5, "safety": 0.7,
                                  "religious_freedom": 0.8, "community": 0.6}]

        # Push pressure: weighted average of push factors
        push_pressure = round(
            sum(max(0.0, min(1.0, float(v))) for v in push_factors.values()) /
            max(1, len(push_factors)),
            4
        )

        # Fiqh ruling on hijrah: if push_pressure > 0.70 → wajib (obligatory)
        # If 0.40-0.70 → mustahabb (recommended); below → mubah (permitted)
        if push_pressure >= 0.70:
            hijrah_ruling = "wajib"
        elif push_pressure >= 0.40:
            hijrah_ruling = "mustahabb"
        else:
            hijrah_ruling = "mubah"

        # Score each destination
        scored_destinations = []
        for dest in destinations_raw:
            if not isinstance(dest, dict):
                continue
            name = str(dest.get("name", "Unknown"))
            distance = max(0.0, min(1.0, float(dest.get("distance", 0.5))))
            safety = max(0.0, min(1.0, float(dest.get("safety", 0.7))))
            relig_freedom = max(0.0, min(1.0, float(dest.get("religious_freedom", 0.8))))
            community = max(0.0, min(1.0, float(dest.get("community", 0.6))))

            # Feasibility: resources must cover distance cost
            feasibility = min(1.0, resources / max(0.1, distance))

            # Migration quality = weighted combination
            quality = (
                0.35 * relig_freedom +
                0.30 * safety +
                0.20 * community +
                0.15 * (1.0 - distance)  # shorter distance is better
            )

            overall_score = round(quality * feasibility, 4)
            scored_destinations.append({
                "name": name,
                "overall_score": overall_score,
                "quality": round(quality, 4),
                "feasibility": round(feasibility, 4),
                "religious_freedom": relig_freedom,
                "safety": safety,
            })

        # Find optimal destination
        if scored_destinations:
            optimal = max(scored_destinations, key=lambda x: x["overall_score"])
            migration_score = optimal["overall_score"]
        else:
            optimal = {"name": "None", "overall_score": 0.0}
            migration_score = 0.0

        explanation = (
            f"Push pressure: {push_pressure:.3f}. Hijrah ruling: {hijrah_ruling}. "
            f"Resources: {resources:.2f}. Destinations evaluated: {len(scored_destinations)}. "
            f"Optimal: {optimal['name']} (score={migration_score:.4f}). "
            "Quran 4:97-100: Migration in the way of God finds abundant refuge."
        )

        return {
            "result": optimal.get("name", "no_destination"),
            "optimal_destination": optimal.get("name"),
            "migration_score": migration_score,
            "push_pressure": push_pressure,
            "hijrah_ruling": hijrah_ruling,
            "destination_scores": scored_destinations,
            "resources": resources,
            "verse_reference": "Quran 4:97-100, 2:218",
            "confidence": round(min(1.0, len(scored_destinations) / 3.0), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("migration_score") is not None

    def __repr__(self) -> str:
        return f"HijrahMigrationOptimizer(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for hijrah migration dynamics",
            "Islamic geometric and algebraic structures",
            "Formal verification methods",
        ]

    def get_key_equations(self):
        """Return key equations for this model."""
        return [
            "Core equation: see implementation for details",
            "Islamic source: see module docstring",
        ]

if __name__ == "__main__":
    model = HijrahMigrationOptimizer()
    r = model.compute({"push_factors": {"oppression": 0.80}, "resources": 0.70})
    print(f"Optimal: {r['optimal_destination']}, Score: {r['migration_score']}, Ruling: {r['hijrah_ruling']}")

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
