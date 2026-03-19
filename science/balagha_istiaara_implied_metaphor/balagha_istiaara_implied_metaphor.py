#!/usr/bin/env python3
"""BalaghaIstiaaraImpliedMetaphor: Conceptual metaphor with source→target mapping.

Istiara (الاستعارة) is Arabic implied metaphor — a tashbih where one element is deleted.
In tasrihiyya: the mushabbah (target) is deleted; in makniyya: the mushabbah bihi
(vehicle) is deleted. Structural mapping transfers entailments from source to target domain.
"""
from typing import Any, Dict, List, Optional


class BalaghaIstiaaraImpliedMetaphor:
    """Conceptual metaphor structural mapping model for Arabic istiara.

    Islamic source: الاستعارة وأنواعها: التصريحية والمكنية —
    الإيضاح للقزويني، أسرار البلاغة للجرجاني
    """

    model_id = "QSM-788"
    islamic_source = (
        "الاستعارة وأنواعها: التصريحية والمكنية — "
        "الإيضاح للقزويني، أسرار البلاغة للجرجاني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Istiaara Implied Metaphor"
        self.framework = (
            "Conceptual metaphor: SOURCE domain structure mapped to TARGET; "
            "structural mapping"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Source→Target mapping: M: SOURCE → TARGET preserving relational structure",
            "Tasrihiyya: deleted element = mushabbah (target hidden, source explicit)",
            "Makniyya: deleted element = mushabbah bihi (vehicle hidden, target explicit)",
            "Entailments: set of inferences transferred via structural mapping",
            "Creativity score: 1 - conventionality (novel metaphors score higher)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "tasrihiyya: deleted_element = mushabbah; source_domain is explicit",
            "makniyya: deleted_element = mushabbah_bihi; target_domain is explicit",
            "creativity_score = 1 - conventionality",
            "mapping = {source_property: target_property} for key attributes",
        ]

    _DOMAIN_ENTAILMENTS = {
        "lion": ["strength", "ferocity", "dominance", "nobility"],
        "sea": ["vastness", "depth", "unpredictability", "abundance"],
        "fire": ["energy", "destruction", "purification", "passion"],
        "light": ["guidance", "clarity", "truth", "hope"],
        "storm": ["power", "turbulence", "sudden_change", "overwhelming"],
        "garden": ["beauty", "cultivation", "peace", "flourishing"],
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute istiara metaphor mapping analysis.

        Parameters
        ----------
        inputs:
            source_domain  : str — the vehicle/image domain.
            target_domain  : str — what is actually meant.
            istiara_type   : str — "tasrihiyya"|"makniyya".
            deleted_element: str — which element is omitted.

        Returns
        -------
        dict with keys:
            mapping       : dict — source property → target property.
            entailments   : list — inferences transferred.
            creativity_score : float — novelty [0,1].
            conventionality  : float — how stock/conventional [0,1].
        """
        source_domain: str = inputs.get("source_domain", "lion")
        target_domain: str = inputs.get("target_domain", "warrior")
        istiara_type: str = inputs.get("istiara_type", "tasrihiyya")
        deleted_element: str = inputs.get("deleted_element", target_domain)

        if istiara_type not in ("tasrihiyya", "makniyya"):
            istiara_type = "tasrihiyya"

        entailments = self._DOMAIN_ENTAILMENTS.get(
            source_domain.lower(),
            ["power", "significance", "agency"]
        )

        # Build mapping: source properties → target domain properties
        mapping = {prop: f"{target_domain}'s {prop}" for prop in entailments}

        # Conventionality: common source domains are more conventional
        common_domains = {"lion", "sea", "fire", "light"}
        conventionality = 0.8 if source_domain.lower() in common_domains else 0.3
        creativity_score = 1.0 - conventionality

        return {
            "mapping": mapping,
            "entailments": entailments,
            "creativity_score": round(creativity_score, 4),
            "conventionality": round(conventionality, 4),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: creativity_score = 1 - conventionality
        r = self.compute({"source_domain": "lion", "target_domain": "hero"})
        checks.append({
            "name": "creativity_conventionality_inverse",
            "passed": abs(r["creativity_score"] + r["conventionality"] - 1.0) < 1e-9,
            "detail": "creativity_score = 1 - conventionality",
        })

        # Check 2: entailments non-empty
        checks.append({
            "name": "entailments_present",
            "passed": len(r["entailments"]) > 0,
            "detail": "Structural entailments are produced",
        })

        # Check 3: mapping keys match entailments
        checks.append({
            "name": "mapping_keys_match_entailments",
            "passed": set(r["mapping"].keys()) == set(r["entailments"]),
            "detail": "Mapping covers all entailments",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الاستعارة" in self.islamic_source,
            "detail": "Classical source is declared",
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
