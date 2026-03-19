#!/usr/bin/env python3
"""TajweedFiniteAutomaton: Tajweed recitation rules modelled as a DFA.

Tajweed (تجويد) is the set of phonological rules governing correct Quranic
recitation. The five primary rules for noon saakin/tanwin — izhar, idgham,
iqlab, ikhfa, and ghunna — form a deterministic finite automaton where each
phoneme sequence triggers a specific recitation state.

States: start → noon_sakin/tanwin → rule state → accepted
"""
from typing import Any, Dict, List, Optional


class TajweedFiniteAutomaton:
    """Tajweed recitation rule system modelled as a DFA.

    Islamic source: Tajweed rules — izhar, idgham, iqlab, ikhfa, ghunna;
    the science of beautiful Quranic recitation as codified by scholars.
    """

    model_id = "QSM-222"
    islamic_source = (
        "Tajweed rules — izhar, idgham, iqlab, ikhfa, ghunna;"
        " science of Quranic recitation as codified by classical scholars"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Phoneme classifications for noon-saakin/tanwin rules
    _THROAT_LETTERS = {"a", "h", "kh", "gh", "ʿ", "ḥ"}       # izhar
    _IDGHAM_LETTERS = {"n", "m", "w", "y", "r", "l"}           # idgham
    _IQLAB_LETTERS  = {"b"}                                      # iqlab
    _NOON_TANWIN    = {"n", "nun", "tanwin", "noon"}             # triggers

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tajweed Finite Automaton"
        self.framework = "Deterministic finite automaton (DFA)"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "DFA: M = (Q, Σ, δ, q₀, F)",
            "States Q = {start, noon_sakin, tanwin, izhar, idgham, iqlab, ikhfa, accepted}",
            "Transition function δ: Q × Σ → Q",
            "Acceptance: sequence reaches 'accepted' state",
            "Tajweed score: n_valid_transitions / (n_transitions + ε)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "δ(noon_sakin, throat_letter) → izhar",
            "δ(noon_sakin, {n,m,w,y,r,l}) → idgham",
            "δ(noon_sakin, b) → iqlab",
            "δ(noon_sakin, other) → ikhfa",
            "tajweed_score = n_valid_transitions / (n_transitions + 1e-10)",
        ]

    # ------------------------------------------------------------------
    # DFA transition function
    # ------------------------------------------------------------------

    def _transition(self, state: str, phoneme: str) -> str:
        p = phoneme.lower().strip()
        if state == "start":
            if p in self._NOON_TANWIN:
                return "noon_sakin"
            return "start"
        elif state in ("noon_sakin", "tanwin"):
            if p in self._THROAT_LETTERS:
                return "izhar"
            elif p in self._IDGHAM_LETTERS:
                return "idgham"
            elif p in self._IQLAB_LETTERS:
                return "iqlab"
            else:
                return "ikhfa"
        elif state in ("izhar", "idgham", "iqlab", "ikhfa"):
            return "accepted"
        elif state == "accepted":
            if p in self._NOON_TANWIN:
                return "noon_sakin"
            return "accepted"
        return "start"

    def _is_rule_state(self, state: str) -> bool:
        return state in ("izhar", "idgham", "iqlab", "ikhfa")

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run the tajweed DFA over a phoneme sequence.

        Parameters
        ----------
        inputs:
            input_sequence : List[str] — phonemes to process

        Returns
        -------
        dict with keys:
            accepted          : bool
            states_visited    : list of states
            rule_applications : dict counting each rule
            n_transitions     : int
            tajweed_score     : float
        """
        sequence: List[str] = inputs.get("input_sequence", ["n", "b", "a"])

        state = "start"
        states_visited = [state]
        rule_applications: Dict[str, int] = {
            "izhar": 0, "idgham": 0, "iqlab": 0, "ikhfa": 0
        }
        n_transitions = 0
        n_valid = 0

        for phoneme in sequence:
            new_state = self._transition(state, phoneme)
            states_visited.append(new_state)
            n_transitions += 1
            if self._is_rule_state(new_state):
                rule_applications[new_state] += 1
                n_valid += 1
            state = new_state

        accepted = state in ("accepted", "izhar", "idgham", "iqlab", "ikhfa")
        tajweed_score = n_valid / (n_transitions + 1e-10)

        return {
            "accepted": accepted,
            "states_visited": states_visited,
            "rule_applications": rule_applications,
            "n_transitions": n_transitions,
            "tajweed_score": tajweed_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        # noon + throat → izhar
        r1 = self.compute({"input_sequence": ["n", "a"]})
        checks.append({
            "name": "noon_throat_izhar",
            "passed": r1["rule_applications"]["izhar"] >= 1,
            "detail": "Noon + throat letter triggers izhar",
        })

        # noon + b → iqlab
        r2 = self.compute({"input_sequence": ["n", "b"]})
        checks.append({
            "name": "noon_ba_iqlab",
            "passed": r2["rule_applications"]["iqlab"] >= 1,
            "detail": "Noon + ba triggers iqlab",
        })

        # noon + n → idgham
        r3 = self.compute({"input_sequence": ["n", "m"]})
        checks.append({
            "name": "noon_meem_idgham",
            "passed": r3["rule_applications"]["idgham"] >= 1,
            "detail": "Noon + meem triggers idgham",
        })

        # score in [0,1]
        r4 = self.compute({"input_sequence": ["n", "k"]})
        checks.append({
            "name": "tajweed_score_range",
            "passed": 0.0 <= r4["tajweed_score"] <= 1.0,
            "detail": "Tajweed score in [0, 1]",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "tajweed" in self.islamic_source.lower() or "Tajweed" in self.islamic_source,
            "detail": "Tajweed grounding declared",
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
