#!/usr/bin/env python3
"""AsbabSafaaMarwaRitualChain: Markov chain over Sa'i ritual states (QSM-740).

Occasion of Revelation: Al-Baqarah 2:158. The Companions were reluctant to
perform sa'i between Safa and Marwa because of its association with pre-Islamic
idol worship. The verse was revealed to clarify its permissibility and sanctity.
The ritual is modelled as a Markov chain alternating between two absorbing
attractor states (Safa and Marwa) over exactly 7 traversals.
"""
from typing import Any, Dict, List, Optional


class AsbabSafaaMarwaRitualChain:
    """Markov chain model of the Sa'i ritual between Safa and Marwa.

    Islamic source: أسباب نزول البقرة:١٥٨ — كراهة الصحابة السعي بين الصفا
    والمروة لارتباطهما بالمشركين — أسباب النزول للواحدي.
    """

    model_id = "QSM-740"
    islamic_source = (
        "أسباب نزول البقرة:١٥٨ — كراهة الصحابة السعي بين الصفا والمروة "
        "لارتباطهما بالمشركين — أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    TOTAL_ITERATIONS = 7

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Safaa Marwa Ritual Chain"
        self.framework = (
            "Markov chain over ritual states; 7 iterations between two absorbing states"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Markov chain: S = {safa, marwa}, alternating deterministic transitions",
            "Transition matrix: T[safa→marwa] = 1, T[marwa→safa] = 1",
            "Ritual progress: π(t) = t / 7 for t ∈ {0,1,...,7}",
            "Completion: C = (iteration ≥ 7)",
            "Absorbing state: marwa at t=7 (final traversal ends at Marwa)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "next_state = 'marwa' if current == 'safa' else 'safa'",
            "iterations_remaining = max(0, 7 - iteration)",
            "ritual_progress = iteration / 7",
            "is_complete = iteration >= 7",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute the next ritual state in the Sa'i Markov chain.

        Parameters
        ----------
        inputs:
            current_state : str  — 'safa' or 'marwa' (current position).
            iteration     : int  — number of traversals completed so far [0..7].
            completed     : bool — whether ritual is already marked complete.

        Returns
        -------
        dict with keys:
            next_state         : str   — the next state after one traversal.
            iterations_remaining: int  — how many traversals remain.
            ritual_progress    : float — fraction of ritual completed [0.0, 1.0].
            is_complete        : bool  — True when iteration >= 7.
        """
        current_state: str = inputs.get("current_state", "safa")
        iteration: int = int(inputs.get("iteration", 0))
        _completed: bool = bool(inputs.get("completed", False))

        if current_state not in ("safa", "marwa"):
            current_state = "safa"

        iteration = max(0, iteration)

        # Deterministic alternating transition
        next_state = "marwa" if current_state == "safa" else "safa"

        new_iteration = iteration + 1
        iterations_remaining = max(0, self.TOTAL_ITERATIONS - new_iteration)
        ritual_progress = min(1.0, new_iteration / self.TOTAL_ITERATIONS)
        is_complete = new_iteration >= self.TOTAL_ITERATIONS

        return {
            "next_state": next_state,
            "iterations_remaining": iterations_remaining,
            "ritual_progress": ritual_progress,
            "is_complete": is_complete,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: safa → marwa transition
        r = self.compute({"current_state": "safa", "iteration": 0})
        checks.append({
            "name": "safa_to_marwa",
            "passed": r["next_state"] == "marwa",
            "detail": "Safa transitions to Marwa",
        })

        # Check 2: marwa → safa transition
        r2 = self.compute({"current_state": "marwa", "iteration": 1})
        checks.append({
            "name": "marwa_to_safa",
            "passed": r2["next_state"] == "safa",
            "detail": "Marwa transitions back to Safa",
        })

        # Check 3: complete at iteration 6 (7th traversal)
        r3 = self.compute({"current_state": "safa", "iteration": 6})
        checks.append({
            "name": "complete_at_seven",
            "passed": r3["is_complete"] is True,
            "detail": "Ritual is complete after 7 traversals",
        })

        # Check 4: ritual_progress in [0, 1]
        checks.append({
            "name": "progress_range",
            "passed": 0.0 <= r["ritual_progress"] <= 1.0,
            "detail": "Ritual progress is a valid fraction",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    # ------------------------------------------------------------------
    # Corpus-connected data retrieval
    # ------------------------------------------------------------------

    def get_corpus_data(self) -> Dict[str, Any]:
        """Retrieve real corpus data for the asbab of 2:158 (Safa/Marwa).

        Returns
        -------
        dict with keys:
            verse       : dict — full verse record for 2:158.
            text_ar     : str  — Arabic text of the verse.
            text_en     : str  — English translation.
            asbab       : dict — asbab al-nuzul entry for 2:158.
            occasion    : str  — occasion of revelation narrative.
            source      : str  — scholarly source for the asbab.
        """
        from science.corpus_connector import CorpusConnector
        cc = CorpusConnector()
        verse = cc.get_verse(2, 158)
        asbab = cc.get_asbab("2:158")

        return {
            "verse": verse,
            "text_ar": verse.get("text_ar", ""),
            "text_en": verse.get("text_en", ""),
            "asbab": asbab,
            "occasion": asbab.get("occasion", ""),
            "source": asbab.get("source", ""),
        }
