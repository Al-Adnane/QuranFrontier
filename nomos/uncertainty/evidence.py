"""
Task 17 - Evidence Tracking

Tracks and scores evidence for Islamic knowledge claims.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Optional


# Source type weights (higher = more reliable)
_SOURCE_WEIGHTS: Dict[str, float] = {
    "quran": 1.0,
    "hadith_sahih": 0.95,
    "hadith_hasan": 0.80,
    "hadith_daif": 0.40,
    "scholarly_consensus": 0.90,
    "classical_scholar": 0.75,
    "contemporary_scholar": 0.65,
    "secondary": 0.50,
    "unknown": 0.30,
}


class EvidenceTracker:
    """Tracks and scores evidence for Islamic knowledge claims."""

    def __init__(self) -> None:
        # claim_id -> list of evidence entries
        self._store: Dict[str, List[dict]] = defaultdict(list)
        # evidence_id -> source dict
        self._source_links: Dict[str, dict] = {}

    # ------------------------------------------------------------------
    # Mutating operations
    # ------------------------------------------------------------------

    def track_evidence(self, claim_id: str, evidence: dict) -> None:
        """Add an evidence entry for a claim.

        Augments the evidence dict with a generated evidence_id and
        timestamp before storing.

        Args:
            claim_id: Unique identifier for the knowledge claim.
            evidence: Evidence metadata dict.  Recognised keys include
                      'source_type', 'text', 'reliability', and any
                      additional domain fields.
        """
        entry = dict(evidence)
        entry.setdefault("source_type", "unknown")
        evidence_id = f"{claim_id}::ev{len(self._store[claim_id])}"
        entry["evidence_id"] = evidence_id
        entry["added_at"] = datetime.now(timezone.utc).isoformat()
        entry["score"] = self.score_evidence(entry)
        self._store[claim_id].append(entry)

    def link_to_source(self, evidence_id: str, source: dict) -> None:
        """Link evidence to a scholarly source.

        Args:
            evidence_id: The evidence_id assigned by track_evidence.
            source:      Source metadata (e.g. author, title, year, url).
        """
        self._source_links[evidence_id] = dict(source)

    # ------------------------------------------------------------------
    # Query operations
    # ------------------------------------------------------------------

    def score_evidence(self, evidence: dict) -> float:
        """Score evidence quality on a 0.0-1.0 scale.

        Scoring factors:
        - source_type weight (see _SOURCE_WEIGHTS)
        - explicit 'reliability' field (0-1) if provided (averaged with weight)
        - presence of 'text' field (+0.05 bonus, up to 1.0)

        Args:
            evidence: Evidence metadata dict.

        Returns:
            Quality score in [0.0, 1.0].
        """
        source_type = str(evidence.get("source_type", "unknown")).lower()
        base_weight = _SOURCE_WEIGHTS.get(source_type, 0.30)

        if "reliability" in evidence:
            reliability = max(0.0, min(1.0, float(evidence["reliability"])))
            base_score = (base_weight + reliability) / 2.0
        else:
            base_score = base_weight

        # Small bonus for having actual text content
        if evidence.get("text"):
            base_score = min(1.0, base_score + 0.05)

        return round(base_score, 6)

    def get_evidence_summary(self, claim_id: str) -> dict:
        """Get all evidence recorded for a claim.

        Returns:
            {
              "claim_id": str,
              "n_evidence": int,
              "mean_score": float,
              "evidence": [...]
            }
        """
        entries = list(self._store.get(claim_id, []))
        n = len(entries)
        mean_score = (sum(e.get("score", 0.0) for e in entries) / n) if n else 0.0

        # Attach source links where available
        enriched = []
        for entry in entries:
            e = dict(entry)
            eid = e.get("evidence_id", "")
            if eid in self._source_links:
                e["source"] = self._source_links[eid]
            enriched.append(e)

        return {
            "claim_id": claim_id,
            "n_evidence": n,
            "mean_score": round(mean_score, 6),
            "evidence": enriched,
        }
