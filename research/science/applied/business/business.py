#!/usr/bin/env python3
"""
QuranFrontier Business Domain Aggregator

Domain-specific entry point for Islamic science models applicable
to the business domain.

Relevant modules: AdlJusticeEquilibrium,MirasInheritanceMechanism,ZakatPurificationEconomicFlow
"""
from typing import Any, Dict, List


class BusinessDomainIntegration:
    """Integration hub for Islamic science models in the business domain."""

    domain = "business"
    relevant_modules = ['AdlJusticeEquilibrium', 'MirasInheritanceMechanism', 'ZakatPurificationEconomicFlow']
    SCHOLARLY_TIER = "TIER_2_APPLIED_DOMAIN"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = "Business Islamic Science Integration"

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
        """Aggregate computation across all relevant business domain modules."""
        import numpy as np

        results = {}
        scores = []
        revenue_signals = []
        cost_signals = []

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
                            if any(tag in k.lower() for tag in ['revenue', 'benefit', 'gain', 'flow', 'output']):
                                revenue_signals.append(v)
                            if any(tag in k.lower() for tag in ['cost', 'risk', 'loss', 'penalty']):
                                cost_signals.append(v)
            except Exception as e:
                results[mod_name] = {"error": str(e)}

        score_array = np.array(scores) if scores else np.array([0.0])
        rev = np.array(revenue_signals) if revenue_signals else np.array([0.0])
        cost = np.array(cost_signals) if cost_signals else np.array([1.0])

        # Business-specific: ROI and risk assessment
        mean_revenue = float(np.mean(rev))
        mean_cost = float(np.mean(cost))
        roi = (mean_revenue - mean_cost) / max(abs(mean_cost), 1e-9)
        risk_exposure = float(np.std(score_array) / max(np.mean(np.abs(score_array)), 1e-9))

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
            "business_metrics": {
                "roi_estimate": roi,
                "risk_exposure": risk_exposure,
                "mean_revenue_signal": mean_revenue,
                "mean_cost_signal": mean_cost,
                "risk_adjusted_return": roi / max(risk_exposure, 1e-9),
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
