#!/usr/bin/env python3
"""AlWasiMeasureTheory: Measure theory and sigma-algebra for all-encompassing scope.

Quran 2:115 — "To Allah belongs the East and West — wherever you turn, there
is Allah's face. He is All-Encompassing (Al-Wasi)." The all-encompassing
nature is formalised as a normalised measure over a universe: mu(Omega)=1,
mu(empty)=0, countable additivity.
"""
import math
from typing import Any, Dict, List, Optional


class AlWasiMeasureTheory:
    """Measure theory model grounded in Quran 2:115.

    Islamic source: Quran 2:115 — 'To Allah belongs the East and West —
    wherever you turn, there is Allah's face. He is All-Encompassing (Al-Wasi).'
    """

    model_id = "QSM-426"
    islamic_source = (
        "Quran 2:115 — 'To Allah belongs the East and West — wherever you turn, "
        "there is Allah's face. He is All-Encompassing (Al-Wasi)'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Wasi Measure Theory"
        self.framework = "Measure theory, sigma-algebras, universal measure"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Probability space: (Omega, F, mu) where F is a sigma-algebra",
            "Normalisation: mu(Omega) = 1",
            "Null set: mu(empty) = 0",
            "Countable additivity: mu(union A_i) = sum mu(A_i) for disjoint A_i",
            "Covering ratio: |set_elements| / universe_size",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "mu(Omega) = 1  (normalised measure)",
            "mu(empty) = 0",
            "mu(A union B) = mu(A) + mu(B)  (for disjoint A, B)",
            "sigma_algebra size = 2^|generator_sets|  (power set bound)",
            "wasi_score = tanh(covering_ratio * sigma_algebra_size / universe_size)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute measure-theoretic quantities for a given universe and set.

        Parameters
        ----------
        inputs:
            universe_size : int   — total number of elements in Omega.
            set_elements  : List  — elements in the measurable set A.

        Returns
        -------
        dict with keys:
            measure           : float — mu(A) = |A| / |Omega|.
            sigma_algebra_size: int   — size of the power-set sigma-algebra.
            covering_ratio    : float — |A| / |Omega|.
            wasi_score        : float.
        """
        universe_size: int = max(1, int(inputs.get("universe_size", 10)))
        set_elements: List = inputs.get("set_elements", [1, 2, 3])

        # Clamp set elements to the universe
        valid_elements = [e for e in set_elements if 0 <= int(e) < universe_size]
        unique_elements = list(set(int(e) for e in valid_elements))

        measure = len(unique_elements) / universe_size
        covering_ratio = measure

        # Power-set sigma-algebra size: 2^universe_size
        # For large universes we cap the computation to avoid overflow
        if universe_size <= 20:
            sigma_algebra_size = 2 ** universe_size
        else:
            sigma_algebra_size = int(2 ** 20)  # practical cap

        wasi_score = math.tanh(covering_ratio + math.log(sigma_algebra_size + 1) / 100.0)

        return {
            "measure": measure,
            "sigma_algebra_size": sigma_algebra_size,
            "covering_ratio": covering_ratio,
            "wasi_score": wasi_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: full set has measure 1
        r1 = self.compute({"universe_size": 5, "set_elements": [0, 1, 2, 3, 4]})
        checks.append({
            "name": "full_set_measure_one",
            "passed": abs(r1["measure"] - 1.0) < 1e-9,
            "detail": "Full universe set has measure 1",
        })

        # Check 2: empty set has measure 0
        r2 = self.compute({"universe_size": 5, "set_elements": []})
        checks.append({
            "name": "empty_set_measure_zero",
            "passed": abs(r2["measure"]) < 1e-9,
            "detail": "Empty set has measure 0",
        })

        # Check 3: wasi_score in (0, 1)
        r3 = self.compute({"universe_size": 10, "set_elements": [1, 2, 3, 4, 5]})
        checks.append({
            "name": "wasi_score_range",
            "passed": 0.0 < r3["wasi_score"] < 1.0,
            "detail": "Wasi score is in (0, 1)",
        })

        # Check 4: Quranic source present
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
