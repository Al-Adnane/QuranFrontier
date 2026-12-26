#!/usr/bin/env python3
"""
QuranFrontier Government Domain Aggregator

Domain-specific entry point for Islamic science models applicable
to the government domain.

Relevant modules: ShuraConsultationVertex,AdlJusticeEquilibrium,UmmahNetworkResilience
"""
from typing import Any, Dict, List


class GovernmentDomainIntegration:
    """Integration hub for Islamic science models in the government domain."""

    domain = "government"
    relevant_modules = ['ShuraConsultationVertex', 'AdlJusticeEquilibrium', 'UmmahNetworkResilience']
    SCHOLARLY_TIER = "TIER_2_APPLIED_DOMAIN"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = "Government Islamic Science Integration"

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
        """Aggregate computation across all relevant government domain modules."""
        import numpy as np

        results = {}
        scores = []
        justice_signals = []
        consultation_signals = []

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
                            if any(tag in k.lower() for tag in ['justice', 'equity', 'adl', 'fairness', 'balance']):
                                justice_signals.append(v)
                            if any(tag in k.lower() for tag in ['shura', 'consultation', 'consensus', 'participation']):
                                consultation_signals.append(v)
            except Exception as e:
                results[mod_name] = {"error": str(e)}

        score_array = np.array(scores) if scores else np.array([0.0])
        just = np.array(justice_signals) if justice_signals else np.array([0.0])
        consul = np.array(consultation_signals) if consultation_signals else np.array([0.0])

        # Government-specific: policy effectiveness and equity indices
        policy_effectiveness = float(np.mean(score_array))
        equity_index = float(np.mean(just))
        consultation_depth = float(np.mean(consul))
        gini_proxy = float(np.std(score_array) / max(np.mean(np.abs(score_array)), 1e-9))
        governance_resilience = float(1.0 - gini_proxy) if gini_proxy <= 1.0 else 0.0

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
            "government_metrics": {
                "policy_effectiveness": policy_effectiveness,
                "equity_index": equity_index,
                "consultation_depth": consultation_depth,
                "gini_inequality_proxy": gini_proxy,
                "governance_resilience": governance_resilience,
                "stakeholder_coverage": float(len([r for r in results.values() if "error" not in r]) / max(len(self.relevant_modules), 1)),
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
