#!/usr/bin/env python3
"""AlTawbahStateMachine: Probabilistic FSM for repentance cycle dynamics.

Al-Tawbah (9:104) promises that Allah accepts tawbah (repentance) from His
servants. This is modelled as a probabilistic finite state machine over the
states {sin, remorse, repentance, forgiveness, relapse}, capturing the
stochastic dynamics of the repentance cycle.
"""
from typing import Any, Dict, List, Optional
import random


class AlTawbahStateMachine:
    """Probabilistic FSM for tawbah (repentance) dynamics.

    Islamic source: Quran 9:104, "Allah accepts repentance from His servants".
    """

    model_id = "QSM-309"
    islamic_source = "Quran 9:104, 'Allah accepts repentance from His servants'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DEFAULT_TRANSITIONS = {
        "sin":        {"remorse": 0.6, "sin": 0.4},
        "remorse":    {"repentance": 0.7, "sin": 0.3},
        "repentance": {"forgiveness": 0.8, "relapse": 0.2},
        "forgiveness": {"sin": 0.1, "forgiveness": 0.9},
        "relapse":    {"remorse": 0.5, "sin": 0.5},
    }

    VALID_STATES = {"sin", "remorse", "repentance", "forgiveness", "relapse"}

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Tawbah State Machine"
        self.framework = "Probabilistic finite state machine, repentance cycle transitions"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "States Q = {sin, remorse, repentance, forgiveness, relapse}",
            "Transition probabilities: T(q, q') = P(next=q' | current=q)",
            "Stationary distribution: pi = pi * T",
            "Ergodic property: all states reachable from any state",
            "Forgiveness visits: count of times in 'forgiveness' state",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(X_{t+1}=j | X_t=i) = T_{ij}  (Markov property)",
            "tawbah_score = forgiveness_visits / n_steps",
            "steady_state: pi*T = pi, sum(pi)=1",
        ]

    def _sample_next_state(self, current: str, transitions: Dict, rng: random.Random) -> str:
        """Sample next state from transition distribution."""
        trans = transitions.get(current, {"sin": 1.0})
        states = list(trans.keys())
        probs = list(trans.values())

        # Normalise
        total = sum(probs)
        if total <= 0:
            return current
        probs = [p / total for p in probs]

        r = rng.random()
        cumsum = 0.0
        for s, p in zip(states, probs):
            cumsum += p
            if r <= cumsum:
                return s
        return states[-1]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate probabilistic FSM for tawbah dynamics.

        Parameters
        ----------
        inputs:
            initial_state: str  — starting state (default "sin").
            transitions  : dict — state transition probabilities (default DEFAULT_TRANSITIONS).
            n_steps      : int  — number of simulation steps (default 50).

        Returns
        -------
        dict with keys:
            final_state       : str  — state after n_steps.
            state_history     : list — sequence of states visited.
            forgiveness_visits: int  — number of times in 'forgiveness' state.
            tawbah_score      : float — fraction of time in forgiveness [0,1].
        """
        initial_state: str = inputs.get("initial_state", "sin")
        transitions: Dict = inputs.get("transitions", None)
        n_steps: int = max(1, int(inputs.get("n_steps", 50)))
        seed: int = int(inputs.get("seed", 42))

        if transitions is None:
            transitions = self.DEFAULT_TRANSITIONS

        if initial_state not in self.VALID_STATES:
            initial_state = "sin"

        rng = random.Random(seed)
        current = initial_state
        history = [current]
        forgiveness_visits = 0

        for _ in range(n_steps):
            current = self._sample_next_state(current, transitions, rng)
            history.append(current)
            if current == "forgiveness":
                forgiveness_visits += 1

        tawbah_score = forgiveness_visits / n_steps

        return {
            "final_state": current,
            "state_history": history,
            "forgiveness_visits": forgiveness_visits,
            "tawbah_score": tawbah_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"initial_state": "sin", "n_steps": 200, "seed": 0})

        checks.append({
            "name": "final_state_valid",
            "passed": r["final_state"] in self.VALID_STATES,
            "detail": "Final state is a valid state",
        })
        checks.append({
            "name": "history_length",
            "passed": len(r["state_history"]) == 201,
            "detail": "State history has n_steps+1 entries (including initial)",
        })
        checks.append({
            "name": "tawbah_score_range",
            "passed": 0.0 <= r["tawbah_score"] <= 1.0,
            "detail": "Tawbah score is in [0,1]",
        })
        checks.append({
            "name": "forgiveness_reachable",
            "passed": r["forgiveness_visits"] > 0,
            "detail": "Forgiveness state is reachable from sin",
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
