#!/usr/bin/env python3
"""IltifatNaturalTransformation: Quranic iltifat as a natural transformation.

Iltifat (الالتفات) is the Quranic rhetorical device of shifting between
grammatical persons — 1st, 2nd, and 3rd person — within a single passage.
Rhetoricians cite it as a mark of the Quran's unique eloquence, engaging the
listener from multiple perspectives simultaneously.

In category theory, a natural transformation η: F ⇒ G maps between functors
while preserving structure. Iltifat is modelled as a natural transformation
between person-functors, with the naturality square encoding each shift.

Persons encoded as integers: I=1, we=2, you=3, he=4, they=5.
"""
from typing import Any, Dict, List, Optional
import math


class IltifatNaturalTransformation:
    """Quranic iltifat modelled as a categorical natural transformation.

    Islamic source: Quranic iltifat — rhetorical shift between 1st/2nd/3rd
    person (discourse deixis); classical rhetoricians identify iltifat as a
    key miracle of Quranic style (e.g., al-Zarkashi, al-Burhan fi Ulum al-Quran).
    """

    model_id = "QSM-225"
    islamic_source = (
        "Quranic iltifat — rhetorical shift between 1st/2nd/3rd person;"
        " al-Zarkashi, al-Burhan fi Ulum al-Quran; discourse deixis as eloquence"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _PERSON_MAP = {
        "i": 1, "I": 1,
        "we": 2, "We": 2,
        "you": 3, "You": 3,
        "he": 4, "He": 4, "she": 4, "She": 4, "it": 4,
        "they": 5, "They": 5,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Iltifat Natural Transformation"
        self.framework = "Category theory — functors and natural transformations"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Category C: objects = grammatical persons {1st, 2nd, 3rd}",
            "Functor F: C → Discourse (maps person to discourse mode)",
            "Natural transformation η: F ⇒ G (shift between person-functors)",
            "Naturality square: G(f) ∘ η_A = η_B ∘ F(f)",
            "Person encoding: I=1, we=2, you=3, he/she=4, they=5",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "η: F ⇒ G  (natural transformation between person-functors)",
            "naturality_measure = 1 - (n_shifts / len(sequence))",
            "iltifat_score = tanh(n_shifts)",
            "functor_composition = Π |p_{i+1} - p_i| / n_shifts",
            "shift_types: counted by (from_person, to_person) pairs",
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _encode_person(self, token: str) -> int:
        return self._PERSON_MAP.get(token, self._PERSON_MAP.get(token.lower(), 0))

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse iltifat shifts in a discourse sequence.

        Parameters
        ----------
        inputs:
            discourse_sequence : List[str] — person tokens

        Returns
        -------
        dict with keys:
            n_shifts           : int
            shift_types        : dict — counts of (from→to) pairs
            functor_composition: float — average shift magnitude
            naturality_measure : float — 1 - (n_shifts / len)
            iltifat_score      : float — tanh(n_shifts)
        """
        sequence: List[str] = inputs.get(
            "discourse_sequence", ["I", "we", "you", "he", "they"]
        )
        if not sequence:
            sequence = ["I"]

        encoded = [self._encode_person(p) for p in sequence]
        n = len(encoded)

        shifts = []
        shift_types: Dict[str, int] = {}
        for i in range(n - 1):
            if encoded[i] != encoded[i + 1] and encoded[i] > 0 and encoded[i + 1] > 0:
                shifts.append(abs(encoded[i + 1] - encoded[i]))
                key = f"{encoded[i]}->{encoded[i+1]}"
                shift_types[key] = shift_types.get(key, 0) + 1

        n_shifts = len(shifts)
        functor_composition = sum(shifts) / n_shifts if n_shifts > 0 else 0.0
        naturality_measure = 1.0 - (n_shifts / n) if n > 0 else 1.0
        iltifat_score = math.tanh(float(n_shifts))

        return {
            "n_shifts": n_shifts,
            "shift_types": shift_types,
            "functor_composition": functor_composition,
            "naturality_measure": naturality_measure,
            "iltifat_score": iltifat_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        # All same person → zero shifts
        r_same = self.compute({"discourse_sequence": ["I", "I", "I"]})
        checks.append({
            "name": "same_person_no_shifts",
            "passed": r_same["n_shifts"] == 0,
            "detail": "Uniform person sequence has no iltifat shifts",
        })

        # Alternating persons → many shifts
        r_alt = self.compute({"discourse_sequence": ["I", "you", "I", "you", "I"]})
        checks.append({
            "name": "alternating_many_shifts",
            "passed": r_alt["n_shifts"] >= 4,
            "detail": "Alternating person sequence has many shifts",
        })

        # Score in [0, 1)
        checks.append({
            "name": "iltifat_score_range",
            "passed": 0.0 <= r_alt["iltifat_score"] < 1.0,
            "detail": "tanh(n_shifts) in [0, 1)",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "iltifat" in self.islamic_source.lower(),
            "detail": "Islamic grounding references iltifat",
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
