"""
Task 20 - Multi-Tafsir Integration
Integrates multiple tafsir sources and tracks interpretive differences.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


class TafsirIntegrator:
    """Integrates multiple tafsir sources and tracks interpretive differences."""

    SCHOLARS = [
        "Ibn Abbas",
        "Al-Tabari",
        "Al-Qurtubi",
        "Ibn Kathir",
        "Al-Zamakhshari",
        "As-Suyuti",
        "Mawdudi",
        "Ibn Arabi",
    ]

    def __init__(self, data_dir: str | Path | None = None) -> None:
        self._data_dir = Path(data_dir) if data_dir else Path(__file__).parent
        self._raw_tafsirs: list[dict] = []
        self._integration_data: dict = {}
        self._load_data()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_data(self) -> None:
        multi_path = self._data_dir / "multi_tafsir.json"
        if multi_path.exists():
            with multi_path.open() as fh:
                raw = json.load(fh)
            self._raw_tafsirs = raw.get("interpretations", [])

        integration_path = self._data_dir / "multi_tafsir_integration.json"
        if integration_path.exists():
            with integration_path.open() as fh:
                self._integration_data = json.load(fh)

    @staticmethod
    def _normalise_interpretation(interp: dict | str) -> dict:
        """Ensure an interpretation is a dict with at least 'scholar' and 'text' keys."""
        if isinstance(interp, str):
            return {"scholar": "unknown", "text": interp}
        return interp

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def integrate_tafsirs(self, verse_key: str, tafsirs: list) -> dict:
        """Integrate multiple tafsir interpretations for a verse.

        Returns a dict with keys:
            verse, scholars, consensus, differences, interpretations
        """
        normalised = [self._normalise_interpretation(t) for t in tafsirs]
        scholars = [t.get("scholar", "unknown") for t in normalised]
        consensus = self.find_consensus(normalised)
        differences = self.identify_differences(normalised)

        return {
            "verse": verse_key,
            "scholars": scholars,
            "consensus": consensus,
            "differences": differences,
            "interpretations": normalised,
        }

    def find_consensus(self, interpretations: list) -> dict:
        """Find areas of scholarly consensus.

        Returns a dict with keys: agreed_points, consensus_rate, majority_view.
        """
        normalised = [self._normalise_interpretation(t) for t in interpretations]

        # Extract text fragments as proxy for shared viewpoints
        text_tokens: list[list[str]] = []
        for interp in normalised:
            text = interp.get("text", "")
            tokens = set(text.lower().split()) if text else set()
            text_tokens.append(list(tokens))

        if not text_tokens:
            return {"agreed_points": [], "consensus_rate": 0.0, "majority_view": None}

        # Words that appear in more than half of interpretations
        all_words: Counter = Counter()
        for tokens in text_tokens:
            all_words.update(tokens)

        threshold = max(1, len(normalised) // 2)
        agreed_words = [w for w, c in all_words.items() if c > threshold]

        consensus_rate = len(agreed_words) / max(len(all_words), 1)

        # Majority view: pick the interpretation whose text has the most agreed words
        majority_view = None
        if normalised and agreed_words:
            agreed_set = set(agreed_words)
            scores = []
            for interp in normalised:
                text_words = set(interp.get("text", "").lower().split())
                scores.append((len(text_words & agreed_set), interp.get("scholar", "unknown")))
            majority_view = max(scores, key=lambda x: x[0])[1]

        return {
            "agreed_points": agreed_words[:20],  # cap for readability
            "consensus_rate": round(min(consensus_rate, 1.0), 4),
            "majority_view": majority_view,
        }

    def identify_differences(self, interpretations: list) -> list:
        """Identify key interpretive differences.

        Returns a list of dicts, each describing a disagreement.
        """
        normalised = [self._normalise_interpretation(t) for t in interpretations]

        if len(normalised) < 2:
            return []

        differences: list[dict] = []
        # Compare each pair of scholars for textual divergence
        for i, interp_a in enumerate(normalised):
            for interp_b in normalised[i + 1 :]:
                scholar_a = interp_a.get("scholar", f"scholar_{i}")
                scholar_b = interp_b.get("scholar", f"scholar_{i+1}")
                text_a = set(interp_a.get("text", "").lower().split())
                text_b = set(interp_b.get("text", "").lower().split())

                # Unique words in each — proxy for different emphasis
                unique_a = text_a - text_b
                unique_b = text_b - text_a

                if unique_a or unique_b:
                    differences.append(
                        {
                            "scholars": [scholar_a, scholar_b],
                            "unique_to_first": sorted(unique_a)[:5],
                            "unique_to_second": sorted(unique_b)[:5],
                            "divergence_score": round(
                                len(unique_a | unique_b) / max(len(text_a | text_b), 1), 4
                            ),
                        }
                    )

        return differences

    def build_tafsir_network(self, verse_interpretations: dict) -> dict:
        """Build network graph of tafsir relationships.

        verse_interpretations: {verse_key: [list of interpretation dicts]}
        Returns: {nodes, edges, metadata}
        """
        nodes: dict[str, dict] = {}  # scholar -> node
        edge_weights: dict[tuple, float] = defaultdict(float)

        for verse_key, tafsirs in verse_interpretations.items():
            normalised = [self._normalise_interpretation(t) for t in tafsirs]
            consensus = self.find_consensus(normalised)

            for interp in normalised:
                scholar = interp.get("scholar", "unknown")
                if scholar not in nodes:
                    nodes[scholar] = {"id": scholar, "verse_count": 0}
                nodes[scholar]["verse_count"] += 1

            # Build edges based on consensus rate between pairs
            for i, interp_a in enumerate(normalised):
                for interp_b in normalised[i + 1 :]:
                    sa = interp_a.get("scholar", "unknown")
                    sb = interp_b.get("scholar", "unknown")
                    if sa != sb:
                        key = tuple(sorted([sa, sb]))
                        edge_weights[key] += consensus["consensus_rate"]

        edges = [
            {"source": k[0], "target": k[1], "weight": round(w, 4)}
            for k, w in edge_weights.items()
        ]

        return {
            "nodes": list(nodes.values()),
            "edges": edges,
            "metadata": {
                "total_verses": len(verse_interpretations),
                "total_scholars": len(nodes),
            },
        }
