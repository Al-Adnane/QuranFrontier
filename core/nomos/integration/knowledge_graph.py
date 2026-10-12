"""
Task 25 - Knowledge Graph Construction
Builds and manages the Quranic knowledge graph using an adjacency-list
representation (no external graph library required, but networkx is used
when available for additional analytics).
"""

import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Optional


class KnowledgeGraphBuilder:
    """Builds and manages the Quranic knowledge graph."""

    NODE_TYPES = [
        "verse",
        "concept",
        "claim",
        "scholar",
        "tafsir",
        "hadith",
        "science_module",
    ]
    EDGE_TYPES = [
        "interprets",
        "relates_to",
        "contradicts",
        "supports",
        "mentions",
    ]

    # Islamic ontology namespace used in RDF export
    _QURAN_NS = "http://quranfrontier.org/ontology#"
    _RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    _RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"

    def __init__(self) -> None:
        # node_id -> {type, data, ...}
        self._nodes: dict[str, dict] = {}
        # list of {source, target, edge_type, weight}
        self._edges: list[dict] = []
        # adjacency list: node_id -> list of neighbour node_ids
        self._adj: dict[str, list[str]] = defaultdict(list)
        self._created_at = datetime.now(timezone.utc).isoformat() + "Z"

    # ------------------------------------------------------------------
    # Core mutation API
    # ------------------------------------------------------------------

    def add_node(self, node_id: str, node_type: str, data: dict) -> None:
        """Add a node to the knowledge graph."""
        if node_type not in self.NODE_TYPES:
            raise ValueError(
                f"Unknown node type '{node_type}'. "
                f"Valid types: {self.NODE_TYPES}"
            )
        self._nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            "data": data,
            "added_at": datetime.now(timezone.utc).isoformat() + "Z",
        }

    def add_edge(
        self,
        source: str,
        target: str,
        edge_type: str,
        weight: float = 1.0,
    ) -> None:
        """Add a directed edge between two nodes."""
        if edge_type not in self.EDGE_TYPES:
            raise ValueError(
                f"Unknown edge type '{edge_type}'. "
                f"Valid types: {self.EDGE_TYPES}"
            )
        if source not in self._nodes:
            raise KeyError(f"Source node '{source}' does not exist.")
        if target not in self._nodes:
            raise KeyError(f"Target node '{target}' does not exist.")

        self._edges.append(
            {
                "source": source,
                "target": target,
                "edge_type": edge_type,
                "weight": float(weight),
            }
        )
        if target not in self._adj[source]:
            self._adj[source].append(target)
        if source not in self._adj[target]:
            self._adj[target].append(source)

    # ------------------------------------------------------------------
    # Builder helpers
    # ------------------------------------------------------------------

    def build_from_verses(self, verses: list) -> None:
        """Build KG nodes and edges from a list of verse dicts."""
        for verse in verses:
            verse_key = verse.get("key") or verse.get("id", "")
            if not verse_key:
                continue
            self.add_node(
                node_id=verse_key,
                node_type="verse",
                data={
                    "surah": verse.get("surah"),
                    "ayah": verse.get("ayah"),
                    "text_arabic": verse.get("text_arabic", ""),
                    "translation": verse.get("translation", ""),
                },
            )
            # Link consecutive verses
            parts = str(verse_key).split(":")
            if len(parts) == 2:
                try:
                    prev_key = f"{parts[0]}:{int(parts[1]) - 1}"
                    if prev_key in self._nodes:
                        self.add_edge(
                            prev_key, verse_key, "relates_to", weight=0.5
                        )
                except ValueError:
                    pass

    def build_from_concepts(self, concepts: dict) -> None:
        """Build KG nodes and edges from a concept ontology dict."""
        for concept_id, concept_data in concepts.items():
            self.add_node(
                node_id=concept_id,
                node_type="concept",
                data=concept_data if isinstance(concept_data, dict) else {"label": concept_data},
            )
        # Wire parent-child relationships if present
        for concept_id, concept_data in concepts.items():
            if not isinstance(concept_data, dict):
                continue
            parent = concept_data.get("parent") or concept_data.get("broader")
            if parent and parent in self._nodes:
                self.add_edge(parent, concept_id, "relates_to", weight=0.8)
            related = concept_data.get("related_to", [])
            for rel_id in related:
                if rel_id in self._nodes:
                    self.add_edge(concept_id, rel_id, "relates_to", weight=0.6)

    # ------------------------------------------------------------------
    # Query API
    # ------------------------------------------------------------------

    def get_neighbors(self, node_id: str) -> list:
        """Return all neighbouring node dicts for the given node."""
        neighbour_ids = self._adj.get(node_id, [])
        return [
            self._nodes[nid]
            for nid in neighbour_ids
            if nid in self._nodes
        ]

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def export_to_json(self) -> dict:
        """Export the graph as a JSON-serialisable dict."""
        return {
            "metadata": {
                "created_at": self._created_at,
                "exported_at": datetime.now(timezone.utc).isoformat() + "Z",
                "node_count": len(self._nodes),
                "edge_count": len(self._edges),
            },
            "nodes": list(self._nodes.values()),
            "edges": self._edges,
        }

    def export_to_rdf(self) -> str:
        """Export graph as RDF Turtle format."""
        lines = [
            f"@prefix qf: <{self._QURAN_NS}> .",
            f"@prefix rdf: <{self._RDF_NS}> .",
            f"@prefix rdfs: <{self._RDFS_NS}> .",
            "",
        ]
        for node_id, node in self._nodes.items():
            safe_id = node_id.replace(":", "_").replace(" ", "_")
            ntype = node["type"]
            lines.append(f"qf:{safe_id}")
            lines.append(f"    rdf:type qf:{ntype} ;")
            label = node["data"].get("label") or node_id
            lines.append(f'    rdfs:label "{label}" .')
            lines.append("")

        for edge in self._edges:
            src = edge["source"].replace(":", "_").replace(" ", "_")
            tgt = edge["target"].replace(":", "_").replace(" ", "_")
            etype = edge["edge_type"]
            lines.append(f"qf:{src} qf:{etype} qf:{tgt} .")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def get_statistics(self) -> dict:
        """Return graph statistics."""
        n = len(self._nodes)
        e = len(self._edges)
        max_possible = n * (n - 1) if n > 1 else 1
        density = e / max_possible if max_possible > 0 else 0.0

        type_counts: dict[str, int] = defaultdict(int)
        for node in self._nodes.values():
            type_counts[node["type"]] += 1

        edge_type_counts: dict[str, int] = defaultdict(int)
        for edge in self._edges:
            edge_type_counts[edge["edge_type"]] += 1

        return {
            "node_count": n,
            "edge_count": e,
            "density": round(density, 6),
            "node_types": dict(type_counts),
            "edge_types": dict(edge_type_counts),
            "avg_degree": round(2 * e / n, 4) if n > 0 else 0.0,
        }
