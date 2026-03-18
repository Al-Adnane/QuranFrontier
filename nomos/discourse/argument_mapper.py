"""
Task 22 - Argument Mapping
Maps argument structures in Islamic scholarly discourse.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


class ArgumentMapper:
    """Maps argument structures in Islamic scholarly discourse."""

    # Linguistic markers used to detect premises / conclusions
    _PREMISE_MARKERS = [
        "because", "since", "as", "given that", "due to",
        "for", "on account of", "in view of", "inasmuch as",
    ]
    _CONCLUSION_MARKERS = [
        "therefore", "thus", "hence", "consequently", "so",
        "it follows that", "as a result", "accordingly",
    ]
    _EVIDENCE_MARKERS = [
        "quran", "hadith", "verse", "surah", "narrated",
        "reported", "according to", "as stated in", "proof",
        "evidence", "dalil",
    ]

    def __init__(self, data_dir: str | Path | None = None) -> None:
        self._data_dir = Path(data_dir) if data_dir else Path(__file__).parent
        self._maps_cache: list[dict] = []
        self._load_data()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_data(self) -> None:
        path = self._data_dir / "argument_maps.json"
        if path.exists():
            with path.open() as fh:
                raw = json.load(fh)
            self._maps_cache = raw.get("maps", [])

    @staticmethod
    def _sentences(text: str) -> list[str]:
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

    @staticmethod
    def _word_in_text(word: str, text: str) -> bool:
        """Return True if *word* appears as a whole word/phrase in *text*."""
        pattern = r"(?<!\w)" + re.escape(word) + r"(?!\w)"
        return bool(re.search(pattern, text))

    def _is_premise(self, sentence: str) -> bool:
        lower = sentence.lower()
        return any(self._word_in_text(m, lower) for m in self._PREMISE_MARKERS)

    def _is_conclusion(self, sentence: str) -> bool:
        lower = sentence.lower()
        return any(self._word_in_text(m, lower) for m in self._CONCLUSION_MARKERS)

    def _is_evidence(self, sentence: str) -> bool:
        lower = sentence.lower()
        return any(self._word_in_text(m, lower) for m in self._EVIDENCE_MARKERS)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def map_argument(self, text: str) -> dict:
        """Extract argument structure (premises, conclusions, evidence).

        Returns a dict with keys: text, premises, conclusions, evidence, structure.
        """
        if not text or not text.strip():
            return {
                "text": text,
                "premises": [],
                "conclusions": [],
                "evidence": [],
                "structure": "empty",
            }

        sentences = self._sentences(text)
        premises: list[str] = []
        conclusions: list[str] = []
        evidence: list[str] = []
        other: list[str] = []

        for sent in sentences:
            if self._is_evidence(sent):
                evidence.append(sent)
            elif self._is_conclusion(sent):
                conclusions.append(sent)
            elif self._is_premise(sent):
                premises.append(sent)
            else:
                other.append(sent)

        # Fallback: if nothing classified, treat first sentence as premise,
        # last as conclusion.
        if not premises and not conclusions and other:
            premises = [other[0]]
            if len(other) > 1:
                conclusions = [other[-1]]

        # Determine high-level structure label
        if evidence and premises and conclusions:
            structure = "full_argument"
        elif premises and conclusions:
            structure = "basic_argument"
        elif conclusions:
            structure = "assertion"
        else:
            structure = "narrative"

        return {
            "text": text,
            "premises": premises,
            "conclusions": conclusions,
            "evidence": evidence,
            "structure": structure,
        }

    def identify_premises(self, argument: dict) -> list:
        """Identify premises in an argument.

        Accepts either an already-mapped argument dict or a raw text dict.
        """
        if "premises" in argument:
            return argument["premises"]
        text = argument.get("text", "")
        mapped = self.map_argument(text)
        return mapped["premises"]

    def validate_argument(self, argument: dict) -> dict:
        """Assess argument validity and soundness.

        Returns a dict with keys: is_valid, is_sound, issues, strength_score.
        """
        mapped = argument if "premises" in argument else self.map_argument(argument.get("text", ""))

        issues: list[str] = []
        premises = mapped.get("premises", [])
        conclusions = mapped.get("conclusions", [])
        evidence = mapped.get("evidence", [])

        if not premises:
            issues.append("No premises identified")
        if not conclusions:
            issues.append("No conclusion identified")
        if not evidence:
            issues.append("No textual evidence cited")

        # Validity: logical structure present (premises + conclusion)
        is_valid = bool(premises) and bool(conclusions)
        # Soundness: valid AND has supporting evidence
        is_sound = is_valid and bool(evidence)

        # Strength score [0, 1]
        score_parts = [
            min(len(premises) / 3, 1.0) * 0.35,      # up to 3 premises => 0.35
            min(len(conclusions) / 2, 1.0) * 0.25,   # up to 2 conclusions => 0.25
            min(len(evidence) / 2, 1.0) * 0.40,      # up to 2 evidence items => 0.40
        ]
        strength_score = round(sum(score_parts), 4)

        return {
            "is_valid": is_valid,
            "is_sound": is_sound,
            "issues": issues,
            "strength_score": strength_score,
        }

    def build_argument_chain(self, arguments: list) -> dict:
        """Link related arguments into chains.

        Arguments sharing premise/conclusion text are considered connected.
        Returns: {nodes, edges, chains}
        """
        mapped_args = []
        for i, arg in enumerate(arguments):
            if "premises" not in arg:
                mapped = self.map_argument(arg.get("text", ""))
            else:
                mapped = arg
            mapped["_idx"] = i
            mapped_args.append(mapped)

        nodes = [
            {
                "id": i,
                "structure": a.get("structure", "unknown"),
                "premise_count": len(a.get("premises", [])),
                "conclusion_count": len(a.get("conclusions", [])),
            }
            for i, a in enumerate(mapped_args)
        ]

        edges: list[dict] = []
        # Connect argument i -> j if a conclusion of i appears as a premise of j
        for i, arg_a in enumerate(mapped_args):
            conc_texts = set(c.lower() for c in arg_a.get("conclusions", []))
            for j, arg_b in enumerate(mapped_args):
                if i == j:
                    continue
                prem_texts = set(p.lower() for p in arg_b.get("premises", []))
                if conc_texts & prem_texts:
                    edges.append({"from": i, "to": j, "type": "entails"})

        # Simple chain detection: connected components via DFS
        adj: dict[int, list[int]] = {i: [] for i in range(len(mapped_args))}
        for edge in edges:
            adj[edge["from"]].append(edge["to"])
            adj[edge["to"]].append(edge["from"])

        visited: set[int] = set()
        chains: list[list[int]] = []
        for start in range(len(mapped_args)):
            if start not in visited:
                chain: list[int] = []
                stack = [start]
                while stack:
                    node = stack.pop()
                    if node in visited:
                        continue
                    visited.add(node)
                    chain.append(node)
                    stack.extend(adj[node])
                chains.append(chain)

        return {"nodes": nodes, "edges": edges, "chains": chains}
