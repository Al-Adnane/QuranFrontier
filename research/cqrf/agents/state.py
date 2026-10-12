"""Shared agentic state — Pydantic, strict epistemic typing."""

from __future__ import annotations

from enum import Enum, IntEnum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class EpistemicLevel(IntEnum):
    """Lower number = higher authority."""
    L0_SILENCE = 0          # humility: tradition silent / no ruling
    L1_TEXTUAL = 1
    L2_EXEGESIS = 2
    L3_RHETORIC = 3
    L4_METRICS = 4
    L5_SYNTAX = 5
    L8_EMBEDDINGS = 8
    L13_RING = 13
    L14_FIELDS = 14
    L16_ASBAB = 16
    L18_TDA = 18
    L19_USUL = 19
    L20_META = 20


class ClaimStatus(str, Enum):
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    PENDING_REVIEW = "PENDING_REVIEW"
    HUMILITY_SILENCE = "HUMILITY_SILENCE"  # L0 path


class EvidenceKind(str, Enum):
    TEXT = "text"
    CITATION = "citation"
    METRIC = "metric"
    INDEX = "index"              # descriptive index, not a ruling
    HYPOTHESIS = "hypothesis"  # structural hypothesis only
    SILENCE = "silence"


class EvidenceNode(BaseModel):
    level: EpistemicLevel
    kind: EvidenceKind
    content: str
    source_id: str
    # Structural confidence only (retrieval/compute quality) — NOT spiritual certainty
    compute_confidence: float = Field(ge=0.0, le=1.0, default=1.0)
    payload: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("content")
    @classmethod
    def no_ruling_language(cls, v: str) -> str:
        lowered = v.lower()
        banned = (
            "derived ruling", "auto fatwa", "issues a hukm", "obligatory that you",
            "therefore it is haram", "therefore it is wajib",
        )
        for b in banned:
            if b in lowered:
                raise ValueError(f"Evidence content may not contain ruling language: {b!r}")
        return v


class SilenceReport(BaseModel):
    """Epistemic humility: computational suggestion without L1–L3 warrant."""
    computational_suggestion: str
    primary_status: str = "silent_or_insufficient"
    disposition: str = (
        "No theological ruling or binding interpretation may be issued. "
        "Consult qualified traditional scholarship."
    )


class AgenticState(BaseModel):
    query: str
    verse_keys: List[str] = Field(default_factory=list)
    execution_plan: List[EpistemicLevel] = Field(default_factory=list)
    gathered_evidence: List[EvidenceNode] = Field(default_factory=list)
    current_synthesis: Optional[str] = None
    final_status: ClaimStatus = ClaimStatus.PENDING_REVIEW
    critic_feedback: Optional[str] = None
    silence: Optional[SilenceReport] = None
    iteration: int = 0

    def primary_evidence(self) -> List[EvidenceNode]:
        return [e for e in self.gathered_evidence if e.level.value in (1, 2, 3)]

    def auxiliary_evidence(self) -> List[EvidenceNode]:
        return [e for e in self.gathered_evidence if e.level.value >= 4]
