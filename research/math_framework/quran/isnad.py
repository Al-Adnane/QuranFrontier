#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Isnād-typed claim model — provenance primitive for the CQRF framework.

The Islamic scholarly tradition solved data provenance with the *isnād*: an
explicit, gradable chain of transmission.  This module formalises that chain so
that every claim the agents produce carries an auditable pedigree.

Four epistemic tiers mirror the classical order of ʿulūm al-Qurʾān::

    SOURCE        naṣẓ — the revealed text and the ten qirāʾāt sabīlah.
                  Immutable, append-only, never inferred from below.
    TRANSMITTED   athar / riwāyah — tafsīr, asbāb al-nuzūl, qirāʾāt riwāyah.
                  Requires an isnād and a grade (ṣaḥīḥ / ḥasan / ḍaʿīf / ...).
    DERIVED       qiyās / raʾy — rhetoric, uṣūl logic, structural analysis.
                  Requires the rule set and code hash that produced it.
    AUXILIARY     aʿrāḍ / ḥisāb — Σ28 counts, abjad, Zipf, TDA, embeddings.
                  Descriptive only; may never feed back into the tiers above.

Authority runs SOURCE ≻ TRANSMITTED ≻ DERIVED ≫ AUXILIARY (rank 0 > 1 > 2 > 3).

Nothing here judges theology.  It records *where a value came from* and lets
:class:`math_framework.quran.muhakam.Muhakam` enforce the isolation rule.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from enum import IntEnum
from typing import Dict, List, Optional, Tuple


class Tier(IntEnum):
    """Epistemic tier. Lower rank = higher authority."""

    SOURCE = 0
    TRANSMITTED = 1
    DERIVED = 2
    AUXILIARY = 3

    @property
    def label(self) -> str:
        return self.name

    @property
    def arabic(self) -> str:
        return {
            Tier.SOURCE: "naṣẓ",
            Tier.TRANSMITTED: "athar",
            Tier.DERIVED: "qiyās",
            Tier.AUXILIARY: "aʿrāḍ",
        }[self]


# Grades recognised by the rijāl / hadith methodology used in this repo.
GRADES: Tuple[str, ...] = (
    "mutawātir", "ṣaḥīḥ", "ḥasan", "mashhūr", "akhbār", "ṣīghat", "ḍaʿīf",
)

# ASCII / un-diacriticised aliases accepted on input, mapped to the canonical form.
_GRADE_ALIASES: Dict[str, str] = {
    "mutawatir": "mutawātir", "mutawātir": "mutawātir",
    "sahih": "ṣaḥīḥ", "ṣaḥīḥ": "ṣaḥīḥ", "sahīh": "ṣaḥīḥ",
    "hasan": "ḥasan", "ḥasan": "ḥasan",
    "mashhur": "mashhūr", "mashhūr": "mashhūr",
    "akhbar": "akhbār", "akhbār": "akhbār",
    "sighat": "ṣīghat", "ṣīghat": "ṣīghat",
    "daif": "ḍaʿīf", "ḍaʿīf": "ḍaʿīf", "daʿif": "ḍaʿīf",
}


def normalize_grade(grade: Optional[str]) -> Optional[str]:
    """Fold ASCII and variant spellings onto the canonical rijāl grade."""
    if grade is None:
        return None
    g = grade.strip()
    return _GRADE_ALIASES.get(g, _GRADE_ALIASES.get(g.lower(), g))



@dataclass
class Link:
    """One link in an isnād — a transmitted work and its author."""

    work: str
    author: str
    death_hijri: Optional[int] = None
    book: Optional[str] = None
    volume: Optional[int] = None
    page: Optional[int] = None
    note: Optional[str] = None

    def to_dict(self) -> Dict:
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class Claim:
    """A single auditable assertion about the corpus.

    ``transmitted`` claims carry an ``isnad`` and a ``grade``.
    ``computed``   claims carry ``computed_by``, ``code_hash`` and ``corpus_hash``.
    The two never mix — that is the Epistemological Isolation Rule made
    machine-checkable.
    """

    claim_id: str
    tier: Tier
    subject: str                     # e.g. "2:189" or "surah:2"
    key: str                         # e.g. "tafsir_tabari"
    value: object
    isnad: List[Link] = field(default_factory=list)
    grade: Optional[str] = None
    computed_by: Optional[str] = None
    code_hash: Optional[str] = None
    corpus_hash: Optional[str] = None
    rule_set: Optional[str] = None    # for DERIVED claims: which uṣūl rules fired
    created_at: Optional[str] = None
    supersedes: Optional[str] = None  # nāsikh/mansūkh style supersession edge
    notes: Optional[str] = None

    # ------------------------------------------------------------------
    def is_transmitted(self) -> bool:
        return self.tier is Tier.TRANSMITTED

    def is_computed(self) -> bool:
        return self.tier in (Tier.DERIVED, Tier.AUXILIARY)

    def pedigree(self) -> Tuple[str, ...]:
        """Isnād author chain, oldest first."""
        return tuple(link.author for link in reversed(self.isnad))

    def content_hash(self) -> str:
        """Deterministic hash of the claim body (provenance excluded)."""
        body = json.dumps(
            {
                "tier": int(self.tier),
                "subject": self.subject,
                "key": self.key,
                "value": self.value,
                "isnad": [l.to_dict() for l in self.isnad],
                "grade": self.grade,
                "computed_by": self.computed_by,
                "code_hash": self.code_hash,
                "corpus_hash": self.corpus_hash,
                "rule_set": self.rule_set,
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        return "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict:
        d = asdict(self)
        d["tier"] = self.tier.label
        d["tier_rank"] = int(self.tier)
        d["tier_arabic"] = self.tier.arabic
        d["content_hash"] = self.content_hash()
        d["pedigree"] = list(self.pedigree())
        return d


# ---------------------------------------------------------------------------
# Constructors
# ---------------------------------------------------------------------------
def transmitted_claim(
    subject: str,
    key: str,
    value: object,
    isnad: List[Link],
    grade: str,
    *,
    created_at: Optional[str] = None,
    notes: Optional[str] = None,
) -> Claim:
    """Build a TRANSMITTED-tier claim from an authenticated chain."""
    return Claim(
        claim_id=f"t:{subject}:{key}",
        tier=Tier.TRANSMITTED,
        subject=subject,
        key=key,
        value=value,
        isnad=isnad,
        grade=normalize_grade(grade),
        created_at=created_at,
        notes=notes,
    )


def computed_claim(
    tier: Tier,
    subject: str,
    key: str,
    value: object,
    *,
    computed_by: str,
    code_hash: str,
    corpus_hash: str,
    rule_set: Optional[str] = None,
    created_at: Optional[str] = None,
    notes: Optional[str] = None,
) -> Claim:
    """Build a DERIVED or AUXILIARY claim from a deterministic computation."""
    if tier not in (Tier.DERIVED, Tier.AUXILIARY):
        raise ValueError(f"computed claims must be DERIVED/AUXILIARY, got {tier}")
    prefix = "d" if tier is Tier.DERIVED else "a"
    return Claim(
        claim_id=f"{prefix}:{subject}:{key}",
        tier=tier,
        subject=subject,
        key=key,
        value=value,
        computed_by=computed_by,
        code_hash=code_hash,
        corpus_hash=corpus_hash,
        rule_set=rule_set,
        created_at=created_at,
        notes=notes,
    )


def corpus_hash_of(raw: bytes) -> str:
    """Content-address a corpus blob so old results stay valid beside new ones."""
    return "sha256:" + hashlib.sha256(raw).hexdigest()


__all__ = [
    "Tier",
    "GRADES",
    "normalize_grade",
    "Link",
    "Claim",
    "transmitted_claim",
    "computed_claim",
    "corpus_hash_of",
]


