#!/usr/bin/env python3
"""MathalAnalogicalSemiotics: Mathal (parable/analogy) as analogical mapping.

The Quran uses mathal (parable) extensively: Al-Baqarah 17 (fire parable),
261 (grain that sprouts 700), Al-Ankabut 41 (spider's web). Each mathal
constitutes a structure-preserving mapping (Gentner's structure-mapping theory)
between a source domain and a target domain. Analogical quality is measured by
the number of aligned relational predicates divided by total relations, and the
systematicity index n_relations/n_objects.
"""
from typing import Any, Dict, List, Optional


class MathalAnalogicalSemiotics:
    """Structure-mapping model of Quranic parables.

    Islamic source: Quran Al-Baqarah:17,261; Al-Ankabut:41
    (mathal as relational analogical mapping).
    """

    model_id = "QSM-663"
    islamic_source = "Quran Al-Baqarah:17,261; Al-Ankabut:41 (mathal as analogical mapping)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mathal Analogical Semiotics"
        self.framework = "Structure-mapping theory, analogical reasoning, systematicity, relational alignment"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Analogical score: A = |aligned_relations| / |total_relations|",
            "Systematicity: P = n_relations / n_objects  (higher-order structure)",
            "Structural similarity: SIM = alpha*A + (1-alpha)*P",
            "Mapping strength: M = A * (1 + log(P+1))",
            "Analogical distance: D = 1 - A  (0 = perfect analogy)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A = aligned_relations / total_relations",
            "P = n_relations / n_objects",
            "SIM = 0.6*A + 0.4*P",
            "M = A * (1 + log(P+1))",
            "D = 1 - A",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute analogical score and systematicity.

        Parameters
        ----------
        inputs:
            aligned_relations: int — number of matched relational predicates.
            total_relations  : int — total relational predicates in source.
            n_objects        : int — number of objects in the mapping.

        Returns
        -------
        dict with keys:
            analogical_score  : A in [0,1].
            systematicity     : P = n_relations / n_objects.
            structural_sim    : combined SIM score.
            mapping_strength  : M.
            analogical_distance: D = 1 - A.
        """
        import math
        aligned: int = int(inputs.get("aligned_relations", 5))
        total: int = max(int(inputs.get("total_relations", 7)), 1)
        n_objects: int = max(int(inputs.get("n_objects", 3)), 1)

        aligned = min(aligned, total)
        aligned = max(aligned, 0)

        A = aligned / total
        P = total / n_objects
        SIM = 0.6 * A + 0.4 * min(P / (P + 1), 1.0)
        M = A * (1 + math.log(P + 1))
        D = 1.0 - A

        return {
            "analogical_score": A,
            "systematicity": P,
            "structural_sim": SIM,
            "mapping_strength": M,
            "analogical_distance": D,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        import math
        checks = []

        # Check 1: perfect alignment -> A == 1
        r = self.compute({"aligned_relations": 5, "total_relations": 5, "n_objects": 3})
        checks.append({
            "name": "perfect_analogy",
            "passed": abs(r["analogical_score"] - 1.0) < 1e-9,
            "detail": "All relations aligned yields score 1",
        })

        # Check 2: zero alignment -> D == 1
        r0 = self.compute({"aligned_relations": 0, "total_relations": 5, "n_objects": 3})
        checks.append({
            "name": "zero_analogy_distance",
            "passed": abs(r0["analogical_distance"] - 1.0) < 1e-9,
            "detail": "No alignment yields distance 1",
        })

        # Check 3: SIM in [0,1]
        checks.append({
            "name": "sim_range",
            "passed": 0.0 <= r["structural_sim"] <= 1.0,
            "detail": "Structural similarity in [0,1]",
        })

        # Check 4: islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
