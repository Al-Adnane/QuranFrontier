"""
Task 23 - Discourse Export
Exports discourse data and generates reports.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class DiscourseExporter:
    """Exports discourse data and generates reports."""

    def __init__(self) -> None:
        pass

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _write_json(data: Any, filepath: str | Path) -> None:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def export_claims(self, claims: list, filepath: str) -> None:
        """Export claims as JSON."""
        payload = {
            "metadata": {"exported": self._timestamp(), "total_claims": len(claims)},
            "claims": claims,
        }
        self._write_json(payload, filepath)

    def generate_discourse_report(self, analysis: dict) -> dict:
        """Generate comprehensive discourse analysis report.

        Returns a structured report dict.
        """
        total_claims = analysis.get("total_claims", 0)
        agreement_rate = analysis.get("agreement_rate", 0.0)
        disagreement_clusters = analysis.get("disagreement_clusters", [])
        scholars = analysis.get("scholars", [])

        # Breakdown by type if available
        claim_type_breakdown = analysis.get("claim_type_breakdown", {})

        # Summary statistics
        summary = {
            "total_claims": total_claims,
            "total_scholars": len(scholars),
            "agreement_rate": agreement_rate,
            "disagreement_cluster_count": len(disagreement_clusters),
            "consensus_level": (
                "high" if agreement_rate >= 0.7
                else "moderate" if agreement_rate >= 0.4
                else "low"
            ),
        }

        report = {
            "report_metadata": {
                "generated": self._timestamp(),
                "version": "1.0",
            },
            "summary": summary,
            "scholars": scholars,
            "claim_type_breakdown": claim_type_breakdown,
            "disagreement_clusters": disagreement_clusters,
            "raw_analysis": analysis,
        }
        return report

    def export_tafsir_network(self, network: dict, filepath: str) -> None:
        """Export tafsir network for visualization."""
        payload = {
            "metadata": {
                "exported": self._timestamp(),
                "node_count": len(network.get("nodes", [])),
                "edge_count": len(network.get("edges", [])),
            },
            "network": network,
        }
        self._write_json(payload, filepath)

    def create_visualization_data(self, discourse_data: dict) -> dict:
        """Prepare data for visualization tools (e.g. D3.js, Gephi).

        Returns a dict with nodes, edges, and chart-ready series.
        """
        nodes = discourse_data.get("nodes", [])
        edges = discourse_data.get("edges", [])

        # Build a simple adjacency list for force-directed graphs
        adjacency: dict[str, list[str]] = {}
        for edge in edges:
            src = str(edge.get("source") or edge.get("from") or "")
            tgt = str(edge.get("target") or edge.get("to") or "")
            adjacency.setdefault(src, []).append(tgt)
            adjacency.setdefault(tgt, []).append(src)

        # Compute degree centrality for each node
        enriched_nodes = []
        for node in nodes:
            node_id = str(node.get("id", ""))
            degree = len(adjacency.get(node_id, []))
            enriched_nodes.append({**node, "degree": degree})

        # Chart-ready time-series placeholder (can be extended)
        agreement_series: list[dict] = []
        if "agreement_history" in discourse_data:
            for entry in discourse_data["agreement_history"]:
                agreement_series.append(
                    {"x": entry.get("timestamp", ""), "y": entry.get("rate", 0.0)}
                )

        return {
            "nodes": enriched_nodes,
            "edges": edges,
            "adjacency": adjacency,
            "agreement_series": agreement_series,
            "metadata": {
                "prepared": self._timestamp(),
                "node_count": len(enriched_nodes),
                "edge_count": len(edges),
            },
        }
