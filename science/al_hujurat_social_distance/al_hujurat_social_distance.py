#!/usr/bin/env python3
"""AlHujuratSocialDistance: Social network analysis inspired by Surah Al-Hujurat.

Surah Al-Hujurat (49:13) declares: 'O people, We created you from male and
female and made you peoples and tribes that you may know one another.' This
module models inter-tribal connectivity as a social network, computing
modularity (community structure), bridging scores, and the balance between
intra-community cohesion and inter-community connection.
"""
from typing import Any, Dict, List, Optional
import math


class AlHujuratSocialDistance:
    """Social network modularity and community analysis.

    Islamic source: Quran 49:11-13, 'O people, We created you from male and
    female and made you peoples and tribes that you may know one another'.
    """

    model_id = "QSM-349"
    islamic_source = "Quran 49:11-13 ('made you peoples and tribes that you may know one another')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Hujurat Social Distance"
        self.framework = "Social network analysis, modularity, community detection"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Modularity: Q = Σ(e_ii - a_i²)",
            "e_ii = fraction of edges within community i",
            "a_i = fraction of edge ends in community i",
            "Bridging score: inter-community edges / total edges",
            "Hujurat score: tanh(modularity * bridging_score + 1e-9)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Q = Σ[A_ij - k_i*k_j/(2m)] * δ(c_i,c_j) / 2m",
            "e_ii = (intra edges in tribe i) / (total edges)",
            "a_i = (degree sum of tribe i) / (2 * total edges)",
            "modularity = Σ_i (e_ii - a_i²)",
            "bridging_score = inter_edges / total_edges",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute social network modularity for tribal structure.

        Parameters
        ----------
        inputs:
            n_tribes          : int         — number of tribes/communities.
            inter_connections : List[float] — inter-tribe connection weights
                                (upper triangle: [0-1, 0-2, ..., (n-2)-(n-1)]).
            intra_density     : float       — fraction of possible intra-tribe
                                edges that exist (same for all tribes).

        Returns
        -------
        dict with keys: modularity, n_communities, bridging_score, hujurat_score.
        """
        n_tribes: int = int(inputs.get("n_tribes", 3))
        inter_conn: List[float] = inputs.get("inter_connections", [])
        intra_density: float = float(inputs.get("intra_density", 0.8))

        n_tribes = max(1, n_tribes)
        intra_density = max(0.0, min(1.0, intra_density))

        # Tribe sizes (assume equal)
        tribe_size = 10
        n_nodes = n_tribes * tribe_size

        # Intra-tribe edges per tribe
        max_intra = tribe_size * (tribe_size - 1) / 2
        intra_edges_per_tribe = intra_density * max_intra

        # Inter-tribe edges from input list
        n_pairs = n_tribes * (n_tribes - 1) // 2
        if not inter_conn:
            inter_conn = [0.2] * n_pairs
        inter_conn = [max(0.0, min(1.0, float(w))) for w in inter_conn[:n_pairs]]
        while len(inter_conn) < n_pairs:
            inter_conn.append(0.2)

        max_inter = tribe_size * tribe_size
        # inter_edges[pair] = inter_conn[pair] * max_inter
        inter_edge_counts = [w * max_inter for w in inter_conn]

        total_intra = intra_edges_per_tribe * n_tribes
        total_inter = sum(inter_edge_counts)
        total_edges = total_intra + total_inter

        if total_edges < 1e-9:
            return {
                "modularity": 0.0,
                "n_communities": n_tribes,
                "bridging_score": 0.0,
                "hujurat_score": 0.0,
            }

        # e_ii = intra_edges_per_tribe / total_edges for each tribe
        e_ii_list = [intra_edges_per_tribe / total_edges for _ in range(n_tribes)]

        # a_i = (2 * intra_i + inter edges touching tribe i) / (2 * total_edges)
        # degree sum of tribe i = 2*intra_i + sum of inter edges touching tribe i
        pair_idx = 0
        inter_touch = [0.0] * n_tribes
        for i in range(n_tribes):
            for j in range(i + 1, n_tribes):
                w = inter_edge_counts[pair_idx]
                inter_touch[i] += w
                inter_touch[j] += w
                pair_idx += 1

        a_i_list = [
            (2 * intra_edges_per_tribe + inter_touch[i]) / (2 * total_edges)
            for i in range(n_tribes)
        ]

        modularity = sum(e_ii_list[i] - a_i_list[i] ** 2 for i in range(n_tribes))

        bridging_score = total_inter / total_edges
        hujurat_score = math.tanh(abs(modularity) + bridging_score)

        return {
            "modularity": modularity,
            "n_communities": n_tribes,
            "bridging_score": bridging_score,
            "hujurat_score": hujurat_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_tribes": 3, "inter_connections": [0.1, 0.1, 0.1], "intra_density": 0.9})
        checks.append({
            "name": "modularity_is_float",
            "passed": isinstance(r["modularity"], float),
            "detail": "Modularity is a float",
        })
        checks.append({
            "name": "n_communities_correct",
            "passed": r["n_communities"] == 3,
            "detail": "n_communities equals n_tribes input",
        })
        checks.append({
            "name": "bridging_in_range",
            "passed": 0.0 <= r["bridging_score"] <= 1.0,
            "detail": "Bridging score in [0, 1]",
        })
        checks.append({
            "name": "hujurat_score_range",
            "passed": 0.0 <= r["hujurat_score"] <= 1.0,
            "detail": "Hujurat score in [0, 1]",
        })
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
