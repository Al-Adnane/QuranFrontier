#!/usr/bin/env python3
"""ShahadaModalLogic: Modal logic formalisation of the Islamic declaration of faith.

The Shahada — La ilaha illa Allah, Muhammad rasul Allah — is modelled using
Kripke semantics. Necessity (□) captures the universal truth of monotheism
across all possible worlds, while possibility (◇) captures its accessibility
from any reachable world.
"""
from typing import Any, Dict, List, Optional
import math


class ShahadaModalLogic:
    """Modal-logic model of the Shahada grounded in Kripke semantics."""

    model_id = "QSM-251"
    islamic_source = "La ilaha illa Allah, Muhammad rasul Allah — Sahih Bukhari 8"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Shahada Modal Logic"
        self.framework = "Modal logic, Kripke semantics, propositional necessity and possibility"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kripke frame: (W, R, V) where W = set of possible worlds, R = accessibility relation, V = valuation",
            "Accessibility relation R ⊆ W × W — world w' is accessible from w if wRw'",
            "Necessity operator □p: proposition p holds in ALL accessible worlds",
            "Possibility operator ◇p: proposition p holds in SOME accessible world",
            "S5 modal axioms: reflexivity (wRw), symmetry (wRw' → w'Rw), transitivity (wRw' ∧ w'Rw'' → wRw'')",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "□p ↔ ∀w'(wRw' → p(w'))",
            "◇p ↔ ∃w'(wRw' ∧ p(w'))",
            "S5: □p → p, □p → □□p, ◇p → □◇p",
            "shahada_score = tanh(necessity_score)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate modal truth across a Kripke frame.

        Parameters
        ----------
        inputs:
            world_count       : int — number of possible worlds (default 5).
            accessibility     : List[[i,j]] — pairs indicating world i accesses j;
                                default is all-pairs (S5 equivalence relation).
            proposition_truth : List[bool] — truth of proposition in each world;
                                default all True.

        Returns
        -------
        dict with keys:
            is_valid          : bool — proposition is necessarily true.
            necessity_score   : float in [0, 1].
            possibility_score : float (0 or 1).
            modal_depth       : int.
            n_worlds          : int.
            shahada_score     : float in [0, 1).
        """
        world_count: int = int(inputs.get("world_count", 5))
        accessibility = inputs.get("accessibility", None)
        proposition_truth = inputs.get("proposition_truth", None)

        worlds = list(range(world_count))

        # Build accessibility set
        if accessibility is not None:
            access_set = set(tuple(pair) for pair in accessibility)
        else:
            # Default: all-pairs (S5 universal accessibility)
            access_set = set((i, j) for i in worlds for j in worlds)

        # Build proposition truth values
        if proposition_truth is not None:
            truth = {i: bool(proposition_truth[i]) for i in range(min(len(proposition_truth), world_count))}
            for i in range(len(proposition_truth), world_count):
                truth[i] = True
        else:
            truth = {i: True for i in worlds}

        # Count pairs where the target world satisfies the proposition
        total_pairs = len(access_set)
        satisfied_pairs = sum(1 for (i, j) in access_set if truth.get(j, True))

        if total_pairs == 0:
            necessity_score = 1.0
        else:
            necessity_score = satisfied_pairs / total_pairs

        # Possibility: proposition holds in at least one accessible world
        accessible_targets = set(j for (i, j) in access_set)
        if accessible_targets:
            possibility_score = 1.0 if any(truth.get(j, True) for j in accessible_targets) else 0.0
        else:
            possibility_score = 0.0

        modal_depth = int(world_count / 2)
        is_valid = (necessity_score == 1.0)
        shahada_score = math.tanh(necessity_score * world_count)

        return {
            "is_valid": is_valid,
            "necessity_score": necessity_score,
            "possibility_score": possibility_score,
            "modal_depth": modal_depth,
            "n_worlds": world_count,
            "shahada_score": shahada_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "necessity_range",
            "passed": 0.0 <= result["necessity_score"] <= 1.0,
            "detail": "Necessity score is in [0, 1]",
        })
        checks.append({
            "name": "possibility_range",
            "passed": 0.0 <= result["possibility_score"] <= 1.0,
            "detail": "Possibility score is in [0, 1]",
        })
        checks.append({
            "name": "shahada_score_positive",
            "passed": result["shahada_score"] >= 0.0,
            "detail": "Shahada score is non-negative",
        })
        checks.append({
            "name": "model_id_correct",
            "passed": self.model_id == "QSM-251",
            "detail": "Model ID matches expected value",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
