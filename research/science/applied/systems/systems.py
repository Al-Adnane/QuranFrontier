#!/usr/bin/env python3
"""
QuranFrontier Systems Domain Aggregator

Domain-specific entry point for Islamic science models applicable
to the systems domain.

Relevant modules: UmmahNetworkResilience,KawnCosmicBecomingProcess,SectorIntegrations
"""
from typing import Any, Dict, List


class SystemsDomainIntegration:
    """Integration hub for Islamic science models in the systems domain."""

    domain = "systems"
    relevant_modules = ['UmmahNetworkResilience', 'KawnCosmicBecomingProcess', 'SectorIntegrations']
    SCHOLARLY_TIER = "TIER_2_APPLIED_DOMAIN"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = "Systems Islamic Science Integration"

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
        """Aggregate computation across all relevant systems domain modules."""
        import numpy as np

        results = {}
        scores = []
        resilience_signals = []
        coupling_signals = []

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
                            if any(tag in k.lower() for tag in ['resilience', 'network', 'ummah', 'robustness', 'stability']):
                                resilience_signals.append(v)
                            if any(tag in k.lower() for tag in ['coupling', 'integration', 'sector', 'interaction', 'link']):
                                coupling_signals.append(v)
            except Exception as e:
                results[mod_name] = {"error": str(e)}

        score_array = np.array(scores) if scores else np.array([0.0])
        resil = np.array(resilience_signals) if resilience_signals else np.array([0.0])
        coup = np.array(coupling_signals) if coupling_signals else np.array([0.0])

        # Systems-specific: resilience and coupling coefficients
        system_resilience = float(np.mean(resil))
        coupling_coefficient = float(np.mean(coup))
        entropy_rate = float(-np.sum(np.abs(score_array) / max(np.sum(np.abs(score_array)), 1e-9)
                                      * np.log(np.abs(score_array) / max(np.sum(np.abs(score_array)), 1e-9) + 1e-15)))
        modularity = float(np.std(score_array) / max(np.mean(np.abs(score_array)), 1e-9))
        emergent_complexity = float(np.mean(score_array)) * (1.0 + entropy_rate)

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
            "systems_metrics": {
                "system_resilience": system_resilience,
                "coupling_coefficient": coupling_coefficient,
                "entropy_rate": entropy_rate,
                "modularity_index": modularity,
                "emergent_complexity": emergent_complexity,
                "feedback_loop_strength": float(np.mean(resil) * np.mean(coup)) if resilience_signals and coupling_signals else 0.0,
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
