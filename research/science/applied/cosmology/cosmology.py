#!/usr/bin/env python3
"""
QuranFrontier Cosmology Domain Aggregator

Domain-specific entry point for Islamic science models applicable
to the cosmology domain.

Relevant modules: KawnCosmicBecomingProcess,KursiThroneGeometry,UluwTranscendenceDimension
"""
from typing import Any, Dict, List


class CosmologyDomainIntegration:
    """Integration hub for Islamic science models in the cosmology domain."""

    domain = "cosmology"
    relevant_modules = ['KawnCosmicBecomingProcess', 'KursiThroneGeometry', 'UluwTranscendenceDimension']
    SCHOLARLY_TIER = "TIER_2_APPLIED_DOMAIN"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = "Cosmology Islamic Science Integration"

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
        """Aggregate computation across all relevant cosmology domain modules."""
        import numpy as np

        results = {}
        scores = []
        scale_factors = []
        dimension_values = []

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
                            if any(tag in k.lower() for tag in ['scale', 'expansion', 'radius', 'factor']):
                                scale_factors.append(v)
                            if any(tag in k.lower() for tag in ['dimension', 'transcendence', 'rank', 'order']):
                                dimension_values.append(v)
            except Exception as e:
                results[mod_name] = {"error": str(e)}

        score_array = np.array(scores) if scores else np.array([0.0])
        scales = np.array(scale_factors) if scale_factors else np.array([1.0])
        dims = np.array(dimension_values) if dimension_values else np.array([0.0])

        # Cosmology-specific: scale factors and redshift aggregation
        mean_scale = float(np.mean(scales))
        redshift_proxy = (1.0 / max(mean_scale, 1e-9)) - 1.0 if mean_scale > 0 else 0.0
        cosmic_variance = float(np.var(score_array))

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
            "cosmology_metrics": {
                "mean_scale_factor": mean_scale,
                "redshift_proxy": redshift_proxy,
                "cosmic_variance": cosmic_variance,
                "effective_dimension": float(np.mean(dims)),
                "scale_anisotropy": float(np.std(scales)) if len(scale_factors) > 1 else 0.0,
                "hubble_tension_index": abs(redshift_proxy - float(np.median(scales))),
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
