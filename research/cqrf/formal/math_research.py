
"""Math Research Agent — open problems pipeline (separate from CQRF reception)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List


class ClaimStatus(str, Enum):
    OPEN = "OPEN"
    CONJECTURE = "CONJECTURE"
    HEURISTIC = "HEURISTIC"
    PROOF_SKETCH = "PROOF_SKETCH"
    MACHINE_CHECKED = "MACHINE_CHECKED"
    REFUTED = "REFUTED"
    WITHDRAWN = "WITHDRAWN"


@dataclass
class ResearchClaim:
    problem_id: str
    statement: str
    domain: str
    status: ClaimStatus = ClaimStatus.OPEN
    sketch: str = ""
    formalization_language: str = ""
    formalization_status: str = "none"
    confidence_note: str = (
        "Unverified model output is not a theorem. "
        "Prefer machine-checked formalization or peer review."
    )
    references: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "problem_id": self.problem_id,
            "statement": self.statement,
            "domain": self.domain,
            "status": self.status.value,
            "sketch": self.sketch,
            "formalization_language": self.formalization_language,
            "formalization_status": self.formalization_status,
            "confidence_note": self.confidence_note,
            "references": self.references,
        }


class MathResearchAgent:
    """Inspired by openai/math: claim → sketch → formalize → verify."""

    STRATEGY_LIBRARY = {
        "number_theory": [
            "circle method / exponential sums",
            "sieve methods",
            "L-functions and zero-free regions",
            "modular forms / Galois representations",
        ],
        "combinatorics": [
            "probabilistic method",
            "Szemeredi regularity / graph limits",
            "Fourier analysis on groups",
            "extremal / stability arguments",
        ],
        "analysis": [
            "energy methods / a priori estimates",
            "dispersive estimates",
            "calculus of variations",
            "spectral theory",
        ],
        "complexity": [
            "PCP / hardness reductions",
            "SDP hierarchies",
            "communication complexity barriers",
            "algebraic complexity",
        ],
        "algebra": [
            "representation theory",
            "homological algebra",
            "model theory tools",
            "K-theory / operator algebras",
        ],
    }

    def plan(self, statement: str, domain: str) -> Dict[str, Any]:
        strategies = self.STRATEGY_LIBRARY.get(
            domain, ["literature search", "special cases", "seek counterexample"]
        )
        return {
            "statement": statement,
            "domain": domain,
            "recommended_strategies": strategies,
            "pipeline": [
                "1. Formalize statement (quantifiers, spaces, constants)",
                "2. Check special cases / small parameters computationally",
                "3. Reduce to known theorems if possible",
                "4. Proof sketch with GAPS labeled explicitly",
                "5. Encode lemmas in Lean/Isabelle; discharge or mark sorry",
                "6. Only then claim MACHINE_CHECKED",
            ],
            "openai_math_lesson": (
                "Scale of attempt + partial Lean coverage. "
                "Unformalized claims can be wrong; verification is the product."
            ),
            "status": ClaimStatus.OPEN.value,
        }

    def attack(
        self,
        problem_id: str,
        statement: str,
        domain: str,
        *,
        sketch: str = "",
        formalization_status: str = "none",
    ) -> ResearchClaim:
        status = ClaimStatus.OPEN
        if sketch and formalization_status == "lean_complete":
            status = ClaimStatus.MACHINE_CHECKED
        elif sketch and formalization_status == "lean_partial":
            status = ClaimStatus.PROOF_SKETCH
        elif sketch:
            status = ClaimStatus.PROOF_SKETCH
        return ResearchClaim(
            problem_id=problem_id,
            statement=statement,
            domain=domain,
            status=status,
            sketch=sketch or "(no sketch yet)",
            formalization_language="Lean" if "lean" in formalization_status else "",
            formalization_status=formalization_status,
        )

    def how_to_answer_open_math(self) -> Dict[str, Any]:
        return {
            "title": "How a model stack can approach unanswered math questions",
            "requirements": [
                "Precise formal statement",
                "Long-horizon reasoning + tools (CAS, SMT, Lean)",
                "Lemma decomposition with explicit gaps",
                "Machine-checkable formalization for final claims",
                "Human expert review",
            ],
            "architecture": {
                "planner": "strategy by domain",
                "searcher": "papers, OEIS, mathlib",
                "prover_llm": "proof attempts / counterexamples",
                "formalizer": "Lean/Isabelle",
                "critic": "reject claims without discharged goals",
                "memory": "failed attempts and partial lemmas",
            },
            "status_lattice": [s.value for s in ClaimStatus],
            "what_cqrf_is_not": (
                "CQRF indexes Qur'anic reception and structural metrics. "
                "It is not a general theorem prover for open pure-math problems."
            ),
            "bridge_from_openai_math": [
                "Separate claim status from marketing",
                "Prefer formalized subset as high confidence",
                "Keep unformalized as PROOF_SKETCH / HEURISTIC only",
            ],
        }
