"""Records: readings, loci, utterances, claims, grades, cell statuses."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, FrozenSet, Optional, Tuple

from .errors import SpecViolation


class Force(Enum):
    ASSERT = "assert"
    REQUEST = "request"
    COMMAND = "command"
    PROHIBIT = "prohibit"
    ASK = "ask"
    SWEAR = "swear"
    CALL = "call"


class Basis(Enum):
    QUOTED = "quoted"                       # the source says it
    INFERRED = "inferred"                   # read off the source by this project
    ASSUMPTION = "modelling assumption"     # no source; needed for the model


class Status(Enum):
    ATTESTED = "attested"
    SOURCE_SILENT = "source silent"
    UNMODELED = "unmodeled"
    STRUCTURAL = "structural"
    BASE = "base"
    NOT_REPRESENTABLE = "not representable"


_TRANS = {"mutawatir": 3, "mashhur": 2, "ahad": 1}
_IND = {"qati": 2, "zanni": 1}
_ATTR = {Basis.QUOTED: 3, Basis.INFERRED: 2, Basis.ASSUMPTION: 1}


@dataclass(frozen=True)
class Grade:
    """A point in a product of partial orders. ``None`` means ungraded, and ungraded is
    comparable only with ungraded. There is deliberately no conversion to a number."""
    transmission: Optional[str]
    indication: Optional[str]
    attribution: Basis

    def __post_init__(self) -> None:
        if self.transmission is not None and self.transmission not in _TRANS:
            raise SpecViolation(f"unknown transmission grade {self.transmission!r}")
        if self.indication is not None and self.indication not in _IND:
            raise SpecViolation(f"unknown indication grade {self.indication!r}")

    def __le__(self, o: "Grade") -> bool:
        def le(a: Any, b: Any, rank: Any) -> bool:
            if a is None or b is None:
                return a is b
            return rank[a] <= rank[b]
        return (le(self.transmission, o.transmission, _TRANS)
                and le(self.indication, o.indication, _IND)
                and le(self.attribution, o.attribution, _ATTR))

    def compare(self, o: "Grade") -> str:
        a, b = self <= o, o <= self
        return "=" if a and b else "<" if a else ">" if b else "∥"

    def __float__(self) -> float:
        raise SpecViolation("a grade is not a number")


@dataclass(frozen=True)
class Utterance:
    """What the text does. It never enters a theory."""
    id: str
    locus: str
    readings: FrozenSet[str]
    force: Force
    content: Optional[Any]
    basis: Basis
    evidence: str


@dataclass(frozen=True)
class Claim:
    """What a source states about the text."""
    id: str
    locus: str
    readings: FrozenSet[str]
    layer: str
    formula: Any
    source: Optional[str]
    passage: Optional[str]
    quotation: Optional[str]
    school: Optional[str]
    grade: Grade
    meaning: str

    @property
    def basis(self) -> Basis:
        return self.grade.attribution

    def __post_init__(self) -> None:
        if not self.readings:
            raise SpecViolation(f"{self.id}: no reading")
        sourced = (self.source, self.passage, self.quotation)
        if self.basis is Basis.ASSUMPTION:
            if any(sourced):
                raise SpecViolation(f"{self.id}: an assumption cannot cite a source")
        elif not all(sourced):
            raise SpecViolation(f"{self.id}: source, passage and quotation are all required")
        if self.school is not None and not self.passage:
            raise SpecViolation(f"{self.id}: a school position needs a cited passage")


@dataclass(frozen=True)
class Cell:
    locus: str
    layer: str
    status: Status
    evidence: Tuple[str, ...] = ()
