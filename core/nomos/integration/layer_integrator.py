"""
Task 24 - Layer Integration
Integrates all 7 layers of the NoMoS system into a unified knowledge model.
"""

import json
import os
from datetime import datetime, timezone
from typing import Optional


class LayerIntegrator:
    """Integrates all 7 layers of the NoMoS system."""

    LAYERS = [
        "quran",
        "hadith",
        "tafsir",
        "fiqh",
        "uncertainty",
        "discourse",
        "knowledge_graph",
    ]

    # Map from integration status JSON keys to canonical layer names
    _STATUS_KEY_MAP = {
        "ontology": "quran",
        "sources": "hadith",
        "discourse": "tafsir",
        "uncertainty": "uncertainty",
        "integration": "fiqh",
        "testing": "discourse",
        "frontier": "knowledge_graph",
    }

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or os.path.join(
            os.path.dirname(__file__)
        )
        self._integrated_data: dict = {}
        self._conflicts: list = []
        self._status_cache: Optional[dict] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def integrate_all_layers(self) -> dict:
        """Integrate all layers into unified model."""
        layer_results = {}
        for layer in self.LAYERS:
            layer_results[layer] = self._load_layer(layer)

        resolved = self.resolve_conflicts(layer_results)
        unified = self.create_unified_model(resolved)
        self._integrated_data = unified
        return unified

    def resolve_conflicts(self, layer_data: dict) -> dict:
        """Identify and resolve conflicting claims across layers."""
        conflicts_found = []
        resolved = {}

        for layer, data in layer_data.items():
            claims = data.get("claims", [])
            for claim in claims:
                claim_id = claim.get("id")
                if claim_id in resolved:
                    existing = resolved[claim_id]
                    if existing.get("confidence", 0) != claim.get(
                        "confidence", 0
                    ):
                        conflict = {
                            "claim_id": claim_id,
                            "layer_a": existing.get("source_layer"),
                            "layer_b": layer,
                            "confidence_a": existing.get("confidence", 0),
                            "confidence_b": claim.get("confidence", 0),
                            "resolution": "highest_confidence",
                        }
                        conflicts_found.append(conflict)
                        # Keep the higher-confidence version
                        if claim.get("confidence", 0) > existing.get(
                            "confidence", 0
                        ):
                            claim["source_layer"] = layer
                            resolved[claim_id] = claim
                else:
                    claim["source_layer"] = layer
                    resolved[claim_id] = claim

        self._conflicts = conflicts_found

        # Rebuild layer_data with resolved claims
        resolved_layer_data = {}
        for layer, data in layer_data.items():
            resolved_layer_data[layer] = dict(data)
            resolved_layer_data[layer]["conflicts_resolved"] = len(
                conflicts_found
            )

        resolved_layer_data["_resolved_claims"] = resolved
        resolved_layer_data["_conflicts"] = conflicts_found
        return resolved_layer_data

    def create_unified_model(self, integrated_data: dict) -> dict:
        """Create the final unified knowledge model."""
        layer_summaries = {}
        total_nodes = 0
        total_edges = 0

        for layer in self.LAYERS:
            ld = integrated_data.get(layer, {})
            nodes = ld.get("node_count", 0)
            edges = ld.get("edge_count", 0)
            total_nodes += nodes
            total_edges += edges
            layer_summaries[layer] = {
                "status": ld.get("status", "integrated"),
                "node_count": nodes,
                "edge_count": edges,
                "metadata": ld.get("metadata", {}),
            }

        resolved_claims = integrated_data.get("_resolved_claims", {})
        conflicts = integrated_data.get("_conflicts", [])

        unified = {
            "model_version": "1.0.0",
            "created_at": datetime.now(timezone.utc).isoformat() + "Z",
            "layers": layer_summaries,
            "summary": {
                "total_layers": len(self.LAYERS),
                "total_nodes": total_nodes,
                "total_edges": total_edges,
                "total_resolved_claims": len(resolved_claims),
                "total_conflicts_resolved": len(conflicts),
            },
            "claims": list(resolved_claims.values()),
            "conflicts": conflicts,
        }
        return unified

    def get_integration_status(self) -> dict:
        """Return status of each layer's integration."""
        if self._status_cache is not None:
            return self._status_cache

        # Try to load from persisted integration status file
        status_file = os.path.join(
            self.data_dir, "complete_integration_status.json"
        )
        raw_status: dict = {}
        if os.path.isfile(status_file):
            try:
                with open(status_file, "r", encoding="utf-8") as fh:
                    raw_status = json.load(fh)
            except (json.JSONDecodeError, OSError):
                pass

        raw_layer_status: dict = raw_status.get("layer_status", {})

        status: dict = {}
        for layer in self.LAYERS:
            # Find matching key in raw status (may use different key name)
            matched: Optional[dict] = None
            for raw_key, canonical in self._STATUS_KEY_MAP.items():
                if canonical == layer and raw_key in raw_layer_status:
                    matched = raw_layer_status[raw_key]
                    break
            if matched is None:
                matched = {}

            status[layer] = {
                "integrated": matched.get("status", "pending") == "integrated",
                "status": matched.get("status", "pending"),
                "details": {k: v for k, v in matched.items() if k != "status"},
            }

        self._status_cache = {
            "layers": status,
            "all_integrated": all(v["integrated"] for v in status.values()),
            "timestamp": raw_status.get(
                "timestamp", datetime.now(timezone.utc).isoformat() + "Z"
            ),
        }
        return self._status_cache

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_layer(self, layer: str) -> dict:
        """Load data for a single layer (stub returning metadata)."""
        layer_dir = os.path.join(
            os.path.dirname(self.data_dir), "..", layer
        )
        return {
            "layer": layer,
            "status": "integrated",
            "node_count": 0,
            "edge_count": 0,
            "claims": [],
            "metadata": {"source_dir": layer_dir},
        }
