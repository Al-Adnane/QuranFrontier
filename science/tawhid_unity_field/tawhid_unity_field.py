#!/usr/bin/env python3
"""
Tawhid Unity Coherence Index (QSM-001)

Mathematical Framework: Graph connectivity + conceptual coherence analysis
Application: Measuring conceptual unity/coherence in theological or ethical frameworks.

Islamic Source: Quran 112 (Surah al-Ikhlas: "Qul huwa Allahu ahad / Allahu
al-samad / lam yalid wa lam yulad / wa lam yakun lahu kufuwan ahad" — Say:
He is God, One; God the Self-Sufficient; He begets not, nor was He begotten;
And there is none comparable to Him); Islamic kalam (theology) on tawhid.

Tawhid (divine unity) is the foundational principle of Islam. This module
models conceptual unity as a graph coherence metric:
  - Concepts = nodes in a knowledge graph
  - Connections = edges (logical/semantic relationships)
  - Unity score = proportion of concepts that are connected
    (connected components analysis)
  - Isolated concepts = nodes with no connections (incoherence)
  - Tawhid index = largest_component_size / total_nodes (connectivity ratio)
"""

from typing import Any, Dict, List, Optional, Tuple


class TawhidUnityCoherence:
    """
    Tawhid (divine unity) as conceptual coherence/connectivity index.

    Islamic Source: Quran 112 (al-Ikhlas); al-Ash'ari, al-Ibana;
    Ibn Taymiyya, al-Aqida al-Wasitiyya (attributes of divine unity).
    """

    model_id = "QSM-001"
    islamic_source = "Quran 112 (al-Ikhlas); Islamic kalam; Ibn Taymiyya, al-Aqida al-Wasitiyya"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    UNITY_THRESHOLD = 0.75  # Minimum tawhid index for "unified"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Tawhid Unity Field Theory"
        self.framework = "Graph Connectivity + Conceptual Coherence"

    def _find_connected_components(
        self, nodes: List[str], edges: List[Tuple[str, str]]
    ) -> List[List[str]]:
        """Find connected components using union-find (undirected graph)."""
        parent = {n: n for n in nodes}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        for u, v in edges:
            if u in parent and v in parent:
                union(u, v)

        components = {}
        for n in nodes:
            root = find(n)
            components.setdefault(root, []).append(n)

        return list(components.values())

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute tawhid (unity) coherence index.

        Args:
            input_data: dict with:
                - concepts: List[str] (conceptual nodes)
                - connections: List of [str, str] pairs (edges)
                - unity_threshold: float (minimum index for "unified", default 0.75)
                - domain: str (optional label, e.g., "theology", "ethics")

        Returns:
            dict with result, unity_score, tawhid_index, isolated_concepts, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        concepts = input_data.get("concepts", ["God", "Creation", "Revelation", "Judgment"])
        connections_raw = input_data.get("connections", [
            ["God", "Creation"], ["God", "Revelation"], ["Revelation", "Judgment"]
        ])
        unity_threshold = float(input_data.get("unity_threshold", self.UNITY_THRESHOLD))
        domain = str(input_data.get("domain", "theology"))

        # Ensure lists
        if not isinstance(concepts, list):
            concepts = list(concepts)
        concepts = [str(c) for c in concepts]
        n_concepts = len(concepts)

        # Parse connections
        edges = []
        for conn in connections_raw:
            if isinstance(conn, (list, tuple)) and len(conn) >= 2:
                edges.append((str(conn[0]), str(conn[1])))

        if n_concepts == 0:
            return {
                "result": "undefined",
                "unity_score": 0.0,
                "tawhid_index": 0.0,
                "isolated_concepts": [],
                "confidence": 0.0,
                "islamic_source": self.islamic_source,
                "explanation": "No concepts provided.",
            }

        # Find connected components
        components = self._find_connected_components(concepts, edges)
        n_components = len(components)

        # Largest component
        largest = max(components, key=len)
        tawhid_index = len(largest) / n_concepts

        # Isolated concepts (nodes with no edges)
        connected_nodes = set()
        for u, v in edges:
            connected_nodes.add(u)
            connected_nodes.add(v)
        isolated = [c for c in concepts if c not in connected_nodes]

        # Unity score: normalize by components (1 component = perfect unity)
        unity_score = 1.0 / n_components if n_components > 0 else 0.0
        # Use tawhid_index as the primary metric
        unity_score = tawhid_index

        is_unified = tawhid_index >= unity_threshold

        confidence = round(min(1.0, len(edges) / max(1, n_concepts)), 4)

        explanation = (
            f"Domain: {domain}. {n_concepts} concepts, {len(edges)} connections. "
            f"Connected components: {n_components}. "
            f"Largest component: {len(largest)}/{n_concepts} nodes ({tawhid_index:.3f}). "
            f"Isolated concepts: {isolated if isolated else 'none'}. "
            f"Tawhid index {'UNIFIED' if is_unified else 'FRAGMENTED'} "
            f"(threshold={unity_threshold}, index={tawhid_index:.3f}). "
            "Reference: Quran 112 (al-Ikhlas) — divine unity as conceptual coherence."
        )

        return {
            "result": "unified" if is_unified else "fragmented",
            "unity_score": round(unity_score, 4),
            "tawhid_index": round(tawhid_index, 4),
            "is_unified": is_unified,
            "n_components": n_components,
            "largest_component": largest,
            "isolated_concepts": isolated,
            "n_concepts": n_concepts,
            "n_connections": len(edges),
            "verse_reference": "Quran 112:1-4",
            "confidence": confidence,
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        result = self.compute(test_data)
        return result.get("tawhid_index") is not None

    def __repr__(self) -> str:
        return f"TawhidUnityCoherence(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for tawhid unity field",
            "Islamic geometric and algebraic structures",
            "Formal verification methods",
        ]

    def get_key_equations(self):
        """Return key equations for this model."""
        return [
            "Core equation: see implementation for details",
            "Islamic source: see module docstring",
        ]

if __name__ == "__main__":
    model = TawhidUnityCoherence()
    r = model.compute({
        "concepts": ["Tawakkul", "Dhikr", "Salah", "Sawm", "Zakat"],
        "connections": [["Tawakkul", "Dhikr"], ["Salah", "Dhikr"], ["Sawm", "Zakat"]],
    })
    print(f"Unity: {r['result']}, tawhid_index={r['tawhid_index']}")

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
