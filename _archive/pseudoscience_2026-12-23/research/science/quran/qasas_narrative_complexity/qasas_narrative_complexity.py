#!/usr/bin/env python3
"""Qasas Narrative Complexity Module (QSM-085).

Models the Quranic stories (qasas) as complex narrative information systems
using algorithmic information theory, graph connectivity, and compression-based
complexity measures. Quran 12:3 announces "nahnu naqussu 'alayka ahsan al-qasas"
(We narrate to you the best of stories); Quran 11:120 affirms that these stories
strengthen the heart. The module computes narrative complexity, information
density, moral coherence, and a Kolmogorov complexity bound.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class QasasNarrativeComplexity:
    """Algorithmic information-theoretic model of Quranic narrative complexity.

    Applies information-theoretic and graph-theoretic measures to Quranic
    story structures. Narrative events form nodes in a directed graph;
    characters and themes provide structural constraints. Complexity is
    bounded by Kolmogorov-style compression analysis.
    """

    model_id = "QSM-085"
    islamic_source = (
        "Quran 12:3 (nahnu naqussu 'alayka ahsan al-qasas — We narrate to you "
        "the best of stories); "
        "Quran 11:120 (wa kullan naqussu 'alayka min anba'i al-rusul — stories "
        "that strengthen the heart); "
        "Al-Tabari, Jami' al-Bayan (exegesis of Quranic narratives)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Directed graph G = (V, E) of narrative events",
            "Algorithmic information theory (Kolmogorov complexity bound)",
            "Shannon entropy for information density",
            "Run-length encoding as compression proxy",
            "Graph connectivity / reachability",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Kolmogorov bound: K(x) ≈ compressed_length / original_length",
            "Information density: H = -sum_i p_i log2(p_i) (event distribution)",
            "Narrative complexity: C = K_bound * (1 + connectivity) * log(characters+1)",
            "Moral coherence: M = unique_theme_ratio * (1 - 0.5 * redundancy)",
            "Compression ratio: r = 2*runs / len(events)",
        ]

    # ------------------------------------------------------------------
    # Information-theoretic helpers
    # ------------------------------------------------------------------

    def _shannon_entropy(self, items: List[str]) -> float:
        """Compute Shannon entropy of a string distribution."""
        if not items:
            return 0.0
        counter = collections.Counter(items)
        total = len(items)
        entropy = 0.0
        for count in counter.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)
        return entropy

    def _run_length_compression_ratio(self, items: List[str]) -> float:
        """Approximate compression ratio via run-length encoding."""
        if not items:
            return 1.0
        runs = 1
        for i in range(1, len(items)):
            if items[i] != items[i - 1]:
                runs += 1
        rle_length = 2 * runs
        original_length = len(items)
        return rle_length / original_length

    def _kolmogorov_bound(self, events: List[str]) -> float:
        """Estimate Kolmogorov complexity via compression-based bound in [0,1]."""
        if not events:
            return 0.0
        ratio = self._run_length_compression_ratio(events)
        return min(1.0, ratio)

    def _graph_connectivity(self, events: List[str]) -> float:
        """Compute a simple narrative connectivity score."""
        if len(events) < 2:
            return 0.0
        transitions = set()
        for i in range(len(events) - 1):
            transitions.add((events[i], events[i + 1]))
        unique_nodes = len(set(events))
        max_transitions = unique_nodes * (unique_nodes - 1) if unique_nodes > 1 else 1
        return len(transitions) / max_transitions

    def compute(self, inputs: Dict) -> Dict:
        """Compute narrative complexity metrics for a Quranic story.

        Parameters
        ----------
        inputs : dict
            'narrative_events' : list of str — ordered list of story events
            'character_count'  : int — number of distinct characters
            'themes'           : list of str — thematic labels for the narrative

        Returns
        -------
        dict
            'narrative_complexity'  : float in [0, inf) — weighted complexity score
            'information_density'   : float — Shannon entropy of event distribution
            'moral_coherence_score' : float in [0, 1] — thematic unity measure
            'kolmogorov_bound'      : float in [0, 1] — incompressibility estimate
        """
        events = [str(e) for e in inputs.get("narrative_events", [])]
        character_count = int(inputs.get("character_count", 1))
        themes = [str(t) for t in inputs.get("themes", [])]

        if not events:
            events = ["event_1"]

        info_density = self._shannon_entropy(events)
        k_bound = self._kolmogorov_bound(events)
        connectivity = self._graph_connectivity(events)

        char_factor = math.log(max(1, character_count) + 1)
        narrative_complexity = k_bound * (1.0 + connectivity) * char_factor

        if not themes:
            moral_coherence = 0.5
        else:
            unique_ratio = len(set(themes)) / len(themes)
            redundancy = 1.0 - unique_ratio
            moral_coherence = unique_ratio * (1.0 - 0.5 * redundancy)
            moral_coherence = max(0.0, min(1.0, moral_coherence))

        return {
            "narrative_complexity": narrative_complexity,
            "information_density": info_density,
            "moral_coherence_score": moral_coherence,
            "kolmogorov_bound": k_bound,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # Shannon entropy of uniform distribution equals log2(N)
        items = ["a", "b", "c", "d"]
        H = self._shannon_entropy(items)
        checks.append(abs(H - 2.0) < 1e-9)

        # Shannon entropy of constant sequence = 0
        H_const = self._shannon_entropy(["a", "a", "a"])
        checks.append(abs(H_const) < 1e-9)

        # Kolmogorov bound in [0,1]
        k = self._kolmogorov_bound(["a", "b", "c", "d"])
        checks.append(0.0 <= k <= 1.0)

        # compute returns dict with required keys
        result = self.compute({
            "narrative_events": ["creation", "trial", "guidance", "redemption"],
            "character_count": 3,
            "themes": ["mercy", "justice", "mercy"],
        })
        checks.append(isinstance(result, dict))
        checks.append(result["narrative_complexity"] >= 0)
        checks.append(result["information_density"] >= 0)
        checks.append(0.0 <= result["moral_coherence_score"] <= 1.0)
        checks.append(0.0 <= result["kolmogorov_bound"] <= 1.0)

        return {
            "valid": all(checks),
            "checks": [
                "uniform_entropy_equals_log2_N",
                "constant_entropy_is_zero",
                "kolmogorov_bound_in_0_1",
                "compute_returns_dict",
                "narrative_complexity_nonnegative",
                "information_density_nonnegative",
                "moral_coherence_in_0_1",
                "kolmogorov_in_0_1",
            ],
            "passed": sum(checks),
            "total": len(checks),
        }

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
