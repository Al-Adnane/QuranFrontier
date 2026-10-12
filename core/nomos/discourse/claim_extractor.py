"""
Task 19 - Claim Extraction
Extracts and classifies claims from Islamic texts.
"""
from __future__ import annotations

import re
import json
import hashlib
from pathlib import Path
from typing import Any


class ClaimExtractor:
    """Extracts and classifies claims from Islamic texts."""

    CLAIM_TYPES = ["scientific", "theological", "historical", "legal", "ethical"]

    # Keyword heuristics for classification
    _TYPE_KEYWORDS: dict[str, list[str]] = {
        "scientific": [
            "science", "physics", "biology", "chemistry", "astronomy", "medicine",
            "natural", "universe", "atom", "cell", "energy", "matter", "evolution",
            "experiment", "observation", "theory", "empirical",
        ],
        "theological": [
            "god", "allah", "divine", "faith", "belief", "tawhid", "prophet",
            "revelation", "quran", "hadith", "angel", "paradise", "hell",
            "worship", "prayer", "iman", "taqwa",
        ],
        "historical": [
            "history", "historical", "century", "era", "period", "ancient",
            "civilization", "event", "battle", "migration", "caliphate",
            "dynasty", "empire", "year", "happened",
        ],
        "legal": [
            "law", "legal", "fiqh", "halal", "haram", "permissible", "forbidden",
            "ruling", "fatwa", "sharia", "obligation", "prohibited", "allowed",
            "jurisprudence", "scholar",
        ],
        "ethical": [
            "ethics", "moral", "virtue", "justice", "adl", "ihsan", "character",
            "conduct", "right", "wrong", "good", "evil", "honesty", "integrity",
        ],
    }

    # Simple sentence-boundary split for claim segmentation
    _SENT_RE = re.compile(r"(?<=[.!?])\s+")

    def __init__(self, data_dir: str | Path | None = None) -> None:
        self._data_dir = Path(data_dir) if data_dir else Path(__file__).parent
        self._known_claims: list[dict] = []
        self._load_existing()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_existing(self) -> None:
        """Load pre-existing claims from the JSON data file."""
        claims_path = self._data_dir / "claims.json"
        if claims_path.exists():
            with claims_path.open() as fh:
                raw = json.load(fh)
            self._known_claims = raw.get("claims", [])

    @staticmethod
    def _make_id(text: str) -> str:
        return "claim_" + hashlib.md5(text.encode()).hexdigest()[:8]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract_claims(self, text: str) -> list:
        """Extract all claims from a text passage.

        Each claim is a dict with keys: id, text, type.
        """
        if not text or not text.strip():
            return []

        sentences = [s.strip() for s in self._SENT_RE.split(text) if s.strip()]
        claims: list[dict] = []
        for sentence in sentences:
            claim_type = self.classify_claim({"text": sentence})
            claim: dict[str, Any] = {
                "id": self._make_id(sentence),
                "text": sentence,
                "type": claim_type,
            }
            claims.append(claim)
        return claims

    def classify_claim(self, claim: dict) -> str:
        """Classify claim type (scientific/theological/historical/legal/ethical).

        Falls back to 'theological' when no keywords match.
        """
        text = claim.get("text", "").lower()

        scores: dict[str, int] = {ct: 0 for ct in self.CLAIM_TYPES}
        for claim_type, keywords in self._TYPE_KEYWORDS.items():
            for kw in keywords:
                if kw in text:
                    scores[claim_type] += 1

        best = max(scores, key=lambda ct: scores[ct])
        # If no keywords matched at all, default to theological
        if scores[best] == 0:
            return "theological"
        return best

    def link_to_concepts(self, claim: dict, concepts: list) -> dict:
        """Link a claim to relevant Islamic/scientific concepts.

        Returns the claim dict augmented with a 'linked_concepts' list.
        """
        claim_text = claim.get("text", "").lower()
        linked: list[str] = []
        for concept in concepts:
            concept_name = concept if isinstance(concept, str) else concept.get("name", "")
            if concept_name.lower() in claim_text:
                linked.append(concept_name)

        result = dict(claim)
        result["linked_concepts"] = linked
        return result

    def batch_extract(self, texts: list) -> list:
        """Extract claims from multiple texts.

        Returns a flat list of all claim dicts.
        """
        all_claims: list[dict] = []
        for text in texts:
            all_claims.extend(self.extract_claims(text))
        return all_claims
