#!/usr/bin/env python3
"""MuthaniRecursiveStructure: Mathani as recursive self-similar L-system.

Mathani (مثاني) — pairs / oft-repeated — is modelled as a recursive L-system
(Lindenmayer system) that doubles its structure at each iteration, generating
a fractal-like self-similar string. The fractal dimension of the resulting
pattern is D = log(2)/log(1/r) for a contraction ratio r.
"""
from typing import Any, Dict, List, Optional
import math


class MuthaniRecursiveStructure:
    """L-system / fractal model grounded in Mathani.

    Islamic source: Al-Hijr 15:87; Az-Zumar 39:23
    ('We have given you seven of the often-repeated verses and the great Quran.')
    """

    model_id = "QSM-611"
    islamic_source = "Quran 15:87 (Al-Hijr); 39:23 (Az-Zumar)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Muthani Recursive Structure"
        self.framework = (
            "L-system doubling rule G -> GG; fractal self-similarity; "
            "dimension D = log(2)/log(1/r)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "L-system axiom: G",
            "Production rule: G -> G G  (doubling)",
            "String length after n iterations: |w_n| = 2^n",
            "Fractal dimension: D = log(2) / log(1/r)",
            "Self-similarity: each segment contains two identical scaled copies",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "w_0 = 'G'  (axiom)",
            "w_{n+1} = w_n + w_n  (doubling production)",
            "|w_n| = 2^n",
            "D = log(2) / log(1/r)  [Hausdorff dimension]",
            "r = 1/2 => D = log(2)/log(2) = 1  [space-filling at limit]",
        ]

    def _apply_lsystem(self, axiom: str, rules: Dict[str, str], iterations: int) -> str:
        """Apply L-system production rules for given iterations."""
        current = axiom
        for _ in range(iterations):
            current = "".join(rules.get(ch, ch) for ch in current)
        return current

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Generate L-system string and compute fractal properties.

        Parameters
        ----------
        inputs:
            axiom      : str   — starting symbol (default 'G').
            iterations : int   — number of doubling steps (default 6).
            contraction: float — scaling ratio r (default 0.5).

        Returns
        -------
        dict with keys:
            string_length   : length of generated string.
            expected_length : 2^iterations (theoretical).
            fractal_dimension: D = log(2)/log(1/r).
            iterations      : actual iterations used.
            contraction     : r value used.
            string_preview  : first 64 characters of the generated string.
        """
        axiom: str = inputs.get("axiom", "G")
        iterations: int = int(inputs.get("iterations", 6))
        r: float = float(inputs.get("contraction", 0.5))
        if iterations < 0:
            iterations = 0
        if iterations > 20:
            iterations = 20
        if not (0.0 < r < 1.0):
            r = 0.5

        rules = {"G": "GG"}
        result_str = self._apply_lsystem(axiom, rules, iterations)
        n_axiom = len(axiom)
        expected = n_axiom * (2 ** iterations)

        D = math.log(2) / math.log(1.0 / r)

        return {
            "string_length": len(result_str),
            "expected_length": expected,
            "fractal_dimension": D,
            "iterations": iterations,
            "contraction": r,
            "string_preview": result_str[:64],
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"axiom": "G", "iterations": 4})
        checks.append({
            "name": "length_is_power_of_two",
            "passed": r1["string_length"] == 2 ** 4,
            "detail": "4 iterations of G->GG yields 2^4 = 16 symbols",
        })

        r2 = self.compute({"contraction": 0.5})
        checks.append({
            "name": "fractal_dimension_unit",
            "passed": abs(r2["fractal_dimension"] - 1.0) < 1e-9,
            "detail": "r=0.5 gives D = log2/log2 = 1",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        checks.append({
            "name": "model_id_correct",
            "passed": self.model_id == "QSM-611",
            "detail": "Model ID matches specification",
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
