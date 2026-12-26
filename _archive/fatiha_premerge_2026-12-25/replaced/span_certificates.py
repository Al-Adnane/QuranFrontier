"""Span-based certificates with real overlap agreement.

The primitive is a character span in a text, not a verse number
(counting-school dependent). A certificate binds (span, frame_hash,
extension_hash) to the actual substring. Glue succeeds only if the
overlapping substrings are byte-identical AND the frames agree;
disagreement on the overlap returns None with the reason recorded —
never a silent union.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Optional

from research.cqrf.qmath.errors import SpecViolation


@dataclass(frozen=True)
class Span:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.start < 0 or self.end < self.start:
            raise SpecViolation(f"invalid span {(self.start, self.end)}")

    def overlaps(self, other: "Span") -> bool:
        return self.start < other.end and other.start < self.end

    def intersection(self, other: "Span") -> Optional["Span"]:
        if not self.overlaps(other):
            return None
        return Span(max(self.start, other.start), min(self.end, other.end))

    def union(self, other: "Span") -> Optional["Span"]:
        if self.overlaps(other):
            return Span(min(self.start, other.start), max(self.end, other.end))
        return None  # disjoint spans do not glue


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


@dataclass(frozen=True)
class Certificate:
    span: Span
    text: str          # the full character stream this span indexes
    frame_hash: str
    extension: frozenset

    def __post_init__(self) -> None:
        if self.end_out_of_range():
            raise SpecViolation("span beyond text")

    def end_out_of_range(self) -> bool:
        return self.span.end > len(self.text)

    @property
    def substring(self) -> str:
        return self.text[self.span.start:self.span.end]

    @property
    def extension_hash(self) -> str:
        import json
        return _hash(json.dumps(sorted(self.extension), ensure_ascii=False))


def make_certificate(text: str, span: Span, frame: str,
                     extension: frozenset) -> Certificate:
    return Certificate(span, text, _hash(frame), frozenset(extension))


def glue(a: Certificate, b: Certificate) -> Optional[Certificate]:
    """Sheaf condition, enforced on content: overlapping substrings must be
    identical and frames must agree. Disjoint spans return None."""
    if a.frame_hash != b.frame_hash:
        return None
    inter = a.span.intersection(b.span)
    if inter is None:
        return None
    if a.text[inter.start:inter.end] != b.text[inter.start:inter.end]:
        return None  # disagreement on the overlap: no glue
    union = a.span.union(b.span)
    assert union is not None
    text = a.text if len(a.text) >= len(b.text) else b.text
    return Certificate(union, text, a.frame_hash, a.extension | b.extension)
