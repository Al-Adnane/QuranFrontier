"""
Task 21 - Discourse Analysis
Analyzes scholarly discourse patterns and networks.
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any


class DiscourseAnalyzer:
    """Analyzes scholarly discourse patterns and networks."""

    def __init__(self, data_dir: str | Path | None = None) -> None:
        self._data_dir = Path(data_dir) if data_dir else Path(__file__).parent
        self._analysis_cache: dict = {}
        self._load_data()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_data(self) -> None:
        path = self._data_dir / "discourse_analysis.json"
        if path.exists():
            with path.open() as fh:
                raw = json.load(fh)
            self._analysis_cache = raw.get("analysis", {})

    @staticmethod
    def _jaccard(set_a: set, set_b: set) -> float:
        if not set_a and not set_b:
            return 1.0
        union = set_a | set_b
        return len(set_a & set_b) / len(union)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_discourse(self, claims: list, scholars: list) -> dict:
        """Analyze discourse patterns across scholars.

        Returns a dict with keys: total_claims, scholars, agreement_rate,
        disagreement_clusters, scholar_claim_map.
        """
        scholar_claim_map: dict[str, list[str]] = defaultdict(list)
        for claim in claims:
            claim_id = claim.get("id", "")
            scholar = claim.get("scholar", "unknown")
            scholar_claim_map[scholar].append(claim_id)

        # Agreement rate: fraction of claims that appear in >1 scholar's set
        claim_scholar_count: dict[str, int] = defaultdict(int)
        for claim in claims:
            claim_scholar_count[claim.get("id", "")] += 1

        shared = sum(1 for c in claim_scholar_count.values() if c > 1)
        total = max(len(claims), 1)
        agreement_rate = shared / total

        # Disagreement clusters: scholars who share < 10% of claims
        clusters: list[list[str]] = []
        scholar_list = list(scholar_claim_map.keys())
        for i, sa in enumerate(scholar_list):
            for sb in scholar_list[i + 1 :]:
                sim = self._jaccard(
                    set(scholar_claim_map[sa]), set(scholar_claim_map[sb])
                )
                if sim < 0.10:
                    clusters.append([sa, sb])

        return {
            "total_claims": len(claims),
            "scholars": scholars,
            "agreement_rate": round(agreement_rate, 4),
            "disagreement_clusters": clusters,
            "scholar_claim_map": dict(scholar_claim_map),
        }

    def calculate_agreement_score(self, claim_id: str, interpretations: list) -> float:
        """Calculate how much scholars agree on a claim.

        Returns a float in [0, 1] where 1 = full agreement.
        """
        if not interpretations:
            return 0.0

        # Each interpretation may have a 'position' or 'text' field
        positions: list[str] = []
        for interp in interpretations:
            pos = interp.get("position") or interp.get("text", "")
            if pos:
                positions.append(pos.strip().lower())

        if not positions:
            return 0.0

        # Agreement = ratio of the most common position to total interpretations
        from collections import Counter
        counts = Counter(positions)
        most_common_count = counts.most_common(1)[0][1]
        return round(most_common_count / len(positions), 4)

    def map_discourse_network(self, scholars: list, shared_claims: dict) -> dict:
        """Create network graph of scholarly relationships.

        shared_claims: {claim_id: [list_of_scholars_who_hold_it]}
        Returns: {nodes, edges}
        """
        nodes = [{"id": s, "label": s} for s in scholars]

        # Edge weight = number of claims shared between two scholars
        edge_weights: dict[tuple, int] = defaultdict(int)
        for claim_id, holders in shared_claims.items():
            holder_list = list(holders)
            for i, sa in enumerate(holder_list):
                for sb in holder_list[i + 1 :]:
                    key = tuple(sorted([sa, sb]))
                    edge_weights[key] += 1

        edges = [
            {"source": k[0], "target": k[1], "weight": w}
            for k, w in edge_weights.items()
        ]

        return {"nodes": nodes, "edges": edges}

    def track_disagreement(self, claim: dict, interpretations: list) -> dict:
        """Track and categorize scholarly disagreements.

        Returns a dict with keys: claim_id, total_interpretations,
        agreement_score, disagreement_type, differing_scholars.
        """
        claim_id = claim.get("id", "unknown")
        score = self.calculate_agreement_score(claim_id, interpretations)

        # Categorise disagreement severity
        if score >= 0.9:
            disagreement_type = "none"
        elif score >= 0.6:
            disagreement_type = "minor"
        elif score >= 0.3:
            disagreement_type = "moderate"
        else:
            disagreement_type = "major"

        # Identify which scholars differ from the majority
        if not interpretations:
            majority_pos = None
            differing = []
        else:
            from collections import Counter
            positions = [
                (i.get("scholar", "unknown"), (i.get("position") or i.get("text", "")).strip().lower())
                for i in interpretations
            ]
            pos_counts = Counter(p for _, p in positions)
            majority_pos = pos_counts.most_common(1)[0][0] if pos_counts else None
            differing = [s for s, p in positions if p != majority_pos]

        return {
            "claim_id": claim_id,
            "total_interpretations": len(interpretations),
            "agreement_score": score,
            "disagreement_type": disagreement_type,
            "majority_position": majority_pos,
            "differing_scholars": differing,
        }
