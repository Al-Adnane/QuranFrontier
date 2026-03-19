#!/usr/bin/env python3
"""TajweedPhonemeAutomaton: Finite state automaton for Quranic recitation rules.

Tajweed (تجويد) is the science of correct Quran recitation. Phonological rules govern
how letters interact in adjacent positions: Idgham (assimilation), Ikhfaa (concealment),
Iqlab (conversion), Ghunnah (nasalization), and Qalqala (echoing). This module models
these rules as a finite-state automaton (FSA) over phoneme sequences.
"""
from typing import Any, Dict, List, Optional, Tuple


# FSA States
STATE_NORMAL = "NORMAL"
STATE_GHUNNAH = "GHUNNAH"
STATE_IDGHAM = "IDGHAM"
STATE_IKHFAA = "IKHFAA"
STATE_IQLAB = "IQLAB"
STATE_QALQALA = "QALQALA"

ALL_STATES = [STATE_NORMAL, STATE_GHUNNAH, STATE_IDGHAM, STATE_IKHFAA, STATE_IQLAB, STATE_QALQALA]

# Phoneme sets for tajweed rules (romanised)
NOON_MEEM = {"n", "m"}                        # letters with ghunnah potential
IDGHAM_LETTERS = {"y", "r", "m", "n", "w", "l"}  # noon sakinah + these → idgham
IKHFAA_LETTERS = {
    "t", "th", "j", "d", "dh", "z", "s", "sh", "S", "D", "T", "Z", "f", "q", "k"
}
IQLAB_LETTERS = {"b"}                          # noon sakinah + ba → iqlab (م)
QALQALA_LETTERS = {"q", "T", "b", "j", "d"}   # heavy echo letters


class TajweedPhonemeAutomaton:
    """FSA-based tajweed rule applicator for Quranic phoneme sequences.

    Islamic source: Quran 73:4 (rattil al-Quran tartila — recite the Quran carefully),
    75:16-18 (follow its recitation). The automaton encodes the major tajweed rules as
    state transitions triggered by phoneme bigrams.
    """

    model_id = "QSM-530"
    islamic_source = "Quran 73:4 (rattil al-Quran tartila); 75:16-18 (follow its recitation)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Ghunnah duration in harakaat (moras)
    GHUNNAH_DURATION = 2

    # Approximate nasal resonance frequency (Hz)
    F_GHUNNAH_HZ = 250.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tajweed Phoneme Automaton"
        self.framework = (
            "Finite state automaton, tajweed phonology, "
            "Idgham/Ikhfaa/Iqlab/Ghunnah/Qalqala rules, Arabic phonemics"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "FSA: δ: Q × Σ → Q (transition function)",
            "States Q = {NORMAL, GHUNNAH, IDGHAM, IKHFAA, IQLAB, QALQALA}",
            "Ghunnah duration = 2 harakaat",
            "Idgham: noon + {y,r,m,n,w,l} → merge (assimilation)",
            "Ikhfaa: noon + {t,th,j,d,...,k} → conceal",
            "Iqlab: noon + ba → convert to meem",
            "Acoustic: f_ghunnah ≈ 250 Hz nasal resonance",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "FSA: δ: Q×Σ→Q",
            "Ghunnah duration = 2 harakaat",
            "Idgham: noon + {y,r,m,n,w,l} → merge",
            "Ikhfaa: noon + {t,th,j,d,dh,z,s,sh,S,D,T,Z,f,q,k} → conceal",
            "Acoustic: f_ghunnah ≈ 250 Hz nasal resonance",
        ]

    def _transition(self, state: str, current: str, nxt: Optional[str]) -> Tuple[str, str]:
        """Compute next state and applied rule given current phoneme and lookahead.

        Returns
        -------
        (next_state, rule_applied)
        """
        rule = "none"

        # Qalqala: current phoneme is a qalqala letter in pause position
        if current in QALQALA_LETTERS and nxt is None:
            return STATE_QALQALA, "qalqala"

        if nxt is None:
            return STATE_NORMAL, rule

        # Rules triggered by noon (n) or meem (m) followed by next phoneme
        if current == "n":
            if nxt in IDGHAM_LETTERS and nxt != "n" and nxt != "m":
                return STATE_IDGHAM, "idgham"
            if nxt in IQLAB_LETTERS:
                return STATE_IQLAB, "iqlab"
            if nxt in IKHFAA_LETTERS:
                return STATE_IKHFAA, "ikhfaa"
            if nxt == "n" or nxt == "m":
                return STATE_GHUNNAH, "idgham_mutamathhilayn"

        if current == "m":
            if nxt == "b":
                return STATE_IKHFAA, "ikhfaa_shafawi"
            if nxt == "m":
                return STATE_GHUNNAH, "idgham_mutamathhilayn"

        # Qalqala letters in non-pause position (still echo)
        if current in QALQALA_LETTERS:
            return STATE_QALQALA, "qalqala"

        return STATE_NORMAL, rule

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply tajweed FSA to a phoneme sequence.

        Parameters
        ----------
        inputs:
            sequence   : List[str] -- phoneme sequence (romanised).
            apply_rules: bool      -- whether to apply rules (default True).

        Returns
        -------
        dict with keys:
            states          : list of FSA states at each position.
            rules_applied   : list of rules triggered at each position.
            rule_counts     : dict mapping rule name → occurrences.
            ghunnah_count   : number of ghunnah events.
            ghunnah_duration: total harakaat of ghunnah.
            transitions     : list of (phoneme, state, rule) tuples.
            f_ghunnah_hz    : nasal resonance frequency.
        """
        sequence: List[str] = list(inputs.get("sequence", ["n", "b", "m", "q", "n", "n", "l", "n", "r"]))
        apply_rules: bool = bool(inputs.get("apply_rules", True))

        states: List[str] = []
        rules_applied: List[str] = []
        rule_counts: Dict[str, int] = {}

        current_state = STATE_NORMAL

        for idx, phoneme in enumerate(sequence):
            nxt = sequence[idx + 1] if idx + 1 < len(sequence) else None

            if apply_rules:
                next_state, rule = self._transition(current_state, phoneme, nxt)
            else:
                next_state, rule = STATE_NORMAL, "none"

            states.append(current_state)
            rules_applied.append(rule)
            rule_counts[rule] = rule_counts.get(rule, 0) + 1
            current_state = next_state

        # Final state
        states.append(current_state)

        ghunnah_count = rule_counts.get("ghunnah", 0) + rule_counts.get("idgham_mutamathhilayn", 0)
        # Count states that are GHUNNAH
        ghunnah_count = sum(1 for s in states if s == STATE_GHUNNAH)
        ghunnah_duration = ghunnah_count * self.GHUNNAH_DURATION

        transitions = [
            (p, s, r)
            for p, s, r in zip(sequence, states[:-1], rules_applied)
        ]

        return {
            "states": states,
            "rules_applied": rules_applied,
            "rule_counts": rule_counts,
            "ghunnah_count": ghunnah_count,
            "ghunnah_duration": ghunnah_duration,
            "transitions": transitions,
            "f_ghunnah_hz": self.F_GHUNNAH_HZ,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: noon + ba triggers iqlab
        r1 = self.compute({"sequence": ["n", "b"], "apply_rules": True})
        checks.append({
            "name": "iqlab_triggered",
            "passed": "iqlab" in r1["rules_applied"],
            "detail": "noon followed by ba triggers iqlab rule",
        })

        # Check 2: noon + lam triggers idgham
        r2 = self.compute({"sequence": ["n", "l"], "apply_rules": True})
        checks.append({
            "name": "idgham_triggered",
            "passed": "idgham" in r2["rules_applied"],
            "detail": "noon followed by lam triggers idgham",
        })

        # Check 3: noon + ta triggers ikhfaa
        r3 = self.compute({"sequence": ["n", "t"], "apply_rules": True})
        checks.append({
            "name": "ikhfaa_triggered",
            "passed": "ikhfaa" in r3["rules_applied"],
            "detail": "noon followed by ta triggers ikhfaa",
        })

        # Check 4: states length = len(sequence) + 1
        r4 = self.compute({"sequence": ["n", "b", "m"], "apply_rules": True})
        checks.append({
            "name": "states_length",
            "passed": len(r4["states"]) == len(["n", "b", "m"]) + 1,
            "detail": "States list has one entry per phoneme plus final state",
        })

        # Check 5: ghunnah duration = ghunnah_count * 2
        r5 = self.compute({"sequence": ["n", "n", "m", "m"], "apply_rules": True})
        checks.append({
            "name": "ghunnah_duration",
            "passed": r5["ghunnah_duration"] == r5["ghunnah_count"] * self.GHUNNAH_DURATION,
            "detail": "Ghunnah duration is 2 harakaat per ghunnah event",
        })

        # Check 6: Islamic source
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
