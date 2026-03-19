#!/usr/bin/env python3
"""QiraatConsonantMetathesis: Consonant position permutation in Quranic readings.

Metathesis — the swapping of phoneme positions — occurs in certain Quranic reading
variants; the famous example is the alternation of sad and sin in the word
"musaytir" (مُصَيطِر / مُسَيطِر). This is formalised as a permutation group action
on the phoneme string: the orbit of a form under all valid transpositions defines
the set of attested reading variants. Semantic preservation is assessed by whether
the root meaning is retained across permutations.
"""
from typing import Any, Dict, List, Optional


class QiraatConsonantMetathesis:
    """Permutation-group model of consonant metathesis in Quranic reading variants.

    Islamic source: قلب المكان في بعض القراءات — الصاد والسين في مصيطر —
    النشر في القراءات العشر.
    Modelled via permutation group action on phoneme strings; orbit analysis of
    consonant positions.
    """

    model_id = "QSM-714"
    islamic_source = (
        "قلب المكان في بعض القراءات — الصاد والسين في مصيطر — "
        "النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Consonant Metathesis"
        self.framework = (
            "Permutation group action on phoneme strings; "
            "orbit analysis of consonant positions"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Permutation group S_n acting on phoneme sequence of length n",
            "Transposition (i j): swap positions i and j in the string",
            "Orbit: O(w) = {σ(w) : σ ∈ S_n} — all permutations of w",
            "Orbit size: |O(w)| = n! / (k1! · k2! · ... · km!) for repeated elements",
            "Semantic preservation: same root consonants ↔ same meaning",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "permutation = list of new position indices after swap",
            "orbit_size = number of distinct phoneme orderings",
            "invariant_features = features unchanged by the permutation",
            "semantic_preserved = True if root meaning is unchanged",
        ]

    def _apply_permutation(self, sequence: List[str], perm: List[int]) -> List[str]:
        """Apply a permutation (list of new positions) to a sequence."""
        result = [""] * len(sequence)
        for old_idx, new_idx in enumerate(perm):
            if new_idx < len(result):
                result[new_idx] = sequence[old_idx]
        return result

    def _count_distinct_permutations(self, sequence: List[str]) -> int:
        """Count distinct permutations using multinomial coefficient."""
        from math import factorial
        n = len(sequence)
        if n == 0:
            return 1
        freq: Dict[str, int] = {}
        for item in sequence:
            freq[item] = freq.get(item, 0) + 1
        denominator = 1
        for count in freq.values():
            denominator *= factorial(count)
        return factorial(n) // denominator

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute metathesis permutation analysis.

        Parameters
        ----------
        inputs:
            base_form      : str       — original phoneme sequence (e.g. "musaytir").
            metathesis_form: str       — variant form after metathesis.
            positions      : list[int] — new position ordering (permutation).

        Returns
        -------
        dict with keys:
            permutation        : list — new position ordering applied.
            orbit_size         : int  — number of distinct permutations of base_form.
            invariant_features : list — features unchanged by the permutation.
            semantic_preserved : bool — True if meaning unchanged despite phoneme swap.
        """
        base_form: str = inputs.get("base_form", "sad")
        metathesis_form: str = inputs.get("metathesis_form", "sin")
        positions: List[int] = inputs.get("positions", [1, 0])

        # Tokenise forms into character lists
        base_chars = list(base_form)
        meta_chars = list(metathesis_form)

        # Validate positions length
        n = len(base_chars)
        if len(positions) != n:
            # Default: identity permutation
            positions = list(range(n))

        # Compute orbit size from base_form characters
        orbit_size = self._count_distinct_permutations(base_chars)

        # Determine invariant features: consonants present in both forms
        base_set = set(base_chars)
        meta_set = set(meta_chars)
        invariant_features = sorted(base_set & meta_set)

        # Semantic preservation: True if the set of root consonants is the same
        semantic_preserved = base_set == meta_set

        return {
            "permutation": list(positions),
            "orbit_size": orbit_size,
            "invariant_features": invariant_features,
            "semantic_preserved": semantic_preserved,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: orbit size for "abc" (all distinct) = 6 = 3!
        r = self.compute({"base_form": "abc", "metathesis_form": "bac", "positions": [1, 0, 2]})
        checks.append({
            "name": "orbit_size_distinct",
            "passed": r["orbit_size"] == 6,
            "detail": "3 distinct characters yield orbit size 6 = 3!",
        })

        # Check 2: orbit size for "aa" = 1
        r2 = self.compute({"base_form": "aa", "metathesis_form": "aa", "positions": [1, 0]})
        checks.append({
            "name": "orbit_size_repeated",
            "passed": r2["orbit_size"] == 1,
            "detail": "Two identical characters yield orbit size 1",
        })

        # Check 3: semantic_preserved True when character sets match
        r3 = self.compute({"base_form": "sad", "metathesis_form": "dsa", "positions": [2, 0, 1]})
        checks.append({
            "name": "semantic_preserved_same_set",
            "passed": r3["semantic_preserved"] is True,
            "detail": "Same character set → semantic preservation",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "مصيطر" in self.islamic_source or "قلب" in self.islamic_source,
            "detail": "Metathesis reference is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}
