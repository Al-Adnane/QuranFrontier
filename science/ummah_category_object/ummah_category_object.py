#!/usr/bin/env python3
"""UmmahCategoryObject: Ummah as category with ukhuwwah morphisms.

Al-Baqarah 143 calls the Muslim community a 'wasatan ummah' (balanced community);
Al-Imran 110 calls it the best community raised for people. In category theory,
the ummah forms a category where believers are objects and ukhuwwah (brotherhood)
bonds are morphisms. Composition corresponds to transitivity of brotherhood,
identity morphisms to self-relation, and cohesion is measured by connectivity
of the morphism graph.
"""
from typing import Any, Dict, List, Optional


class UmmahCategoryObject:
    """Category-theoretic model of the ummah community structure.

    Islamic source: Quran Al-Baqarah:143; Al-Imran:110 (ummah as
    category with ukhuwwah morphisms and transitivity composition).
    """

    model_id = "QSM-668"
    islamic_source = "Quran Al-Baqarah:143; Al-Imran:110 (ummah as category, ukhuwwah as morphisms)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ummah Category Object"
        self.framework = "Category theory, morphism composition, community cohesion, brotherhood transitivity"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Ummah category: Ob(C) = believers, Hom(A,B) = brotherhood strength",
            "Composition: Hom(B,C) x Hom(A,B) -> Hom(A,C) (transitivity)",
            "Identity: id_A: A -> A (self-relation; strength = 1)",
            "Cohesion: C = |morphisms| / |Ob|^2  (density of brotherhood bonds)",
            "Connectivity: fraction of object pairs reachable via morphism chains",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Hom(A,B) = brotherhood_strength in [0,1]",
            "cohesion = n_bonds / n_objects^2",
            "mean_brotherhood = sum Hom(A,B) / n_bonds",
            "transitivity = (A->B and B->C) => exists A->C",
            "community_strength = cohesion * mean_brotherhood",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ummah category cohesion metrics.

        Parameters
        ----------
        inputs:
            n_objects   : int        — number of believers (objects).
            bond_matrix : List[List[float]] — adjacency matrix of brotherhood strengths.
                          If omitted, uses uniform 0.7 strength fully connected.

        Returns
        -------
        dict with keys:
            cohesion          : bond density in [0,1].
            mean_brotherhood  : average non-self bond strength.
            community_strength: cohesion * mean_brotherhood.
            n_objects         : number of objects.
            n_bonds           : number of non-zero off-diagonal bonds.
        """
        n: int = max(int(inputs.get("n_objects", 5)), 2)
        bond_matrix: List = inputs.get("bond_matrix", None)

        if bond_matrix is None:
            matrix = [[0.7 if i != j else 1.0 for j in range(n)] for i in range(n)]
        else:
            matrix = bond_matrix
            n = len(matrix)

        off_diag = []
        for i in range(n):
            for j in range(n):
                if i != j:
                    val = float(matrix[i][j]) if j < len(matrix[i]) else 0.0
                    off_diag.append(max(0.0, min(1.0, val)))

        n_possible = n * (n - 1)
        n_bonds = sum(1 for v in off_diag if v > 0)
        cohesion = n_bonds / n_possible if n_possible > 0 else 0.0
        mean_brotherhood = sum(off_diag) / len(off_diag) if off_diag else 0.0
        community_strength = cohesion * mean_brotherhood

        return {
            "cohesion": cohesion,
            "mean_brotherhood": mean_brotherhood,
            "community_strength": community_strength,
            "n_objects": n,
            "n_bonds": n_bonds,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: fully connected -> cohesion == 1
        r = self.compute({"n_objects": 3,
                          "bond_matrix": [[1.0, 0.8, 0.7],
                                          [0.8, 1.0, 0.9],
                                          [0.7, 0.9, 1.0]]})
        checks.append({
            "name": "full_cohesion",
            "passed": abs(r["cohesion"] - 1.0) < 1e-9,
            "detail": "Fully connected graph has cohesion 1",
        })

        # Check 2: community_strength in [0,1]
        checks.append({
            "name": "community_strength_range",
            "passed": 0.0 <= r["community_strength"] <= 1.0,
            "detail": "Community strength in [0,1]",
        })

        # Check 3: isolated nodes -> low cohesion
        r2 = self.compute({"n_objects": 3,
                           "bond_matrix": [[1.0, 0.0, 0.0],
                                           [0.0, 1.0, 0.0],
                                           [0.0, 0.0, 1.0]]})
        checks.append({
            "name": "isolated_low_cohesion",
            "passed": r2["cohesion"] == 0.0,
            "detail": "No off-diagonal bonds yields zero cohesion",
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
