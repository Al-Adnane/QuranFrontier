#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Epistemic ontology for the async multi-agent state graph.

Three deliberate departures from a naive implementation:

1. **Agents never emit propositions.**  An :class:`EvidenceNode` carries either a
   structured :class:`Payload` (tensors, Betti arrays, parse trees) or a list of
   :class:`Atom`s that were produced by a *registered translator*.  Free prose is
   not a legal payload, so an LLM cannot paraphrase an interpretation into
   evidence.

2. **The relation vocabulary is closed.**  :data:`Relation` is an enum; a
   translator that cannot express its finding in these symbols must flag
   ``UNTRANSLABLE`` rather than approximate.  Silent approximation is how an
   auxiliary claim slips past the critic.

3. **Silence is a verdict, not a source.**  :data:`Status.SILENT` is a terminal
   answer-state carrying a required :class:`Silence` block, structurally barred
   from coexisting with a theological ruling.
"""

from __future__ import annotations

from enum import Enum, IntEnum
from typing import Annotated, Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Level(IntEnum):
    """Epistemic hierarchy. Lower number = higher authority.

    Mirrors :class:`math_framework.quran.isnad.Tier` for the primary kernel and
    extends to the full 20-level CQRF architecture.
    """

    L0_SILENCE = 0          # terminal verdict, never a source of evidence
    L1_TEXTUAL = 1
    L2_EXEGESIS = 2
    L3_RHETORIC = 3
    L4_METRICS = 4
    L5_SYNTACTIC_GRAPH = 5
    L6_INTRACORPUS_LINKS = 6
    L7_HISTORICAL_CODOLOGY = 7
    L8_VECTOR_EMBEDDINGS = 8
    L9_PHONETIC_PROSODY = 9
    L10_DEONTIC_LOGIC = 10
    L11_SEMANTIC_ONTOLOGY = 11
    L12_COMPARATIVE_SEMANTICS = 12
    L13_STRUCTURAL_MACRO = 13
    L14_SEMANTIC_FIELDS = 14
    L15_GRAMMATICAL_IKHTILAF = 15
    L16_ASBAB_GRAPH = 16
    L17_RECEPTION_HISTORY = 17
    L18_TOPOLOGICAL_DATA = 18
    L19_USUL_LOGIC = 19
    L20_META_TAFSIR = 20

    @property
    def is_primary(self) -> bool:
        """L1-L3: the foundational grounding tier."""
        return 1 <= int(self) <= 3

    @property
    def is_auxiliary(self) -> bool:
        """L4-L20: descriptive / auxiliary, never self-grounding."""
        return int(self) >= 4


class Status(str, Enum):
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    PENDING = "PENDING"
    SILENT = "SILENT"          # L1-L3 silent ⇒ no ruling issuable


class Relation(str, Enum):
    """Closed symbolic vocabulary shared by every translator."""
    THEMATIC_LINK = "thematic_link"
    ABROGATES = "abrogates"
    EXEMPLIFIES = "exemplifies"
    PRESUPPOSES = "presupposes"
    CAUSALLY_PRECEDES = "causally_precedes"
    SYNONYMOUS_WITH = "synonymous_with"



# ---------------------------------------------------------------------------
# Structured payloads — the ONLY thing a raw agent may emit
# ---------------------------------------------------------------------------
class Betti(BaseModel):
    """L18 persistent-homology summary: b_k over dimensions 0..d."""

    model_config = ConfigDict(frozen=True)
    betti: List[int] = Field(min_length=1)
    dimension: int = Field(ge=0, le=7)


class Cluster(BaseModel):
    """L8/L14 vector-space cluster descriptor."""

    model_config = ConfigDict(frozen=True)
    label: str
    size: int = Field(ge=0)
    centroid_norm: float = Field(ge=0.0)


class ParseTree(BaseModel):
    """L5/L15 syntactic structure: nodes and labelled edges."""

    model_config = ConfigDict(frozen=True)
    nodes: List[str]
    edges: List[Annotated[str, Field(pattern=r"^[^>]+->[^>]+$")]]


class Scalar(BaseModel):
    """L4-L7, L9-L13, L16-L17, L19-L20 scalar or vector metric."""

    model_config = ConfigDict(frozen=True)
    name: str
    value: Union[float, int, List[float]]


class Atom(BaseModel):
    """A closed-vocabulary first-order predicate instance.

    ``polarity=False`` represents ``¬relation(subject, obj)`` — the explicit
    form of denial.  Negation must be data, not prose, so that a contradicting
    auxiliary claim is expressible and therefore refutable by the solver.
    """

    model_config = ConfigDict(frozen=True)
    relation: Relation
    subject: str
    obj: str
    polarity: bool = True
    strength: float = Field(default=1.0, ge=0.0, le=1.0)



class Evidence(BaseModel):
    """One node produced by one agent for one query.

    Exactly one of ``payload`` (raw structure) or ``atoms`` (translated
    symbolic form) must be present — a node cannot carry both, because that
    would let a translator's output shadow its own source data.
    """

    model_config = ConfigDict(frozen=True)
    level: Level
    source_id: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
    payload: Optional[BaseModel] = None
    atoms: Optional[List[Atom]] = None
    translator: Optional[str] = None      # registered translator id, if any
    translator_hash: Optional[str] = None # folds into the claim code_hash

    @model_validator(mode="after")
    def _exactly_one_form(self) -> "Evidence":
        has_payload = self.payload is not None
        has_atoms = bool(self.atoms)
        if has_payload and has_atoms:
            raise ValueError("Evidence may carry a payload XOR translated atoms, never both")
        if not has_payload and not has_atoms:
            raise ValueError("Evidence must carry a payload or translated atoms")
        if has_atoms and not self.translator:
            raise ValueError("Atoms require a registered translator id")
        if self.level.is_auxiliary and has_payload and not self.translator:
            raise ValueError("Auxiliary payload must declare a translator before use")
        return self


class Silence(BaseModel):
    """Required companion of ``Status.SILENT`` — epistemic humility, schema-enforced."""

    model_config = ConfigDict(frozen=True)
    scope: str = Field(min_length=1)
    queried_primary: List[Level]
    prohibition: str


class Ruling(BaseModel):
    """Only permitted when the critic returns VALIDATED."""

    model_config = ConfigDict(frozen=True)
    text: str = Field(min_length=1)
    grounded_by: List[Level] = Field(min_length=1)


class State(BaseModel):
    """Shared, versioned memory of one orchestrator run."""

    query: str = Field(min_length=1)
    plan: List[Level] = Field(default_factory=list)
    evidence: List[Evidence] = Field(default_factory=list)
    synthesis: Optional[str] = None
    status: Status = Status.PENDING
    feedback: Optional[str] = None
    silence: Optional[Silence] = None
    ruling: Optional[Ruling] = None
    iteration: int = Field(default=0, ge=0)
    primary_queried: bool = False   # were L1-L3 actually consulted this run?


    @model_validator(mode="after")
    def _status_invariants(self) -> "State":
        if self.status is Status.SILENT and self.silence is None:
            raise ValueError("SILENT status requires a Silence block")
        if self.status is Status.SILENT and self.ruling is not None:
            raise ValueError("SILENT status forbids a theological ruling")
        if self.status is Status.VALIDATED and self.ruling is None:
            raise ValueError("VALIDATED status requires a grounded ruling")
        if self.status is Status.VALIDATED and self.silence is not None:
            raise ValueError("VALIDATED status forbids a Silence block")
        return self


__all__ = [
    "Level", "Status", "Relation",
    "Betti", "Cluster", "ParseTree", "Scalar",
    "Atom", "Evidence", "Silence", "Ruling", "State",
]
