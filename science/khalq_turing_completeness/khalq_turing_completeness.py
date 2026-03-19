#!/usr/bin/env python3
"""KhalqTuringCompleteness: Creation word 'kun' as Turing-complete computation.

Khalq (خلق — creation) and the divine command 'kun' (كن — be!) are
modelled as a universal Turing machine. The act of creation is the execution
of a maximally compressed program: Kolmogorov complexity K(universe) is
short relative to the output. The 'kun fayakun' pattern (Be! and it is)
represents a one-step Turing transition from empty tape to full existence.
"""
from typing import Any, Dict, List, Optional, Tuple
import math


class KhalqTuringCompleteness:
    """Universal-computation model of divine creation (khalq / kun).

    Islamic source: Quran Al-Baqarah:117 (badi'u al-samawati wal-ard,
    wa-idha qada amran fa-innama yaqulu lahu kun fa-yakun);
    Ya-Sin:82 (innama amruhu idha arada shay'an an yaqula lahu kun fa-yakun).
    """

    model_id = "QSM-569"
    islamic_source = "Quran Al-Baqarah:117; Ya-Sin:82"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khalq Turing Completeness"
        self.framework = (
            "Turing machine; Kolmogorov complexity; "
            "universal computation; one-step creation; halting"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Turing machine: T = (Q, Gamma, delta, q0, F)",
            "Universal TM: simulates any TM from description",
            "Kolmogorov complexity: K(x) = min{|p| : U(p) = x}",
            "'Kun' = single-instruction creation: delta(q0, B) = (qF, x, R)",
            "Compression: K(universe) << |universe| (divine economy)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "T: (Q, Gamma, delta, q0, F)",
            "'kun' = universal Turing machine UTM",
            "K(universe) = min program length producing observable universe",
            "creation ratio: |output| / K(output) — compression factor",
            "khalq_score = 1 - K(output) / |output|",
        ]

    # ------------------------------------------------------------------
    # Minimal Turing machine simulator
    # ------------------------------------------------------------------

    @staticmethod
    def _run_tm(
        tape: List[str],
        transitions: Dict[Tuple[str, str], Tuple[str, str, str]],
        initial_state: str,
        accept_states: set,
        max_steps: int = 1000,
    ) -> Dict[str, Any]:
        """Run a Turing machine and return result.

        transitions: dict mapping (state, symbol) -> (new_state, write_symbol, direction)
        direction: 'L' or 'R'
        """
        tape = list(tape)
        head = 0
        state = initial_state
        steps = 0

        while state not in accept_states and steps < max_steps:
            if head < 0:
                tape.insert(0, "_")
                head = 0
            elif head >= len(tape):
                tape.append("_")

            symbol = tape[head]
            key = (state, symbol)
            if key not in transitions:
                break
            new_state, write_sym, direction = transitions[key]
            tape[head] = write_sym
            state = new_state
            head += (1 if direction == "R" else -1)
            steps += 1

        halted = state in accept_states
        return {
            "tape": tape,
            "final_state": state,
            "steps": steps,
            "halted": halted,
        }

    @staticmethod
    def _kolmogorov_approx(s: str) -> int:
        """Approximate K(s) via run-length encoding length."""
        if not s:
            return 0
        compressed = []
        count = 1
        for i in range(1, len(s)):
            if s[i] == s[i - 1]:
                count += 1
            else:
                compressed.append((s[i - 1], count))
                count = 1
        compressed.append((s[-1], count))
        # Encoded as pairs of (char, count)
        return sum(1 + len(str(c)) for _, c in compressed)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run a simple Turing machine and compute creation metrics.

        Parameters
        ----------
        inputs:
            input_tape   : str  — initial tape as string (default "_").
            n_ones       : int  — number of 1s to write (creation size, default 8).

        Returns
        -------
        dict with keys:
            output_tape     : final tape string.
            steps_taken     : number of TM steps.
            output_length   : |output|.
            k_approx        : approximate Kolmogorov complexity.
            khalq_score     : 1 - K/|output|, compression ratio.
            halted          : bool — TM reached accept state.
        """
        n_ones: int = max(1, int(inputs.get("n_ones", 8)))

        # Simple TM: write n_ones '1's on a blank tape, then halt
        # States: q0 (writing), qF (halt)
        # Transitions: (q0, _) -> (q0, 1, R) for each step except last
        # Simplified: use counter embedded in states
        transitions: Dict[Tuple[str, str], Tuple[str, str, str]] = {}
        states = [f"q{i}" for i in range(n_ones + 1)]
        for i in range(n_ones):
            transitions[(states[i], "_")] = (states[i + 1], "1", "R")
            transitions[(states[i], "1")] = (states[i + 1], "1", "R")

        tape = ["_"] * (n_ones + 1)
        result = self._run_tm(
            tape,
            transitions,
            initial_state=states[0],
            accept_states={states[n_ones]},
        )

        output_str = "".join(result["tape"]).strip("_")
        output_length = len(output_str) if output_str else 1
        k_approx = self._kolmogorov_approx(output_str or "1")
        # Khalq score: how compressed the creation is relative to description
        khalq_score = max(0.0, 1.0 - k_approx / output_length)

        return {
            "output_tape": output_str,
            "steps_taken": result["steps"],
            "output_length": output_length,
            "k_approx": k_approx,
            "khalq_score": khalq_score,
            "halted": result["halted"],
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_ones": 8})
        checks.append({
            "name": "tm_halts",
            "passed": r["halted"] is True,
            "detail": "Turing machine reaches accept state",
        })
        checks.append({
            "name": "output_non_empty",
            "passed": r["output_length"] > 0,
            "detail": "TM produces non-empty output",
        })
        checks.append({
            "name": "k_approx_positive",
            "passed": r["k_approx"] > 0,
            "detail": "Kolmogorov complexity estimate is positive",
        })
        checks.append({
            "name": "khalq_score_range",
            "passed": 0.0 <= r["khalq_score"] <= 1.0,
            "detail": "Khalq score in [0, 1]",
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
