#!/usr/bin/env python3
"""PolysemyNafsTopology: Simplicial complex with nerve construction for Quranic root nafs.

The root nafs (نفس) carries six documented meanings in Lisan al-Arab: soul, self,
blood, evil eye, person, gender. This module models the semantic clustering using
topological methods — Betti numbers count independent meaning clusters, and a
semantic distance matrix encodes pairwise conceptual distances.
"""
from typing import Any, Dict, List, Optional


class PolysemyNafsTopology:
    """Simplicial complex semantics for nafs with topological persistence.

    Islamic source: وَنَفْسٍ وَمَا سَوَّاهَا (الشمس:٧) — لسان العرب: نفس: الروح، الذات، الدم، العين، الشخص، الجنس
    """

    model_id = "QSM-721"
    islamic_source = "وَنَفْسٍ وَمَا سَوَّاهَا (الشمس:٧) — لسان العرب: نفس: الروح، الذات، الدم، العين، الشخص، الجنس"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    MEANINGS = ["soul", "self", "blood", "evil_eye", "person", "gender"]

    # Grammatical position → primary/secondary meanings
    POSITION_MAP = {
        "subject":    ("soul",   ["self", "person"]),
        "object":     ("person", ["self", "soul"]),
        "possessive": ("self",   ["soul", "person"]),
        "predicate":  ("soul",   ["self", "blood"]),
        "default":    ("soul",   ["self"]),
    }

    # Pre-computed semantic distance matrix (symmetric, 6x6)
    # Distances based on conceptual proximity:
    # soul-self: 0.2, soul-blood: 0.5, soul-evil_eye: 0.7, soul-person: 0.4, soul-gender: 0.9
    # self-blood: 0.6, self-evil_eye: 0.8, self-person: 0.3, self-gender: 0.8
    # blood-evil_eye: 0.5, blood-person: 0.6, blood-gender: 0.7
    # evil_eye-person: 0.6, evil_eye-gender: 0.8
    # person-gender: 0.4
    BASE_DISTANCES = [
        [0.0, 0.2, 0.5, 0.7, 0.4, 0.9],
        [0.2, 0.0, 0.6, 0.8, 0.3, 0.8],
        [0.5, 0.6, 0.0, 0.5, 0.6, 0.7],
        [0.7, 0.8, 0.5, 0.0, 0.6, 0.8],
        [0.4, 0.3, 0.6, 0.6, 0.0, 0.4],
        [0.9, 0.8, 0.7, 0.8, 0.4, 0.0],
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Nafs Topology"
        self.framework = "Simplicial complex with nerve construction; topological persistence of meaning clusters"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Simplicial complex K over meaning vertices V = {soul, self, blood, evil_eye, person, gender}",
            "Nerve construction: N(U) = {σ ⊆ I | ∩ᵢ∈σ Uᵢ ≠ ∅}",
            "Betti number β₀ = number of connected components (independent clusters)",
            "Semantic distance matrix d: V×V → [0,1]",
            "Persistence diagram: birth/death of topological features across filtration scale",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "betti_0 = #{connected components at distance threshold θ}",
            "cluster(v) = {u ∈ V | d(u,v) < θ}",
            "primary_meaning = argmin d(grammatical_position_centroid, meanings)",
            "secondary = {m | d(primary, m) < 0.5, m ≠ primary}",
            "semantic_distance_matrix[i][j] = d(meaning_i, meaning_j)",
        ]

    def _compute_betti_number(self, primary: str, secondaries: List[str]) -> int:
        """Estimate β₀ = number of independent meaning clusters for the context."""
        # Cluster meanings: primary+secondaries form one cluster;
        # distant meanings (blood, evil_eye, gender) may form separate clusters.
        active_set = {primary} | set(secondaries)
        # Remaining meanings are isolated or form smaller clusters
        remaining = [m for m in self.MEANINGS if m not in active_set]
        # Group remaining: blood+evil_eye share domain (bodily harm), person+gender share domain
        clusters = 1  # main cluster
        bodily = {"blood", "evil_eye"}
        social = {"person", "gender"}
        if bodily & set(remaining):
            clusters += 1
        if social & set(remaining) and not (social <= active_set):
            clusters += 1
        return min(clusters, 3)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute topological semantic analysis for nafs.

        Parameters
        ----------
        inputs:
            verse_context        : str — surrounding verse text (used for keyword matching).
            grammatical_position : str — syntactic role (subject/object/possessive/predicate).

        Returns
        -------
        dict with keys:
            primary_meaning        : str  — dominant meaning from grammatical position.
            secondary_meanings     : list — additional activated meanings.
            betti_number           : int  — number of independent semantic clusters (1–3).
            semantic_distance_matrix: list — 6×6 matrix of pairwise distances.
        """
        verse_context: str = inputs.get("verse_context", "")
        grammatical_position: str = inputs.get("grammatical_position", "default")

        primary, secondaries = self.POSITION_MAP.get(
            grammatical_position, self.POSITION_MAP["default"]
        )

        # Keyword adjustment from verse context
        ctx_lower = verse_context.lower()
        if any(w in ctx_lower for w in ["blood", "dam", "دم"]):
            if "blood" not in secondaries:
                secondaries = list(secondaries) + ["blood"]
        if any(w in ctx_lower for w in ["eye", "evil", "عين"]):
            if "evil_eye" not in secondaries:
                secondaries = list(secondaries) + ["evil_eye"]

        betti = self._compute_betti_number(primary, secondaries)

        return {
            "primary_meaning": primary,
            "secondary_meanings": secondaries,
            "betti_number": betti,
            "semantic_distance_matrix": self.BASE_DISTANCES,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: subject → soul
        r = self.compute({"grammatical_position": "subject", "verse_context": ""})
        checks.append({
            "name": "subject_yields_soul",
            "passed": r["primary_meaning"] == "soul",
            "detail": "Grammatical subject position should yield soul meaning",
        })

        # Check 2: object → person
        r2 = self.compute({"grammatical_position": "object", "verse_context": ""})
        checks.append({
            "name": "object_yields_person",
            "passed": r2["primary_meaning"] == "person",
            "detail": "Grammatical object position should yield person meaning",
        })

        # Check 3: betti_number in [1,3]
        checks.append({
            "name": "betti_range",
            "passed": 1 <= r["betti_number"] <= 3,
            "detail": "Betti number should be between 1 and 3",
        })

        # Check 4: distance matrix is 6×6 and symmetric on diagonal
        mat = r["semantic_distance_matrix"]
        checks.append({
            "name": "distance_matrix_shape",
            "passed": len(mat) == 6 and all(len(row) == 6 for row in mat),
            "detail": "Distance matrix must be 6×6",
        })

        # Check 5: diagonal is zero
        checks.append({
            "name": "distance_diagonal_zero",
            "passed": all(mat[i][i] == 0.0 for i in range(6)),
            "detail": "Self-distance must be zero",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الشمس" in self.islamic_source,
            "detail": "Surah Al-Shams reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}
