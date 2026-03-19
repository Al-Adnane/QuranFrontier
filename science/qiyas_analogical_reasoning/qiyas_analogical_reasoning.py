#!/usr/bin/env python3
"""Qiyas Analogical Reasoning (QSM-113)
Islamic Source: Classical usul al-fiqh — asl, far', hukm, illah; Quran 4:59 (refer disputes to Allah and Messenger)
Math Framework: Dependent type theory, formal analogy, Jaccard similarity, structural mapping
"""
from typing import Any, Dict, List, Optional
import math


class QiyasAnalogicalReasoning:
    model_id = "QSM-113"
    islamic_source = (
        "Classical usul al-fiqh: asl (original case), far' (new case), hukm (ruling), illah (ratio legis); "
        "Quran 4:59 (refer disputes to Allah and Messenger); Ibn Qudama, Rawdat al-Nazir"
    )
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Qiyas Analogical Reasoning"
        self.framework = "Dependent type theory, formal analogy, structural similarity mapping"
        # P(illah relevant) prior — can be domain-tuned
        self.p_illah_prior = self.config.get("p_illah_prior", 0.75)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Jaccard similarity: S(A,B) = |A ∩ B| / |A ∪ B|  [feature set overlap]",
            "Illah transfer confidence: C = S(asl, far') × P(illah_relevant)",
            "Analogical strength: Q = C × illah_match_score",
            "Feature intersection: A ∩ B = {f | f ∈ A and f ∈ B}",
            "Feature union: A ∪ B = {f | f ∈ A or f ∈ B}",
            "Type-theoretic analogy: Γ ⊢ asl : Case → Γ, illah_shared ⊢ far' : Case",
            "Qiyas strength ∈ [0,1]: 1 = identical illah, 0 = no overlap",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "S(asl, far') = |features_asl ∩ features_far'| / |features_asl ∪ features_far'|  [Jaccard]",
            "C = S × P(illah_relevant)  [illah transfer confidence]",
            "Q_strength = C × illah_match  [qiyas analogical strength]",
            "illah_match ∈ {0.0, 0.5, 1.0}: exact / partial / no illah match",
            "derived_ruling: transfer hukm from asl to far' when Q_strength >= threshold",
            "Confidence interval: CI = [Q - 1.96*σ, Q + 1.96*σ]  (σ from feature uncertainty)",
        ]

    def _jaccard_similarity(self, features_a: List[str], features_b: List[str]) -> float:
        """Jaccard similarity between two feature sets."""
        set_a = set(str(f).lower().strip() for f in features_a)
        set_b = set(str(f).lower().strip() for f in features_b)
        if not set_a and not set_b:
            return 1.0
        intersection = set_a & set_b
        union = set_a | set_b
        return len(intersection) / len(union)

    def _illah_match_score(self, illah: str, far_features: List[str]) -> float:
        """Check if the illah (ratio legis) is present in the new case's features."""
        illah_lower = str(illah).lower().strip()
        far_lower = [str(f).lower().strip() for f in far_features]

        # Exact match
        if illah_lower in far_lower:
            return 1.0
        # Partial match: any feature contains illah keyword
        for feat in far_lower:
            if illah_lower in feat or feat in illah_lower:
                return 0.75
        # Word-level overlap
        illah_words = set(illah_lower.split())
        far_words = set(w for feat in far_lower for w in feat.split())
        overlap = illah_words & far_words
        if overlap:
            return len(overlap) / max(len(illah_words), 1) * 0.5
        return 0.0

    def _derive_ruling(self, base_ruling: str, confidence: float, threshold: float = 0.4) -> str:
        """Derive ruling for the new case based on confidence."""
        if confidence >= threshold:
            return f"{base_ruling} [transferred by qiyas, confidence={confidence:.2f}]"
        return f"Ruling unclear — insufficient illah match (confidence={confidence:.2f})"

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute qiyas analogical reasoning.

        inputs:
            asl: dict {'case': str, 'ruling': str, 'illah': str, 'features': list}
            far_case: dict {'case': str, 'features': list}

        returns:
            illah_match, analogical_confidence, derived_ruling, qiyas_strength
        """
        asl = inputs.get("asl", {
            "case": "khamr (wine)",
            "ruling": "haram (forbidden)",
            "illah": "intoxicating",
            "features": ["liquid", "intoxicating", "fermented", "alters_mind"],
        })
        far_case = inputs.get("far_case", {
            "case": "nabidh (date wine)",
            "features": ["liquid", "intoxicating", "fermented", "sweet"],
        })

        asl_features = asl.get("features", [])
        far_features = far_case.get("features", [])
        illah = asl.get("illah", "")
        base_ruling = asl.get("ruling", "unknown")

        jaccard = self._jaccard_similarity(asl_features, far_features)
        illah_match = self._illah_match_score(illah, far_features)
        analogical_confidence = jaccard * self.p_illah_prior
        qiyas_strength = analogical_confidence * illah_match
        derived_ruling = self._derive_ruling(base_ruling, qiyas_strength)

        # Feature intersection and union for transparency
        set_a = set(str(f).lower().strip() for f in asl_features)
        set_b = set(str(f).lower().strip() for f in far_features)
        shared_features = list(set_a & set_b)
        all_features = list(set_a | set_b)

        return {
            "illah_match": round(illah_match, 6),
            "analogical_confidence": round(analogical_confidence, 6),
            "derived_ruling": derived_ruling,
            "qiyas_strength": round(qiyas_strength, 6),
            "jaccard_similarity": round(jaccard, 6),
            "shared_features": shared_features,
            "total_features_union": len(all_features),
            "asl_case": asl.get("case", ""),
            "far_case": far_case.get("case", ""),
        }

    def verify(self) -> Dict:
        """Verify mathematical properties of analogical reasoning."""
        checks = []

        # Identical feature sets → Jaccard = 1
        j_identical = self._jaccard_similarity(["a", "b", "c"], ["a", "b", "c"])
        checks.append(f"Identical features → Jaccard=1.0: {j_identical:.4f} → {abs(j_identical - 1.0) < 1e-9}")

        # Disjoint feature sets → Jaccard = 0
        j_disjoint = self._jaccard_similarity(["a", "b"], ["c", "d"])
        checks.append(f"Disjoint features → Jaccard=0.0: {j_disjoint:.4f} → {abs(j_disjoint) < 1e-9}")

        # Jaccard in [0,1]
        j_partial = self._jaccard_similarity(["a", "b", "c"], ["b", "c", "d"])
        checks.append(f"Partial overlap Jaccard ∈ [0,1]: {j_partial:.4f} → {0.0 <= j_partial <= 1.0}")

        # Exact illah match → score = 1.0
        illah_exact = self._illah_match_score("intoxicating", ["liquid", "intoxicating", "sweet"])
        checks.append(f"Exact illah match = 1.0: {illah_exact:.4f} → {illah_exact == 1.0}")

        # No illah match → score = 0.0
        illah_none = self._illah_match_score("intoxicating", ["solid", "nutritious", "halal"])
        checks.append(f"No illah match = 0.0: {illah_none:.4f} → {illah_none == 0.0}")

        # compute() returns all required keys
        result = self.compute({})
        required_keys = ["illah_match", "analogical_confidence", "derived_ruling", "qiyas_strength"]
        all_keys = all(k in result for k in required_keys)
        checks.append(f"All output keys present → {all_keys}")

        # Qiyas strength in [0,1]
        qs = result["qiyas_strength"]
        checks.append(f"Qiyas strength ∈ [0,1]: {qs:.4f} → {0.0 <= qs <= 1.0}")

        valid = (
            abs(j_identical - 1.0) < 1e-9
            and abs(j_disjoint) < 1e-9
            and 0.0 <= j_partial <= 1.0
            and illah_exact == 1.0
            and illah_none == 0.0
            and all_keys
            and 0.0 <= qs <= 1.0
        )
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
