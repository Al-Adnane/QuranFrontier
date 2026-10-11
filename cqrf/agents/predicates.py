"""
Typed symbolic layer: closed-world ontology + SymbolicPredicate + TDA features.
Translators may ONLY emit predicates whose terms exist in CLASSICAL_ONTOLOGY.
"""

from __future__ import annotations

from enum import Enum, IntEnum
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from pydantic import BaseModel, Field, field_validator


class EpistemicLevel(IntEnum):
    L0_SILENCE = 0
    L1_TEXTUAL = 1
    L2_EXEGESIS = 2
    L3_RHETORIC = 3
    L4_METRICS = 4
    L18_TOPOLOGY = 18
    L19_USUL_INDEX = 19
    L20_META = 20


class ClaimStatus(str, Enum):
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    EPISTEMIC_SILENCE = "EPISTEMIC_SILENCE"
    PENDING_REVIEW = "PENDING_REVIEW"
    TAFWID_TERMINAL = "TAFWID_TERMINAL"  # circuit breaker: human review


class PredicateModality(str, Enum):
    ABSOLUTE = "Absolute"
    CONTEXTUAL = "Contextual"
    PROBABLE = "Probable"
    ABROGATED_SLOT = "AbrogatedSlot"  # label only; not a naskh engine
    HYPOTHESIS = "Hypothesis"  # L4+ default


# Closed-world classical concept labels (index vocabulary — not exhaustive truth)
CLASSICAL_ONTOLOGY: Set[str] = {
    "Covenant", "Guidance", "Book", "Doubt", "Godwariness", "Faith",
    "Disbelief", "Hypocrisy", "Mercy", "Legal_Obligation_Label",
    "Structural_Relation", "Letter_Metric", "Abjad_Metric",
    "Asbab_Context", "Balaghah_Device", "Silence",
}


class TDAFeatures(BaseModel):
    betti_0: Optional[int] = None
    betti_1: Optional[int] = None
    persistence_interval: Optional[Tuple[float, float]] = None
    computed: bool = False


class SymbolicPredicate(BaseModel):
    predicate_name: str
    terms: List[str]
    epistemic_origin: EpistemicLevel
    modality: PredicateModality = PredicateModality.HYPOTHESIS
    ontology_hit: bool = True  # False if rejected by closed-world filter

    @field_validator("terms")
    @classmethod
    def terms_in_ontology(cls, v: List[str]) -> List[str]:
        unknown = [t for t in v if t not in CLASSICAL_ONTOLOGY]
        if unknown:
            raise ValueError(
                f"Closed-world ontology violation: unknown terms {unknown}. "
                "Translator may only use CLASSICAL_ONTOLOGY labels."
            )
        return v


class TypedEvidenceNode(BaseModel):
    level: EpistemicLevel
    raw_payload: Dict[str, Any] = Field(default_factory=dict)
    symbolic_predicates: List[SymbolicPredicate] = Field(default_factory=list)
    source_id: str
    kind: str = "index"


class ScholarlyReviewPacket(BaseModel):
    """API/UI shape for EPISTEMIC_SILENCE / TAFWID_TERMINAL."""
    status: ClaimStatus
    hypothesis_for_review: Optional[str] = None
    auxiliary_predicates: List[SymbolicPredicate] = Field(default_factory=list)
    primary_grounding: str = "silent_or_orthogonal"
    disposition: str = (
        "Hypothesis for human scholarly review only. "
        "Not tafsīr. Not a ruling. Not ijtihād by the machine."
    )
    tafwid_note: str = (
        "Where L1–L3 do not ground the auxiliary pattern, the matter is "
        "consigned to qualified human scholarship (and ultimately to Allah)."
    )


class AgenticState(BaseModel):
    query: str
    verse_keys: List[str] = Field(default_factory=list)
    execution_plan: List[EpistemicLevel] = Field(default_factory=list)
    gathered_evidence: List[TypedEvidenceNode] = Field(default_factory=list)
    current_synthesis: Optional[str] = None
    final_status: ClaimStatus = ClaimStatus.PENDING_REVIEW
    critic_feedback: Optional[str] = None
    epistemic_search_depth: int = 0
    max_epistemic_search_depth: int = 2
    review_packet: Optional[ScholarlyReviewPacket] = None

    def primary_nodes(self) -> List[TypedEvidenceNode]:
        return [e for e in self.gathered_evidence if e.level.value in (1, 2, 3)]

    def auxiliary_nodes(self) -> List[TypedEvidenceNode]:
        return [e for e in self.gathered_evidence if e.level.value >= 4]


class NeuroSymbolicTranslator:
    """
    Maps raw features → predicates ONLY via closed ontology membership.
    Does NOT invent theological meanings for barcodes.
    Default: emit only structural/index predicates when explicitly allowed.
    """

    # Allowed predicate names for auxiliary origins
    AUX_ALLOWED_NAMES = {
        "STRUCTURAL_RELATION_HYPOTHESIS",
        "METRIC_OBSERVATION",
        "INDEX_LABEL",
    }

    @classmethod
    def from_tda(
        cls,
        features: TDAFeatures,
        *,
        candidate_terms: Optional[List[str]] = None,
        allow_relation: bool = False,
    ) -> List[SymbolicPredicate]:
        """
        If allow_relation is False (default), TDA never emits thematic relations —
        only a metric observation that TDA ran. Thematic mapping requires
        explicit ontology terms AND allow_relation (research mode).
        """
        preds: List[SymbolicPredicate] = []
        preds.append(
            SymbolicPredicate(
                predicate_name="METRIC_OBSERVATION",
                terms=["Letter_Metric"],  # placeholder index term; not a theme claim
                epistemic_origin=EpistemicLevel.L18_TOPOLOGY,
                modality=PredicateModality.HYPOTHESIS,
            )
        )
        if allow_relation and features.betti_1 and features.betti_1 > 0 and candidate_terms:
            safe = [t for t in candidate_terms if t in CLASSICAL_ONTOLOGY]
            if len(safe) >= 2:
                preds.append(
                    SymbolicPredicate(
                        predicate_name="STRUCTURAL_RELATION_HYPOTHESIS",
                        terms=safe[:2],
                        epistemic_origin=EpistemicLevel.L18_TOPOLOGY,
                        modality=PredicateModality.PROBABLE,
                    )
                )
        return preds
