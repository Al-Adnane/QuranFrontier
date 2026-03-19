#!/usr/bin/env python3
"""KhalifaSuccessorStateMachine: Human vicegerency as finite-state automaton.

The concept of khalifa (vicegerent/steward) from Quran 2:30 is formalised as
a finite-state automaton (FSA) with divine input signals and ethical outputs.
States represent moral conditions; transitions are triggered by shariah-constrained
inputs; outputs measure ethical compliance.
"""
from typing import Any, Dict, List, Optional


class KhalifaSuccessorStateMachine:
    """Finite-state automaton model of khalifa (human vicegerency).

    Islamic source: Quran 2:30 (Al-Baqarah:30).
    """

    model_id = "QSM-538"
    islamic_source = "Quran 2:30 (Al-Baqarah:30) — 'inni ja'ilun fi al-ard khalifa'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # State definitions
    STATES = ["righteous", "straying", "repentant", "transgressing"]
    # Inputs constrained by shariah
    INPUTS_SHARIAH = ["worship", "service", "neglect", "tawbah", "transgress"]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khalifa Successor State Machine"
        self.framework = (
            "Human vicegerency as finite-state automaton with divine input "
            "and ethical output; x_{t+1} = f(x_t, u_t)"
        )

        # Transition function: (state, input) -> next_state
        self._transitions: Dict = {
            ("righteous", "worship"): "righteous",
            ("righteous", "service"): "righteous",
            ("righteous", "neglect"): "straying",
            ("righteous", "tawbah"): "righteous",
            ("righteous", "transgress"): "transgressing",
            ("straying", "worship"): "repentant",
            ("straying", "tawbah"): "repentant",
            ("straying", "neglect"): "transgressing",
            ("straying", "service"): "straying",
            ("straying", "transgress"): "transgressing",
            ("repentant", "worship"): "righteous",
            ("repentant", "service"): "righteous",
            ("repentant", "neglect"): "straying",
            ("repentant", "tawbah"): "righteous",
            ("repentant", "transgress"): "transgressing",
            ("transgressing", "tawbah"): "repentant",
            ("transgressing", "worship"): "repentant",
            ("transgressing", "neglect"): "transgressing",
            ("transgressing", "service"): "straying",
            ("transgressing", "transgress"): "transgressing",
        }

        # Output function (ethical score in [0,1])
        self._outputs: Dict = {
            "righteous": 1.0,
            "repentant": 0.75,
            "straying": 0.25,
            "transgressing": 0.0,
        }

    def get_mathematical_structures(self) -> List[str]:
        return [
            "FSA: (Q, Sigma, delta, q0, F) where Q=states, Sigma=inputs",
            "Transition: x_{t+1} = f(x_t, u_t); u_t in U_shariah",
            "Output: y_t = h(x_t) in [0,1] (ethical score)",
            "Reachability: set of states reachable from initial state",
            "Acceptance: F = {righteous} (final/accepting state set)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x_{t+1} = f(x_t, u_t)  [state transition]",
            "y_t = h(x_t)  [ethical output]",
            "u_t in U_shariah  [shariah-bounded input space]",
            "Stability: exists path from any state to 'righteous'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate FSA trajectory from initial state through input sequence.

        Parameters
        ----------
        inputs:
            initial_state : str  — starting state (default 'straying').
            input_sequence: List[str] — sequence of inputs (default ['tawbah','worship']).

        Returns
        -------
        dict with keys:
            final_state      : state after input sequence.
            final_output     : ethical score of final state.
            trajectory       : list of states visited.
            output_trajectory: list of ethical scores.
            accepted         : bool — final state is 'righteous'.
        """
        state = inputs.get("initial_state", "straying")
        if state not in self.STATES:
            state = "straying"

        seq = inputs.get("input_sequence", ["tawbah", "worship"])
        if not isinstance(seq, list):
            seq = ["tawbah"]

        trajectory = [state]
        output_traj = [self._outputs.get(state, 0.0)]

        for u in seq:
            if u not in self.INPUTS_SHARIAH:
                u = "neglect"
            key = (state, u)
            state = self._transitions.get(key, state)
            trajectory.append(state)
            output_traj.append(self._outputs.get(state, 0.0))

        return {
            "final_state": state,
            "final_output": self._outputs.get(state, 0.0),
            "trajectory": trajectory,
            "output_trajectory": output_traj,
            "accepted": state == "righteous",
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_good = self.compute({"initial_state": "straying", "input_sequence": ["tawbah", "worship"]})
        r_bad = self.compute({"initial_state": "righteous", "input_sequence": ["neglect", "transgress"]})

        checks.append({
            "name": "tawbah_leads_to_repentance",
            "passed": r_good["trajectory"][1] in ["repentant", "righteous"],
            "detail": "Tawbah transitions from straying toward good",
        })
        checks.append({
            "name": "transgression_reduces_score",
            "passed": r_bad["final_output"] < 1.0,
            "detail": "Transgression reduces ethical score",
        })
        checks.append({
            "name": "output_in_range",
            "passed": 0.0 <= r_good["final_output"] <= 1.0,
            "detail": "Ethical output is in [0,1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
