#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Muḥākam — the arbiter that enforces the Epistemological Isolation Rule.

The uṣūl al-fiqh tradition resolved disagreement with ranked principles rather
than by averaging opinions.  This module turns those principles into executable
checks so that agent output is admitted, quarantined, or rejected *before* it
can touch the corpus.

Executed principles
-------------------
R1  naṣṣ         Naṣẓ overrides qiyās. No lower tier may write into SOURCE.
R2  izāla        Isolation. AUXILIARY may never write to SOURCE/TRANSMITTED/DERIVED.
R3  isnād        A TRANSMITTED claim requires a non-empty chain.
R4  jarḥ wa taʿdīl  A grade is required and must be a recognised rijāl grade.
R5  sanad         A DERIVED/AUXILIARY claim requires computed_by + code_hash + corpus_hash.
R6  muzāla       Provenance modes never mix: transmitted claims carry no computed_by.
R7  takdīb       Ḍaʿīf transmission cannot overrule Ṣaḥīḥ / Mutawātir.
R8  nāsikh       A supersession edge must point at a claim in a tier ≤ its own.

Every check returns a :class:`Verdict` carrying the rule that fired, so an
arbiter decision is itself auditable.  Nothing here issues a theological
ruling; the arbiter only guards *provenance and precedence*.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .isnad import GRADES, Claim, Tier, normalize_grade


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    arabic: str
    principle: str


RULES: Dict[str, Rule] = {
    "R1": Rule("R1", "nasz_overrides_qiyas", "naṣṣ", "Naṣẓ overrides qiyās; lower tiers never write into SOURCE."),
    "R2": Rule("R2", "isolation", "izāla", "AUXILIARY is descriptive and never feeds back upward."),
    "R3": Rule("R3", "isnad_required", "isnād", "TRANSMITTED claims require a non-empty chain of transmission."),
    "R4": Rule("R4", "gradability", "jarḥ wa taʿdīl", "A recognised rijāl grade is required for transmitted claims."),
    "R5": Rule("R5", "computation_provenance", "sanad", "Computed claims require agent, code hash and corpus hash."),
    "R6": Rule("R6", "no_provenance_mixing", "muzāla", "Transmitted and computed provenance never mix."),
    "R7": Rule("R7", "weak_cannot_override_strong", "takdīb", "Ḍaʿīf cannot overrule Ṣaḥīḥ or Mutawātir."),
    "R8": Rule("R8", "supersession_consistency", "nāsikh", "A supersession edge must not climb above its own tier."),
}

# Grades too weak to overrule the strong ones (R7).
_STRONG_GRADES = frozenset({"mutawātir", "ṣaḥīḥ"})
_WEAK_GRADES = frozenset({"ḍaʿīf"})


@dataclass
class Verdict:
    admitted: bool
    rule_id: Optional[str] = None
    reason: str = ""

    @property
    def rule(self) -> Optional[Rule]:
        return RULES.get(self.rule_id) if self.rule_id else None

    def to_dict(self) -> Dict:
        return {
            "admitted": self.admitted,
            "rule_id": self.rule_id,
            "rule_name": self.rule.name if self.rule else None,
            "arabic": self.rule.arabic if self.rule else None,
            "reason": self.reason,
        }


def _ok(reason: str = "conforms to guardrail") -> Verdict:
    return Verdict(True, None, reason)



class Muhakam:
    """The arbiter. Every agent write passes through :meth:`admit`."""

    def __init__(self, *, strict: bool = True):
        self.strict = strict
        self.log: List[Dict] = []
        self._by_id: Dict[str, Claim] = {}
        self._accepted: List[Claim] = []
        self._transmitted: Dict[Tuple[str, str], List[Claim]] = {}

    # -- tier-level write checks ---------------------------------------
    def check_write(self, actor_tier: Tier, target_tier: Tier) -> Verdict:
        """R1/R2 — an agent may only write to its own tier or below."""
        if target_tier is Tier.SOURCE and actor_tier is not Tier.SOURCE:
            return Verdict(False, "R1", f"{actor_tier.label} cannot write into SOURCE (naṣẓ).")
        if actor_tier is Tier.AUXILIARY and target_tier is not Tier.AUXILIARY:
            return Verdict(False, "R2", f"AUXILIARY cannot write into {target_tier.label}.")
        if int(actor_tier) > int(target_tier):
            return Verdict(False, "R2", f"{actor_tier.label} may not write upward into {target_tier.label}.")
        return _ok()

    # -- claim admission ------------------------------------------------
    def admit(self, claim: Claim, *, against: Optional["Muhakam"] = None) -> Verdict:
        v = self._admit(claim, self if against is None else against)
        self.log.append({"claim_id": claim.claim_id, **v.to_dict()})
        return v

    def _admit(self, claim: Claim, ref: "Muhakam") -> Verdict:
        # R3 — transmitted claims need a chain.
        if claim.tier is Tier.TRANSMITTED and not claim.isnad:
            return Verdict(False, "R3", "TRANSMITTED claim has an empty isnād.")

        # R4 — grade must be recognised.
        if claim.tier is Tier.TRANSMITTED:
            if not claim.grade:
                return Verdict(False, "R4", "TRANSMITTED claim has no grade.")
            if normalize_grade(claim.grade) not in GRADES:
                return Verdict(False, "R4", f"Unrecognised grade {claim.grade!r}.")


        # R7 — a weak transmission cannot overrule a strong one on the same subject/key.
        if claim.tier is Tier.TRANSMITTED and claim.grade in _WEAK_GRADES:
            for other in ref.transmitted_for(claim.subject, claim.key):
                if other.grade in _STRONG_GRADES:
                    return Verdict(
                        False, "R7",
                        f"Ḍaʿīf claim cannot overrule {other.grade} on {claim.subject}:{claim.key}.",
                    )

        # R5 — computed claims need full provenance.
        if claim.is_computed():
            missing = [
                n for n, v in (("computed_by", claim.computed_by),
                               ("code_hash", claim.code_hash),
                               ("corpus_hash", claim.corpus_hash)) if not v
            ]
            if missing:
                return Verdict(False, "R5", "Missing provenance: " + ", ".join(missing))

        # R6 — provenance modes never mix.
        if claim.is_transmitted() and claim.computed_by:
            return Verdict(False, "R6", "TRANSMITTED claim carries computed_by.")
        if claim.is_computed() and claim.isnad:
            return Verdict(False, "R6", "Computed claim carries an isnād; the modes do not mix.")

        # R8 — supersession must not climb above its own tier.
        if claim.supersedes:
            base = ref.by_id.get(claim.supersedes)
            if base is None:
                return Verdict(False, "R8", f"Supersession target {claim.supersedes!r} unknown.")
            if int(base.tier) < int(claim.tier):
                return Verdict(
                    False, "R8",
                    f"{claim.tier.label} may not supersede higher-tier {base.tier.label}.",
                )

        return _ok()

    # -- registry -------------------------------------------------------
    @property
    def by_id(self) -> Dict[str, Claim]:
        return self._by_id

    def transmitted_for(self, subject: str, key: str) -> List[Claim]:
        return self._transmitted.get((subject, key), [])

    def seal(self, claims: List[Claim]) -> "Muhakam":
        """Admit a batch, keeping an index for later precedence checks."""
        for c in claims:
            if self.admit(c).admitted:
                self._accepted.append(c)
                self._by_id[c.claim_id] = c
                if c.tier is Tier.TRANSMITTED:
                    self._transmitted.setdefault((c.subject, c.key), []).append(c)
        return self

    @property
    def accepted(self) -> List[Claim]:
        return self._accepted

    @property
    def rejected(self) -> List[Dict]:
        return [e for e in self.log if not e["admitted"]]

    def report(self) -> Dict:
        return {
            "strict": self.strict,
            "rules": {k: {"name": r.name, "arabic": r.arabic, "principle": r.principle}
                      for k, r in RULES.items()},
            "admitted": len(self.accepted),
            "rejected": len(self.rejected),
            "rejections": self.rejected,
        }


__all__ = ["Rule", "RULES", "Verdict", "Muhakam"]
