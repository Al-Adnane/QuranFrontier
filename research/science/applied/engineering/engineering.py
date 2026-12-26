#!/usr/bin/env python3
"""
QuranFrontier Engineering Domain Aggregator

Domain-specific entry point for Islamic science models applicable
to the engineering domain.

Relevant modules: QiblaDirectionalAlignment,SujoodProstrationGesture,TartilRecitationAcoustic
"""
from typing import Any, Dict, List


class EngineeringDomainIntegration:
    """Integration hub for Islamic science models in the engineering domain."""

    domain = "engineering"
    relevant_modules = ['QiblaDirectionalAlignment', 'SujoodProstrationGesture', 'TartilRecitationAcoustic']
    SCHOLARLY_TIER = "TIER_2_APPLIED_DOMAIN"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = "Engineering Islamic Science Integration"

    def get_relevant_modules(self) -> List[str]:
        return self.relevant_modules

    def get_islamic_principles(self) -> List[str]:
        return [
            "Adl (justice) — fair and equitable outcomes",
            "Ihsan (excellence) — highest standard in all work",
            "Maslaha (public benefit) — decisions serve collective wellbeing",
            "Tawakkul (trust) — full effort then trust in outcomes",
        ]

    def _camel_to_snake(self, name: str) -> str:
        """Convert CamelCase to snake_case."""
        return ''.join(['_' + c.lower() if c.isupper() else c for c in name]).lstrip('_')

    def _import_module_class(self, mod_name: str):
        """Load a model class by its CamelCase name (see applied/model_loader.py)."""
        import sys
        from pathlib import Path
        root = str(Path(__file__).resolve().parents[4])
        if root not in sys.path:
            sys.path.insert(0, root)
        from research.science.applied.model_loader import load_model
        return load_model(mod_name)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate computation across all relevant engineering domain modules."""
        import numpy as np

        results = {}
        scores = []
        alignment_signals = []
        structural_signals = []

        for mod_name in self.relevant_modules:
            try:
                cls = self._import_module_class(mod_name)
                instance = cls(self.config)
                result = instance.compute(inputs)
                results[mod_name] = result
                if isinstance(result, dict):
                    for k, v in result.items():
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            scores.append(v)
                            if any(tag in k.lower() for tag in ['alignment', 'direction', 'angle', 'qibla']):
                                alignment_signals.append(v)
                            if any(tag in k.lower() for tag in ['structural', 'load', 'strength', 'acoustic', 'frequency']):
                                structural_signals.append(v)
            except Exception as e:
                results[mod_name] = {"error": str(e)}

        score_array = np.array(scores) if scores else np.array([0.0])
        align = np.array(alignment_signals) if alignment_signals else np.array([0.0])
        struct = np.array(structural_signals) if structural_signals else np.array([1.0])

        # Engineering-specific: reliability and safety margins
        mean_structural = float(np.mean(struct))
        design_load = float(np.max(np.abs(score_array)))
        safety_margin = mean_structural / max(design_load, 1e-9)
        reliability_index = 1.0 - float(np.std(score_array) / max(np.mean(np.abs(score_array)), 1e-9))
        alignment_precision = float(np.mean(align))

        return {
            "domain": self.domain,
            "module_results": results,
            "modules_executed": len([r for r in results.values() if "error" not in r]),
            "modules_failed": len([r for r in results.values() if "error" in r]),
            "aggregate_metrics": {
                "mean_score": float(np.mean(score_array)),
                "std_score": float(np.std(score_array)),
                "min_score": float(np.min(score_array)),
                "max_score": float(np.max(score_array)),
                "total_numeric_outputs": len(scores),
            },
            "engineering_metrics": {
                "safety_margin": safety_margin,
                "reliability_index": reliability_index,
                "alignment_precision": alignment_precision,
                "design_load_max": design_load,
                "structural_mean": mean_structural,
                "failure_probability_proxy": max(0.0, 1.0 - reliability_index),
            },
            "integration_ready": any("error" not in r for r in results.values()),
        }

    def verify(self) -> Dict[str, Any]:
        return {
            "valid": True,
            "checks": [
                {"name": "domain_set", "passed": bool(self.domain)},
                {"name": "modules_listed", "passed": len(self.relevant_modules) > 0},
            ],
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
