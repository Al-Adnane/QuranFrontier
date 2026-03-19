#!/usr/bin/env python3
"""RingCompositionPalindrome: Quranic chiastic/ring structure via palindromic analysis.

Ring composition (also called chiasm or concentric structure) is a literary
device in which themes or passages are arranged in a mirror-like pattern:
A-B-C-B'-A', with the central element C as the pivot. Scholars such as
Mary Douglas and Michel Cuypers have identified extensive ring structures
throughout the Quran (e.g., Surah al-Baqarah as a 7-part ring).

Formally, a sequence w = wᴿ (w equals its reversal) is a palindrome. This
module computes the degree of palindromic symmetry as a proxy for ring depth,
with partial palindrome scoring based on matching pairs from the outside in.
"""
from typing import Any, Dict, List, Optional, Union


class RingCompositionPalindrome:
    """Palindromic symmetry model of Quranic ring/chiastic composition.

    Islamic source: Quranic ring/chiastic composition — concentric thematic
    structure (A-B-C-B'-A'); as analysed by Cuypers in 'The Banquet' and
    Douglas in 'Thinking in Circles'.
    """

    model_id = "QSM-227"
    islamic_source = (
        "Quranic ring/chiastic composition — concentric thematic structure (A-B-C-B'-A');"
        " Cuypers 'The Banquet', Douglas 'Thinking in Circles'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ring Composition Palindrome"
        self.framework = "Palindromic automata, string symmetry analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Palindrome condition: w = wᴿ (reversal symmetry)",
            "Partial palindrome score: matching_pairs / total_pairs",
            "Ring depth: len(sequence) // 2",
            "Centre element: sequence[len//2] for odd-length sequences",
            "Chiastic score = symmetry_score (palindromic measure)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "w = wᴿ  (full palindrome)",
            "symmetry_score = matching_pairs / total_pairs",
            "ring_depth = len(sequence) // 2",
            "matching_pairs = |{i : seq[i] == seq[n-1-i], i < n//2}|",
            "chiastic_score = symmetry_score",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse palindromic/ring symmetry of a thematic sequence.

        Parameters
        ----------
        inputs:
            thematic_sequence : List[str | int] — thematic labels

        Returns
        -------
        dict with keys:
            is_palindrome  : bool
            symmetry_score : float — matching_pairs / total_pairs
            center_element : any  — middle element (None for even length)
            ring_depth     : int  — len // 2
            chiastic_score : float — equals symmetry_score
        """
        sequence: List = inputs.get("thematic_sequence", ["A", "B", "C", "B", "A"])
        if not sequence:
            sequence = ["A"]

        n = len(sequence)
        ring_depth = n // 2
        total_pairs = ring_depth  # pairs to check: (0,n-1), (1,n-2), ..., (k-1, n-k)

        matching_pairs = 0
        for i in range(ring_depth):
            if sequence[i] == sequence[n - 1 - i]:
                matching_pairs += 1

        is_palindrome = (matching_pairs == total_pairs) and (total_pairs > 0 or n == 1)

        # Symmetry score
        if total_pairs == 0:
            symmetry_score = 1.0 if n == 1 else 0.0
        else:
            symmetry_score = matching_pairs / total_pairs

        # Centre element
        if n % 2 == 1:
            center_element = sequence[n // 2]
        else:
            center_element = None

        chiastic_score = symmetry_score

        return {
            "is_palindrome": is_palindrome,
            "symmetry_score": symmetry_score,
            "center_element": center_element,
            "ring_depth": ring_depth,
            "chiastic_score": chiastic_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Perfect ring → palindrome
        r_pal = self.compute({"thematic_sequence": ["A", "B", "C", "B", "A"]})
        checks.append({
            "name": "perfect_ring_is_palindrome",
            "passed": r_pal["is_palindrome"] is True,
            "detail": "A-B-C-B-A is a perfect ring/palindrome",
        })

        # Non-palindrome
        r_nonpal = self.compute({"thematic_sequence": ["A", "B", "C", "D", "E"]})
        checks.append({
            "name": "non_ring_not_palindrome",
            "passed": r_nonpal["is_palindrome"] is False,
            "detail": "A-B-C-D-E is not a palindrome",
        })

        # Symmetry score in [0, 1]
        checks.append({
            "name": "symmetry_score_range",
            "passed": 0.0 <= r_pal["symmetry_score"] <= 1.0,
            "detail": "Symmetry score in [0, 1]",
        })

        # Centre element of odd sequence
        checks.append({
            "name": "center_element_odd",
            "passed": r_pal["center_element"] == "C",
            "detail": "Centre element of A-B-C-B-A is C",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "ring" in self.islamic_source.lower() or "chiast" in self.islamic_source.lower(),
            "detail": "Islamic grounding references ring composition",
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
