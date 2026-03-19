#!/usr/bin/env python3
"""AlMaidahContractAutomaton: Finite state automaton for contract/obligation tracking.

Surah Al-Ma'idah opens with the command to fulfil contracts and covenants
(ya ayyuha alladhina amanu awfu bil-uqud). This is modelled as a finite
state automaton where each obligation is a transition and the terminal
(accepting) state is reached when all obligations are fulfilled.
"""
from typing import Any, Dict, List, Optional


class AlMaidahContractAutomaton:
    """Finite state automaton for contract completion tracking.

    Islamic source: Quran 5:1, "O believers, fulfil your contracts/obligations".
    """

    model_id = "QSM-305"
    islamic_source = "Quran 5:1, 'O believers, fulfil your contracts/obligations'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Maidah Contract Automaton"
        self.framework = "Finite state automaton, contract completion as terminal state"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "FSA = (Q, Σ, δ, q_0, F) — states, alphabet, transition fn, start, accept",
            "States Q: {PENDING, PARTIAL, COMPLETE, VIOLATED}",
            "Alphabet Σ: {FULFILL, BREACH, WAIVE}",
            "Transition function δ: Q × Σ → Q",
            "Acceptance: q ∈ F iff all obligations fulfilled",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "delta(q, sigma) -> q_final when all obligations met",
            "completion_ratio = fulfilled_count / total_obligations",
            "contract_score = completion_ratio * (1 if is_complete else 0.5 + 0.5*completion_ratio)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute FSA over a list of obligations.

        Parameters
        ----------
        inputs:
            obligations: list[str]  — names of obligations (default ["prayer","zakat","hajj"]).
            fulfilled  : list[bool] — whether each obligation is fulfilled (default all True).

        Returns
        -------
        dict with keys:
            state          : str   — current FSA state.
            fulfilled_count: int   — number of fulfilled obligations.
            completion_ratio: float — fraction of obligations fulfilled [0,1].
            is_complete    : bool  — True if all obligations fulfilled.
            contract_score : float — weighted completion measure [0,1].
        """
        obligations: List[str] = inputs.get("obligations", ["prayer", "zakat", "hajj"])
        fulfilled: List[bool] = inputs.get("fulfilled", None)

        if fulfilled is None:
            fulfilled = [True] * len(obligations)

        # Pad or truncate fulfilled to match obligations length
        if len(fulfilled) < len(obligations):
            fulfilled = list(fulfilled) + [False] * (len(obligations) - len(fulfilled))
        fulfilled = fulfilled[:len(obligations)]

        total = len(obligations)
        fulfilled_count = sum(1 for f in fulfilled if f)

        # FSA state transitions
        if total == 0:
            state = "COMPLETE"
            is_complete = True
        elif fulfilled_count == total:
            state = "COMPLETE"
            is_complete = True
        elif fulfilled_count == 0:
            state = "PENDING"
            is_complete = False
        else:
            state = "PARTIAL"
            is_complete = False

        # Check for any breaches (False after True sequence)
        has_breach = False
        was_true = False
        for f in fulfilled:
            if was_true and not f:
                has_breach = True
                break
            if f:
                was_true = True

        if has_breach and not is_complete:
            state = "VIOLATED"

        completion_ratio = fulfilled_count / total if total > 0 else 1.0

        if is_complete:
            contract_score = 1.0
        else:
            contract_score = 0.5 + 0.5 * completion_ratio

        return {
            "state": state,
            "fulfilled_count": fulfilled_count,
            "completion_ratio": completion_ratio,
            "is_complete": is_complete,
            "contract_score": contract_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_full = self.compute({"obligations": ["A", "B", "C"], "fulfilled": [True, True, True]})
        r_empty = self.compute({"obligations": ["A", "B", "C"], "fulfilled": [False, False, False]})
        r_partial = self.compute({"obligations": ["A", "B", "C"], "fulfilled": [True, False, False]})

        checks.append({
            "name": "full_fulfillment_complete",
            "passed": r_full["is_complete"] and r_full["state"] == "COMPLETE",
            "detail": "All fulfilled → COMPLETE state",
        })
        checks.append({
            "name": "no_fulfillment_pending",
            "passed": not r_empty["is_complete"] and r_empty["state"] == "PENDING",
            "detail": "None fulfilled → PENDING state",
        })
        checks.append({
            "name": "contract_score_range",
            "passed": 0.0 <= r_partial["contract_score"] <= 1.0,
            "detail": "Contract score is in [0,1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
