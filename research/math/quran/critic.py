#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Epistemic Critic — a hard logical gate backed by the Z3 theorem prover.

Answers to the three design challenges:

* **Neuro-symbolic bridge** — agents emit structured payloads only; a
  *registered translator* converts payload -> closed-vocabulary :class:`Atom`s.
  The critic refuses atoms with no translator and refuses raw auxiliary
  payloads that were never translated, so a tensor can never be paraphrased
  into a claim.

* **Contradiction detection** — no string matching.  Atoms become Z3 predicates
  over interned concept integers.  Primary atoms (L1-L3) are asserted as
  axioms; auxiliary atoms (L4-L20) become hypotheses.  ``UNSAT`` on
  ``axioms ∧ ¬hypothesis`` is a proven contradiction; ``SAT`` is a proven
  absence of contradiction in this vocabulary.  Anything outside the closed
  vocabulary is ``UNTRANSLABLE`` — rejected, never silently ignored.

* **Epistemic humility** — when L1-L3 are genuinely silent the critic returns
  ``Status.SILENT`` with a required :class:`Silence` block, and the schema
  forbids co-issuing a ruling.

This module judges *provenance, grounding and consistency*.  It issues no
theological verdict of its own.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import z3

from .ontology import Atom, Evidence, Level, Relation, Silence, State, Status

_PRED_NAMES: Dict[Relation, str] = {r: f"rel_{r.value}" for r in Relation}


@dataclass
class Finding:
    status: Status
    reason: str
    rule: str
    contradicting: Tuple[str, ...] = ()

    def __iter__(self):
        return iter((self.status, self.reason))


class Critic:
    """Hard gate between agent evidence and any published synthesis."""

    def __init__(self, *, require_grounding: bool = True):
        self.require_grounding = require_grounding
        self.trace: List[Dict] = []

    def evaluate(self, state: State) -> Finding:
        f = self._evaluate(state)
        self.trace.append({"rule": f.rule, "status": f.status.value, "reason": f.reason})
        return f


    # -- rules ----------------------------------------------------------
    def _evaluate(self, state: State) -> Finding:
        ev = state.evidence
        if not ev:
            return Finding(Status.REJECTED, "No evidence gathered.", "R0_empty")

        # Reject untranslated auxiliary structure outright (Q1).
        for e in ev:
            if e.level.is_auxiliary and e.payload is not None:
                return Finding(
                    Status.REJECTED,
                    f"{e.source_id} is auxiliary structure with no translator output.",
                    "R9_untranslated",
                )

        primary = [e for e in ev if e.level.is_primary]
        auxiliary = [e for e in ev if e.level.is_auxiliary]

        # Grounding: L4-20 may never stand alone.
        if self.require_grounding and auxiliary and not primary:
            if state.primary_queried:
                # L1-L3 were consulted and returned nothing -> humility (Q3).
                return Finding(
                    Status.SILENT,
                    "L1-L3 returned nothing for this query; no ruling may be issued.",
                    "R11_silence",
                )
            return Finding(
                Status.REJECTED,
                "Auxiliary evidence (L4-L20) has no grounding in L1-L3.",
                "R10_ungrounded",
            )

        # No primary evidence at all -> the tradition is silent, not wrong.
        if not primary:
            if state.primary_queried:
                return Finding(
                    Status.SILENT,
                    "L1-L3 returned nothing for this query; no ruling may be issued.",
                    "R11_silence",
                )
            return Finding(Status.REJECTED, "No primary evidence gathered.", "R0_empty")

        verdict, detail = self._check_contradiction(primary, auxiliary)
        if verdict == "UNSAT":
            return Finding(
                Status.REJECTED,
                f"Auxiliary claim contradicts primary authority: {detail}",
                "R12_contradiction",
            )
        if verdict == "UNTRANSLABLE":
            return Finding(Status.REJECTED, detail, "R13_untranslatable")

        return Finding(Status.VALIDATED, "Synthesis conforms to the epistemic hierarchy.", "ok")

    # -- Z3 core (Q2) ----------------------------------------------------
    def _check_contradiction(
        self, primary: List[Evidence], auxiliary: List[Evidence]
    ) -> Tuple[str, str]:
        """Return (SAT|UNSAT|UNTRANSLABLE, detail)."""
        if not auxiliary:
            return "SAT", "no auxiliary claims to test"

        atoms_primary = self._collect(primary)
        atoms_aux = self._collect(auxiliary)
        if atoms_primary is None:
            return "UNTRANSLABLE", "Primary evidence carries untranslatable structure."
        if atoms_aux is None:
            return "UNTRANSLABLE", "Auxiliary evidence carries untranslatable structure."
        if not atoms_primary or not atoms_aux:
            return "SAT", "nothing to refute"

        symbols: Dict[str, object] = {}

        def sort(name: str):
            if name not in symbols:
                symbols[name] = z3.Int(f"c_{len(symbols)}")
            return symbols[name]

        preds = {
            r: z3.Function(_PRED_NAMES[r], z3.IntSort(), z3.IntSort(), z3.BoolSort())
            for r in Relation
        }

        def concretize(atoms: List[Atom]) -> List:
            out = []
            for a in atoms:
                p = preds[a.relation](sort(a.subject), sort(a.obj))
                out.append(p if a.polarity else z3.Not(p))
            return out


        s = z3.Solver()
        s.set("timeout", 2000)
        for i, clause in enumerate(concretize(atoms_primary)):
            s.assert_and_track(clause, z3.Bool(f"ax_{i}"))

        for atom, hyp in zip(atoms_aux, concretize(atoms_aux)):
            s.push()
            # Contradiction = axioms AND the auxiliary claim cannot both hold.
            s.add(hyp)
            res = s.check()
            s.pop()
            if res == z3.unsat:
                return "UNSAT", f"{atom.relation.value}({atom.subject}, {atom.obj})"
            if res == z3.unknown:
                return "UNTRANSLABLE", "solver returned unknown"
        return "SAT", "no refutation found"


    @staticmethod
    def _collect(evidence: List[Evidence]) -> Optional[List[Atom]]:
        out: List[Atom] = []
        for e in evidence:
            if e.atoms:
                out.extend(e.atoms)
            elif e.payload is not None:
                return None
        return out

    # -- verdict assembly ------------------------------------------------
    @staticmethod
    def silence_block(state: State, extra: Optional[str] = None) -> Silence:
        return Silence(
            scope=extra or state.query,
            queried_primary=[Level.L1_TEXTUAL, Level.L2_EXEGESIS, Level.L3_RHETORIC],
            prohibition="The transmitted tradition is silent here; "
                        "no theological ruling may be issued from computational evidence alone.",
        )


__all__ = ["Critic", "Finding"]
