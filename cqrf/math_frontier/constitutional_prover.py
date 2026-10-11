
"""Constitutional theorem-proving wrapper.

Heuristic generation is auxiliary. Validation requires external formal tools.
Status never jumps to MACHINE_CHECKED without an external checker callback.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class AttemptStatus(str, Enum):
    OPEN = "OPEN"
    HEURISTIC = "HEURISTIC"
    PROOF_SKETCH = "PROOF_SKETCH"
    GAPS_REMAIN = "GAPS_REMAIN"
    REFUTED = "REFUTED"
    MACHINE_CHECKED = "MACHINE_CHECKED"  # only via external_checker True
    WITHDRAWN = "WITHDRAWN"


@dataclass
class ProofAttempt:
    problem_id: str
    statement: str
    domain: str
    status: AttemptStatus
    sketch: str = ""
    gaps: List[str] = field(default_factory=list)
    lean_goals: List[str] = field(default_factory=list)
    external_check: Optional[bool] = None
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "problem_id": self.problem_id,
            "statement": self.statement,
            "domain": self.domain,
            "status": self.status.value,
            "sketch": self.sketch,
            "gaps": self.gaps,
            "lean_goals": self.lean_goals,
            "external_check": self.external_check,
            "notes": self.notes,
            "constitution": (
                "MACHINE_CHECKED requires external_checker==True. "
                "Heuristic text alone is never a theorem."
            ),
        }


class ConstitutionalProver:
    """
    Pipeline:
      propose sketch -> list gaps -> optional Lean goal list -> external check
    Critic refuses MACHINE_CHECKED without external_checker.
    """

    def __init__(self, external_checker: Optional[Callable[[str], bool]] = None):
        self.external_checker = external_checker

    def propose(
        self,
        problem_id: str,
        statement: str,
        domain: str,
        sketch: str,
        gaps: Optional[List[str]] = None,
        lean_goals: Optional[List[str]] = None,
    ) -> ProofAttempt:
        gaps = gaps or ["GAP: sketch not machine-checked"]
        lean_goals = lean_goals or []
        status = AttemptStatus.PROOF_SKETCH if sketch else AttemptStatus.OPEN
        if gaps:
            status = AttemptStatus.GAPS_REMAIN if sketch else status
        return ProofAttempt(
            problem_id=problem_id,
            statement=statement,
            domain=domain,
            status=status,
            sketch=sketch,
            gaps=gaps,
            lean_goals=lean_goals,
            notes="Auxiliary heuristic only until external formal verification.",
        )

    def critique(self, attempt: ProofAttempt) -> ProofAttempt:
        """Hard gate: no MACHINE_CHECKED without external checker success."""
        if attempt.status == AttemptStatus.MACHINE_CHECKED and attempt.external_check is not True:
            attempt.status = AttemptStatus.GAPS_REMAIN
            attempt.gaps = list(attempt.gaps) + [
                "CRITIC: MACHINE_CHECKED revoked — external_check is not True"
            ]
        if attempt.external_check is True and not attempt.gaps:
            attempt.status = AttemptStatus.MACHINE_CHECKED
        elif attempt.external_check is True and attempt.gaps:
            attempt.status = AttemptStatus.GAPS_REMAIN
            attempt.notes = "External check passed some goals but gaps remain."
        if attempt.external_check is False:
            attempt.status = AttemptStatus.REFUTED
        return attempt

    def run_external_check(self, attempt: ProofAttempt) -> ProofAttempt:
        if not self.external_checker:
            attempt.gaps = list(attempt.gaps) + [
                "No external_checker configured (wire Lean/Isabelle/CAS)."
            ]
            attempt.external_check = None
            return self.critique(attempt)
        # Checker receives problem_id; returns bool
        ok = bool(self.external_checker(attempt.problem_id))
        attempt.external_check = ok
        if ok and not attempt.gaps:
            attempt.status = AttemptStatus.MACHINE_CHECKED
        return self.critique(attempt)
