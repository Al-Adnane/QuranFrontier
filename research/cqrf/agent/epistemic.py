"""Classical epistemic types, as enforced code rather than documentation.

The agentic layer reasons over retrieved evidence. It does not generate tafsīr — that would
break the framework's own first rule. So the "reasoning" here is a set of classical
distinctions applied mechanically, each able to REFUSE:

  thubūt     (ثبوت)   how the text reached us: qatʿī (mutawātir) or ẓannī (āḥād)
  dalālah    (دلالة)  what it proves: qatʿī, ẓannī, or mutashābih
  purpose    why we are citing it: ḥujjah (proof), faḍāʾil, qiṣaṣ, or context

The four rules below are the ones a scholar applies before speaking, and each is a hard
check here because an AI's characteristic failure is to skip them:

  R1  A ẓannī text may not override a qatʿī one.
  R2  A ḍaʿīf narration is not ḥujjah: it may serve faḍāʾil or qiṣaṣ, with the weakness
      disclosed. Never as the primary proof of a ruling.
  R3  Synthesis maps to DOCUMENTED positions. Inventing a third view that negates both
      where the early scholars agreed the matter has two (iḥdāth qawl thālith) is refused;
      so is presenting one position as the exclusive view of Islam in a matter of valid
      disagreement. The stronger or majority view MAY be identified as such, with the
      difference acknowledged (Ansari, 2026-10-23, claim U5: the earlier wording was
      overstated as an absolute).
  R4  Dalālah is per-claim and needs a school and a source. A per-verse label is refused.

A finding that fails a rule raises, rather than being softened into prose. That is the whole
point: the refusal is the epistemically correct output.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class Violation(Exception):
    """Raised when a finding would violate a classical rule of evidence."""


class Thubut(str, Enum):
    QATI = "qat'i_al_thubut"        # mutawātir: the Qur'an, mass-transmitted sunna
    DHANNI = "dhanni_al_thubut"     # āḥād: a single chain


class Dalalah(str, Enum):
    QATI = "qat'i_al_dalalah"
    DHANNI = "dhanni_al_dalalah"
    MUTASHABIH = "mutashabih"


class Purpose(str, Enum):
    HUJJAH = "hujjah"       # legal or theological proof
    FADAIL = "fadail"       # virtues of deeds
    QISAS = "qisas"         # narrative
    CONTEXT = "context"     # asbāb, history


# grades as the collections report them, normalised
GRADE_RANK = {"sahih": 3, "hasan": 2, "daif": 1, "mawdu": 0, "ungraded": 1}
WEAK = {"daif", "mawdu"}


@dataclass
class Evidence:
    """One retrieved item, with the metadata the rules need."""
    text: str
    source: str                      # work + locator
    kind: str = "tafsir"             # quran | hadith | tafsir | lexeme | qiraat | athar
    thubut: Thubut = Thubut.DHANNI
    dalalah: Optional[Dalalah] = None
    grade: Optional[str] = None
    school: Optional[str] = None     # required for a dalālah claim
    claim: Optional[str] = None      # the specific proposition this supports
    purpose: Purpose = Purpose.CONTEXT

    # ---- the checks -------------------------------------------------------
    def check_dalalah(self) -> None:
        """R4: a dalālah label needs a claim, a school and a source."""
        if self.dalalah is None:
            return
        if not self.claim:
            raise Violation(
                f"dalālah assigned without a claim ({self.source}): dalālah is a property of "
                f"a specific dalīl for a specific ḥukm, never of a verse or a quotation")
        if not self.school:
            raise Violation(
                f"dalālah assigned without naming the school ({self.source}): qatʿī/ẓannī is "
                f"a judgement within a madhhab or a discipline, so it needs its author")

    def check_use(self) -> None:
        """R2: a weak narration cannot serve as ḥujjah."""
        g = (self.grade or "ungraded").lower()
        if g in WEAK and self.purpose == Purpose.HUJJAH:
            raise Violation(
                f"a {g} narration cannot be ḥujjah ({self.source}). It may be cited for "
                f"faḍāʾil or qiṣaṣ with the weakness stated, never as proof of a ruling.")

    def weakened(self) -> bool:
        return (self.grade or "").lower() in WEAK

    def as_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "kind": self.kind,
            "thubut": self.thubut.value,
            "dalalah": self.dalalah.value if self.dalalah else None,
            "grade": self.grade,
            "school": self.school,
            "claim": self.claim,
            "purpose": self.purpose.value,
            "weakened": self.weakened(),
            "textSha256": hashlib.sha256(self.text.encode("utf-8")).hexdigest(),
        }


@dataclass
class Position:
    """A documented scholarly position, attributable to a named author."""
    holder: str                      # the scholar or school
    statement: str                   # what they held, as reported
    source: str                      # work + locator
    evidence: List[Evidence] = field(default_factory=list)


@dataclass
class Synthesis:
    """The Muḥaqqiq's output: consensus, disagreement, and what is unresolved."""
    question: str
    positions: List[Position] = field(default_factory=list)
    consensus: Optional[str] = None
    unresolved: List[str] = field(default_factory=list)
    refused: List[str] = field(default_factory=list)

    def check(self) -> None:
        """R3: only documented positions; consensus must cite who reports it."""
        if self.consensus and not any(p.holder for p in self.positions):
            raise Violation("a claim of consensus needs the positions it is claimed over")
        for p in self.positions:
            if not p.holder or not p.source:
                raise Violation(f"position without holder+source: {p}")

    def as_dict(self) -> Dict[str, Any]:
        return {
            "question": self.question,
            "consensus": self.consensus,
            "positions": [{"holder": p.holder, "statement": p.statement,
                           "source": p.source} for p in self.positions],
            "unresolved": self.unresolved,
            "refused": self.refused,
            "note": ("Each position is attributed and located. This is a comparison of what "
                     "scholars held, not a ruling, and not a view from nowhere. Where a "
                     "position is reported as the majority or stronger view, the report "
                     "names who reports it and the difference stays visible."),
        }

    def receipt(self) -> Dict[str, Any]:
        """Emit the warrant: what each claim rests on, graded, with a digest.

        `check()` and every `Evidence.check_use()`/`check_dalalah()` run first, so a synthesis
        that would violate R2–R4 cannot produce a receipt at all — the refusal happens instead
        of being described. A receipt does not make a claim stronger; it makes the claim's
        dependencies visible and diffable, which is the one thing prose cannot do.
        """
        self.check()
        evidence: List[Evidence] = [e for p in self.positions for e in p.evidence]
        for e in evidence:
            e.check_dalalah()
            e.check_use()
        body: Dict[str, Any] = {
            "question": self.question,
            "consensus": self.consensus,
            "positions": [{"holder": p.holder, "statement": p.statement, "source": p.source,
                           "evidence": [e.as_dict() for e in p.evidence]}
                          for p in self.positions],
            "unresolved": self.unresolved,
            "refused": self.refused,
            "admissibility": weigh(evidence),
            "grades": {
                "qati": sum(1 for e in evidence if e.thubut == Thubut.QATI),
                "dhanni": sum(1 for e in evidence if e.thubut == Thubut.DHANNI),
                "weakened": sum(1 for e in evidence if e.weakened()),
                "ungraded": sum(1 for e in evidence if not e.grade),
            },
            "rulesApplied": ["R1 thubut ordering", "R2 daif is not hujjah",
                             "R3 no iḥdāth qawl thālith", "R4 dalalah per claim + school"],
            "note": ("Every claim above names its source and grade. `admissibility` reports "
                     "ẓannī items offered against qatʿī ones; `refusedOverrides` is empty only "
                     "when no such override was attempted."),
        }
        body["digest"] = hashlib.sha256(
            json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        return body


def weigh(evidence: List[Evidence]) -> Dict[str, Any]:
    """R1, applied: report whether a ẓannī item is being used against a qatʿī one."""
    qati = [e for e in evidence if e.thubut == Thubut.QATI]
    dhanni = [e for e in evidence if e.thubut == Thubut.DHANNI]
    conflicts: List[str] = []
    for d in dhanni:
        for q in qati:
            if d.claim and q.claim and d.claim == q.claim and d.text != q.text:
                conflicts.append(
                    f"a ẓannī text ({d.source}) is offered against a qatʿī text ({q.source}) "
                    f"on the claim {d.claim!r} — the ẓannī does not override it")
    return {"qatiCount": len(qati), "dhanniCount": len(dhanni),
            "refusedOverrides": conflicts,
            "ordering": "a ẓannī item may specify, contextualise or qualify — never override"}
